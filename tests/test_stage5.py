"""Humidity and writing the offset."""

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)

from custom_components.ha_hmip_thermostate.core import engine
from homeassistant.components import persistent_notification
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .conftest import GROUP, PANEL, set_climate
from .test_integration import room_of, set_options, tick, turn

DISPLAY_ONLY = "switch.hmip_thermostate_nur_anzeigen"


def test_floor_in_the_chain():
    floor = engine.Request(18.0, reason="humidity")
    result = engine.calculate(17.0, floor=floor)
    assert result.target == 18.0
    assert result.steps[-2].state == "active"
    # Warm enough already
    assert engine.calculate(20.0, floor=floor).target == 20.0
    # An open window wins.
    window = {engine.WINDOW: engine.Request(12.0)}
    assert engine.calculate(20.0, window, floor=floor).target == 12.0


async def test_damp_room_stays_warm(hass, freezer, entry):
    hass.states.async_set("sensor.outside_dew", "5.0")
    await set_options(hass, freezer, entry, outdoor_dew_point="sensor.outside_dew")
    freezer.move_to("2026-12-11 23:00:00+00:00")
    # Warm enough: heating more does not help.
    set_climate(hass, GROUP, 17.0, "auto", current_humidity=70)
    await tick(hass, freezer, 61)
    assert room_of(entry)["target"] == 17.0
    set_climate(
        hass, GROUP, 17.0, "auto", current_humidity=70, current_temperature=19.0
    )
    await tick(hass, freezer, 6)
    room = room_of(entry)
    assert room["plan"] == 17.0
    assert room["target"] == 18.0
    assert room["reason"] == "humidity"
    assert hass.states.get("sensor.hmip_wohnen_grund").state == (
        "Zu feucht, mindestens 18,0"
    )
    # Air outside not drier
    hass.states.async_set("sensor.outside_dew", "15.0")
    await tick(hass, freezer, 6)
    assert room_of(entry)["target"] == 17.0
    hass.states.async_set("sensor.outside_dew", "5.0")
    await tick(hass, freezer, 6)
    assert room_of(entry)["target"] == 18.0
    # Not wanted in this room
    await turn(hass, "turn_off", "switch.hmip_wohnen_feuchteschutz")
    await tick(hass, freezer, 6)
    assert room_of(entry)["target"] == 17.0


async def test_offset_is_written(hass, freezer, entry):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    devices, entities = dr.async_get(hass), er.async_get(hass)
    device = devices.async_get_or_create(
        config_entry_id=owner.entry_id, identifiers={("homematicip_local", "panel")}
    )
    created = entities.async_get_or_create(
        "climate", "homematicip_local", "panel", device_id=device.id
    )
    hass.states.async_remove(PANEL)
    entities.async_update_entity(created.entity_id, new_entity_id=PANEL)
    async_mock_service(
        hass,
        "homematicip_local",
        "get_paramset",
        response={"TEMPERATURE_OFFSET": 0.0},
        supports_response=True,
    )
    written = async_mock_service(hass, "homematicip_local", "put_paramset")
    room = next(iter(entry.subentries.values()))
    hass.config_entries.async_update_subentry(
        entry, room, data={**room.data, "control_thermostat": PANEL}
    )
    await hass.async_block_till_done()
    await turn(hass, "turn_off", DISPLAY_ONLY)
    set_climate(hass, PANEL, 21.5, current_temperature=21.8)
    for _ in range(31):
        await tick(hass, freezer, 60)
    # Not without the switch
    assert not written

    await turn(hass, "turn_on", "switch.hmip_wohnen_offset_schreiben")
    await tick(hass, freezer, 60)
    assert [c.data["paramset"] for c in written] == [{"TEMPERATURE_OFFSET": -1.0}]
    assert written[0].data["device_id"] == device.id

    # At most every 6 hours
    for _ in range(10):
        await tick(hass, freezer, 60)
    assert len(written) == 1


async def test_outdoor_dew_point_from_weather(hass, freezer, entry):
    hub = entry.runtime_data
    # Without a choice the first weather entity with a dew point is used.
    hass.states.async_set("weather.home", "sunny", {"temperature": 2.0})
    hass.states.async_set(
        "weather.forecast_home",
        "sunny",
        {"temperature": 1.7, "humidity": 80, "dew_point": -1.4},
    )
    assert hub.outdoor_dew_point_entity() == "weather.forecast_home"
    assert hub.outdoor_dew_point() == -1.4
    # Chosen weather entity without dew point: Magnus formula
    hass.states.async_set(
        "weather.fusion", "sunny", {"temperature": 20.0, "humidity": 50}
    )
    await set_options(hass, freezer, entry, outdoor_dew_point="weather.fusion")
    hub = entry.runtime_data
    assert hub.outdoor_dew_point() == pytest.approx(9.3, abs=0.1)
    hass.states.async_set("weather.fusion", "unavailable")
    assert hub.outdoor_dew_point() is None
    # A sensor still works.
    hass.states.async_set("sensor.outside_dew", "5.0")
    await set_options(hass, freezer, entry, outdoor_dew_point="sensor.outside_dew")
    assert entry.runtime_data.outdoor_dew_point() == 5.0


async def test_damp_room_with_weather_entity(hass, freezer, entry):
    hass.states.async_set(
        "weather.forecast_home", "sunny", {"temperature": 6.0, "dew_point": 5.0}
    )
    await set_options(hass, freezer, entry)
    freezer.move_to("2026-12-11 23:00:00+00:00")
    set_climate(hass, GROUP, 17.0, "auto", current_humidity=70)
    await tick(hass, freezer, 61)
    set_climate(
        hass, GROUP, 17.0, "auto", current_humidity=70, current_temperature=19.0
    )
    await tick(hass, freezer, 6)
    assert room_of(entry)["target"] == 18.0
    # Air outside not drier
    hass.states.async_set(
        "weather.forecast_home", "rainy", {"temperature": 16.0, "dew_point": 15.0}
    )
    await tick(hass, freezer, 6)
    assert room_of(entry)["target"] == 17.0


VENTILATE = "binary_sensor.hmip_wohnen_luften_empfohlen"
DEHUMIDIFY = "binary_sensor.hmip_wohnen_entfeuchten_empfohlen"


async def test_humidity_advice(hass, freezer, entry):
    hass.states.async_set("sensor.outside_dew", "5.0")
    await set_options(hass, freezer, entry, outdoor_dew_point="sensor.outside_dew")
    calls = async_mock_service(hass, "homeassistant", "turn_on")
    await turn(hass, "turn_off", DISPLAY_ONLY)
    set_climate(hass, GROUP, 20.0, current_humidity=60)
    await tick(hass, freezer, 6)
    assert hass.states.get(VENTILATE).state == "off"
    assert hass.states.get(DEHUMIDIFY).state == "off"

    set_climate(hass, GROUP, 20.0, current_humidity=70)
    await tick(hass, freezer, 6)
    assert hass.states.get(VENTILATE).state == "on"
    assert hass.states.get(DEHUMIDIFY).state == "on"
    assert hass.states.get(VENTILATE).attributes["limit"] == 65
    # Nothing is switched, it is only a recommendation.
    assert not calls

    # Air outside not drier: airing does not help.
    hass.states.async_set("sensor.outside_dew", "18.0")
    await tick(hass, freezer, 6)
    assert hass.states.get(VENTILATE).state == "off"
    assert hass.states.get(DEHUMIDIFY).state == "on"

    # Below the limit, but not clearly: still damp.
    set_climate(hass, GROUP, 20.0, current_humidity=63)
    await tick(hass, freezer, 6)
    assert hass.states.get(DEHUMIDIFY).state == "on"
    set_climate(hass, GROUP, 20.0, current_humidity=59)
    await tick(hass, freezer, 6)
    assert hass.states.get(DEHUMIDIFY).state == "off"


async def test_old_devices_are_dropped(hass, freezer, entry, hass_storage):
    room = next(iter(entry.subentries.values()))
    hass.config_entries.async_update_subentry(
        entry,
        room,
        data={**room.data, "ventilation": ["fan.vent"], "auto_windows": ["cover.roof"]},
    )
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, "rain_sensor": "binary_sensor.rain"}
    )
    await hass.async_block_till_done()
    hass_storage["ha_hmip_thermostate.humidity"] = {
        "version": 1,
        "data": {"ours": {"fan.vent": room.subentry_id}, "offsets": {}},
    }
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    data = entry.subentries[room.subentry_id].data
    assert "ventilation" not in data and "auto_windows" not in data
    assert "rain_sensor" not in entry.options
    notes = persistent_notification._async_get_or_create_notifications(hass)
    assert "fan.vent" in notes["ha_hmip_thermostate_humidity_devices"]["message"]


async def test_sensors_with_other_units_are_refused(hass, entry):
    hass.states.async_set(
        "sensor.spread",
        "3",
        {"unit_of_measurement": "K", "device_class": "temperature"},
    )
    flow = hass.config_entries.options
    result = await flow.async_init(entry.entry_id)
    result = await flow.async_configure(
        result["flow_id"], {"outdoor_dew_point": "sensor.spread"}
    )
    assert result["errors"] == {"outdoor_dew_point": "wrong_unit"}

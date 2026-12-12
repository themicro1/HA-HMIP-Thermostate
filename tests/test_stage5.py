"""Humidity and writing the offset."""

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)

from custom_components.ha_hmip_thermostate.core import engine
from custom_components.ha_hmip_thermostate.humidity import window_allowed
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


def test_window_allowed():
    assert window_allowed(12.0, 8.0, False)
    assert not window_allowed(12.0, 8.0, True)
    assert not window_allowed(12.0, 13.0, False)
    assert not window_allowed(None, 8.0, False)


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


async def test_devices_against_humidity(hass, freezer, entry):
    room = next(iter(entry.subentries.values()))
    hass.states.async_set("fan.vent", "off")
    hass.states.async_set("cover.roof", "closed")
    hass.states.async_set("sensor.outside_dew", "5.0")
    hass.states.async_set("binary_sensor.rain", "off")
    hass.config_entries.async_update_subentry(
        entry,
        room,
        data={**room.data, "ventilation": ["fan.vent"], "auto_windows": ["cover.roof"]},
    )
    await set_options(
        hass,
        freezer,
        entry,
        outdoor_dew_point="sensor.outside_dew",
        rain_sensor="binary_sensor.rain",
    )
    on = async_mock_service(hass, "homeassistant", "turn_on")
    off = async_mock_service(hass, "homeassistant", "turn_off")
    opened = async_mock_service(hass, "cover", "open_cover")
    closed = async_mock_service(hass, "cover", "close_cover")

    # Nothing while only displaying
    set_climate(hass, GROUP, 20.0, current_humidity=70)
    await tick(hass, freezer, 6)
    assert not on and not opened

    await turn(hass, "turn_off", DISPLAY_ONLY)
    await tick(hass, freezer, 6)
    assert [c.data["entity_id"] for c in on] == ["fan.vent"]
    assert [c.data["entity_id"] for c in opened] == ["cover.roof"]
    hass.states.async_set("fan.vent", "on")
    hass.states.async_set("cover.roof", "open")
    assert room_of(entry)["humidity_devices"]["window_allowed"] is True

    # Rain closes the window, the fan keeps running.
    hass.states.async_set("binary_sensor.rain", "on")
    await tick(hass, freezer, 6)
    assert [c.data["entity_id"] for c in closed] == ["cover.roof"]
    assert not off
    hass.states.async_set("cover.roof", "closed")

    # Dry again: only what was switched here goes off.
    set_climate(hass, GROUP, 20.0, current_humidity=55)
    await tick(hass, freezer, 6)
    assert [c.data["entity_id"] for c in off] == ["fan.vent"]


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


async def test_no_windows_without_rain_sensor(hass, freezer, entry):
    room = next(iter(entry.subentries.values()))
    hass.states.async_set("cover.roof", "closed")
    hass.states.async_set(
        "weather.forecast_home", "sunny", {"temperature": 6.0, "dew_point": 5.0}
    )
    hass.config_entries.async_update_subentry(
        entry, room, data={**room.data, "auto_windows": ["cover.roof"]}
    )
    await set_options(hass, freezer, entry, outdoor_dew_point="weather.forecast_home")
    opened = async_mock_service(hass, "cover", "open_cover")
    await turn(hass, "turn_off", DISPLAY_ONLY)
    set_climate(hass, GROUP, 20.0, current_humidity=70)
    await tick(hass, freezer, 6)
    assert not opened
    assert room_of(entry)["humidity_devices"]["window_allowed"] is False

"""Cooling."""

from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)

from custom_components.ha_hmip_thermostate.const import DOMAIN
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .conftest import GROUP, PANEL, SCHEDULE, set_climate
from .test_integration import (  # noqa: F401
    auto,
    person,
    room_of,
    set_options,
    tick,
    turn,
)
from .test_writer import PRESETS, WRITE, calls, data  # noqa: F401

# P1 plus 2 K
COOL = {
    day: {
        "base_temperature": 19.0,
        "periods": [{"starttime": "06:00", "endtime": "22:00", "temperature": 22.0}],
    }
    for day in SCHEDULE
}


def cooling_group(hass, target=22.0, profile="P4"):
    set_climate(
        hass,
        GROUP,
        target,
        "auto",
        **PRESETS,
        schedule_data=COOL if profile == "P4" else SCHEDULE,
        current_schedule_profile=profile,
    )


async def cool(hass, freezer, entry):
    hass.states.async_set("sensor.mode", "Kühlen")
    await set_options(hass, freezer, entry, mode_entity="sensor.mode")
    await tick(hass, freezer, 6)


def register(hass):
    """Give the thermostats devices of Homematic(IP) Local."""
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    devices, entities = dr.async_get(hass), er.async_get(hass)
    ids = {}
    for entity_id in (GROUP, PANEL):
        device = devices.async_get_or_create(
            config_entry_id=owner.entry_id,
            identifiers={("homematicip_local", entity_id)},
        )
        created = entities.async_get_or_create(
            "climate", "homematicip_local", entity_id, device_id=device.id
        )
        hass.states.async_remove(entity_id)
        entities.async_update_entity(created.entity_id, new_entity_id=entity_id)
        ids[entity_id] = device.id
    return ids


async def test_cooling_target(hass, freezer, auto):  # noqa: F811
    cooling_group(hass)
    await cool(hass, freezer, auto)
    room = room_of(auto)
    assert room["cooling"] is True
    assert room["plan"] == 22.0
    assert room["target"] == 22.0

    # Absence makes it warmer.
    hass.states.async_set("zone.work", "0", {"friendly_name": "Firma"})
    person(hass, "Firma")
    await set_options(
        hass,
        freezer,
        auto,
        mode_entity="sensor.mode",
        persons=["person.a"],
        work_zones=["zone.work"],
    )
    await tick(hass, freezer, 6)
    assert room_of(auto)["target"] == 23.0

    # Never below the dew point plus the margin (8.6 + 14 K).
    person(hass, "home")
    await set_options(hass, freezer, auto, mode_entity="sensor.mode", dew_margin=14)
    await tick(hass, freezer, 6)
    assert room_of(auto)["target"] == 23.0
    assert room_of(auto)["limits"]["min"] == 23.0

    # A room can stay out of cooling.
    await turn(hass, "turn_off", "switch.hmip_wohnen_kuhlen")
    await tick(hass, freezer, 6)
    assert room_of(auto)["reason"] == "cooling_off"
    assert room_of(auto)["target"] is None
    assert hass.states.get("sensor.hmip_wohnen_grund").state == "Kühlen aus"


async def test_window_stops_cooling(hass, freezer, auto):  # noqa: F811
    cooling_group(hass)
    room = next(iter(auto.subentries.values()))
    hass.states.async_set("binary_sensor.window", "off")
    hass.config_entries.async_update_subentry(
        auto, room, data={**room.data, "windows": ["binary_sensor.window"]}
    )
    await hass.async_block_till_done()
    await cool(hass, freezer, auto)
    hass.states.async_set("binary_sensor.window", "on")
    await tick(hass, freezer, 90)
    assert room_of(auto)["reason"] == "window_cooling"
    assert room_of(auto)["target"] == 23.0


async def test_writer_switches_to_cooling(hass, freezer, calls, auto):  # noqa: F811
    ids = register(hass)
    values = async_mock_service(hass, "homematicip_local", "set_device_value")
    async_mock_service(
        hass,
        "homematicip_local",
        "get_schedule_profile",
        response=COOL,
        supports_response=True,
    )
    # P4 is read again
    auto.runtime_data._p4.clear()
    cooling_group(hass, 20.0, profile="P1")
    set_climate(hass, PANEL, 20.0, "auto", max_temp=22.0, **PRESETS)
    await cool(hass, freezer, auto)
    await tick(hass, freezer, 6)
    written = [
        (c.data["device_id"], c.data["parameter"], c.data["value"]) for c in values
    ]
    assert (ids[GROUP], "HEATING_COOLING", "1") in written
    assert (ids[PANEL], "HEATING_COOLING", "1") in written

    # Then the cooling program
    await tick(hass, freezer, 25)
    written = [
        (c.data["device_id"], c.data["parameter"], c.data["value"]) for c in values
    ]
    assert (ids[GROUP], "ACTIVE_PROFILE", "4") in written

    # Back to heating
    count = len(values)
    hass.states.async_set("sensor.mode", "Heizen")
    await tick(hass, freezer, 25)
    assert [(c.data["device_id"], c.data["value"]) for c in values[count:]] == [
        (ids[GROUP], "0"),
        (ids[PANEL], "0"),
    ]


async def test_fill_cooling_profile(hass, freezer, calls, auto):  # noqa: F811
    ids = register(hass)
    set_climate(hass, GROUP, 20.0, "auto", **PRESETS)
    set_climate(hass, PANEL, 20.0, "auto", max_temp=22.0, **PRESETS)
    auto.runtime_data.recalculate()
    device = next(
        d
        for d in dr.async_entries_for_config_entry(dr.async_get(hass), auto.entry_id)
        if d.identifiers and next(iter(d.identifiers))[1] in auto.subentries
    )
    count = len(calls["profile"])
    await hass.services.async_call(
        DOMAIN, "fill_cooling_profile", {"device_id": device.id}, blocking=True
    )
    filled = calls["profile"][count:]
    assert [c.data["device_id"] for c in filled] == [ids[GROUP], ids[PANEL]]
    assert {c.data["profile"] for c in filled} == {"P4"}
    monday = filled[0].data["simple_profile_data"]["MONDAY"]
    assert monday["periods"][0]["temperature"] == 19.0
    assert monday["base_temperature"] == 22.0

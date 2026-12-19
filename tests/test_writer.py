"""Writing to the thermostats and the watchdog."""

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)

from custom_components.ha_hmip_thermostate import watchdog
from custom_components.ha_hmip_thermostate.const import DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .conftest import GROUP, PANEL, set_climate
from .test_integration import (  # noqa: F401
    auto,
    person,
    room_of,
    set_options,
    tick,
    turn,
)

PRESETS = {
    "hvac_modes": ["auto", "heat", "off"],
    "preset_modes": [
        "boost",
        "none",
        "week_program_1",
        "week_program_2",
        "week_program_3",
    ],
    "preset_mode": "week_program_1",
    "interface_id": "openccu-VirtualDevices",
    "address": "INT0000001:1",
}
WRITE = "switch.hmip_wohnen_auf_thermostate_schreiben"


@pytest.fixture
async def calls(hass, freezer, auto):  # noqa: F811
    """Allow writing in the room and record what is written."""
    set_climate(hass, GROUP, 20.0, "auto", **PRESETS)
    set_climate(hass, PANEL, 20.0, "auto", max_temp=22.0, **PRESETS)
    recorded = {
        service: async_mock_service(hass, "climate", service)
        for service in ("set_temperature", "set_preset_mode", "set_hvac_mode")
    }
    recorded["profile"] = async_mock_service(
        hass, "homematicip_local", "set_schedule_profile"
    )
    # The fixture went back in time, the pending run would never come.
    writer = auto.runtime_data.writer
    if writer._cancel:
        writer._cancel()
        writer._cancel = None
    await turn(hass, "turn_off", "switch.hmip_thermostate_nur_anzeigen")
    await turn(hass, "turn_on", WRITE)
    await tick(hass, freezer, 70)
    return recorded


def data(calls, service):
    return [c.data for c in calls[service]]


async def test_nothing_without_permission(hass, freezer, calls, auto):  # noqa: F811
    await turn(hass, "turn_on", "switch.hmip_thermostate_urlaub")
    await turn(hass, "turn_off", WRITE)
    await tick(hass, freezer, 70)
    assert all(not c for c in calls.values())


async def test_short_term_value(hass, freezer, calls, auto):  # noqa: F811
    assert data(calls, "set_temperature") == []
    await turn(hass, "turn_on", "switch.hmip_thermostate_urlaub")
    await tick(hass, freezer, 6)
    assert data(calls, "set_temperature") == [{"entity_id": GROUP, "temperature": 17.0}]

    # The report of the CCU is no manual change.
    set_climate(hass, GROUP, 17.0, "auto", **PRESETS)
    await tick(hass, freezer, 6)
    assert room_of(auto)["override"] is None
    assert len(calls["set_temperature"]) == 1

    # Back to the plan, a few seconds later
    await turn(hass, "turn_off", "switch.hmip_thermostate_urlaub")
    await tick(hass, freezer, 6)
    assert len(calls["set_temperature"]) == 1
    await tick(hass, freezer, 15)
    assert calls["set_temperature"][-1].data["temperature"] == 20.0


async def test_profile_follows_presence(hass, freezer, calls, auto):  # noqa: F811
    hass.states.async_set("zone.work", "0", {"friendly_name": "Firma"})
    person(hass, "Firma")
    await set_options(
        hass, freezer, auto, persons=["person.a"], work_zones=["zone.work"]
    )
    await tick(hass, freezer, 6)
    assert data(calls, "set_preset_mode") == [
        {"entity_id": GROUP, "preset_mode": "week_program_2"},
        {"entity_id": PANEL, "preset_mode": "week_program_2"},
    ]
    # The new profile brings its own temperature, there is nothing to set.
    set_climate(
        hass, GROUP, 19.0, "auto", **{**PRESETS, "preset_mode": "week_program_2"}
    )
    await tick(hass, freezer, 70)
    assert data(calls, "set_temperature") == []
    assert room_of(auto)["override"] is None


async def test_back_to_automatic(hass, freezer, calls, auto):  # noqa: F811
    set_climate(hass, GROUP, 22.0, "heat", **PRESETS)
    await tick(hass, freezer, 6)
    assert room_of(auto)["override"]
    assert data(calls, "set_hvac_mode") == []
    auto.runtime_data.situation.clear_override(room_of(auto)["id"])
    auto.runtime_data.recalculate()
    await tick(hass, freezer, 6)
    assert data(calls, "set_hvac_mode") == [{"entity_id": GROUP, "hvac_mode": "auto"}]


async def test_switch_point_is_left_to_the_ccu(hass, freezer, calls, auto):  # noqa: F811
    # 21:59 local time, the CCU is a minute early.
    freezer.move_to("2026-12-11 20:59:10+00:00")
    set_climate(hass, GROUP, 17.0, "auto", **PRESETS)
    await tick(hass, freezer, 6)
    await tick(hass, freezer, 6)
    assert room_of(auto)["target"] == 20.0
    assert data(calls, "set_temperature") == []


async def test_week_programs(hass, freezer, calls, auto):  # noqa: F811
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    devices, entities = dr.async_get(hass), er.async_get(hass)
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
    set_climate(hass, GROUP, 20.0, "auto", **PRESETS)
    set_climate(hass, PANEL, 20.0, "auto", max_temp=22.0, **PRESETS)
    auto.runtime_data.recalculate()
    await tick(hass, freezer, 6)
    written = [(c.data["profile"]) for c in calls["profile"]]
    # P2 and P3 for the group, also P1 for the panel
    assert sorted(written) == ["P1", "P2", "P2", "P3", "P3"]
    work = next(c.data for c in calls["profile"] if c.data["profile"] == "P2")
    assert work["simple_profile_data"]["MONDAY"]["periods"][0]["temperature"] == 16.0
    # Only again after a change
    auto.runtime_data.recalculate()
    await tick(hass, freezer, 6)
    assert len(calls["profile"]) == 5


async def test_watchdog(hass, freezer, auto):  # noqa: F811
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    owner.mock_state(hass, ConfigEntryState.LOADED)
    set_climate(hass, GROUP, 20.0, "auto", **PRESETS)
    beats = async_mock_service(hass, "homematicip_local", "set_variable_value")
    answer = {"result": "false"}
    async_mock_service(
        hass,
        "homematicip_local",
        "get_variable_value",
        response=answer,
        supports_response=True,
    )
    dog = auto.runtime_data.watchdog
    await dog._beat()
    assert beats == []
    await turn(hass, "turn_on", "switch.hmip_thermostate_watchdog_herzschlag")
    await dog._beat()
    assert [c.data["name"] for c in beats] == [watchdog.HEARTBEAT]

    answer["result"] = "true"
    await dog._beat()
    assert beats[-1].data == {
        "entry_id": owner.entry_id,
        "name": watchdog.TRIGGERED,
        "value": "false",
    }
    assert not dog._reported

    # The variables are missing in the CCU.
    answer["result"] = ""
    count = len(beats)
    await dog._beat()
    assert dog._reported
    assert len(beats) == count + 1
    answer["result"] = "false"
    await dog._beat()
    assert not dog._reported

    response = await hass.services.async_call(
        DOMAIN, "export_watchdog_script", blocking=True, return_response=True
    )
    text = response["script"]
    assert '"VirtualDevices.INT0000001:1.ACTIVE_PROFILE"' in text
    assert "age > 600" in text


async def test_no_programs_for_other_thermostats(hass, freezer, calls, auto):  # noqa: F811
    """A panel from another integration gets no week programs."""
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    other = MockConfigEntry(domain="generic_thermostat")
    other.add_to_hass(hass)
    devices, entities = dr.async_get(hass), er.async_get(hass)
    ids = {}
    for entity_id, entry in ((GROUP, owner), (PANEL, other)):
        device = ids[entity_id] = devices.async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(entry.domain, entity_id)},
        )
        created = entities.async_get_or_create(
            "climate", entry.domain, entity_id, device_id=device.id
        )
        hass.states.async_remove(entity_id)
        entities.async_update_entity(created.entity_id, new_entity_id=entity_id)
    set_climate(hass, GROUP, 20.0, "auto", **PRESETS)
    set_climate(hass, PANEL, 20.0, "auto", max_temp=22.0, **PRESETS)
    auto.runtime_data.recalculate()
    await tick(hass, freezer, 6)
    written = sorted(
        (c.data["device_id"] == ids[GROUP].id, c.data["profile"])
        for c in calls["profile"]
    )
    # Only the group, P2 and P3; nothing for the other panel
    assert written == [(True, "P2"), (True, "P3")]

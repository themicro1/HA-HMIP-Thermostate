"""The climate entity of a room and the hidden HmIP thermostats."""

from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)

from custom_components.ha_hmip_thermostate import config_flow
from custom_components.ha_hmip_thermostate.const import DOMAIN
from homeassistant.components.climate import DATA_COMPONENT, HVACMode
from homeassistant.components.homeassistant import exposed_entities
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component

from .conftest import GROUP, set_climate
from .test_integration import add_thermostat, auto, room_of, tick, turn  # noqa: F401
from .test_writer import PRESETS, WRITE

ROOM = "climate.hmip_wohnen"


def _entity(hass):
    return hass.data[DATA_COMPONENT].get_entity(ROOM)


async def test_state(hass, freezer, auto):  # noqa: F811
    state = hass.states.get(ROOM)
    assert state.state == "auto"
    assert state.attributes["current_temperature"] == 21.0
    assert state.attributes["current_humidity"] == 45
    # Not writing: the target of the group
    assert state.attributes["temperature"] == 20.0
    assert state.attributes["hvac_modes"] == ["auto", "heat", "off"]
    assert state.attributes["reason"] == "plan"
    assert (state.attributes["min_temp"], state.attributes["max_temp"]) == (5.0, 23.0)

    set_climate(hass, GROUP, 4.5, state="off")
    await tick(hass, freezer, 5)
    state = hass.states.get(ROOM)
    assert state.state == "off"
    assert state.attributes["temperature"] is None


async def test_manual_change_while_writing(hass, freezer, auto):  # noqa: F811
    set_climate(hass, GROUP, 20.0, "auto", **PRESETS)
    calls = async_mock_service(hass, "climate", "set_temperature")
    await turn(hass, "turn_off", "switch.hmip_thermostate_nur_anzeigen")
    await turn(hass, "turn_on", WRITE)
    await tick(hass, freezer, 30)

    await _entity(hass).async_set_temperature(temperature=22.0)
    await tick(hass, freezer, 30)
    room = room_of(auto)
    assert room["override"]["value"] == 22.0
    assert room["target"] == 22.0
    state = hass.states.get(ROOM)
    assert state.state == "heat"
    assert state.attributes["temperature"] == 22.0
    # The integration writes the group, not the climate entity itself.
    assert [c.data["entity_id"] for c in calls] == [GROUP]
    assert calls[-1].data["temperature"] == 22.0

    await _entity(hass).async_set_hvac_mode(HVACMode.AUTO)
    await tick(hass, freezer, 5)
    assert room_of(auto)["override"] is None


async def test_passes_through_without_writing(hass, freezer, auto):  # noqa: F811
    calls = {
        s: async_mock_service(hass, "climate", s)
        for s in ("set_temperature", "set_hvac_mode", "set_preset_mode")
    }
    set_climate(hass, GROUP, 20.0, "auto", **PRESETS)
    await tick(hass, freezer, 5)

    await _entity(hass).async_set_temperature(temperature=21.5)
    assert calls["set_temperature"][-1].data == {
        "entity_id": GROUP,
        "temperature": 21.5,
    }
    await _entity(hass).async_turn_off()
    assert calls["set_hvac_mode"][-1].data == {"entity_id": GROUP, "hvac_mode": "off"}
    await _entity(hass).async_set_preset_mode("boost")
    assert calls["set_preset_mode"][-1].data["preset_mode"] == "boost"

    set_climate(hass, GROUP, 20.0, "auto", **{**PRESETS, "preset_mode": "boost"})
    await tick(hass, freezer, 5)
    assert hass.states.get(ROOM).attributes["preset_mode"] == "boost"
    await _entity(hass).async_set_preset_mode("none")
    assert calls["set_preset_mode"][-1].data["preset_mode"] == "week_program_1"


def _thermostats(hass):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    group = add_thermostat(
        hass, owner, "K 1 Heizungsgruppe", "Kind", model="HmIP-HEATING"
    )
    wall = add_thermostat(hass, owner, "K 1 Wand", "Kind")
    return group, wall


async def _setup(hass, group):
    entry = MockConfigEntry(
        domain=DOMAIN,
        subentries_data=[
            ConfigSubentryData(
                data={"climate": group, "area": "kind"},
                subentry_type="room",
                title="Kind",
                unique_id=group,
            )
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_own_entity_is_no_thermostat_and_others_are_hidden(hass):
    assert await async_setup_component(hass, "homeassistant", {})
    group, wall = _thermostats(hass)
    registry = er.async_get(hass)
    registry.async_update_entity(wall, hidden_by=er.RegistryEntryHider.USER)
    entry = await _setup(hass, group)

    own = registry.async_get_entity_id(
        "climate", DOMAIN, f"{next(iter(entry.subentries))}_room"
    )
    assert own is not None
    assert own not in config_flow.find_members(hass, group)
    assert wall in config_flow.find_members(hass, group)
    assert own in config_flow.own_climates(hass)

    # Hidden by us, the one the user hid stays the user's.
    assert registry.async_get(group).hidden_by == er.RegistryEntryHider.INTEGRATION
    assert registry.async_get(wall).hidden_by == er.RegistryEntryHider.USER
    assert not exposed_entities.async_should_expose(hass, "conversation", group)

    # Switched off: shown again
    await turn(hass, "turn_off", "switch.hmip_thermostate_hide_hmip_thermostats")
    await hass.async_block_till_done()
    assert registry.async_get(group).hidden_by is None
    assert registry.async_get(wall).hidden_by == er.RegistryEntryHider.USER
    assert exposed_entities.async_should_expose(hass, "conversation", group)

    # On again, then the integration is removed
    await turn(hass, "turn_on", "switch.hmip_thermostate_hide_hmip_thermostats")
    assert registry.async_get(group).hidden_by == er.RegistryEntryHider.INTEGRATION
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert registry.async_get(group).hidden_by is None
    assert exposed_entities.async_should_expose(hass, "conversation", group)


async def test_room_form_excludes_own_climate(hass):
    group, _wall = _thermostats(hass)
    await _setup(hass, group)
    schema = config_flow.room_schema(hass)
    own = config_flow.own_climates(hass)
    selector = next(v for k, v in schema.schema.items() if str(k) == "climate")
    assert selector.config["exclude_entities"] == own

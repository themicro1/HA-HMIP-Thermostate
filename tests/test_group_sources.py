"""Thermostats of a heating group as temperature sources."""

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ha_hmip_thermostate import config_flow
from custom_components.ha_hmip_thermostate.const import DOMAIN
from homeassistant.components.repairs import issue_handler, repairs_flow_manager
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import issue_registry as ir

from .test_integration import add_thermostat


async def _setup(hass, rooms):
    # The repairs flows without their web views, which need http.
    hass.data["repairs"] = {}
    issue_handler.async_setup(hass)
    # Older Home Assistant loads the platforms here, newer ones lazily.
    if process := getattr(issue_handler, "async_process_repairs_platforms", None):
        await process(hass)
    entry = MockConfigEntry(domain=DOMAIN, subentries_data=rooms)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _thermostats(hass):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    group = add_thermostat(
        hass, owner, "K 1 Heizungsgruppe", "Kind", model="HmIP-HEATING"
    )
    wall = add_thermostat(hass, owner, "K 1 Wand", "Kind", current_temperature=20.5)
    trv = add_thermostat(
        hass,
        owner,
        "K 1 Heizkörper",
        "Kind",
        model="HmIP-eTRV-2",
        current_temperature=22.5,
    )
    return group, wall, trv


def _old_room(group):
    """A room created before the sources were suggested."""
    return ConfigSubentryData(
        data={"climate": group}, subentry_type="room", title="Kind", unique_id=group
    )


async def test_new_rooms_take_all_thermostats(hass):
    group, wall, trv = _thermostats(hass)
    entry = await _setup(hass, [config_flow.room_from_group(hass, group)])
    room = next(iter(entry.subentries.values()))
    assert room.data["temperature_sensors"] == [trv, wall]
    assert room.data["temperature_aggregation"] == "mean"
    temperature = entry.runtime_data.data["rooms"][room.subentry_id]["temperature"]
    assert temperature["result"] == 21.5
    # Nothing to offer, the room has them already.
    assert not ir.async_get(hass).issues


async def test_old_rooms_get_an_offer_and_keep_their_choice(hass):
    group, wall, trv = _thermostats(hass)
    entry = await _setup(hass, [_old_room(group)])
    room_id = next(iter(entry.subentries))
    issue_id = f"group_sources_{room_id}"
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue is not None and issue.is_fixable
    assert issue.translation_placeholders["sources"] == "K 1 Heizkörper, K 1 Wand"
    # Nothing is changed by the offer alone.
    assert "temperature_sensors" not in entry.subentries[room_id].data

    flows = repairs_flow_manager(hass)
    result = await flows.async_init(DOMAIN, data={"issue_id": issue_id})
    assert result["step_id"] == "confirm"
    result = await flows.async_configure(result["flow_id"], {"temperature_sensors": []})
    assert result["errors"] == {"base": "none_selected"}
    # Single thermostats can be deselected.
    result = await flows.async_configure(
        result["flow_id"], {"temperature_sensors": [wall]}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    data = entry.subentries[room_id].data
    assert data["temperature_sensors"] == [wall]
    assert data["temperature_aggregation"] == "mean"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None

    # After a restart the deselected thermostat is not offered again.
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


async def test_no_offer_with_one_thermostat_or_own_sensors(hass):
    group, wall, _trv = _thermostats(hass)
    own = _old_room(group)
    own["data"] = {"climate": group, "temperature_sensors": [wall]}
    await _setup(hass, [own])
    assert not ir.async_get(hass).issues

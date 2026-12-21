"""Windows from Room Properties, with the own window list as fallback."""

from dataclasses import dataclass
import sys
import types

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ha_hmip_thermostate.const import DOMAIN
from custom_components.ha_hmip_thermostate.core import shading
from custom_components.ha_hmip_thermostate.repairs import async_create_fix_flow
from custom_components.ha_hmip_thermostate.room_properties import ISSUE_TAKE_OVER, RP_DOMAIN, RP_SIGNAL
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import area_registry as ar, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send

OWN = [{"azimuth": 180.0, "tilt": 90.0, "glazing": "double"}]


@dataclass(frozen=True)
class FakeWindow:
    """A window as the API of Room Properties returns it."""

    id: str
    azimuth: float | None
    tilt: float = 90.0
    glazing: str | None = "triple"
    name: str | None = None
    sun: bool = True
    u_value: float | None = 0.6
    g_value: float | None = 0.5
    contacts: tuple = ()
    actuators: tuple = ()
    covers: tuple = ()


@pytest.fixture
def fake_api():
    """Put a fake API of Room Properties in place."""
    module = types.ModuleType(f"custom_components.{RP_DOMAIN}.api")
    module.API_VERSION = 1
    module.windows = {}
    module.get_windows = lambda hass, area_id=None: module.windows.get(area_id, [])
    sys.modules[f"custom_components.{RP_DOMAIN}.api"] = module
    yield module
    del sys.modules[f"custom_components.{RP_DOMAIN}.api"]


def _room(entry):
    return next(iter(entry.subentries.values()))


async def _with_areas(hass, entry):
    """Give the room a main area and one more, with the own windows."""
    registry = ar.async_get(hass)
    kitchen, dining = registry.async_create("Küche"), registry.async_create("Essen")
    room = _room(entry)
    hass.config_entries.async_update_subentry(
        entry,
        room,
        data={**room.data, "area": kitchen.id, "more_areas": [dining.id], "window_list": OWN},
    )
    await hass.async_block_till_done()
    return kitchen.id, dining.id


def _rp_entry(hass, state=ConfigEntryState.LOADED):
    rp = MockConfigEntry(domain=RP_DOMAIN, state=state)
    rp.add_to_hass(hass)
    return rp


async def test_without_room_properties_own_windows(hass, entry):
    await _with_areas(hass, entry)
    hub = entry.runtime_data
    windows, source = hub.room_properties.windows(_room(entry).subentry_id, _room(entry).data)
    assert source == "own"
    assert windows == shading.windows_of({"window_list": OWN})


async def test_windows_of_all_areas_live(hass, entry, fake_api):
    kitchen, dining = await _with_areas(hass, entry)
    fake_api.windows = {
        kitchen: [FakeWindow("w1", 181, contacts=("binary_sensor.k",), covers=("cover.k",))],
        dining: [FakeWindow("w2", 91, glazing="custom", u_value=0.8, g_value=0.4), FakeWindow("w3", None)],
    }
    _rp_entry(hass)
    hub = entry.runtime_data
    room = _room(entry)
    windows, source = hub.room_properties.windows(room.subentry_id, room.data)
    assert source == "room_properties"
    assert [(w.azimuth, w.glazing, w.u_value) for w in windows] == [(181, "triple", None), (91, None, 0.8)]
    assert windows[0].entities == ("binary_sensor.k", "cover.k")
    # The own list stays.
    assert room.data["window_list"] == OWN
    # Changes come with the signal; another number of windows reloads.
    fake_api.windows[kitchen] = [*fake_api.windows[kitchen], FakeWindow("w4", 1)]
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED


async def test_cache_while_not_loaded_and_take_over(hass, entry, fake_api):
    kitchen, _dining = await _with_areas(hass, entry)
    fake_api.windows = {kitchen: [FakeWindow("w1", 181, tilt=26, name="Dachfenster")]}
    rp = _rp_entry(hass)
    hub = entry.runtime_data
    room = _room(entry)
    hub.room_properties.windows(room.subentry_id, room.data)
    # Set up but not loaded: the windows last received
    rp.mock_state(hass, ConfigEntryState.NOT_LOADED)
    windows, source = hub.room_properties.windows(room.subentry_id, room.data)
    assert source == "cache" and windows[0].name == "Dachfenster"
    # Removed: the own windows again, and a repair offers to take them over.
    await hass.config_entries.async_remove(rp.entry_id)
    await hass.async_block_till_done()
    windows, source = hub.room_properties.windows(room.subentry_id, room.data)
    assert source == "own"
    hub.room_properties.async_check_issue()
    issue = ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_TAKE_OVER)
    assert issue is not None
    flow = await async_create_fix_flow(hass, ISSUE_TAKE_OVER, issue.data)
    flow.hass = hass
    result = await flow.async_step_init()
    assert result["step_id"] == "take_over"
    await flow.async_step_take_over({})
    await hass.async_block_till_done()
    taken = _room(entry).data["window_list"]
    assert taken == [{"azimuth": 181.0, "tilt": 26.0, "glazing": "triple", "name": "Dachfenster"}]
    assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_TAKE_OVER) is None


async def test_window_editor_shows_managed(hass, entry, fake_api):
    from .test_windows import _reconfigure

    kitchen, _dining = await _with_areas(hass, entry)
    fake_api.windows = {kitchen: [FakeWindow("w1", 181, name="Terrassentür")]}
    _rp_entry(hass)
    flow, result, room = await _reconfigure(hass, entry, {"edit_windows": True})
    assert result["menu_options"] == ["windows_done"]
    text = result["description_placeholders"]["windows"]
    assert "Raumeigenschaften" in text and "Terrassentür" in text
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "windows_done"})
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "room_save"})
    await hass.async_block_till_done()
    # The own list is not touched.
    assert _room(entry).data["window_list"] == OWN

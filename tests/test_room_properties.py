"""Windows from Room Properties, with the own window list as fallback."""

from dataclasses import dataclass
from datetime import timedelta
import sys
import types
from types import SimpleNamespace

from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.ha_hmip_thermostate.const import DOMAIN
from custom_components.ha_hmip_thermostate.core import shading
from custom_components.ha_hmip_thermostate.repairs import async_create_fix_flow
from custom_components.ha_hmip_thermostate.room_properties import ISSUE_TAKE_OVER, RP_DOMAIN, RP_SIGNAL, names_taken_over
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import area_registry as ar, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.loader import IntegrationNotFound

OWN = [{"azimuth": 180.0, "tilt": 90.0, "glazing": "double"}]


@dataclass(frozen=True)
class FakeWindow:
    """A window of Room Properties."""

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


@dataclass(frozen=True)
class FakeClimate:
    """A heating of Room Properties."""

    id: str
    emitter: str | None
    climate_entity: str | None = None


class Result:
    """What a query returns: the values under the names asked for."""

    def __init__(self, item, names):
        self.id = item.id
        self.values = {n: getattr(item, n, UNKNOWN) for n in names}

    def __getitem__(self, name):
        return self.values.get(name, UNKNOWN)


UNKNOWN = type("Unknown", (), {"__bool__": lambda self: False})()


@pytest.fixture
def fake_api():
    """Put a fake API of Room Properties in place."""
    module = types.ModuleType(f"custom_components.{RP_DOMAIN}.api")
    module.API_VERSION_CURRENT = 5
    module.API_VERSION_COMPATIBLE = 3
    module.UNKNOWN = UNKNOWN
    module.windows = {}
    module.climate = {}

    def query(hass, element_type, fields, *, area_id=None, include_shared=True):
        items = {"window": module.windows, "climate": module.climate}[element_type]
        return [Result(item, fields) for item in items.get(area_id, [])]

    module.query = query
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


LOOKUP = "custom_components.ha_hmip_thermostate.room_properties.async_get_integration"


@pytest.mark.parametrize("language", ["de", "en"])
async def test_setup_points_to_room_properties(hass, language):
    """Not installed: link to install. Installed: link to set up. Set up: used."""
    hass.config.language = language

    async def note():
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
        assert result["step_id"] == "user"
        hass.config_entries.flow.async_abort(result["flow_id"])
        return result["description_placeholders"]["room_properties"]

    with patch(LOOKUP, side_effect=IntegrationNotFound(RP_DOMAIN)):
        text = await note()
    assert "hacs_repository/?owner=themicro1&repository=HA-Room-Properties" in text
    assert "(https://github.com/themicro1/HA-Room-Properties)" in text
    with patch(LOOKUP):
        text = await note()
    assert "config_flow_start/?domain=ha_room_properties" in text
    assert "hacs_repository" not in text
    _rp_entry(hass)
    text = await note()
    assert "http" not in text and "/room-properties" in text


async def test_options_and_window_dialog_point_to_room_properties(hass, entry):
    from .test_windows import _reconfigure

    with patch(LOOKUP, side_effect=IntegrationNotFound(RP_DOMAIN)):
        result = await hass.config_entries.options.async_init(entry.entry_id)
        assert "hacs_repository" in result["description_placeholders"]["room_properties"]
        _flow, result, _room_ = await _reconfigure(hass, entry, {"edit_windows": True})
        assert "hacs_repository" in result["description_placeholders"]["windows"]
        assert "window_add" in result["menu_options"]


async def test_renamed_window_reloads(hass, entry, fake_api):
    kitchen, _dining = await _with_areas(hass, entry)
    fake_api.windows = {kitchen: [FakeWindow("w1", 181, name="Links")]}
    _rp_entry(hass)
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    hub = entry.runtime_data
    # Only a value changes: calculated again without a reload.
    fake_api.windows = {kitchen: [FakeWindow("w1", 90, name="Links")]}
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    assert entry.runtime_data is hub
    fake_api.windows = {kitchen: [FakeWindow("w1", 90, name="Rechts")]}
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    assert entry.runtime_data is not hub


async def test_no_window_there_keeps_own(hass, entry, fake_api):
    """New windows are only suggestions there, or windows are switched off."""
    from .test_windows import _reconfigure

    kitchen, _dining = await _with_areas(hass, entry)
    _rp_entry(hass)
    room = _room(entry)
    link = entry.runtime_data.room_properties
    windows, source = link.windows(room.subentry_id, room.data)
    assert source == "own" and len(windows) == 1
    # Still changed here, with a hint on the panel
    flow, result, _room_ = await _reconfigure(hass, entry, {"edit_windows": True})
    assert "window_add" in result["menu_options"]
    assert "/room-properties" in result["description_placeholders"]["windows"]
    flow.async_abort(result["flow_id"])
    # Taken there: used; removed there: the own ones again, nothing to take over
    fake_api.windows = {kitchen: [FakeWindow("w1", 90)]}
    assert link.windows(room.subentry_id, room.data)[1] == "room_properties"
    fake_api.windows = {}
    assert link.windows(room.subentry_id, room.data)[1] == "own"
    assert room.subentry_id not in link._cache


async def test_names_not_known_there(hass, entry, fake_api):
    """A name the API does not know counts as not entered."""

    @dataclass(frozen=True)
    class Bare:
        id: str
        azimuth: float

    kitchen, _dining = await _with_areas(hass, entry)
    fake_api.windows = {kitchen: [Bare("w1", 270)]}
    _rp_entry(hass)
    room = _room(entry)
    windows, source = entry.runtime_data.room_properties.windows(room.subentry_id, room.data)
    assert source == "room_properties"
    assert windows == [shading.Window(270.0)]


async def test_old_room_properties(hass, entry, fake_api):
    """The API before 0.2.0 is not read, the setup asks to update."""
    kitchen, _dining = await _with_areas(hass, entry)
    del fake_api.API_VERSION_CURRENT, fake_api.API_VERSION_COMPATIBLE
    fake_api.API_VERSION = 1
    fake_api.windows = {kitchen: [FakeWindow("w1", 90)]}
    _rp_entry(hass)
    room = _room(entry)
    assert entry.runtime_data.room_properties.windows(room.subentry_id, room.data)[1] == "own"
    result = await hass.config_entries.options.async_init(entry.entry_id)
    text = result["description_placeholders"]["room_properties"]
    assert "0.2.0" in text and "hacs_repository" in text


async def test_heating_type_live(hass, entry, fake_api):
    kitchen, dining = await _with_areas(hass, entry)
    room = _room(entry)
    hass.config_entries.async_update_subentry(entry, room, data={**room.data, "heating_type": "radiator"})
    await hass.async_block_till_done()
    shown = lambda: entry.runtime_data.data["rooms"][room.subentry_id]["heating_type"]  # noqa: E731
    assert shown() == "radiator"
    fake_api.climate = {kitchen: [FakeClimate("c1", "underfloor")]}
    _rp_entry(hass)
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    assert shown() == "underfloor"
    # Two kinds: the one with the thermostat of the room, otherwise the own value.
    fake_api.climate[dining] = [FakeClimate("c2", "infrared")]
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    assert shown() == "radiator"
    fake_api.climate[dining] = [FakeClimate("c2", "infrared", room.data["climate"])]
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    assert shown() == "infrared"
    # The form does not ask for it, and keeps the own value.
    flow = hass.config_entries.subentries
    result = await flow.async_init(
        (entry.entry_id, "room"),
        context={"source": "reconfigure", "subentry_id": room.subentry_id},
    )
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "general"})
    assert "heating_type" not in result["data_schema"].schema
    assert "Raumeigenschaften" in result["description_placeholders"]["source"]
    result = await flow.async_configure(
        result["flow_id"], {"name": "Wohnen", "climate": room.data["climate"], "area": kitchen}
    )
    await flow.async_configure(result["flow_id"], {"next_step_id": "room_save"})
    await hass.async_block_till_done()
    assert _room(entry).data["heating_type"] == "radiator"


async def test_any_error_there_leaves_the_heating_alone(hass, entry, fake_api, caplog):
    kitchen, _dining = await _with_areas(hass, entry)
    fake_api.windows = {kitchen: [FakeWindow("w1", 90)]}
    _rp_entry(hass)
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    hub, room = entry.runtime_data, _room(entry)
    link, working = hub.room_properties, fake_api.query
    target = hub.data["rooms"][room.subentry_id]["target"]

    def broken(*args, **kwargs):
        raise RuntimeError("broken")

    fake_api.query = broken
    caplog.clear()
    for _ in range(3):
        hub.recalculate()
    assert hub.last_update_success
    assert hub.data["rooms"][room.subentry_id]["target"] == target
    windows, source = link.windows(room.subentry_id, room.data)
    assert source == "cache" and windows[0].azimuth == 90
    # Once for the windows, once for the heating
    assert caplog.text.count("Could not read the") == 2
    fake_api.query = working
    hub.recalculate()
    assert link.windows(room.subentry_id, room.data)[1] == "room_properties"
    # A new error is logged again.
    fake_api.query = broken
    hub.recalculate()
    assert caplog.text.count("Could not read the") == 4


async def test_versions_of_the_api(hass, entry, fake_api, freezer, caplog):
    kitchen, _dining = await _with_areas(hass, entry)
    fake_api.windows = {kitchen: [FakeWindow("w1", 90)]}
    _rp_entry(hass)
    link, room = entry.runtime_data.room_properties, _room(entry)
    source = lambda: link.windows(room.subentry_id, room.data)[1]  # noqa: E731
    warnings = lambda: caplog.text.count("Room Properties has API version")  # noqa: E731
    assert source() == "room_properties"
    # 0.2.0 had one version only: read without a warning.
    del fake_api.API_VERSION_CURRENT, fake_api.API_VERSION_COMPATIBLE
    fake_api.API_VERSION = 2
    assert source() == "room_properties"
    link._check_version()
    assert warnings() == 0
    # 0.3.0 and 0.4.x: nothing read here differs, read as well.
    for versions in ((3, 2), (4, 3), (5, 3)):
        fake_api.API_VERSION_CURRENT, fake_api.API_VERSION_COMPATIBLE = versions
        assert source() == "room_properties"
        link._check_version()
    assert warnings() == 0
    # Something new there: still read, a warning once a day.
    fake_api.API_VERSION_CURRENT, fake_api.API_VERSION_COMPATIBLE = 6, 3
    assert source() == "room_properties"
    link._check_version()
    link._check_version()
    assert warnings() == 1
    # Something else there: the windows last received, and a note in the settings.
    fake_api.API_VERSION_CURRENT, fake_api.API_VERSION_COMPATIBLE = 7, 7
    assert source() == "cache"
    assert link.heating_type(room.data) is None
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert "HA HMIP Thermostate" in result["description_placeholders"]["room_properties"]
    freezer.tick(timedelta(days=1, minutes=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert warnings() == 2


async def test_only_changes_that_matter(hass, entry, fake_api):
    await _with_areas(hass, entry)
    _rp_entry(hass)
    with patch.object(entry.runtime_data, "recalculate") as recalculate:
        async_dispatcher_send(hass, RP_SIGNAL, SimpleNamespace(types=frozenset({"ventilation"})))
        await hass.async_block_till_done()
        recalculate.assert_not_called()
        async_dispatcher_send(hass, RP_SIGNAL, SimpleNamespace(types=frozenset({"shading"})))
        await hass.async_block_till_done()
        recalculate.assert_called_once()


async def test_names_are_taken_over(hass, entry, fake_api):
    """A window renamed there gets the name here too, without asking."""
    kitchen, _dining = await _with_areas(hass, entry)
    room = _room(entry)
    own = [{**OWN[0], "name": "Alt", "entities": ["cover.k"]}, {**OWN[0], "azimuth": 90.0, "name": "Ost"}]
    hass.config_entries.async_update_subentry(entry, room, data={**room.data, "window_list": own})
    await hass.async_block_till_done()
    names = lambda: [w["name"] for w in _room(entry).data["window_list"]]  # noqa: E731
    fake_api.windows = {kitchen: [FakeWindow("w1", 175, name="Alt", covers=("cover.k",))]}
    _rp_entry(hass)
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    assert names() == ["Alt", "Ost"]
    fake_api.windows = {kitchen: [FakeWindow("w1", 175, name="Neu", covers=("cover.k",))]}
    async_dispatcher_send(hass, RP_SIGNAL, None)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert names() == ["Neu", "Ost"]
    # Only the name: direction and glazing stay the own ones.
    assert _room(entry).data["window_list"][0] == {**own[0], "name": "Neu"}
    # Renamed while this was not running: taken over at the start, no loop of reloads.
    assert await hass.config_entries.async_unload(entry.entry_id)
    fake_api.windows = {kitchen: [FakeWindow("w1", 175, name="Neuer", covers=("cover.k",))]}
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert names() == ["Neuer", "Ost"]
    with patch.object(hass.config_entries, "async_reload") as reload:
        async_dispatcher_send(hass, RP_SIGNAL, None)
        await hass.async_block_till_done()
        reload.assert_not_called()


@pytest.mark.parametrize(
    ("own", "there", "expected"),
    [
        # Contacts and blinds count more than the direction
        (
            [(180, "A", ("cover.a",)), (90, "B", ("cover.b",))],
            [(90, "neu A", ("cover.a",)), (180, "neu B", ("cover.b",))],
            ["neu A", "neu B"],
        ),
        # One blind for two windows: the direction tells them apart
        (
            [(180, "A", ("cover.a",)), (90, "B", ("cover.a",))],
            [(90, "neu B", ("cover.a",)), (180, "neu A", ("cover.a",))],
            ["neu A", "neu B"],
        ),
        # Without contacts and blinds: the direction, if there is only one
        ([(180, "A", ())], [(180, "neu A", ("cover.a",)), (90, "B", ())], ["neu A"]),
        ([(180, "A", ())], [(180, "X", ()), (180, "Y", ())], ["A"]),
        ([(180, "A", ()), (180, "B", ())], [(180, "X", ())], ["A", "B"]),
        # Other contacts and blinds: another window
        ([(180, "A", ("cover.a",))], [(180, "X", ("cover.x",))], ["A"]),
        # No name there: the own one stays
        ([(180, "A", ("cover.a",))], [(180, None, ("cover.a",))], ["A"]),
    ],
)
def test_which_window_gets_the_name(own, there, expected):
    items = [{"azimuth": a, "tilt": 90.0, "name": n, "entities": list(e)} for a, n, e in own]
    windows = [shading.Window(a, name=n, entities=e) for a, n, e in there]
    assert [i["name"] for i in names_taken_over(items, windows)] == expected

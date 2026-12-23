"""Tests with Home Assistant."""

from datetime import timedelta
import json
from pathlib import Path
from types import MappingProxyType
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.ha_hmip_thermostate import card, config_flow, panel_sync
from custom_components.ha_hmip_thermostate.const import DOMAIN, VERSION
from custom_components.ha_hmip_thermostate.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.ha_hmip_thermostate.websocket import ws_room, ws_subscribe
from homeassistant.config_entries import ConfigSubentry
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
)
from homeassistant.util import dt as dt_util

from .conftest import GROUP, PANEL, set_climate

ROOT = Path(__file__).parents[1] / "custom_components" / DOMAIN


async def tick(hass, freezer, seconds):
    """Let time pass."""
    freezer.tick(timedelta(seconds=seconds))
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done()


async def turn(hass, service, entity_id):
    """Use a switch."""
    await hass.services.async_call(
        "switch", service, {"entity_id": entity_id}, blocking=True
    )


async def test_entities(hass, freezer, entry):
    freezer.move_to("2026-12-11 11:00:00+00:00")
    await tick(hass, freezer, 61)
    target = hass.states.get("sensor.hmip_wohnen_soll")
    assert target.state == "20.0"
    assert target.attributes["device_target"] == 21.5
    reason = hass.states.get("sensor.hmip_wohnen_grund")
    assert reason.state == "Plan 20,0 · am Gerät manuell 21,5"
    assert float(hass.states.get("sensor.hmip_wohnen_taupunkt").state) == 8.6
    assert hass.states.get("switch.hmip_thermostate_nur_anzeigen").state == "on"
    assert hass.states.get("switch.hmip_wohnen_bedienteil_abgleich").state == "off"


async def test_switch_point(hass, freezer, entry):
    freezer.move_to("2026-12-11 20:59:30+00:00")
    await tick(hass, freezer, 1)
    set_climate(hass, GROUP, 20.0, state="auto")
    await tick(hass, freezer, 5)
    assert hass.states.get("sensor.hmip_wohnen_soll").state == "20.0"
    assert hass.states.get("sensor.hmip_wohnen_grund").state == "Plan 20,0"
    # 22:00 local time
    await tick(hass, freezer, 26)
    assert hass.states.get("sensor.hmip_wohnen_soll").state == "17.0"


@pytest.mark.parametrize("state", ["unknown", "unavailable"])
async def test_no_data(hass, freezer, entry, state):
    hass.states.async_set(GROUP, state, {"min_temp": 5.0, "max_temp": 30.5})
    await tick(hass, freezer, 5)
    assert hass.states.get("sensor.hmip_wohnen_soll").state == "unknown"
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Gruppe meldet keine Werte"


async def test_switch_survives_reload(hass, entry):
    await turn(hass, "turn_off", "switch.hmip_wohnen_automatik")
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("switch.hmip_wohnen_automatik").state == "off"


async def test_offset(hass, freezer, entry):
    room = next(iter(entry.subentries.values()))
    hass.config_entries.async_update_subentry(
        entry,
        room,
        data={**room.data, "control_thermostat": PANEL},
    )
    await hass.async_block_till_done()
    set_climate(hass, PANEL, 21.5, current_temperature=21.8)
    for _ in range(31):
        await tick(hass, freezer, 60)
    offset = entry.runtime_data.data["rooms"][room.subentry_id]["offset"]
    assert (offset["current"], offset["suggested"]) == (0.0, -1.0)


@pytest.fixture
def clock():
    """Control the clock of the panel sync."""
    now = [1000.0]
    with patch.object(panel_sync, "monotonic", lambda: now[0]):
        yield now


async def test_display_only_never_writes(hass, freezer, entry, clock):
    calls = async_mock_service(hass, "climate", "set_temperature")
    await turn(hass, "turn_on", "switch.hmip_wohnen_bedienteil_abgleich")
    set_climate(hass, GROUP, 20.0)
    await tick(hass, freezer, 10)
    assert calls == []


@pytest.fixture
async def writing(hass, entry):
    """Allow writing."""
    await turn(hass, "turn_on", "switch.hmip_wohnen_bedienteil_abgleich")
    await turn(hass, "turn_off", "switch.hmip_thermostate_nur_anzeigen")
    return async_mock_service(hass, "climate", "set_temperature")


async def test_sync_both_ways(hass, freezer, writing, clock):
    set_climate(hass, PANEL, 20.0, max_temp=22.0)
    await tick(hass, freezer, 4)
    assert writing == []
    await tick(hass, freezer, 2)
    assert [c.data for c in writing] == [{"entity_id": GROUP, "temperature": 20.0}]
    # The CCU's report is no new input.
    clock[0] += 8
    set_climate(hass, GROUP, 20.0)
    await tick(hass, freezer, 10)
    assert len(writing) == 1

    clock[0] += 60
    set_climate(hass, GROUP, 21.0)
    await tick(hass, freezer, 6)
    assert writing[-1].data == {"entity_id": PANEL, "temperature": 21.0}


async def test_sync_rate_limit(hass, freezer, writing, clock):
    set_climate(hass, GROUP, 20.0)
    await tick(hass, freezer, 6)
    set_climate(hass, GROUP, 19.0)
    clock[0] += 10
    await tick(hass, freezer, 6)
    assert len(writing) == 1
    clock[0] += 55
    await tick(hass, freezer, 51)
    assert [c.data["temperature"] for c in writing] == [20.0, 19.0]


async def test_sync_respects_range(hass, freezer, writing, clock):
    set_climate(hass, GROUP, 23.0)
    await tick(hass, freezer, 6)
    assert writing == []


async def test_sync_ignores_restart_and_off(hass, freezer, writing, clock):
    hass.states.async_set(GROUP, "unavailable")
    set_climate(hass, GROUP, 18.0)
    set_climate(hass, GROUP, 4.5, state="off")
    await tick(hass, freezer, 6)
    assert writing == []


async def test_config_flow_finds_groups(hass):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=owner.entry_id,
        identifiers={("homematicip_local", "1")},
        model="HmIP-HEATING",
    )
    er.async_get(hass).async_get_or_create(
        "climate",
        "homematicip_local",
        "1",
        device_id=device.id,
        suggested_object_id="group",
    )
    set_climate(hass, GROUP, 21.0, friendly_name="D 1 Heizungsgruppe")

    flow = hass.config_entries.flow
    result = await flow.async_init(DOMAIN, context={"source": "user"})
    result = await flow.async_configure(result["flow_id"], {})
    assert result["step_id"] == "groups"
    result = await flow.async_configure(result["flow_id"], {"groups": [GROUP]})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    room = next(iter(result["result"].subentries.values()))
    assert (room.title, room.data["code"]) == ("D 1", "D 1")


def add_thermostat(hass, owner, name, area=None, model="HmIPW-WTH", **attributes):
    """Create a thermostat with a device and return its entity id."""
    key = name.lower().replace(" ", "_").replace(",", "")
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=owner.entry_id,
        identifiers={("homematicip_local", key)},
        model=model,
    )
    if area:
        area_id = ar.async_get(hass).async_get_or_create(area).id
        dr.async_get(hass).async_update_device(device.id, area_id=area_id)
    entity = er.async_get(hass).async_get_or_create(
        "climate",
        "homematicip_local",
        key,
        device_id=device.id,
        suggested_object_id=key,
    )
    set_climate(hass, entity.entity_id, 21.0, friendly_name=name, **attributes)
    return entity.entity_id


async def test_rooms_are_derived_from_thermostats(hass):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    group = {"model": "HmIP-HEATING"}
    big = add_thermostat(
        hass, owner, "E 2,3,4 Heizungsgruppe", current_temperature=22.0, **group
    )
    e2 = add_thermostat(
        hass, owner, "E 2 Thermostat", "Küche", current_temperature=20.1
    )
    e3 = add_thermostat(
        hass, owner, "E 3 Thermostat", "Essen", current_temperature=22.0
    )
    e4 = add_thermostat(
        hass, owner, "E 4 Thermostat", "Wohnen", current_temperature=21.3
    )
    bath = add_thermostat(hass, owner, "D 4 Heizungsgruppe", "Bad", **group)
    bath_wall = add_thermostat(hass, owner, "D 4 Thermostat", "Bad")
    hall = add_thermostat(hass, owner, "D 3 Heizungsgruppe", "Flur", **group)
    add_thermostat(hass, owner, "E 20 Thermostat", "Garage")

    assert config_flow.find_groups(hass) == sorted([big, bath, hall])

    title, data = config_flow.suggest_room(hass, big)
    assert title == "Küche · Essen · Wohnen"
    assert data["control_thermostat"] == e3
    assert data["panels"] == [e2, e4]
    # Several thermostats measure: all of them count, as a mean.
    assert data["temperature_sensors"] == [e2, e3, e4]
    assert data["temperature_aggregation"] == "mean"
    assert data["area"] == ar.async_get(hass).async_get_area_by_name("Essen").id

    title, data = config_flow.suggest_room(hass, bath)
    assert (title, data["code"]) == ("Bad", "D 4")
    assert data["control_thermostat"] == bath_wall
    assert "panels" not in data
    # One thermostat: the group is entered, the user sees what counts.
    assert data["temperature_sensors"] == [bath]

    title, data = config_flow.suggest_room(hass, hall)
    assert title == "Flur"
    assert "control_thermostat" not in data


def room_device(hass, room_id):
    """Return the device of a room."""
    return next(
        d
        for e in hass.config_entries.async_entries(DOMAIN)
        for d in dr.async_entries_for_config_entry(dr.async_get(hass), e.entry_id)
        if (DOMAIN, room_id) in d.identifiers
    )


def area_name(hass, room_id):
    """Return the area name of a room's device."""
    area_id = room_device(hass, room_id).area_id
    return ar.async_get(hass).async_get_area(area_id).name if area_id else None


async def test_devices_get_the_area_of_the_room(hass):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    group = {"model": "HmIP-HEATING"}
    add_thermostat(
        hass, owner, "E 2,3 Heizungsgruppe", current_temperature=22.0, **group
    )
    add_thermostat(hass, owner, "E 2 Thermostat", "Küche", current_temperature=20.1)
    add_thermostat(hass, owner, "E 3 Thermostat", "Essen", current_temperature=22.0)
    add_thermostat(hass, owner, "D 4 Heizungsgruppe", "Bad", **group)
    flow = hass.config_entries.flow
    result = await flow.async_init(DOMAIN, context={"source": "user"})
    result = await flow.async_configure(result["flow_id"], {})
    assert result["step_id"] == "groups"
    result = await flow.async_configure(
        result["flow_id"], {"groups": config_flow.find_groups(hass)}
    )
    await hass.async_block_till_done()
    entry = result["result"]
    assert {s.title: area_name(hass, i) for i, s in entry.subentries.items()} == {
        "Bad": "Bad",
        "Küche · Essen": "Essen",
    }
    assert len(ar.async_get(hass).areas) == 3

    areas = ar.async_get(hass)
    found = {
        room["name"]: [areas.async_get_area(a).name for a in room["areas"]]
        for room in entry.runtime_data.data["rooms"].values()
    }
    assert found == {"Bad": ["Bad"], "Küche · Essen": ["Essen", "Küche"]}

    # An area removed or chosen by the user stays as it is.
    registry = dr.async_get(hass)
    bath = next(i for i, s in entry.subentries.items() if s.title == "Bad")
    device = room_device(hass, bath)
    registry.async_update_device(device.id, area_id=None)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert area_name(hass, bath) is None


async def test_migration_sets_missing_areas(hass):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    group = {"model": "HmIP-HEATING"}
    climates = [
        add_thermostat(hass, owner, "D 1 Heizungsgruppe", "Pia", **group),
        add_thermostat(hass, owner, "D 4 Heizungsgruppe", "Bad", **group),
    ]
    entry = MockConfigEntry(
        domain=DOMAIN,
        minor_version=1,
        subentries_data=[config_flow.room_from_group(hass, c) for c in climates],
    )
    entry.add_to_hass(hass)
    pia, bath = entry.subentries
    registry = dr.async_get(hass)
    for room_id in (pia, bath):
        registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            config_subentry_id=room_id,
            identifiers={(DOMAIN, room_id)},
        )
    chosen = room_device(hass, bath)
    other = ar.async_get(hass).async_get_or_create("Anders")
    registry.async_update_device(chosen.id, area_id=other.id)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.minor_version == 2
    assert area_name(hass, pia) == "Pia"
    assert area_name(hass, bath) == "Anders"


async def test_no_guess_without_clear_control_sensor(hass):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    group = add_thermostat(
        hass, owner, "X 1 Heizungsgruppe", "Raum", model="HmIP-HEATING"
    )
    add_thermostat(hass, owner, "A", "Raum")
    add_thermostat(hass, owner, "B", "Raum")
    _, data = config_flow.suggest_room(hass, group)
    assert "control_thermostat" not in data
    assert "panels" not in data
    # Only radiator thermostats: their mean still counts.
    assert data["temperature_sensors"] == ["climate.a", "climate.b"]


async def test_persons_are_check_boxes(hass):
    hass.states.async_set("person.a", "home", {"friendly_name": "Anna"})
    hass.states.async_set("person.dummy", "home", {"friendly_name": "Dummy"})
    flow = hass.config_entries.flow
    result = await flow.async_init(DOMAIN, context={"source": "user"})
    field = next(k for k in result["data_schema"].schema if k == "persons")
    config = result["data_schema"].schema[field].config
    assert (config["mode"], config["multiple"]) == ("list", True)
    assert [o["label"] for o in config["options"]] == ["Anna", "Dummy"]
    assert field.description["suggested_value"] == ["person.a", "person.dummy"]
    result = await flow.async_configure(result["flow_id"], {"persons": ["person.a"]})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {"persons": ["person.a"]}


async def test_room_flow(hass, entry):
    hass.states.async_set("person.a", "home")
    set_climate(
        hass,
        "climate.bath",
        21.0,
        friendly_name="Bad Thermostat",
        min_temp=5,
        max_temp=30,
    )
    flow = hass.config_entries.subentries
    result = await flow.async_init((entry.entry_id, "room"), context={"source": "user"})
    result = await flow.async_configure(result["flow_id"], {"climate": "climate.bath"})
    # A new room goes through every page.
    pages = []
    while result["type"] is FlowResultType.FORM:
        pages.append(result["step_id"])
        suggested = {
            str(k): k.description["suggested_value"]
            for k in result["data_schema"].schema
            if k.description and "suggested_value" in k.description
        }
        if result["step_id"] == "general":
            assert suggested["name"] == "Bad"
            # Taken from the thermostat
            assert (suggested["min_temperature"], suggested["max_temperature"]) == (
                5,
                30,
            )
        if result["step_id"] == "presence":
            suggested["room_persons"] = ["person.a"]
            suggested["away_delay"] = 90
        result = await flow.async_configure(result["flow_id"], suggested)
        if result["type"] is FlowResultType.MENU:
            result = await flow.async_configure(
                result["flow_id"], {"next_step_id": "windows_done"}
            )
    assert pages == [
        "general",
        "sensors",
        "presence",
        "comfort",
        "cooling",
        "window_sensors",
    ]
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert hass.states.get("sensor.hmip_bad_soll") is not None
    assert len(entry.subentries) == 2
    room = next(s for s in entry.subentries.values() if s.title == "Bad")
    assert room.data["room_persons"] == ["person.a"]
    # Shown in minutes, stored in hours
    assert room.data["away_delay"] == 1.5


async def test_room_flow_rejects_used_group(hass, entry):
    flow = hass.config_entries.subentries
    room_id = next(iter(entry.subentries))
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({"climate": "climate.bath"}),
            subentry_type="room",
            title="Bad",
            unique_id="climate.bath",
        ),
    )
    await hass.async_block_till_done()
    result = await flow.async_init(
        (entry.entry_id, "room"),
        context={"source": "reconfigure", "subentry_id": room_id},
    )
    assert result["menu_options"] == [
        "room_all",
        "general",
        "sensors",
        "presence",
        "comfort",
        "cooling",
        "window_sensors",
        "room_save",
    ]
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "general"})
    result = await flow.async_configure(
        result["flow_id"],
        {"name": "Wohnen", "climate": "climate.bath", "heating_type": "underfloor"},
    )
    assert result["errors"] == {"climate": "already_used"}


async def test_options_flow(hass, entry):
    hass.config_entries.async_update_entry(entry, options={"persons": ["person.gone"]})
    await hass.async_block_till_done()
    flow = hass.config_entries.options
    result = await flow.async_init(entry.entry_id)
    result = await flow.async_configure(
        result["flow_id"],
        {"persons": ["person.gone"], "surplus_entity": "binary_sensor.ems"},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.runtime_data.data["externals"] == [{"key": "surplus", "state": None}]


async def test_diagnostics_hide_persons(hass, entry):
    hass.config_entries.async_update_entry(entry, options={"persons": ["person.x"]})
    await hass.async_block_till_done()
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert "person.x" not in json.dumps(result)


def _keys(node, prefix=""):
    if not isinstance(node, dict):
        return {prefix}
    return {k for key, sub in node.items() for k in _keys(sub, f"{prefix}.{key}")}


def test_languages_are_complete():
    files = list((ROOT / "translations").glob("*.json"))
    keys = [_keys(json.loads(f.read_text(encoding="utf-8"))) for f in files]
    assert len(files) >= 2
    assert all(k == keys[0] for k in keys)


async def test_websocket(hass, freezer, entry):
    connection = MagicMock(subscriptions={})
    ws_subscribe(hass, connection, {"id": 7, "type": f"{DOMAIN}/subscribe"})
    connection.send_result.assert_called_once_with(7)
    message = connection.send_message.call_args.args[0]
    json.dumps(message)
    assert len(message["event"]["rooms"]) == 1
    set_climate(hass, GROUP, 19.0)
    await tick(hass, freezer, 5)
    assert connection.send_message.call_count > 1

    await hass.config_entries.async_unload(entry.entry_id)
    ws_subscribe(hass, connection, {"id": 8, "type": f"{DOMAIN}/subscribe"})
    assert connection.send_error.call_args.args[:2] == (8, "not_loaded")


async def test_card_is_registered(hass):
    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    with patch("homeassistant.components.frontend.add_extra_js_url") as add:
        await card.async_register_card(hass)
    path = hass.http.async_register_static_paths.call_args.args[0][0]
    assert Path(path.path).is_file()
    assert add.call_args.args[1].startswith(path.url_path)


def test_versions_match():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["version"] == VERSION


def room_of(entry):
    """Return the only room of the snapshot."""
    return next(iter(entry.runtime_data.data["rooms"].values()))


@pytest.fixture
async def auto(hass, freezer, entry):
    """Friday noon, the group follows its plan of 20 degrees."""
    freezer.move_to("2026-12-11 11:00:00+00:00")
    set_climate(hass, GROUP, 20.0, state="auto")
    set_climate(hass, PANEL, 20.0, state="auto", max_temp=22.0)
    await tick(hass, freezer, 61)
    entry.runtime_data.situation.clear_override(room_of(entry)["id"])
    await tick(hass, freezer, 61)
    assert room_of(entry)["reason"] == "plan"
    return entry


async def set_options(hass, freezer, entry, **options):
    """Change the global settings."""
    hass.config_entries.async_update_entry(entry, options=options)
    await hass.async_block_till_done()


def person(hass, state, **attributes):
    hass.states.async_set("person.a", state, {"friendly_name": "A", **attributes})


async def test_presence(hass, freezer, auto):
    hass.config.latitude, hass.config.longitude = 50.0, 8.0
    hass.states.async_set("zone.work", "0", {"friendly_name": "Firma"})
    person(hass, "home")
    await set_options(
        hass, freezer, auto, persons=["person.a"], work_zones=["zone.work"]
    )
    assert room_of(auto)["target"] == 20.0

    person(hass, "Firma")
    await tick(hass, freezer, 5)
    assert room_of(auto)["target"] == 19.0
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Plan 20,0 · Arbeit/Schule −1,0"

    # 30 minutes of preheating after leaving work, 0.75 K below the plan
    person(hass, "not_home")
    await tick(hass, freezer, 5)
    assert room_of(auto)["reason"] == "presence_preheat"
    assert room_of(auto)["target"] == 19.5
    await tick(hass, freezer, 31 * 60)
    assert room_of(auto)["reason"] == "presence_away"
    assert room_of(auto)["target"] == 18.5

    person(hass, "not_home", latitude=51.0, longitude=8.0)
    await tick(hass, freezer, 5)
    assert room_of(auto)["target"] == 17.0
    assert room_of(auto)["reason"] == "presence_far"

    person(hass, "unknown")
    await tick(hass, freezer, 5)
    assert room_of(auto)["reason"] == "plan"


async def test_slow_room_waits_before_setback(hass, freezer, auto):
    room = next(iter(auto.subentries.values()))
    hass.config_entries.async_update_subentry(
        auto, room, data={**room.data, "away_delay": 2, "room_persons": ["person.a"]}
    )
    person(hass, "not_home")
    await hass.async_block_till_done()
    await tick(hass, freezer, 61)
    assert room_of(auto)["target"] == 20.0
    assert await hass.config_entries.async_reload(auto.entry_id)
    await tick(hass, freezer, 2 * 3600)
    assert room_of(auto)["target"] == 18.5


async def test_vacation_and_window(hass, freezer, auto):
    await turn(hass, "turn_on", "switch.hmip_thermostate_urlaub")
    assert room_of(auto)["target"] == 17.0
    room = next(iter(auto.subentries.values()))
    hass.states.async_set("binary_sensor.window", "off")
    hass.config_entries.async_update_subentry(
        auto, room, data={**room.data, "windows": ["binary_sensor.window"]}
    )
    await hass.async_block_till_done()
    hass.states.async_set("binary_sensor.window", "on")
    await tick(hass, freezer, 30)
    assert room_of(auto)["reason"] == "vacation"
    await tick(hass, freezer, 60)
    assert room_of(auto)["target"] == 12.0


async def test_change_at_the_thermostat(hass, freezer, auto):
    set_climate(hass, PANEL, 22.0, state="auto", max_temp=22.0)
    await tick(hass, freezer, 5)
    assert room_of(auto)["target"] == 22.0
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Manuell 22,0 bis 15:02"

    # survives a restart
    assert await hass.config_entries.async_reload(auto.entry_id)
    await hass.async_block_till_done()
    assert room_of(auto)["target"] == 22.0
    await tick(hass, freezer, 3 * 3600)
    assert room_of(auto)["target"] == 20.0


async def test_back_to_the_plan_ends_the_change(hass, freezer, auto):
    set_climate(hass, GROUP, 22.0, state="auto")
    await tick(hass, freezer, 5)
    assert room_of(auto)["override"]
    set_climate(hass, GROUP, 20.0, state="auto")
    await tick(hass, freezer, 5)
    assert room_of(auto)["override"] is None


async def test_own_program_of_a_panel_is_no_change(hass, freezer, auto):
    constant = {
        day: {"base_temperature": 17.0, "periods": []}
        for day in ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY")
    }
    set_climate(hass, PANEL, 17.0, state="auto", schedule_data=constant)
    await tick(hass, freezer, 5)
    assert room_of(auto)["override"] is None


async def test_absence_ends_the_change(hass, freezer, auto):
    person(hass, "home")
    await set_options(hass, freezer, auto, persons=["person.a"])
    set_climate(hass, GROUP, 22.0, state="auto")
    await tick(hass, freezer, 5)
    person(hass, "not_home")
    await tick(hass, freezer, 5)
    person(hass, "home")
    await tick(hass, freezer, 5)
    assert room_of(auto)["target"] == 20.0


async def test_actions(hass, freezer, auto):
    device = room_device(hass, room_of(auto)["id"]).id

    async def call(action, **data):
        await hass.services.async_call(
            DOMAIN, action, {"device_id": device, **data}, blocking=True
        )

    await call("set_override", temperature=21)
    assert room_of(auto)["target"] == 21.0
    # 11:00 is over, so it means tomorrow
    await call("start_party", temperature=22.5, until="11:00:00")
    assert room_of(auto)["target"] == 22.5
    assert room_of(auto)["party"]["until"].startswith("2026-12-12T11:00")
    await call("stop_party")
    assert room_of(auto)["target"] == 20.0
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "stop_party", {"device_id": "x"}, blocking=True
        )


async def test_websocket_room(hass, auto):
    connection = MagicMock()
    connection.user.name = "Anna"
    room_id = room_of(auto)["id"]
    base = {"id": 1, "type": f"{DOMAIN}/room", "room_id": room_id}
    ws_room(hass, connection, {**base, "action": "set_override", "temperature": 21.0})
    off = {"hours": None, "switch_point": False, "absence": False}
    ws_room(hass, connection, {**base, "action": "set_conditions", "conditions": off})
    assert room_of(auto)["reason"] == "override_open"
    ws_room(hass, connection, {**base, "action": "clear_override"})
    assert room_of(auto)["override"] is None
    ws_room(hass, connection, {**base, "room_id": "x", "action": "clear_override"})
    assert connection.send_error.call_args.args[1] == "not_found"


async def test_nothing_is_written(hass, freezer, auto):
    calls = async_mock_service(hass, "climate", "set_temperature")
    await turn(hass, "turn_off", "switch.hmip_thermostate_nur_anzeigen")
    await turn(hass, "turn_on", "switch.hmip_thermostate_urlaub")
    await tick(hass, freezer, 120)
    assert room_of(auto)["target"] == 17.0
    assert calls == []


async def test_raise_by_the_energy_management(hass, freezer, auto):
    hass.states.async_set("binary_sensor.ems", "on")
    await set_options(hass, freezer, auto, surplus_entity="binary_sensor.ems")
    assert room_of(auto)["target"] == 21.0
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Plan 20,0 · EMS wärmer +1,0"

    select = "select.hmip_wohnen_temperaturanhebung"
    assert hass.states.get(select).state == "always"

    async def choose(option):
        await hass.services.async_call(
            "select",
            "select_option",
            {"entity_id": select, "option": option},
            blocking=True,
        )

    await choose("day")
    assert room_of(auto)["target"] == 21.0
    # 22:30 local time
    freezer.move_to("2026-12-11 21:30:00+00:00")
    await tick(hass, freezer, 61)
    assert room_of(auto)["target"] == 17.0
    await choose("always")
    assert room_of(auto)["target"] == 18.0
    await choose("off")
    assert room_of(auto)["target"] == 17.0
    # survives a restart
    assert await hass.config_entries.async_reload(auto.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(select).state == "off"


MODES = {
    "hvac_modes": ["auto", "heat", "off"],
    "preset_modes": ["boost", "none"],
    "preset_mode": "none",
}


@pytest.fixture
def mode_calls(hass, writing):
    """Record what is written besides the temperature."""
    set_climate(hass, GROUP, 21.5, **MODES)
    set_climate(hass, PANEL, 21.5, max_temp=22.0, **MODES)
    return (
        async_mock_service(hass, "climate", "set_hvac_mode"),
        async_mock_service(hass, "climate", "set_preset_mode"),
    )


async def test_sync_mode(hass, freezer, writing, mode_calls, clock):
    hvac, _ = mode_calls
    set_climate(hass, PANEL, 17.0, "auto", max_temp=22.0, **MODES)
    await tick(hass, freezer, 6)
    assert [c.data for c in hvac] == [{"entity_id": GROUP, "hvac_mode": "auto"}]
    # The group's report is no new input, its temperature goes to the panel.
    clock[0] += 5
    set_climate(hass, GROUP, 20.0, "auto", **MODES)
    await tick(hass, freezer, 16)
    assert len(hvac) == 1
    assert writing[-1].data == {"entity_id": PANEL, "temperature": 20.0}

    clock[0] += 100
    set_climate(hass, GROUP, 20.0, "heat", **MODES)
    await tick(hass, freezer, 6)
    assert hvac[-1].data == {"entity_id": PANEL, "hvac_mode": "heat"}


async def test_sync_boost(hass, freezer, writing, mode_calls, clock):
    _, preset = mode_calls
    boost = {**MODES, "preset_mode": "boost"}
    set_climate(hass, PANEL, 30.0, max_temp=22.0, **boost)
    await tick(hass, freezer, 6)
    assert [c.data for c in preset] == [{"entity_id": GROUP, "preset_mode": "boost"}]
    # The boost temperature is never passed on.
    await tick(hass, freezer, 16)
    assert writing == []
    clock[0] += 100
    set_climate(hass, GROUP, 30.0, **boost)
    set_climate(hass, GROUP, 21.5, **MODES)
    await tick(hass, freezer, 6)
    assert preset[-1].data == {"entity_id": PANEL, "preset_mode": "none"}


async def test_sync_ignores_own_plan_of_a_panel(hass, freezer, writing, clock):
    constant = {
        day: {"base_temperature": 17.0, "periods": []}
        for day in (
            "MONDAY",
            "TUESDAY",
            "WEDNESDAY",
            "THURSDAY",
            "FRIDAY",
            "SATURDAY",
            "SUNDAY",
        )
    }
    freezer.move_to("2026-12-11 11:00:00+00:00")
    set_climate(hass, PANEL, 21.5, "auto", schedule_data=constant)
    set_climate(hass, PANEL, 17.0, "auto", schedule_data=constant)
    await tick(hass, freezer, 10)
    assert writing == []


async def test_absence_can_be_ignored(hass, freezer, auto):
    person(hass, "not_home")
    await set_options(hass, freezer, auto, persons=["person.a"])
    assert room_of(auto)["target"] == 18.5
    await turn(hass, "turn_off", "switch.hmip_wohnen_abwesenheit_berucksichtigen")
    assert room_of(auto)["reason"] == "plan"
    await turn(hass, "turn_on", "switch.hmip_wohnen_abwesenheit_berucksichtigen")
    assert room_of(auto)["target"] == 18.5

    # no setback at all
    await set_options(hass, freezer, auto, persons=["person.a"], away_delta=0)
    assert room_of(auto)["reason"] == "plan"
    assert [p["profile"] for p in room_of(auto)["profiles"]] == ["P2"]

"""Tests with Home Assistant."""

from datetime import timedelta
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.ha_hmip_thermostate import card, panel_sync
from custom_components.ha_hmip_thermostate.const import DOMAIN, VERSION
from custom_components.ha_hmip_thermostate.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.ha_hmip_thermostate.websocket import ws_subscribe
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr, entity_registry as er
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
    from pytest_homeassistant_custom_component.common import MockConfigEntry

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


async def test_room_flow(hass, entry):
    flow = hass.config_entries.subentries
    base = {
        "name": "Bad",
        "heating_type": "underfloor",
        "temperature_aggregation": "mean",
        "humidity_aggregation": "max",
    }
    start = {"context": {"source": "user"}}
    result = await flow.async_init((entry.entry_id, "room"), **start)
    result = await flow.async_configure(result["flow_id"], {**base, "climate": GROUP})
    assert result["errors"] == {"climate": "already_used"}
    result = await flow.async_configure(
        result["flow_id"], {**base, "climate": "climate.bath"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert hass.states.get("sensor.hmip_bad_soll") is not None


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

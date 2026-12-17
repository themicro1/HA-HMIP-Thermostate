"""Editing from the card: week programs, switches and entity categories."""

from unittest.mock import MagicMock

from custom_components.ha_hmip_thermostate import websocket
from custom_components.ha_hmip_thermostate.core import profiles
from homeassistant.const import EntityCategory
from homeassistant.helpers import entity_registry as er

from .conftest import GROUP, PANEL
from .test_cooling import register
from .test_integration import auto, room_of, tick  # noqa: F401
from .test_writer import WRITE, calls, data  # noqa: F401

WORKDAY = [[0, 360, 17.0], [360, 540, 21.0], [540, 1440, 17.0]]
WEEK = [WORKDAY] * 7


async def send(hass, handler, message):
    """Run a command of the card like the WebSocket API, return the connection."""
    connection = MagicMock()
    handler(hass, connection, {"id": 1, **message})
    await hass.async_block_till_done()
    return connection


def test_from_blocks():
    week = profiles.from_blocks(WEEK)
    assert week["MONDAY"] == {
        "base_temperature": 17.0,
        "periods": [{"starttime": "06:00", "endtime": "09:00", "temperature": 21.0}],
    }
    assert set(week) == set(profiles.WEEKDAYS)


def test_valid_week():
    assert profiles.valid_week(WEEK)
    assert not profiles.valid_week(WEEK[:6])
    # gap, off the grid, too warm, odd step, too many blocks
    assert not profiles.valid_week([[[0, 300, 17.0], [360, 1440, 17.0]]] * 7)
    assert not profiles.valid_week([[[0, 361, 17.0], [361, 1440, 17.0]]] * 7)
    assert not profiles.valid_week([[[0, 1440, 31.0]]] * 7)
    assert not profiles.valid_week([[[0, 1440, 20.3]]] * 7)
    many = [[i * 60, (i + 1) * 60, 17.0 + i % 2] for i in range(24)]
    assert not profiles.valid_week([many] * 7)


async def test_write_p1(hass, freezer, calls, auto):  # noqa: F811
    ids = register(hass)
    count = len(calls["profile"])
    connection = await send(
        hass,
        websocket.ws_program,
        {
            "room_id": room_of(auto)["id"],
            "profile": "P1",
            "week": WEEK,
        },
    )
    connection.send_result.assert_called_once()
    written = calls["profile"][count:]
    assert [c.data["device_id"] for c in written][:2] == [ids[GROUP], ids[PANEL]]
    assert written[0].data["profile"] == "P1"
    assert written[0].data["simple_profile_data"]["SUNDAY"]["base_temperature"] == 17.0


async def test_write_invalid(hass, freezer, calls, auto):  # noqa: F811
    register(hass)
    count = len(calls["profile"])
    connection = await send(
        hass,
        websocket.ws_program,
        {
            "room_id": room_of(auto)["id"],
            "profile": "P1",
            "week": [[[0, 1000, 17.0]]] * 7,
        },
    )
    assert connection.send_error.call_args.args[1] == "invalid"
    assert len(calls["profile"]) == count


async def test_p4_from_p1(hass, freezer, calls, auto):  # noqa: F811
    ids = register(hass)
    auto.runtime_data.recalculate()
    count = len(calls["profile"])
    connection = await send(
        hass,
        websocket.ws_program,
        {
            "room_id": room_of(auto)["id"],
            "profile": "P4",
            "delta": 1.5,
        },
    )
    connection.send_result.assert_called_once()
    written = [c for c in calls["profile"][count:] if c.data["profile"] == "P4"]
    assert [c.data["device_id"] for c in written] == [ids[GROUP], ids[PANEL]]
    monday = written[0].data["simple_profile_data"]["MONDAY"]
    # The plan of the tests: 17 degrees, 20 in the day
    temperatures = {monday["base_temperature"]} | {
        p["temperature"] for p in monday["periods"]
    }
    assert temperatures == {18.5, 21.5}


async def test_switch_from_card(hass, freezer, auto):  # noqa: F811
    room_id = room_of(auto)["id"]
    assert room_of(auto)["absence"]
    connection = await send(
        hass,
        websocket.ws_room,
        {
            "room_id": room_id,
            "action": "set_switch",
            "key": "absence",
            "on": False,
        },
    )
    connection.send_result.assert_called_once()
    await hass.async_block_till_done()
    assert not auto.runtime_data.switch("absence", room_id)


async def test_entity_categories(hass, freezer, auto):  # noqa: F811
    registry = er.async_get(hass)
    assert registry.async_get(WRITE).entity_category is EntityCategory.CONFIG
    assert (
        registry.async_get(
            "switch.hmip_wohnen_abwesenheit_berucksichtigen"
        ).entity_category
        is EntityCategory.CONFIG
    )
    automatic = next(
        e
        for e in er.async_entries_for_config_entry(registry, auto.entry_id)
        if e.unique_id.endswith("_automatic")
    )
    assert automatic.entity_category is None

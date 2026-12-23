"""The modes, the settings and the history of changes behind the room card."""

from datetime import timedelta
from unittest.mock import MagicMock

import pytest

from custom_components.ha_hmip_thermostate import websocket
from custom_components.ha_hmip_thermostate.const import DOMAIN
from custom_components.ha_hmip_thermostate.core import climate_math
from custom_components.ha_hmip_thermostate.diagnostics import (
    async_get_config_entry_diagnostics,
)
from homeassistant.core import Context
from homeassistant.exceptions import Unauthorized
from homeassistant.util import dt as dt_util

from .conftest import GROUP, PANEL, set_climate
from .test_integration import (  # noqa: F401
    auto,
    person,
    room_of,
    set_options,
    tick,
    turn,
)
from .test_writer import PRESETS, calls, data  # noqa: F401


def client(admin=True):
    """Return a connection of the user Anna."""
    connection = MagicMock(subscriptions={})
    connection.user.name = "Anna"
    connection.user.is_admin = admin
    return connection


async def send(hass, entry, handler, connection=None, **message):
    """Run a command of the card for the room."""
    connection = connection or client()
    handler(
        hass,
        connection,
        {"id": 1, "house": False, "room_id": room_of(entry)["id"], **message},
    )
    await hass.async_block_till_done()
    return connection


async def mode(hass, entry, name, **message):
    connection = await send(hass, entry, websocket.ws_mode, mode=name, **message)
    connection.send_error.assert_not_called()
    return room_of(entry)


async def test_warmer_and_colder(hass, freezer, auto):  # noqa: F811
    assert room_of(auto)["control"]["mode"] == "auto"
    room = await mode(hass, auto, "warmer")
    assert (room["target"], room["automatic_target"]) == (22.0, 20.0)
    assert room["control"]["mode"] == "warmer"
    assert room["control"]["until"].startswith("2026-12-11T15:0")
    assert room["reason"] == "override_warmer"
    # A second tap starts from the plan again.
    assert (await mode(hass, auto, "warmer"))["target"] == 22.0
    room = await mode(hass, auto, "colder")
    assert room["target"] == 18.0
    assert room["log"][0]["kind"] == "colder"
    assert room["log"][0]["source"] == {"type": "user", "name": "Anna"}
    await tick(hass, freezer, 3 * 3600 + 5)
    assert room_of(auto)["control"]["mode"] == "auto"


async def test_shift_ends_at_the_switch_point(hass, freezer, auto):  # noqa: F811
    freezer.move_to("2026-12-11 19:30:00+00:00")
    room = await mode(hass, auto, "warmer")
    # The plan changes at 22:00, before the three hours are over.
    assert room["control"]["until"].startswith("2026-12-11T22:00")


async def test_hold(hass, freezer, auto):  # noqa: F811
    room = await mode(hass, auto, "heat")
    assert room["target"] == 20.0
    assert room["control"] == {
        "mode": "heat",
        "ends": "open",
        "start": room["control"]["start"],
        "until": None,
        "reset": True,
    }
    # Another target is still held, also the one of the plan.
    await send(hass, auto, websocket.ws_mode, target=21.0)
    assert room_of(auto)["control"]["mode"] == "heat"
    assert room_of(auto)["target"] == 21.0
    # Neither the next switch point nor the CCU following it ends it.
    freezer.move_to("2026-12-11 21:00:10+00:00")
    set_climate(hass, GROUP, 17.0, state="auto")
    await tick(hass, freezer, 70)
    assert room_of(auto)["target"] == 21.0
    connection = await send(hass, auto, websocket.ws_mode, mode="cool")
    assert connection.send_error.call_args.args[1] == "failed"
    assert room_of(auto)["control"]["mode"] == "heat"


async def test_target_of_the_plan_ends_the_change(hass, freezer, auto):  # noqa: F811
    await send(hass, auto, websocket.ws_mode, target=22.0)
    assert room_of(auto)["control"]["mode"] == "manual"
    await send(hass, auto, websocket.ws_mode, target=20.0)
    assert room_of(auto)["control"]["mode"] == "auto"
    assert room_of(auto)["override"] is None


async def test_party_and_step_back(hass, freezer, auto):  # noqa: F811
    room = await mode(hass, auto, "party", temperature=23.0, hours=4)
    assert room["control"]["mode"] == "party"
    assert room["control"]["until"].startswith("2026-12-11T16:0")
    # A manual change lies on top, going back once uncovers the party.
    await send(hass, auto, websocket.ws_mode, target=21.0)
    assert room_of(auto)["control"]["mode"] == "manual"
    room = await mode(hass, auto, "reset")
    assert (room["control"]["mode"], room["target"]) == ("party", 23.0)
    room = await mode(hass, auto, "reset")
    assert (room["control"]["mode"], room["target"]) == ("auto", 20.0)
    connection = await send(hass, auto, websocket.ws_mode, mode="party")
    assert connection.send_error.call_args.args[1] == "failed"


async def test_absent_until_somebody_comes_or_goes(hass, freezer, auto):  # noqa: F811
    person(hass, "home")
    await set_options(hass, freezer, auto, persons=["person.a"])
    room = await mode(hass, auto, "absent")
    assert (room["target"], room["reason"]) == (18.5, "presence_manual")
    assert room["control"]["mode"] == "absent"
    assert room["control"]["ends"] == "presence"
    person(hass, "unavailable")
    await tick(hass, freezer, 5)
    assert room_of(auto)["control"]["mode"] == "absent"
    # Leaving ends it, from now on the real absence counts.
    person(hass, "not_home")
    await tick(hass, freezer, 5)
    assert room_of(auto)["control"]["mode"] == "auto"
    assert room_of(auto)["reason"] == "presence_away"
    await mode(hass, auto, "absent")
    person(hass, "home")
    await tick(hass, freezer, 5)
    assert room_of(auto)["control"]["mode"] == "auto"
    assert room_of(auto)["target"] == 20.0


async def test_absent_without_persons(hass, freezer, auto):  # noqa: F811
    room = await mode(hass, auto, "absent")
    assert (room["control"]["ends"], room["target"]) == ("open", 18.5)
    room = await mode(hass, auto, "auto")
    assert (room["control"]["mode"], room["target"]) == ("auto", 20.0)


def _day(offset, hour=12):
    day = dt_util.now().replace(hour=hour, minute=0, second=0, microsecond=0)
    return (day + timedelta(days=offset)).replace(tzinfo=None)


async def test_vacation(hass, freezer, auto):  # noqa: F811
    await mode(hass, auto, "warmer")
    plan = {"house": True, "from": _day(1), "until": _day(3)}
    connection = await send(hass, auto, websocket.ws_vacation, **plan)
    connection.send_result.assert_called_once()
    room = room_of(auto)
    assert room["vacation"]["active"] is False
    assert room["vacation"]["scope"] == "house"
    assert room["control"]["mode"] == "warmer"

    freezer.move_to("2026-12-12 11:00:05+00:00")
    await tick(hass, freezer, 5)
    room = room_of(auto)
    assert (room["control"]["mode"], room["target"]) == ("vacation", 17.0)
    assert room["control"]["until"].startswith("2026-12-14T12:00")
    assert auto.runtime_data.data["vacation"]

    # A step back frees only this room, the house stays on vacation.
    room = await mode(hass, auto, "reset")
    assert (room["control"]["mode"], room["target"]) == ("auto", 20.0)
    assert auto.runtime_data.data["vacation"]
    await send(hass, auto, websocket.ws_vacation, house=True)
    assert not auto.runtime_data.data["vacation"]


async def test_vacation_ends_by_itself(hass, freezer, auto):  # noqa: F811
    await send(
        hass, auto, websocket.ws_vacation, **{"from": _day(-1), "until": _day(1)}
    )
    assert room_of(auto)["vacation"]["scope"] == "room"
    assert not auto.runtime_data.data["vacation"]
    # Survives a restart
    assert await hass.config_entries.async_reload(auto.entry_id)
    await hass.async_block_till_done()
    assert room_of(auto)["control"]["mode"] == "vacation"
    freezer.move_to("2026-12-12 11:00:05+00:00")
    await tick(hass, freezer, 5)
    assert room_of(auto)["control"]["mode"] == "auto"
    connection = await send(
        hass, auto, websocket.ws_vacation, **{"from": _day(2), "until": _day(1)}
    )
    assert connection.send_error.call_args.args[1] == "invalid"


async def test_vacation_by_the_switch_has_no_step_back(hass, freezer, auto):  # noqa: F811
    await turn(hass, "turn_on", "switch.hmip_thermostate_urlaub")
    room = room_of(auto)
    assert room["control"]["mode"] == "vacation"
    assert room["control"]["reset"] is False


async def test_off_and_on(hass, freezer, calls, auto):  # noqa: F811
    await mode(hass, auto, "off")
    assert data(calls, "set_hvac_mode")[-1]["hvac_mode"] == "off"
    set_climate(hass, GROUP, 5.0, "off", **PRESETS)
    await tick(hass, freezer, 5)
    room = room_of(auto)
    assert room["control"]["mode"] == "off"
    assert room["log"][0]["kind"] == "off"
    # Warmer switches the group on, its way back to the plan ends nothing.
    await mode(hass, auto, "warmer")
    assert data(calls, "set_hvac_mode")[-1]["hvac_mode"] == "auto"
    set_climate(hass, GROUP, 20.0, "auto", **PRESETS)
    await tick(hass, freezer, 5)
    assert room_of(auto)["control"]["mode"] == "warmer"
    assert room_of(auto)["target"] == 22.0


async def test_target_in_manual_mode_is_written(hass, freezer, calls, auto):  # noqa: F811
    set_climate(hass, GROUP, 20.0, "heat", **PRESETS)
    await send(hass, auto, websocket.ws_mode, target=21.5)
    await tick(hass, freezer, 70)
    assert data(calls, "set_temperature")[-1] == {
        "entity_id": GROUP,
        "temperature": 21.5,
    }


async def test_who_changed_it(hass, freezer, auto):  # noqa: F811
    set_climate(hass, PANEL, 22.0, state="auto", max_temp=22.0, friendly_name="Tür")
    await tick(hass, freezer, 5)
    assert room_of(auto)["log"][0]["source"] == {"type": "device", "name": "Tür"}

    user = await hass.auth.async_create_user("Ben")
    await auto.runtime_data.situation.async_load_users()
    state = hass.states.get(GROUP)
    hass.states.async_set(
        GROUP,
        "auto",
        {**state.attributes, "temperature": 21.0},
        context=Context(user_id=user.id),
    )
    await tick(hass, freezer, 5)
    entry = room_of(auto)["log"][0]
    assert (entry["value"], entry["source"]["name"]) == (21.0, "Ben")
    # Several taps in a row are one entry.
    count = len(room_of(auto)["log"])
    for value in (21.5, 22.0, 22.5):
        await send(hass, auto, websocket.ws_mode, target=value)
    log = room_of(auto)["log"]
    assert (len(log), log[0]["value"]) == (count + 1, 22.5)


async def test_settings(hass, freezer, auto):  # noqa: F811
    connection = await send(hass, auto, websocket.ws_settings)
    fields = connection.send_result.call_args.args[1]["fields"]
    assert fields["away_delta"] == {
        "value": None,
        "default": -1.5,
        "min": -10,
        "max": 0,
        "step": 0.5,
    }
    # Empty limits are those of the thermostat.
    assert fields["max_temperature"]["default"] == 23.0

    subscriber = client()
    websocket.ws_subscribe(hass, subscriber, {"id": 7, "type": f"{DOMAIN}/subscribe"})
    connection = await send(
        hass,
        auto,
        websocket.ws_settings,
        values={"away_delta": -3.0, "away_delay": 90},
        switches={"humidity": False},
        conditions={"hours": 5, "switch_point": False, "absence": False},
        **{"raise": "day"},
    )
    connection.send_error.assert_not_called()
    room = room_of(auto)
    assert room["raise_mode"] == "day"
    assert not auto.runtime_data.switch("humidity", room["id"])
    assert next(iter(auto.subentries.values())).data["away_delay"] == 1.5
    connection = await send(hass, auto, websocket.ws_settings)
    fields = connection.send_result.call_args.args[1]["fields"]
    assert (fields["away_delta"]["value"], fields["away_delay"]["value"]) == (-3.0, 90)

    # The open card goes on after the reload.
    count = subscriber.send_message.call_count
    await mode(hass, auto, "warmer")
    assert subscriber.send_message.call_count > count
    assert room_of(auto)["control"]["until"].startswith("2026-12-11T15:0")
    subscriber.subscriptions[7]()

    # Empty again: the default
    await send(hass, auto, websocket.ws_settings, values={"away_delta": None})
    assert "away_delta" not in next(iter(auto.subentries.values())).data


async def test_settings_are_checked(hass, freezer, auto):  # noqa: F811
    connection = await send(
        hass,
        auto,
        websocket.ws_settings,
        values={"min_temperature": 21.0, "max_temperature": 19.0},
        switches={"humidity": False},
    )
    assert connection.send_error.call_args.args[1] == "max_below_min"
    assert auto.runtime_data.switch("humidity", room_of(auto)["id"])


async def test_settings_are_for_admins(hass, freezer, auto):  # noqa: F811
    guest = client(admin=False)
    for handler, message in (
        (websocket.ws_settings, {}),
        (websocket.ws_program, {"profile": "P1", "week": []}),
        (websocket.ws_room, {"action": "set_raise", "mode": "off"}),
    ):
        with pytest.raises(Unauthorized):
            await send(hass, auto, handler, guest, **message)
    await send(hass, auto, websocket.ws_mode, guest, mode="warmer")
    assert room_of(auto)["control"]["mode"] == "warmer"


def test_felt_temperature():
    assert climate_math.felt_temperature(21.0, 0) is None
    dry = climate_math.felt_temperature(21.0, 30)
    damp = climate_math.felt_temperature(21.0, 70)
    assert dry < 21.0 < damp
    assert round(climate_math.felt_temperature(21.0, 50), 1) == 21.1


async def test_diagnostics_hide_who_changed_it(hass, freezer, auto):  # noqa: F811
    await mode(hass, auto, "warmer")
    result = await async_get_config_entry_diagnostics(hass, auto)
    assert "Anna" not in str(result)

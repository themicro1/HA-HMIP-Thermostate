"""WebSocket commands of the card."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.util import dt as dt_util

from .const import (
    COOLING_PROFILE,
    DOMAIN,
    RAISE_MODES,
    SIGNAL_LOADED,
    SWITCH_ABSENCE,
    SWITCH_AUTOMATIC,
    SWITCH_COOLING,
    SWITCH_HUMIDITY,
    SWITCH_OFFSET,
    SWITCH_PANEL_SYNC,
    SWITCH_WRITE,
)
from .core import profiles
from .hub import Hub
from .modes import MODES, async_set_mode, async_set_target
from .services import SCHEMAS, VALID_DELTA, VALID_TEMPERATURE, run
from .settings import VALUES_SCHEMA, changed_data, room_settings

# The switches of a room that the card can change
ROOM_SWITCHES = (
    SWITCH_AUTOMATIC,
    SWITCH_WRITE,
    SWITCH_ABSENCE,
    SWITCH_COOLING,
    SWITCH_PANEL_SYNC,
    SWITCH_HUMIDITY,
    SWITCH_OFFSET,
)
VALID_CONDITIONS = {
    vol.Required("hours"): vol.Any(
        None, vol.All(vol.Coerce(float), vol.Range(min=0.25, max=72))
    ),
    vol.Required("switch_point"): bool,
    vol.Required("absence"): bool,
}
# Changes of the settings, not of what applies now
ADMIN_ACTIONS = ("set_conditions", "set_raise", "set_switch")


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    """Register the commands."""
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_room)
    websocket_api.async_register_command(hass, ws_mode)
    websocket_api.async_register_command(hass, ws_vacation)
    websocket_api.async_register_command(hass, ws_settings)
    websocket_api.async_register_command(hass, ws_program)


def _hub(hass: HomeAssistant) -> Hub | None:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0].runtime_data if entries else None


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def ws_subscribe(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Send the snapshot now and after every change."""
    if _hub(hass) is None:
        connection.send_error(msg["id"], "not_loaded", "Integration is not loaded")
        return
    unsubscribe: CALLBACK_TYPE | None = None

    @callback
    def send() -> None:
        if hub := _hub(hass):
            connection.send_message(websocket_api.event_message(msg["id"], hub.data))

    @callback
    def detach() -> None:
        nonlocal unsubscribe
        if unsubscribe:
            unsubscribe()
            unsubscribe = None

    @callback
    def attach() -> None:
        # Saved settings reload the entry, with a new hub.
        nonlocal unsubscribe
        detach()
        entries = hass.config_entries.async_entries(DOMAIN)
        if entries and (hub := getattr(entries[0], "runtime_data", None)):
            unsubscribe = hub.async_add_listener(send)
            connection.send_message(websocket_api.event_message(msg["id"], hub.data))

    stop = async_dispatcher_connect(hass, SIGNAL_LOADED, attach)

    @callback
    def close() -> None:
        stop()
        detach()

    connection.subscriptions[msg["id"]] = close
    connection.send_result(msg["id"])
    attach()


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/room",
        vol.Required("room_id"): str,
        vol.Required("action"): vol.In(
            [*SCHEMAS, "set_conditions", "set_raise", "set_switch"]
        ),
        vol.Optional("key"): vol.In(ROOM_SWITCHES),
        vol.Optional("on"): bool,
        vol.Optional("temperature"): VALID_TEMPERATURE,
        vol.Optional("until"): cv.time,
        vol.Optional("mode"): vol.In(RAISE_MODES),
        vol.Optional("conditions"): VALID_CONDITIONS,
    }
)
@callback
def ws_room(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Change the override or the party mode of a room."""
    hub = _hub(hass)
    room_id, action = msg["room_id"], msg["action"]
    if hub is None or room_id not in hub.rooms:
        connection.send_error(msg["id"], "not_found", "Room not found")
        return
    if action in ADMIN_ACTIONS and not connection.user.is_admin:
        raise Unauthorized
    if action == "set_conditions":
        if "conditions" in msg:
            hub.situation.set_conditions(room_id, msg["conditions"])
    elif action == "set_raise":
        if "mode" in msg:
            hub.situation.set_raise(room_id, msg["mode"])
    elif action == "set_switch":
        if "key" in msg and "on" in msg:
            hass.async_create_task(hub.async_set_switch(msg["key"], room_id, msg["on"]))
    else:
        run(
            hub,
            room_id,
            action,
            msg.get("temperature"),
            msg.get("until"),
            _user(connection),
        )
    hub.recalculate()
    connection.send_result(msg["id"])


def _user(connection: websocket_api.ActiveConnection) -> dict[str, Any]:
    return {"type": "user", "name": connection.user.name}


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/mode",
        vol.Required("room_id"): str,
        # A mode, or only another target
        vol.Exclusive("mode", "change"): vol.In(MODES),
        vol.Exclusive("target", "change"): VALID_TEMPERATURE,
        # Of the party
        vol.Optional("temperature"): VALID_TEMPERATURE,
        vol.Optional("hours"): vol.All(vol.Coerce(float), vol.Range(min=0.25, max=72)),
    }
)
@websocket_api.async_response
async def ws_mode(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Switch a room to a mode, or change its target."""
    hub = _hub(hass)
    room_id = msg["room_id"]
    if hub is None or room_id not in hub.rooms:
        connection.send_error(msg["id"], "not_found", "Room not found")
        return
    try:
        if "mode" in msg:
            await async_set_mode(
                hub,
                room_id,
                msg["mode"],
                _user(connection),
                temperature=msg.get("temperature"),
                hours=msg.get("hours"),
            )
        elif "target" in msg:
            await async_set_target(hub, room_id, msg["target"], _user(connection))
        else:
            connection.send_error(msg["id"], "invalid", "Nothing to change")
            return
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "failed", str(err))
        return
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/vacation",
        vol.Required("room_id"): str,
        # The whole house instead of the room
        vol.Optional("house", default=False): bool,
        # Without both the vacation ends.
        vol.Inclusive("from", "plan"): cv.datetime,
        vol.Inclusive("until", "plan"): cv.datetime,
    }
)
@callback
def ws_vacation(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Plan or end a vacation."""
    hub = _hub(hass)
    room_id, house = msg["room_id"], msg["house"]
    if hub is None or room_id not in hub.rooms:
        connection.send_error(msg["id"], "not_found", "Room not found")
        return
    if "from" in msg:
        start, until = _local(msg["from"]), _local(msg["until"])
        if until <= start or until <= dt_util.now():
            connection.send_error(msg["id"], "invalid", "The end is not in the future")
            return
        hub.situation.set_vacation(
            None if house else room_id, start, until, _user(connection)
        )
    elif house:
        hub.situation.end_house_vacation()
    else:
        hub.situation.end_vacation(room_id)
    hub.recalculate()
    connection.send_result(msg["id"])


def _local(value: datetime) -> datetime:
    """Return a time of the card, which has no time zone, in that of the house."""
    if value.tzinfo is None:
        return value.replace(tzinfo=dt_util.get_default_time_zone())
    return value


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/settings",
        vol.Required("room_id"): str,
        # Without anything to save only the settings are returned.
        vol.Optional("values"): VALUES_SCHEMA,
        vol.Optional("switches"): {vol.In(ROOM_SWITCHES): bool},
        vol.Optional("raise"): vol.In(RAISE_MODES),
        vol.Optional("conditions"): VALID_CONDITIONS,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_settings(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return the settings of a room, or save changed ones."""
    hub = _hub(hass)
    room_id = msg["room_id"]
    if hub is None or room_id not in hub.rooms:
        connection.send_error(msg["id"], "not_found", "Room not found")
        return
    room = hub.rooms[room_id]
    try:
        # Checked first, so that everything is saved or nothing.
        data = changed_data(room.data, msg.get("values", {}))
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "max_below_min", str(err))
        return
    for key, on in msg.get("switches", {}).items():
        await hub.async_set_switch(key, room_id, on)
    if "raise" in msg:
        hub.situation.set_raise(room_id, msg["raise"])
    if "conditions" in msg:
        hub.situation.set_conditions(room_id, msg["conditions"])
    hub.recalculate()
    if data != dict(room.data):
        # Reloads the entry
        hass.config_entries.async_update_subentry(hub.config_entry, room, data=data)
        connection.send_result(msg["id"])
        return
    connection.send_result(msg["id"], room_settings(hub, room_id))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/program",
        vol.Required("room_id"): str,
        vol.Required("profile"): vol.In(["P1", COOLING_PROFILE]),
        # Seven days of [start, end, temperature], or P4 from P1 plus delta
        vol.Exclusive("week", "source"): list,
        vol.Exclusive("delta", "source"): VALID_DELTA,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_program(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Write the week program P1 or P4 of a room, edited in the card."""
    hub = _hub(hass)
    room_id, profile = msg["room_id"], msg["profile"]
    if hub is None or room_id not in hub.rooms:
        connection.send_error(msg["id"], "not_found", "Room not found")
        return
    try:
        if "delta" in msg and profile == COOLING_PROFILE:
            await hub.async_fill_cooling(room_id, msg["delta"])
        elif "week" in msg:
            week = [
                [[int(b[0]), int(b[1]), float(b[2])] for b in day]
                if isinstance(day, list)
                else day
                for day in msg["week"]
            ]
            if not profiles.valid_week(week):
                connection.send_error(msg["id"], "invalid", "Invalid week program")
                return
            await hub.async_write_program(room_id, profile, profiles.from_blocks(week))
        else:
            connection.send_error(msg["id"], "invalid", "Nothing to write")
            return
    except (HomeAssistantError, TypeError, ValueError, IndexError) as err:
        connection.send_error(msg["id"], "failed", str(err))
        return
    connection.send_result(msg["id"])

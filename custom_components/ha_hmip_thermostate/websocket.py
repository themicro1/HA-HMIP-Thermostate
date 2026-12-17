"""WebSocket commands of the card."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .const import (
    COOLING_PROFILE,
    DOMAIN,
    RAISE_MODES,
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
from .services import SCHEMAS, VALID_DELTA, VALID_TEMPERATURE, run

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


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    """Register the commands."""
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_room)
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
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "Integration is not loaded")
        return
    hub = entries[0].runtime_data

    @callback
    def send() -> None:
        connection.send_message(websocket_api.event_message(msg["id"], hub.data))

    connection.subscriptions[msg["id"]] = hub.async_add_listener(send)
    connection.send_result(msg["id"])
    send()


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
        vol.Optional("conditions"): {
            vol.Required("hours"): vol.Any(
                None, vol.All(vol.Coerce(float), vol.Range(min=0.25, max=72))
            ),
            vol.Required("switch_point"): bool,
            vol.Required("absence"): bool,
        },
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
        run(hub, room_id, action, msg.get("temperature"), msg.get("until"))
    hub.recalculate()
    connection.send_result(msg["id"])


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

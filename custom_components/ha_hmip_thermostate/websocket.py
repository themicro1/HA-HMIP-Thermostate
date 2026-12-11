"""WebSocket commands of the card."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, RAISE_MODES
from .services import SCHEMAS, VALID_TEMPERATURE, run


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    """Register the commands."""
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_room)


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
        vol.Required("action"): vol.In([*SCHEMAS, "set_conditions", "set_raise"]),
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
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    hub = entries[0].runtime_data if entries else None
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
    else:
        run(hub, room_id, action, msg.get("temperature"), msg.get("until"))
    hub.recalculate()
    connection.send_result(msg["id"])

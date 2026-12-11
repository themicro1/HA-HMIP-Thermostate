"""WebSocket commands of the card."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .const import DOMAIN


@callback
def async_register_commands(hass: HomeAssistant) -> None:
    """Register the commands."""
    websocket_api.async_register_command(hass, ws_subscribe)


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

"""Actions."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import time
from typing import Any

import voluptuous as vol

from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.util import dt as dt_util

from .const import COOLING_FILL_DELTA, DOMAIN
from .core.override import party_end
from .hub import Hub
from .watchdog import script

VALID_TEMPERATURE = vol.All(vol.Coerce(float), vol.Range(min=5, max=30))
DELTA = "delta"
# P4 from P1: usually warmer, in steps of 0.5 K
VALID_DELTA = vol.All(
    vol.Coerce(float), vol.Range(min=-5, max=10), lambda v: round(v * 2) / 2
)
ROOM = {vol.Required("device_id"): vol.All(cv.ensure_list, [cv.string])}
TEMPERATURE = {vol.Required("temperature"): VALID_TEMPERATURE}
SCHEMAS = {
    "set_override": {**ROOM, **TEMPERATURE},
    "clear_override": ROOM,
    "start_party": {**ROOM, **TEMPERATURE, vol.Required("until"): cv.time},
    "stop_party": ROOM,
}


@callback
def run(
    hub: Hub,
    room_id: str,
    action: str,
    temperature: float | None = None,
    until: time | None = None,
    source: Mapping[str, Any] | None = None,
) -> None:
    """Run an action in a room."""
    now = dt_util.now()
    situation = hub.situation
    if action == "set_override" and temperature is not None:
        situation.set_override(room_id, temperature, now, source=source)
    elif action == "start_party" and temperature is not None and until is not None:
        situation.start_party(
            room_id, temperature, party_end(now, until.hour, until.minute), source
        )
    elif action == "clear_override":
        situation.clear_override(room_id)
    elif action == "stop_party":
        situation.stop_party(room_id)


@callback
def async_register_services(hass: HomeAssistant) -> None:
    """Register the actions."""

    def rooms_of(call: ServiceCall) -> tuple[Hub | None, list[str]]:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        hub: Hub | None = entries[0].runtime_data if entries else None
        registry = dr.async_get(hass)
        rooms: list[str] = []
        for device_id in call.data["device_id"]:
            device = registry.async_get(device_id)
            found = {
                key
                for domain, key in (device.identifiers if device else ())
                if domain == DOMAIN and hub is not None and key in hub.rooms
            }
            if not found:
                raise ServiceValidationError(
                    translation_domain=DOMAIN, translation_key="not_a_room"
                )
            rooms.extend(found)
        return hub, rooms

    async def handle(call: ServiceCall) -> None:
        hub, rooms = rooms_of(call)
        if hub is None:
            return
        for room_id in rooms:
            run(
                hub,
                room_id,
                call.service,
                call.data.get("temperature"),
                call.data.get("until"),
                hub.situation.source_of(call.context.user_id),
            )
        hub.recalculate()

    for name, schema in SCHEMAS.items():
        hass.services.async_register(DOMAIN, name, handle, vol.Schema(schema))

    async def fill_cooling(call: ServiceCall) -> None:
        hub, rooms = rooms_of(call)
        if hub is None:
            return
        for room_id in rooms:
            await hub.async_fill_cooling(room_id, call.data[DELTA])

    hass.services.async_register(
        DOMAIN,
        "fill_cooling_profile",
        fill_cooling,
        vol.Schema(
            {**ROOM, vol.Optional(DELTA, default=COOLING_FILL_DELTA): VALID_DELTA}
        ),
    )

    async def export(call: ServiceCall) -> ServiceResponse:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="not_loaded"
            )
        return {"script": script(entries[0].runtime_data)}

    hass.services.async_register(
        DOMAIN,
        "export_watchdog_script",
        export,
        supports_response=SupportsResponse.ONLY,
    )

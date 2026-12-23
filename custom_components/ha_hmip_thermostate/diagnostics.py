"""Diagnostics."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .const import CONF_PERSONS, CONF_ROOM_PERSONS, VERSION
from .hub import HubConfigEntry

# Where somebody is and who changed something stays private.
REDACT = {CONF_PERSONS, CONF_ROOM_PERSONS, "log"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: HubConfigEntry
) -> dict[str, Any]:
    """Return configuration and snapshot."""
    return async_redact_data(
        {
            "version": VERSION,
            "options": dict(entry.options),
            "rooms": [
                {"title": sub.title, "data": dict(sub.data)}
                for sub in entry.subentries.values()
            ],
            "snapshot": entry.runtime_data.data,
        },
        REDACT,
    )

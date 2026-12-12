"""Sensors and contacts already offered for a room.

A new one in the area of a room is offered once, under repairs. What the
user declined is not offered again.
"""

from __future__ import annotations

from collections.abc import Iterable

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import DOMAIN

KEY = f"{DOMAIN}_known"


class Known:
    """Entities offered per room, by the heating group of the room."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Prepare the store."""
        self._store: Store[dict[str, list[str]]] = Store(hass, 1, f"{DOMAIN}.known")
        self._rooms: dict[str, list[str]] = {}

    async def async_load(self) -> None:
        """Load what was offered before."""
        self._rooms = dict(await self._store.async_load() or {})

    def get(self, climate: str) -> set[str] | None:
        """Return what was offered, None if the room was never checked."""
        found = self._rooms.get(climate)
        return set(found) if found is not None else None

    async def async_add(self, climate: str, entity_ids: Iterable[str]) -> None:
        """Remember entities as offered."""
        self._rooms[climate] = sorted({*self._rooms.get(climate, []), *entity_ids})
        await self._store.async_save(self._rooms)


async def async_get_known(hass: HomeAssistant) -> Known:
    """Return the store of offered entities."""
    if (known := hass.data.get(KEY)) is None:
        known = Known(hass)
        await known.async_load()
        hass.data[KEY] = known
    return known

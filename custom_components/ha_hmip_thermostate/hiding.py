"""Hides the HmIP thermostats of the rooms behind the climate entity of the room.

Each room has one climate entity of its own. So that dashboards of the area
and voice assistants show and use only that one, the HmIP heating groups and
thermostats of the rooms are hidden and no longer exposed to assistants.

Only what this integration changed is changed back: an entity the user hid
or did not expose stays as it is. Everything is changed back when the switch
is turned off, a room no longer uses the entity, or the integration is removed.
"""

from __future__ import annotations

from collections.abc import Iterable
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store

from .const import DOMAIN

if TYPE_CHECKING:
    from .hub import Hub

_LOGGER = logging.getLogger(__name__)
ASSISTANTS = ("conversation", "cloud.alexa", "cloud.google_assistant")
HIDDEN = er.RegistryEntryHider.INTEGRATION


def _store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    return Store(hass, 1, f"{DOMAIN}.hidden")


def _exposed_entities(hass: HomeAssistant) -> Any:
    """Return the module for assistants, None while it is not set up."""
    try:
        from homeassistant.components.homeassistant import (  # noqa: PLC0415
            exposed_entities,
        )
        from homeassistant.components.homeassistant.const import (  # noqa: PLC0415
            DATA_EXPOSED_ENTITIES,
        )
    except ImportError:
        return None
    return exposed_entities if DATA_EXPOSED_ENTITIES in hass.data else None


class Hider:
    """Hides the thermostats of the rooms."""

    def __init__(self, hass: HomeAssistant, hub: Hub | None = None) -> None:
        """Initialize."""
        self.hass = hass
        self._hub = hub
        self._store = _store(hass)
        self._hidden: set[str] = set()
        # "assistant|entity_id"
        self._unexposed: set[str] = set()
        self._loaded = False

    async def _load(self) -> None:
        if self._loaded:
            return
        data = await self._store.async_load() or {}
        self._hidden = set(data.get("hidden", []))
        self._unexposed = set(data.get("unexposed", []))
        self._loaded = True

    def thermostats(self) -> set[str]:
        """Return the HmIP climate entities of all rooms."""
        hub = self._hub
        if hub is None:
            return set()
        found: set[str] = set()
        for sub in hub.rooms.values():
            found.update(hub._thermostats(sub.data))  # noqa: SLF001
        registry = er.async_get(self.hass)
        return {
            e
            for e in found
            if (entry := registry.async_get(e)) is not None and entry.platform != DOMAIN
        }

    async def async_apply(self, on: bool) -> None:
        """Hide the thermostats, or show them again."""
        await self._load()
        wanted = self.thermostats() if on else set()
        # First the assistants: for a hidden entity Home Assistant would decide
        # on its own not to expose it, and keep that.
        self._unexpose(wanted)
        self._hide(wanted)
        await self._store.async_save(
            {"hidden": sorted(self._hidden), "unexposed": sorted(self._unexposed)}
        )

    def _hide(self, wanted: Iterable[str]) -> None:
        registry = er.async_get(self.hass)
        wanted = set(wanted)
        for entity_id in sorted(wanted - self._hidden):
            entry = registry.async_get(entity_id)
            if entry is None or entry.hidden_by is not None:
                # Hidden by the user: not ours to change back later.
                continue
            registry.async_update_entity(entity_id, hidden_by=HIDDEN)
            self._hidden.add(entity_id)
        for entity_id in sorted(self._hidden - wanted):
            entry = registry.async_get(entity_id)
            if entry is not None and entry.hidden_by == HIDDEN:
                registry.async_update_entity(entity_id, hidden_by=None)
            self._hidden.discard(entity_id)

    def _unexpose(self, wanted: Iterable[str]) -> None:
        exposed = _exposed_entities(self.hass)
        if exposed is None:
            return
        wanted_keys = {f"{a}|{e}" for a in ASSISTANTS for e in wanted}
        for key in sorted(wanted_keys - self._unexposed):
            assistant, entity_id = key.split("|", 1)
            try:
                if not exposed.async_should_expose(self.hass, assistant, entity_id):
                    continue
                exposed.async_expose_entity(self.hass, assistant, entity_id, False)
            except (KeyError, ValueError) as err:
                _LOGGER.debug(
                    "Cannot unexpose %s for %s: %s", entity_id, assistant, err
                )
                continue
            self._unexposed.add(key)
        for key in sorted(self._unexposed - wanted_keys):
            assistant, entity_id = key.split("|", 1)
            if er.async_get(self.hass).async_get(entity_id) is not None:
                try:
                    exposed.async_expose_entity(self.hass, assistant, entity_id, True)
                except (KeyError, ValueError) as err:
                    _LOGGER.debug(
                        "Cannot expose %s for %s again: %s", entity_id, assistant, err
                    )
            self._unexposed.discard(key)


async def async_restore(hass: HomeAssistant) -> None:
    """Show everything again, when the integration is removed."""
    hider = Hider(hass)
    await hider.async_apply(False)
    await hider._store.async_remove()  # noqa: SLF001

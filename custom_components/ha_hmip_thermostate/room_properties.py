"""Windows and kind of heating from Room Properties (ha_room_properties).

If Room Properties is loaded, the windows of a room come from there: from
every area of the room. The own window list of the room stays as it is and is
used again as soon as Room Properties is not set up.

While Room Properties is set up but not (yet) loaded, e.g. during the start,
the windows last received are used, kept in an own store, so the blind
recommendation does not jump to old data. If Room Properties is removed, a
repair offers to take these windows over into the rooms; nothing is
overwritten without the user agreeing.
"""

from __future__ import annotations

from collections.abc import Mapping
import importlib
import logging
from types import ModuleType
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import (
    SIGNAL_CONFIG_ENTRY_CHANGED,
    ConfigEntry,
    ConfigEntryChange,
    ConfigEntryState,
)
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.storage import Store
from homeassistant.loader import IntegrationNotFound, async_get_integration

from .const import (
    CONF_CLIMATE,
    CONF_MORE_AREAS,
    CONF_WINDOW_LIST,
    DOMAIN,
    GLAZING,
    SUBENTRY_ROOM,
)
from .core import shading

if TYPE_CHECKING:
    from .hub import Hub

_LOGGER = logging.getLogger(__name__)

RP_DOMAIN = "ha_room_properties"
RP_SIGNAL = f"{RP_DOMAIN}_updated"
# Oldest API of Room Properties that is understood
RP_API = 1
ISSUE_TAKE_OVER = "room_properties_removed"

OWN = "own"
LIVE = "room_properties"
CACHE = "cache"

URL_REPOSITORY = "https://github.com/themicro1/HA-Room-Properties"
URL_INSTALL = (
    "https://my.home-assistant.io/redirect/hacs_repository/"
    "?owner=themicro1&repository=HA-Room-Properties&category=integration"
)
URL_SET_UP = (
    f"https://my.home-assistant.io/redirect/config_flow_start/?domain={RP_DOMAIN}"
)


def room_areas(hass: HomeAssistant, data: Mapping[str, Any]) -> list[str]:
    """Return every area of a room: the main one first, then the others."""
    from .hub import room_area

    main = room_area(hass, data)
    areas = [main.id] if main else []
    areas.extend(a for a in data.get(CONF_MORE_AREAS) or [] if a not in areas)
    return areas


def _api(hass: HomeAssistant) -> ModuleType | None:
    """Return the API of Room Properties if it is loaded and new enough."""
    if not hass.config_entries.async_loaded_entries(RP_DOMAIN):
        return None
    try:
        api = importlib.import_module(f"custom_components.{RP_DOMAIN}.api")
    except ImportError:
        return None
    if getattr(api, "API_VERSION", 0) < RP_API:
        return None
    return api


def configured(hass: HomeAssistant) -> bool:
    """Return if Room Properties is set up and not disabled."""
    return any(
        e.disabled_by is None for e in hass.config_entries.async_entries(RP_DOMAIN)
    )


def _provides(hass: HomeAssistant, api: ModuleType, type_key: str) -> bool:
    """Return if a kind of property is switched on in Room Properties."""
    return any(t["key"] == type_key for t in api.get_types(hass))


async def async_notice(hass: HomeAssistant) -> str:
    """Return the note on Room Properties for the forms of the setup.

    Not installed: what it is good for and where to get it. Installed but not
    set up: where to set it up. Otherwise that it is used.
    """
    german = hass.config.language.startswith("de")
    if configured(hass):
        return (
            "**Raumeigenschaften** ist eingerichtet: Fenster und Heizart der Räume kommen von dort und bleiben synchron."
            if german
            else "**Room Properties** is set up: windows and heating type of the rooms come from there and stay in sync."
        )
    try:
        await async_get_integration(hass, RP_DOMAIN)
    except IntegrationNotFound:
        return (
            "**Empfohlen: Raumeigenschaften installieren.** Die Integration ist nicht installiert. "
            "Sie hält Fenster und Heizart der Räume an einer Stelle, auch für andere Integrationen. "
            f"[Im Marketplace (HACS) öffnen]({URL_INSTALL}) · [Auf GitHub ansehen]({URL_REPOSITORY})\n\n"
            "Es geht auch ohne, und du kannst sie jederzeit nachträglich installieren. Danach Home Assistant neu starten."
            if german
            else "**Recommended: install Room Properties.** The integration is not installed. "
            "It keeps windows and heating type of the rooms in one place, also for other integrations. "
            f"[Open in the Marketplace (HACS)]({URL_INSTALL}) · [View on GitHub]({URL_REPOSITORY})\n\n"
            "It works without it too, and you can install it at any time later. Restart Home Assistant afterwards."
        )
    return (
        "**Raumeigenschaften** ist installiert, aber nicht eingerichtet. Danach kommen Fenster und Heizart der Räume von dort. "
        f"[Raumeigenschaften einrichten]({URL_SET_UP})"
        if german
        else "**Room Properties** is installed but not set up. Once it is, windows and heating type of the rooms come from there. "
        f"[Set up Room Properties]({URL_SET_UP})"
    )


def _window(item: Any) -> shading.Window | None:
    """Return a window of Room Properties as used here."""
    if item.azimuth is None:
        return None
    glazing = item.glazing if item.glazing in GLAZING else None
    return shading.Window(
        float(item.azimuth) % 360,
        float(item.tilt),
        glazing,
        item.name,
        tuple(dict.fromkeys((*item.contacts, *item.actuators, *item.covers))),
        bool(item.sun),
        None if glazing else item.u_value,
        None if glazing else item.g_value,
    )


def _stored(window: shading.Window) -> dict[str, Any]:
    return shading.window_items([window])[0]


def _from_stored(items: list[dict[str, Any]]) -> list[shading.Window]:
    return shading.windows_of({CONF_WINDOW_LIST: items})


class RoomPropertiesLink:
    """Reads the windows of the rooms from Room Properties."""

    def __init__(self, hass: HomeAssistant, hub: Hub) -> None:
        """Initialize."""
        self.hass = hass
        self.hub = hub
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.room_properties")
        # Room id -> windows last received, as stored
        self._cache: dict[str, list[dict[str, Any]]] = {}
        # Names of the windows per room when the sensors were made
        self._names: dict[str, list[str | None]] = {}

    async def async_load(self) -> None:
        """Load the windows last received."""
        self._cache = (await self._store.async_load() or {}).get("rooms", {})
        self._names = self._window_names()

    async def async_save(self) -> None:
        """Save at once: after a reload the windows last received are read again."""
        await self._store.async_save({"rooms": self._cache})

    def _window_names(self) -> dict[str, list[str | None]]:
        return {
            room_id: [w.name for w in self.windows(room_id, sub.data)[0]]
            for room_id, sub in self.hub.rooms.items()
        }

    @callback
    def async_start(self, entry: ConfigEntry) -> CALLBACK_TYPE:
        """Follow changes of Room Properties."""

        @callback
        def _updated(_update: Any) -> None:
            self._changed()

        @callback
        def _entry(change: ConfigEntryChange, changed: ConfigEntry) -> None:
            if changed.domain == RP_DOMAIN:
                self._changed()

        removers = [
            async_dispatcher_connect(self.hass, RP_SIGNAL, _updated),
            async_dispatcher_connect(self.hass, SIGNAL_CONFIG_ENTRY_CHANGED, _entry),
        ]
        self.async_check_issue()

        @callback
        def _remove() -> None:
            for remove in removers:
                remove()

        return _remove

    @callback
    def _changed(self) -> None:
        """Windows changed: calculate again; other sensors need a reload."""
        if self.hub.config_entry.state is not ConfigEntryState.LOADED:
            return
        names = self._window_names()
        self.async_check_issue()
        if names != self._names:
            # The sensors are made per window and carry its name.
            self._names = names
            self.hass.config_entries.async_schedule_reload(self.hub.config_entry.entry_id)
            return
        self.hub.recalculate()

    def managed(self) -> bool:
        """Return if the windows come from Room Properties now."""
        api = _api(self.hass)
        return api is not None and _provides(self.hass, api, "window")

    def heating_type(self, data: Mapping[str, Any]) -> str | None:
        """Return the kind of heating of a room, None if not known there.

        The element with the thermostat of the room counts, otherwise the only
        kind there is in its areas.
        """
        if (api := _api(self.hass)) is None:
            return None
        try:
            found = {
                item.id: item
                for area_id in room_areas(self.hass, data)
                for item in api.get_climate(
                    self.hass, area_id=area_id, include_shared=False
                )
                if item.emitter
            }
        except (AttributeError, TypeError, ValueError):
            _LOGGER.warning("Could not read the heating of Room Properties", exc_info=True)
            return None
        for item in found.values():
            if item.climate_entity == data.get(CONF_CLIMATE):
                return item.emitter
        kinds = {item.emitter for item in found.values()}
        return kinds.pop() if len(kinds) == 1 else None

    def windows(
        self, room_id: str, data: Mapping[str, Any], *, remember: bool = True
    ) -> tuple[list[shading.Window], str]:
        """Return the windows of a room and where they come from."""
        api = _api(self.hass)
        if api is not None and not _provides(self.hass, api, "window"):
            # Windows are switched off there.
            return shading.windows_of(data), OWN
        if api is not None:
            found: dict[str, shading.Window] = {}
            try:
                for area_id in room_areas(self.hass, data):
                    for item in api.get_windows(self.hass, area_id=area_id):
                        if item.id not in found and (window := _window(item)):
                            found[item.id] = window
            except (AttributeError, TypeError, ValueError):
                _LOGGER.warning("Could not read the windows of Room Properties", exc_info=True)
            else:
                windows = list(found.values())
                if remember:
                    self._remember(room_id, windows)
                return windows, LIVE
        if configured(self.hass) and room_id in self._cache:
            return _from_stored(self._cache[room_id]), CACHE
        return shading.windows_of(data), OWN

    def _remember(self, room_id: str, windows: list[shading.Window]) -> None:
        items = [_stored(w) for w in windows]
        if self._cache.get(room_id) != items:
            self._cache[room_id] = items
            self._store.async_delay_save(lambda: {"rooms": self._cache}, 5)

    @callback
    def async_check_issue(self) -> None:
        """Offer to take the windows over if Room Properties is gone."""
        rooms = self.hub.rooms
        differs = [
            room_id
            for room_id, items in self._cache.items()
            if room_id in rooms
            and [_stored(w) for w in shading.windows_of(rooms[room_id].data)] != items
        ]
        if configured(self.hass) or not differs:
            ir.async_delete_issue(self.hass, DOMAIN, ISSUE_TAKE_OVER)
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            ISSUE_TAKE_OVER,
            is_fixable=True,
            is_persistent=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_TAKE_OVER,
            translation_placeholders={"rooms": str(len(differs))},
            data={"kind": ISSUE_TAKE_OVER, "entry_id": self.hub.config_entry.entry_id},
        )

    async def async_take_over(self) -> None:
        """Write the windows last received into the rooms."""
        entry = self.hub.config_entry
        for sub in list(entry.subentries.values()):
            if sub.subentry_type != SUBENTRY_ROOM or sub.subentry_id not in self._cache:
                continue
            windows = _from_stored(self._cache[sub.subentry_id])
            data = {**sub.data, CONF_WINDOW_LIST: [_stored(w) for w in windows]}
            self.hass.config_entries.async_update_subentry(entry, sub, data=data)
        self._cache = {}
        await self._store.async_save({"rooms": {}})
        ir.async_delete_issue(self.hass, DOMAIN, ISSUE_TAKE_OVER)


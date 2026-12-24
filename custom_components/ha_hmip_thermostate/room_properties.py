"""Windows and kind of heating from Room Properties (ha_room_properties).

If Room Properties is loaded, the windows of a room come from there: from
every area of the room. The own window list of the room stays, only the names
given in Room Properties are taken over into it; it is used while Room Properties knows no window of the room (new windows may
only be suggestions there until the user takes them) or is not set up.

While Room Properties is set up but not (yet) loaded, e.g. during the start,
the windows last received are used, kept in an own store, so the blind
recommendation does not jump to old data. If Room Properties is removed, a
repair offers to take these windows over into the rooms; apart from the names
nothing is overwritten without the user agreeing.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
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
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.loader import IntegrationNotFound, async_get_integration
from homeassistant.util import dt as dt_util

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
# Versions of the API of Room Properties this was built for. "Current" is raised
# there for anything new, "compatible" only if something goes away or behaves
# differently: 2 asks for values by name, 3 changed only the state of its
# sensors, which are not used here. Current 5 only added kinds of heat
# generators, which are not read.
RP_CURRENT = 5
RP_COMPATIBLE = 3
RP_OLDEST = 2
# Kinds of elements whose changes matter here; blinds belong to the windows
RP_TYPES = frozenset({"window", "shading", "climate"})
WARN_INTERVAL = timedelta(days=1)
WARNED = f"{DOMAIN}_room_properties_warned"
# Values asked for, by their names in the API of Room Properties
WINDOW_FIELDS = (
    "name",
    "azimuth",
    "tilt",
    "glazing",
    "u_value",
    "g_value",
    "sun",
    "contacts",
    "actuators",
    "covers",
)
CLIMATE_FIELDS = ("emitter", "climate_entity")
ISSUE_TAKE_OVER = "room_properties_removed"

OWN = "own"
LIVE = "room_properties"
CACHE = "cache"

# Panel of Room Properties in the side bar
URL_PANEL = "/room-properties"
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


def _module(hass: HomeAssistant) -> ModuleType | None:
    """Return the API of Room Properties if it is loaded, of any version."""
    if not hass.config_entries.async_loaded_entries(RP_DOMAIN):
        return None
    try:
        return importlib.import_module(f"custom_components.{RP_DOMAIN}.api")
    except Exception:  # noqa: BLE001 - must never stop the heating
        return None


def _versions(api: ModuleType) -> tuple[int, int]:
    """Return the current and the compatible version of the API.

    Up to Room Properties 0.2.0 there was only one version.
    """
    single = getattr(api, "API_VERSION", 0)
    return (
        getattr(api, "API_VERSION_CURRENT", single),
        getattr(api, "API_VERSION_COMPATIBLE", single),
    )


def _readable(compatible: int) -> bool:
    """Return if an API with this compatible version can be read."""
    return RP_OLDEST <= compatible <= RP_COMPATIBLE


def _api(hass: HomeAssistant) -> ModuleType | None:
    """Return the API of Room Properties if it is loaded and compatible."""
    api = _module(hass)
    if api is None or not _readable(_versions(api)[1]):
        return None
    return api


def configured(hass: HomeAssistant) -> bool:
    """Return if Room Properties is set up and not disabled."""
    return any(
        e.disabled_by is None for e in hass.config_entries.async_entries(RP_DOMAIN)
    )


def _values(api: ModuleType, item: Any, names: tuple[str, ...]) -> dict[str, Any]:
    """Return the values of an element; not known or not entered is None."""
    return {
        name: None if (value := item[name]) is api.UNKNOWN else value for name in names
    }


async def async_notice(hass: HomeAssistant) -> str:
    """Return the note on Room Properties for the forms of the setup.

    Not installed: what it is good for and where to get it. Installed but not
    set up: where to set it up. Otherwise that it is used.
    """
    german = hass.config.language.startswith("de")
    api = _module(hass)
    if api is not None and _versions(api)[1] > RP_COMPATIBLE:
        return (
            "**Raumeigenschaften** ist neuer, als diese Version von HA HMIP Thermostate versteht, und wird nicht gelesen. "
            "Es gelten die zuletzt erhaltenen Fenster. Bitte HA HMIP Thermostate aktualisieren."
            if german
            else "**Room Properties** is newer than this version of HA HMIP Thermostate understands and is not read. "
            "The windows last received are used. Please update HA HMIP Thermostate."
        )
    if api is not None and _api(hass) is None:
        return (
            "**Raumeigenschaften** ist zu alt und wird nicht gelesen. Bitte auf Version 0.2.0 oder neuer aktualisieren. "
            f"[Im Marketplace (HACS) öffnen]({URL_INSTALL})"
            if german
            else "**Room Properties** is too old and is not read. Please update it to version 0.2.0 or newer. "
            f"[Open in the Marketplace (HACS)]({URL_INSTALL})"
        )
    if configured(hass):
        return (
            "**Raumeigenschaften** ist eingerichtet: Fenster und Heizart der Räume kommen von dort und bleiben synchron. "
            f"Neue Fenster, die dort nicht von selbst übernommen werden, findest du unter „Vorschläge“: [Raumeigenschaften öffnen]({URL_PANEL}). "
            "Für Räume, die dort keine Fenster haben, gilt die eigene Fensterliste."
            if german
            else "**Room Properties** is set up: windows and heating type of the rooms come from there and stay in sync. "
            f"New windows that are not taken there by themselves are under “Suggestions”: [Open Room Properties]({URL_PANEL}). "
            "Rooms without windows there use their own window list."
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


def _window(values: Mapping[str, Any]) -> shading.Window | None:
    """Return a window of Room Properties as used here."""
    if values["azimuth"] is None:
        return None
    glazing = values["glazing"] if values["glazing"] in GLAZING else None
    entities = (
        *(values["contacts"] or ()),
        *(values["actuators"] or ()),
        *(values["covers"] or ()),
    )
    return shading.Window(
        float(values["azimuth"]) % 360,
        90.0 if values["tilt"] is None else float(values["tilt"]),
        glazing,
        values["name"],
        tuple(dict.fromkeys(entities)),
        values["sun"] is not False,
        None if glazing else values["u_value"],
        None if glazing else values["g_value"],
    )


def _stored(window: shading.Window) -> dict[str, Any]:
    return shading.window_items([window])[0]


def _from_stored(items: list[dict[str, Any]]) -> list[shading.Window]:
    return shading.windows_of({CONF_WINDOW_LIST: items})


def _likeness(own: shading.Window, other: shading.Window) -> tuple[int, bool]:
    """Return how sure two windows are the same one, (0, False): not at all.

    Shared contacts and blinds count, then the direction. The direction alone
    counts only if one of the two has no contacts and blinds to compare.
    """
    shared = len(set(own.entities) & set(other.entities))
    same_direction = (own.azimuth, own.tilt) == (other.azimuth, other.tilt)
    if not shared and own.entities and other.entities:
        return 0, False
    return shared, same_direction


def _only_best(scores: list[tuple[int, bool]]) -> int | None:
    """Return the index of the highest score, None if there is no single one."""
    best = max(scores, default=(0, False))
    if best == (0, False) or scores.count(best) > 1:
        return None
    return scores.index(best)


def names_taken_over(
    items: list[dict[str, Any]], windows: list[shading.Window]
) -> list[dict[str, Any]]:
    """Return the own windows with the names of the same windows given.

    Windows that cannot be told apart, or have no name there, stay as they are.
    """
    own = _from_stored(items)
    likeness = [[_likeness(mine, other) for other in windows] for mine in own]
    result = list(items)
    for i, scores in enumerate(likeness):
        j = _only_best(scores)
        if j is None or _only_best([row[j] for row in likeness]) != i:
            continue
        if (name := windows[j].name) and name != own[i].name:
            result[i] = {**items[i], "name": name}
    return result


class RoomPropertiesLink:
    """Reads the windows of the rooms from Room Properties."""

    def __init__(self, hass: HomeAssistant, hub: Hub) -> None:
        """Initialize."""
        self.hass = hass
        self.hub = hub
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.room_properties")
        # Room id -> windows last received, as stored
        self._cache: dict[str, list[dict[str, Any]]] = {}
        # What could not be read, logged once until it works again
        self._failed: set[str] = set()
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
        def _updated(update: Any) -> None:
            types = getattr(update, "types", None)
            if types is None or RP_TYPES & types:
                self._changed()

        @callback
        def _entry(change: ConfigEntryChange, changed: ConfigEntry) -> None:
            if changed.domain == RP_DOMAIN:
                self._changed()

        removers = [
            async_dispatcher_connect(self.hass, RP_SIGNAL, _updated),
            async_dispatcher_connect(self.hass, SIGNAL_CONFIG_ENTRY_CHANGED, _entry),
            async_track_time_interval(self.hass, self._check_version, WARN_INTERVAL),
        ]
        self._check_version()
        # Renamed there while this was not running
        self._take_names()
        self.async_check_issue()

        @callback
        def _remove() -> None:
            for remove in removers:
                remove()

        return _remove

    @callback
    def _check_version(self, _now: datetime | None = None) -> None:
        """Warn at the start and then once a day if the API is another one.

        An older current version is fine: nothing added since is needed here.
        """
        if (api := _module(self.hass)) is None:
            return
        current, compatible = _versions(api)
        if _readable(compatible) and current <= RP_CURRENT:
            return
        now, last = dt_util.utcnow(), self.hass.data.get(WARNED)
        # Not again with every reload; the timer may come a moment early
        if last is not None and now - last < WARN_INTERVAL - timedelta(minutes=1):
            return
        self.hass.data[WARNED] = now
        _LOGGER.warning(
            "Room Properties has API version %s (compatible %s), this was built for %s (%s): %s",
            current,
            compatible,
            RP_CURRENT,
            RP_COMPATIBLE,
            "it is still read"
            if _readable(compatible)
            else "it is not read, the values known here are used",
        )

    @callback
    def _changed(self) -> None:
        """Windows changed: calculate again; other sensors need a reload."""
        if self.hub.config_entry.state is not ConfigEntryState.LOADED:
            return
        names = self._window_names()
        taken = self._take_names()
        self.async_check_issue()
        if taken:
            # The changed rooms reload the entry by themselves.
            self._names = names
            return
        if names != self._names:
            # The sensors are made per window and carry its name.
            self._names = names
            self.hass.config_entries.async_schedule_reload(self.hub.config_entry.entry_id)
            return
        self.hub.recalculate()

    @callback
    def _take_names(self) -> bool:
        """Take names given in Room Properties over into the own window lists.

        Return if a room was changed.
        """
        entry = self.hub.config_entry
        taken = False
        for room_id, sub in list(self.hub.rooms.items()):
            if not (items := sub.data.get(CONF_WINDOW_LIST)):
                continue
            windows, source = self.windows(room_id, sub.data)
            if source != LIVE:
                continue
            if (named := names_taken_over(items, windows)) != items:
                data = {**sub.data, CONF_WINDOW_LIST: named}
                taken |= self.hass.config_entries.async_update_subentry(
                    entry, sub, data=data
                )
        return taken

    def heating_type(self, data: Mapping[str, Any]) -> str | None:
        """Return the kind of heating of a room, None if not known there.

        The element with the thermostat of the room counts, otherwise the only
        kind there is in its areas.
        """
        if (api := _api(self.hass)) is None:
            return None
        try:
            found = {
                item.id: values
                for area_id in room_areas(self.hass, data)
                for item in api.query(
                    self.hass,
                    "climate",
                    CLIMATE_FIELDS,
                    area_id=area_id,
                    include_shared=False,
                )
                if (values := _values(api, item, CLIMATE_FIELDS))["emitter"]
            }
        except Exception:  # noqa: BLE001 - must never stop the heating
            self._read_failed("heating")
            return None
        self._read_worked("heating")
        for item in found.values():
            if item["climate_entity"] == data.get(CONF_CLIMATE):
                return item["emitter"]
        kinds = {item["emitter"] for item in found.values()}
        return kinds.pop() if len(kinds) == 1 else None

    def windows(
        self, room_id: str, data: Mapping[str, Any], *, remember: bool = True
    ) -> tuple[list[shading.Window], str]:
        """Return the windows of a room and where they come from."""
        if (api := _api(self.hass)) is not None:
            found: dict[str, shading.Window] = {}
            try:
                for area_id in room_areas(self.hass, data):
                    for item in api.query(
                        self.hass, "window", WINDOW_FIELDS, area_id=area_id
                    ):
                        if item.id not in found and (
                            window := _window(_values(api, item, WINDOW_FIELDS))
                        ):
                            found[item.id] = window
            except Exception:  # noqa: BLE001 - must never stop the heating
                self._read_failed("windows")
            else:
                self._read_worked("windows")
                windows = list(found.values())
                if remember:
                    self._remember(room_id, windows)
                if windows:
                    return windows, LIVE
                # None taken there yet, or windows switched off there
                return shading.windows_of(data), OWN
        if configured(self.hass) and room_id in self._cache:
            return _from_stored(self._cache[room_id]), CACHE
        return shading.windows_of(data), OWN

    def _read_failed(self, what: str) -> None:
        """Log an error once; it would come again with every calculation."""
        if what not in self._failed:
            self._failed.add(what)
            _LOGGER.warning(
                "Could not read the %s of Room Properties, using the values known here",
                what,
                exc_info=True,
            )

    def _read_worked(self, what: str) -> None:
        if what in self._failed:
            self._failed.discard(what)
            _LOGGER.info("Reading the %s of Room Properties works again", what)

    def _remember(self, room_id: str, windows: list[shading.Window]) -> None:
        items = [_stored(w) for w in windows]
        if self._cache.get(room_id, []) != items:
            if items:
                self._cache[room_id] = items
            else:
                del self._cache[room_id]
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


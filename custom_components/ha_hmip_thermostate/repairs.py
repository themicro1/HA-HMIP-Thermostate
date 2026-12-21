"""Offer the thermostats of a heating group as temperature sources.

New rooms get them right away. Rooms set up before only get a repair issue:
nothing is changed until the user agrees, and the user can still deselect
single thermostats or ignore the issue.
"""

from __future__ import annotations

from collections.abc import Mapping
import hashlib
from typing import Any

import voluptuous as vol

from homeassistant.components.repairs import RepairsFlow
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import (
    entity_registry as er,
    issue_registry as ir,
    selector as sel,
)

from .config_flow import group_sources, room_sources
from .const import (
    CONF_AUTO_FILL,
    CONF_CLIMATE,
    CONF_HUMIDITY_SENSORS,
    CONF_TEMPERATURE_AGGREGATION,
    CONF_TEMPERATURE_SENSORS,
    CONF_WINDOWS,
    DOMAIN,
    SUBENTRY_ROOM,
)
from .core.climate_math import MEAN
from .known import async_get_known
from .room_properties import ISSUE_TAKE_OVER

ISSUE_GROUP_SOURCES = "group_sources"


def _issue_id(room_id: str) -> str:
    return f"{ISSUE_GROUP_SOURCES}_{room_id}"


def _name(hass: HomeAssistant, entity_id: str) -> str:
    state = hass.states.get(entity_id)
    return state.name if state else entity_id


@callback
def async_check_group_sources(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Raise an issue for each room whose group has unused thermostats."""
    prefix = f"{ISSUE_GROUP_SOURCES}_"
    for domain, issue_id in list(ir.async_get(hass).issues):
        if (
            domain == DOMAIN
            and issue_id.startswith(prefix)
            and issue_id.removeprefix(prefix) not in entry.subentries
        ):
            ir.async_delete_issue(hass, DOMAIN, issue_id)
    for room_id, room in entry.subentries.items():
        if room.subentry_type != SUBENTRY_ROOM:
            continue
        sources = (
            []
            if room.data.get(CONF_TEMPERATURE_SENSORS)
            else group_sources(hass, room.data[CONF_CLIMATE])
        )
        if not sources:
            ir.async_delete_issue(hass, DOMAIN, _issue_id(room_id))
            continue
        ir.async_create_issue(
            hass,
            DOMAIN,
            _issue_id(room_id),
            is_fixable=True,
            is_persistent=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_GROUP_SOURCES,
            translation_placeholders={
                "room": room.title,
                "sources": ", ".join(_name(hass, e) for e in sources),
            },
            data={"entry_id": entry.entry_id, "room_id": room_id},
        )


class GroupSourcesFlow(RepairsFlow):
    """Let the user choose which thermostats of the group count."""

    def __init__(self, entry_id: str, room_id: str) -> None:
        """Remember the room."""
        self._entry_id = entry_id
        self._room_id = room_id

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Start with the choice."""
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Show the thermostats, all selected."""
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        room = entry.subentries.get(self._room_id) if entry else None
        if entry is None or room is None:
            return self.async_abort(reason="room_gone")
        sources = group_sources(self.hass, room.data[CONF_CLIMATE])
        errors: dict[str, str] = {}
        if user_input is not None:
            chosen = [
                e for e in user_input.get(CONF_TEMPERATURE_SENSORS, []) if e in sources
            ]
            if chosen:
                # The update listener reloads the entry.
                self.hass.config_entries.async_update_subentry(
                    entry,
                    room,
                    data={
                        **room.data,
                        CONF_TEMPERATURE_SENSORS: chosen,
                        CONF_TEMPERATURE_AGGREGATION: MEAN,
                    },
                )
                return self.async_create_entry(data={})
            errors["base"] = "none_selected"
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_TEMPERATURE_SENSORS, default=sources
                    ): sel.SelectSelector(
                        sel.SelectSelectorConfig(
                            options=[
                                sel.SelectOptionDict(value=e, label=_name(self.hass, e))
                                for e in sources
                            ],
                            multiple=True,
                            mode=sel.SelectSelectorMode.LIST,
                        )
                    )
                }
            ),
            description_placeholders={"room": room.title},
            errors=errors,
        )


async def async_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None
) -> RepairsFlow:
    """Return the flow that fixes an issue."""
    data = data or {}
    if data.get("kind") == ISSUE_TAKE_OVER:
        return TakeOverFlow(str(data.get("entry_id")))
    if data.get("kind") == ISSUE_SOURCES:
        return SourcesFlow(str(data.get("entry_id")), str(data.get("room_id")))
    return GroupSourcesFlow(str(data.get("entry_id")), str(data.get("room_id")))


ISSUE_SOURCES = "sources"


class TakeOverFlow(RepairsFlow):
    """Take the windows last received from Room Properties into the rooms."""

    def __init__(self, entry_id: str) -> None:
        """Initialize."""
        self._entry_id = entry_id

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Ask first."""
        return await self.async_step_take_over()

    async def async_step_take_over(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Overwrite the own windows of the rooms only on confirmation."""
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        hub = getattr(entry, "runtime_data", None) if entry else None
        if hub is None:
            return self.async_abort(reason="room_gone")
        if user_input is not None:
            await hub.room_properties.async_take_over()
            return self.async_create_entry(data={})
        return self.async_show_form(step_id="take_over", data_schema=vol.Schema({}))
SOURCE_KEYS = (CONF_TEMPERATURE_SENSORS, CONF_HUMIDITY_SENSORS, CONF_WINDOWS)
ADD = "add"
DROP = "drop"


def _gone(hass: HomeAssistant, entity_id: str) -> bool:
    """Return if an entity no longer exists."""
    return (
        er.async_get(hass).async_get(entity_id) is None
        and hass.states.get(entity_id) is None
    )


def source_changes(
    hass: HomeAssistant, data: Mapping[str, Any], known: set[str]
) -> tuple[list[str], list[str]]:
    """Return the sensors and contacts new in the area and those gone.

    New: offered for the room, neither in it nor offered before. The heating
    group and its thermostats are left to the group's own offer.
    """
    group = data[CONF_CLIMATE]
    skip = {group, *group_sources(hass, group)}
    offered = room_sources(hass, data)
    new = [
        e
        for key in SOURCE_KEYS
        for e in offered[key]
        if e not in skip and e not in known and e not in data.get(key, [])
    ]
    gone = [e for key in SOURCE_KEYS for e in data.get(key, []) if _gone(hass, e)]
    return list(dict.fromkeys(new)), list(dict.fromkeys(gone))


async def async_check_sources(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Raise an issue for each room with new or vanished sensors and contacts."""
    known = await async_get_known(hass)
    prefix = f"{ISSUE_SOURCES}_"
    wanted: set[str] = set()
    for room_id, room in entry.subentries.items():
        if room.subentry_type != SUBENTRY_ROOM or not room.data.get(CONF_AUTO_FILL):
            continue
        climate = room.data[CONF_CLIMATE]
        offered = known.get(climate)
        if offered is None:
            # First check of a room set up before: what is there now counts
            # as known, the form shows it anyway.
            sources = room_sources(hass, room.data)
            await known.async_add(climate, (e for k in SOURCE_KEYS for e in sources[k]))
            offered = known.get(climate) or set()
        new, gone = source_changes(hass, room.data, offered)
        if not new and not gone:
            continue
        digest = hashlib.sha1(",".join(sorted(new + gone)).encode()).hexdigest()[:8]
        issue_id = f"{prefix}{room_id}_{digest}"
        wanted.add(issue_id)
        ir.async_create_issue(
            hass,
            DOMAIN,
            issue_id,
            is_fixable=True,
            is_persistent=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=ISSUE_SOURCES,
            translation_placeholders={
                "room": room.title,
                "new": ", ".join(_name(hass, e) for e in new) or "–",
                "gone": ", ".join(gone) or "–",
            },
            data={
                "entry_id": entry.entry_id,
                "room_id": room_id,
                "kind": ISSUE_SOURCES,
            },
        )
    for domain, issue_id in list(ir.async_get(hass).issues):
        if domain == DOMAIN and issue_id.startswith(prefix) and issue_id not in wanted:
            ir.async_delete_issue(hass, DOMAIN, issue_id)


class SourcesFlow(RepairsFlow):
    """Take over new sensors and contacts, drop vanished ones."""

    def __init__(self, entry_id: str, room_id: str) -> None:
        """Remember the room."""
        self._entry_id = entry_id
        self._room_id = room_id

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Start with the choice."""
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Show what is new and what is gone, all selected."""
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        room = entry.subentries.get(self._room_id) if entry else None
        if entry is None or room is None:
            return self.async_abort(reason="room_gone")
        known = await async_get_known(self.hass)
        climate = room.data[CONF_CLIMATE]
        new, gone = source_changes(self.hass, room.data, known.get(climate) or set())
        if user_input is not None:
            add = [e for e in user_input.get(ADD, []) if e in new]
            drop = [e for e in user_input.get(DROP, []) if e in gone]
            offered = room_sources(self.hass, room.data)
            data = dict(room.data)
            for key in SOURCE_KEYS:
                current = [e for e in data.get(key, []) if e not in drop]
                if not data.get(key) and key != CONF_WINDOWS:
                    # Empty means the group: keep it counting.
                    current = [climate] if any(e in offered[key] for e in add) else []
                current += [e for e in offered[key] if e in add and e not in current]
                if current:
                    data[key] = current
                else:
                    data.pop(key, None)
            # What was offered and not taken is not offered again.
            await known.async_add(climate, new)
            if data != dict(room.data):
                # The update listener reloads the entry.
                self.hass.config_entries.async_update_subentry(entry, room, data=data)
            return self.async_create_entry(data={})
        schema: dict[Any, Any] = {}
        if new:
            schema[vol.Optional(ADD, default=new)] = self._choice(new)
        if gone:
            schema[vol.Optional(DROP, default=gone)] = self._choice(gone)
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema(schema),
            description_placeholders={
                "room": room.title,
                "new": ", ".join(_name(self.hass, e) for e in new) or "–",
                "gone": ", ".join(gone) or "–",
            },
        )

    def _choice(self, entity_ids: list[str]) -> sel.SelectSelector:
        return sel.SelectSelector(
            sel.SelectSelectorConfig(
                options=[
                    sel.SelectOptionDict(value=e, label=f"{_name(self.hass, e)} ({e})")
                    for e in entity_ids
                ],
                multiple=True,
                mode=sel.SelectSelectorMode.LIST,
            )
        )

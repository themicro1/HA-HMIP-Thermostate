"""Offer the thermostats of a heating group as temperature sources.

New rooms get them right away. Rooms set up before only get a repair issue:
nothing is changed until the user agrees, and the user can still deselect
single thermostats or ignore the issue.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.repairs import RepairsFlow
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import issue_registry as ir, selector as sel

from .config_flow import group_sources
from .const import (
    CONF_CLIMATE,
    CONF_TEMPERATURE_AGGREGATION,
    CONF_TEMPERATURE_SENSORS,
    DOMAIN,
    SUBENTRY_ROOM,
)
from .core.climate_math import MEAN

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
    return GroupSourcesFlow(str(data.get("entry_id")), str(data.get("room_id")))

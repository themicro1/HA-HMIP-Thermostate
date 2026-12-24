"""Public holidays: such a day runs the program of a Sunday or a Saturday.

The state of a calendar only tells about now. The next switch point and the
hours after midnight need the coming days, so the events are read ahead. They
are stored, so that a restart on a holiday does not heat like on a weekday.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, timedelta
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_HOLIDAY,
    CONF_HOLIDAY_CALENDARS,
    CONF_HOLIDAY_EVES,
    DOMAIN,
    HOLIDAY_SUNDAY,
    HOLIDAY_WEEKDAYS,
)

if TYPE_CHECKING:
    from .hub import Hub

_LOGGER = logging.getLogger(__name__)
# The next switch point is looked for within a week.
DAYS_AHEAD = 10
SUNDAY = 6
# (month, day) -> key of the name
EVES = {(12, 24): "christmas_eve", (12, 31): "new_years_eve"}


def event_days(events: Any) -> dict[str, str]:
    """Return day -> name of the all-day events of a calendar.

    Events with a time are appointments, not holidays.
    """
    found: dict[str, str] = {}
    for event in events or []:
        try:
            # Raises for a date with a time
            start = date.fromisoformat(event["start"])
            end = date.fromisoformat(event["end"])
        except (KeyError, TypeError, ValueError):
            continue
        # The end is exclusive, but some calendars repeat the start.
        end = max(end, start + timedelta(days=1))
        for offset in range(min((end - start).days, 366)):
            day = (start + timedelta(days=offset)).isoformat()
            found.setdefault(day, str(event.get("summary") or ""))
    return found


class Holidays:
    """Knows the holidays of the next days."""

    def __init__(self, hass: HomeAssistant, hub: Hub) -> None:
        """Initialize."""
        self.hass = hass
        self._hub = hub
        self._store: Store[dict[str, dict[str, str]]] = Store(
            hass, 1, f"{DOMAIN}.holidays"
        )
        # calendar -> day -> name
        self._days: dict[str, dict[str, str]] = {}

    @property
    def calendars(self) -> list[str]:
        """Return the chosen calendars."""
        return self._hub.config_entry.options.get(CONF_HOLIDAY_CALENDARS) or []

    async def async_load(self) -> None:
        """Load what was read last."""
        stored = await self._store.async_load() or {}
        self._days = {key: stored[key] for key in self.calendars if key in stored}

    async def async_refresh(self) -> None:
        """Read the next days. A calendar that does not answer keeps its days."""
        start = dt_util.start_of_local_day()
        days = dict(self._days)
        for entity_id in self.calendars:
            try:
                response = await self.hass.services.async_call(
                    "calendar",
                    "get_events",
                    {
                        "entity_id": entity_id,
                        "start_date_time": start.isoformat(),
                        "end_date_time": (
                            start + timedelta(days=DAYS_AHEAD)
                        ).isoformat(),
                    },
                    blocking=True,
                    return_response=True,
                )
            except HomeAssistantError as err:
                _LOGGER.warning("Could not read holidays of %s: %s", entity_id, err)
                continue
            found = response.get(entity_id) if isinstance(response, dict) else None
            if isinstance(found, dict) and "events" in found:
                days[entity_id] = event_days(found["events"])
        if days != self._days:
            self._days = days
            await self._store.async_save(days)
            self._hub.recalculate()

    def of(self, day: date) -> dict[str, str | None] | None:
        """Return the holiday of a day: its name, or the key of a known one."""
        for entity_id in self.calendars:
            name = self._days.get(entity_id, {}).get(day.isoformat())
            if name is not None:
                return {"name": name or None, "key": None if name else "holiday"}
        if self._hub.config_entry.options.get(CONF_HOLIDAY_EVES) and (
            key := EVES.get((day.month, day.day))
        ):
            return {"name": None, "key": key}
        return None

    def upcoming(self, now: datetime) -> list[dict[str, Any]]:
        """Return the holidays from today on."""
        today = dt_util.as_local(now).date()
        return [
            {"date": day.isoformat(), **found}
            for offset in range(DAYS_AHEAD)
            if (found := self.of(day := today + timedelta(days=offset)))
        ]

    def weekdays(self, data: Mapping[str, Any], now: datetime) -> dict[date, int]:
        """Return the days on which a room runs the program of another weekday.

        Yesterday is included for looking back over midnight. A Sunday stays
        a Sunday.
        """
        weekday = HOLIDAY_WEEKDAYS.get(data.get(CONF_HOLIDAY, HOLIDAY_SUNDAY))
        if weekday is None:
            return {}
        today = dt_util.as_local(now).date()
        return {
            day: weekday
            for offset in range(-1, DAYS_AHEAD)
            if (day := today + timedelta(days=offset)).weekday()
            not in (weekday, SUNDAY)
            and self.of(day)
        }

    def today(self, data: Mapping[str, Any], now: datetime) -> dict[str, Any] | None:
        """Return the holiday if it changes the program of the room today."""
        day = dt_util.as_local(now).date()
        if day not in self.weekdays(data, now) or (found := self.of(day)) is None:
            return None
        return {**found, "like": data.get(CONF_HOLIDAY, HOLIDAY_SUNDAY)}

"""Presence, windows, manual changes and party mode of the rooms.

Only calculates. What has to survive a restart is stored.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, timedelta
from time import monotonic
from typing import TYPE_CHECKING, Any

from homeassistant.core import (
    Event,
    EventStateChangedData,
    HomeAssistant,
    State,
    callback,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.location import distance

from .const import (
    CONF_AWAY_DELAY,
    CONF_AWAY_DELTA,
    CONF_CLIMATE,
    CONF_DAY_END,
    CONF_DAY_START,
    CONF_FAR_DISTANCE,
    CONF_FAR_TEMPERATURE,
    CONF_GUEST_CALENDAR,
    CONF_GUEST_ROOM,
    CONF_PANELS,
    CONF_PERSONS,
    CONF_PREHEAT,
    CONF_ROOM_PERSONS,
    CONF_SURPLUS_DELTA,
    CONF_SURPLUS_ENTITY,
    CONF_SURPLUS_MAX,
    CONF_VACATION_CALENDAR,
    CONF_VACATION_TEMPERATURE,
    CONF_WINDOW_DELAY,
    CONF_WINDOW_TEMPERATURE,
    CONF_WINDOWS,
    CONF_WORK_DELTA,
    CONF_WORK_ZONES,
    DEFAULT_DAY_END,
    DEFAULT_DAY_START,
    DEFAULTS,
    DOMAIN,
    NO_COOLING,
    RAISE_ALWAYS,
    RAISE_DAY,
    RAISE_OFF,
    STAGE_STEP,
    SWITCH_ABSENCE,
    SWITCH_VACATION,
)
from .core import engine, presence, schedule
from .core.override import Conditions, override_end
from .values import is_usable, number, window_open

if TYPE_CHECKING:
    from .hub import Hub

# The clocks of the CCU and of Home Assistant may differ a little.
CLOCK_TOLERANCE = timedelta(minutes=2)
SAME_TEMPERATURE = 0.25
# The report of a switch point of the CCU may come this late.
LATE_REPORT = timedelta(minutes=5)
# Kinds of a changed target
MANUAL = "manual"
HOLD = "hold"
WARMER = "warmer"
COLDER = "colder"
# "Warmer" and "colder" last this long, or until the next switch point
SHIFT = Conditions(hours=3.0, switch_point=True, absence=False)
# "Heating" and "cooling" keep the target until somebody changes it
KEEP = Conditions(hours=None, switch_point=False, absence=False)
# The group follows the thermostat that was turned within a few seconds
TURNED_WINDOW = 60
LOG_LENGTH = 10


class Situation:
    """What is going on in the rooms."""

    def __init__(self, hass: HomeAssistant, hub: Hub) -> None:
        """Initialize."""
        self.hass = hass
        self._hub = hub
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.state")
        self._rooms: dict[str, dict[str, Any]] = {}
        # person -> end of preheating
        self._preheat: dict[str, str] = {}
        # Vacation of the whole house: from, until
        self._vacation: dict[str, str] | None = None
        # user id -> name, for "who changed it"
        self._users: dict[str, str | None] = {}
        # thermostat -> target and time of its last change
        self._turned: dict[str, tuple[float, float]] = {}
        # thermostat -> time it was set back to automatic
        self._to_auto: dict[str, float] = {}
        # Raise in steps: how many steps all rooms are raised by
        self.stage = 0

    async def async_load(self) -> None:
        """Load the stored state."""
        stored = await self._store.async_load() or {}
        rooms = stored.get("rooms", {})
        self._rooms = {key: rooms[key] for key in self._hub.rooms if key in rooms}
        self._preheat = stored.get("preheat", {})
        self._vacation = stored.get("vacation")
        self.stage = int(stored.get("stage", 0))

    async def async_save(self) -> None:
        """Save at once, e.g. before a reload."""
        await self._store.async_save(self._as_dict())

    @callback
    def _changed(self) -> None:
        self._store.async_delay_save(self._as_dict, 1)

    @callback
    def _as_dict(self) -> dict[str, Any]:
        return {
            "rooms": self._rooms,
            "preheat": self._preheat,
            "stage": self.stage,
            "vacation": self._vacation,
        }

    def _room(self, room_id: str) -> dict[str, Any]:
        return self._rooms.setdefault(room_id, {})

    # --- Settings -----------------------------------------------------------

    def value(self, key: str, data: Mapping[str, Any] | None = None) -> float:
        """Return a setting of the room, else the global one, else the default."""
        for source in (data or {}, self._hub.config_entry.options):
            if (found := source.get(key)) is not None:
                return float(found)
        return DEFAULTS[key]

    def persons(self, data: Mapping[str, Any]) -> list[str]:
        """Return the persons of a room, without a choice all of them."""
        return (
            data.get(CONF_ROOM_PERSONS)
            or self._hub.config_entry.options.get(CONF_PERSONS)
            or []
        )

    def _work_zones(self) -> set[str]:
        """Return the states a person has in the zones."""
        zones = self._hub.config_entry.options.get(CONF_WORK_ZONES, [])
        return {s.name for e in zones if (s := self.hass.states.get(e))}

    def conditions(self, room_id: str) -> Conditions:
        """Return what ends a manual change in the room."""
        return Conditions(**self._room(room_id).get("conditions", {}))

    def raise_mode(self, room_id: str) -> str:
        """Return when the energy management may raise the temperature."""
        return self._room(room_id).get("raise", RAISE_ALWAYS)

    def _is_day(self, now: datetime) -> bool:
        options = self._hub.config_entry.options
        start, end = (
            dt_util.parse_time(options.get(key) or default)
            for key, default in (
                (CONF_DAY_START, DEFAULT_DAY_START),
                (CONF_DAY_END, DEFAULT_DAY_END),
            )
        )
        if start is None or end is None:
            return True
        time = dt_util.as_local(now).time()
        if start <= end:
            return start <= time < end
        return time >= start or time < end

    # --- Commands -----------------------------------------------------------

    @callback
    def set_override(
        self,
        room_id: str,
        temperature: float,
        now: datetime,
        *,
        kind: str = MANUAL,
        source: Mapping[str, Any] | None = None,
    ) -> None:
        """Start a manual change."""
        running = self._room(room_id).get("override")
        if kind == MANUAL and running and running.get("kind") == HOLD:
            # Only the target that is kept changes.
            kind = HOLD
        data = self._hub.rooms[room_id].data
        state = self.hass.states.get(data[CONF_CLIMATE])
        plan = state.attributes.get("schedule_data") if state else None
        point = schedule.next_switch_point(
            plan, now, self._hub.holidays.weekdays(data, now)
        )
        self._room(room_id)["override"] = {
            "value": temperature,
            "start": now.isoformat(),
            "switch_at": point.at.isoformat() if point else None,
            "kind": kind,
        }
        if kind == HOLD:
            # Heating does not go on as cooling when the system changes over.
            override = self._room(room_id)["override"]
            override["mode"] = self._hub.room_mode(room_id)[0]
        self._log(room_id, kind, temperature, now, source)

    @callback
    def clear_override(self, room_id: str) -> None:
        """End a manual change."""
        if self._room(room_id).pop("override", None):
            self._changed()

    @callback
    def start_party(
        self,
        room_id: str,
        temperature: float,
        until: datetime,
        source: Mapping[str, Any] | None = None,
    ) -> None:
        """Start the party mode."""
        room = self._room(room_id)
        now = dt_util.now()
        room.pop("override", None)
        room["party"] = {
            "value": temperature,
            "until": until.isoformat(),
            "start": now.isoformat(),
        }
        self._log(room_id, "party", temperature, now, source)

    @callback
    def stop_party(self, room_id: str) -> None:
        """End the party mode."""
        if self._room(room_id).pop("party", None):
            self._changed()

    @callback
    def set_absent(
        self,
        room_id: str,
        now: datetime,
        source: Mapping[str, Any] | None = None,
    ) -> None:
        """Treat the room as empty until somebody of it comes or goes."""
        room = self._room(room_id)
        room.pop("override", None)
        room.pop("party", None)
        room["absent"] = {
            "start": now.isoformat(),
            "home": self._home(self.persons(self._hub.rooms[room_id].data)),
        }
        self._log(room_id, "absent", None, now, source)

    @callback
    def clear_absent(self, room_id: str) -> None:
        """End the absence set by hand."""
        if self._room(room_id).pop("absent", None):
            self._changed()

    @callback
    def clear_modes(self, room_id: str) -> None:
        """End everything that was set by hand, except a vacation."""
        self.clear_override(room_id)
        self.stop_party(room_id)
        self.clear_absent(room_id)

    @callback
    def set_vacation(
        self,
        room_id: str | None,
        start: datetime,
        until: datetime,
        source: Mapping[str, Any] | None = None,
    ) -> None:
        """Plan a vacation of a room, or of the whole house without one."""
        plan = {"from": start.isoformat(), "until": until.isoformat()}
        rooms = [room_id] if room_id else list(self._hub.rooms)
        if room_id is None:
            self._vacation = plan
        for key in rooms:
            room = self._room(key)
            for old in ("vacation", "vacation_skip", "vacation_seen"):
                room.pop(old, None)
            if room_id:
                room["vacation"] = plan
            self._log(key, "vacation", None, dt_util.now(), source)

    @callback
    def end_vacation(self, room_id: str) -> None:
        """End the vacation of one room, the rest of the house keeps it."""
        room = self._room(room_id)
        if room.pop("vacation", None) is None and self._vacation:
            room["vacation_skip"] = self._vacation["until"]
        self._changed()

    @callback
    def end_house_vacation(self) -> None:
        """End the vacation of the whole house."""
        self._vacation = None
        self._changed()

    @callback
    def _log(
        self,
        room_id: str,
        kind: str,
        value: float | None,
        now: datetime,
        source: Mapping[str, Any] | None,
    ) -> None:
        """Remember who changed what."""
        entries = self._room(room_id).setdefault("log", [])
        entry = {
            "at": now.isoformat(),
            "kind": kind,
            "value": value,
            "source": dict(source or {"type": "automation"}),
        }
        # Several taps on + in a row are one change.
        if entries and kind == MANUAL and entries[0]["kind"] == MANUAL:
            last = dt_util.parse_datetime(entries[0]["at"])
            if (
                entries[0]["source"] == entry["source"]
                and last is not None
                and now - last < timedelta(minutes=1)
            ):
                entries.pop(0)
        entries.insert(0, entry)
        del entries[LOG_LENGTH:]
        self._changed()

    def log(self, room_id: str) -> list[dict[str, Any]]:
        """Return the last changes by hand, the newest first."""
        return self._room(room_id).get("log", [])

    @callback
    def log_off(
        self, room_id: str, now: datetime, source: Mapping[str, Any] | None
    ) -> None:
        """Remember who switched the room off."""
        self._log(room_id, "off", None, now, source)

    async def async_load_users(self) -> None:
        """Learn the names of the users."""
        self._users = {u.id: u.name for u in await self.hass.auth.async_get_users()}

    def source_of(self, user_id: str | None) -> dict[str, Any]:
        """Return who stands behind a change made in Home Assistant."""
        if user_id is None:
            return {"type": "automation"}
        return {"type": "user", "name": self._users.get(user_id)}

    def _device_source(self, group: str, value: float, event: Event) -> dict[str, Any]:
        """Return who or which thermostat changed the target of a group."""
        if event.context.user_id:
            return self.source_of(event.context.user_id)
        now = monotonic()
        turned = [
            (at, entity_id)
            for entity_id in self._hub.members(group)
            if (found := self._turned.get(entity_id))
            and found[0] == value
            and now - (at := found[1]) <= TURNED_WINDOW
        ]
        # The first one was turned, the others follow it.
        entity_id = min(turned)[1] if turned else group
        return {"type": "device", "name": self._hub.name_of(entity_id)}

    @callback
    def set_conditions(self, room_id: str, conditions: Mapping[str, Any]) -> None:
        """Change what ends a manual change."""
        self._room(room_id)["conditions"] = dict(conditions)
        self._changed()

    @callback
    def set_raise(self, room_id: str, mode: str) -> None:
        """Change when the energy management may raise the temperature."""
        self._room(room_id)["raise"] = mode
        self._changed()

    # --- Events -------------------------------------------------------------

    @callback
    def on_state(self, event: Event[EventStateChangedData]) -> None:
        """Look at a changed state."""
        old, new = event.data["old_state"], event.data["new_state"]
        # Nothing follows from a restart or a lost connection.
        if old is None or new is None or not is_usable(old) or not is_usable(new):
            return
        if new.domain == "person":
            self._on_person(new.entity_id, old.state, new.state)
        elif new.domain == "climate":
            self._on_climate(event)

    @callback
    def _on_person(self, entity_id: str, old: str, new: str) -> None:
        if old == new:
            return
        zones = self._work_zones()
        if new in zones or new == "home":
            if self._preheat.pop(entity_id, None):
                self._changed()
        elif old in zones:
            end = dt_util.now() + timedelta(minutes=self.value(CONF_PREHEAT))
            self._preheat[entity_id] = end.isoformat()
            self._changed()

    @callback
    def _on_climate(self, event: Event[EventStateChangedData]) -> None:
        old, new = event.data["old_state"], event.data["new_state"]
        # Switched on again, the thermostat first goes back to its plan.
        if old is None or new is None or "off" in (old.state, new.state):
            return
        value = number(new.attributes.get("temperature"))
        if value is not None and value != number(old.attributes.get("temperature")):
            self._turned[new.entity_id] = (value, monotonic())
        if value is None or self._hub.writer.is_own(new.entity_id, value):
            return
        changed = value != number(old.attributes.get("temperature"))
        to_manual = new.state != "auto" and old.state == "auto"
        to_auto = new.state == "auto" and old.state != "auto"
        if not (changed or to_manual or to_auto):
            return
        # The boost function ends by itself.
        if "boost" in (
            old.attributes.get("preset_mode"),
            new.attributes.get("preset_mode"),
        ):
            return
        if to_auto:
            self._to_auto[new.entity_id] = monotonic()
        now = dt_util.now()
        for room_id, sub in self._hub.rooms.items():
            group = sub.data[CONF_CLIMATE]
            if new.entity_id == group:
                if to_manual:
                    self.set_override(
                        room_id,
                        value,
                        now,
                        source=self._device_source(group, value, event),
                    )
                    continue
            # The mode of a panel says nothing about the room.
            elif new.entity_id not in sub.data.get(CONF_PANELS, []) or not changed:
                continue
            elif (state := self.hass.states.get(group)) and number(
                state.attributes.get("temperature")
            ) == value:
                # The panel only follows the group.
                continue
            if self._window_open(sub.data, now, delayed=False):
                # The thermostat lowers itself for the open window: not manual.
                continue
            days = self._written_days(room_id, now)
            planned = self._planned(group, now, days)
            if not planned:
                continue
            if self.is_weekday_program(room_id, old, new, value, now):
                # Not manual: on a holiday the CCU still runs the program of
                # the weekday. The writer sets the right value again.
                if self._back_to_auto(new.entity_id):
                    self.clear_override(room_id)
                continue
            if any(abs(value - plan) < SAME_TEMPERATURE for plan in planned):
                # A switch point, or somebody went back to the plan.
                if len(set(planned)) > 1 and self._outlasts_plan(room_id):
                    continue
                self.clear_override(room_id)
            elif new.entity_id != group and any(
                abs(value - plan) < SAME_TEMPERATURE
                for plan in self._planned(new.entity_id, now, days)
            ):
                # The panel follows a week program of its own.
                continue
            elif changed:
                self.set_override(
                    room_id,
                    value,
                    now,
                    source=(
                        self._device_source(group, value, event)
                        if new.entity_id == group or event.context.user_id
                        else {
                            "type": "device",
                            "name": self._hub.name_of(new.entity_id),
                        }
                    ),
                )

    def _outlasts_plan(self, room_id: str) -> bool:
        """Return if the manual change goes on after a switch point."""
        override = self._room(room_id).get("override")
        return (
            bool(override) and not self._conditions_of(room_id, override).switch_point
        )

    def _conditions_of(
        self, room_id: str, override: Mapping[str, Any] | None
    ) -> Conditions:
        """Return what ends this change: its kind, or the setting of the room."""
        kind = (override or {}).get("kind")
        if kind in (WARMER, COLDER):
            return SHIFT
        return KEEP if kind == HOLD else self.conditions(room_id)

    def _written_days(self, room_id: str, now: datetime) -> dict[date, int]:
        """Return the holidays that the thermostats of a room follow.

        Without writing they stay on the program of the weekday.
        """
        if not self._hub.writer.allowed(room_id):
            return {}
        return self._hub.holidays.weekdays(self._hub.rooms[room_id].data, now)

    def _back_to_auto(self, entity_id: str) -> bool:
        at = self._to_auto.get(entity_id)
        return at is not None and monotonic() - at <= TURNED_WINDOW

    def is_weekday_program(
        self, room_id: str, old: State, new: State, value: float, now: datetime
    ) -> bool:
        """Return if the CCU went to the program of the weekday on a holiday."""
        days = self._written_days(room_id, now)
        if not days:
            return False
        plan = new.attributes.get("schedule_data")
        planned = self._planned(new.entity_id, now, days)
        if self._planned(new.entity_id, now) == planned:
            return False

        def matches(at: datetime) -> bool:
            wanted = schedule.temperature_at(plan, at)
            return wanted is not None and abs(value - wanted) < SAME_TEMPERATURE

        if matches(now) and (
            self._back_to_auto(new.entity_id)
            or plan != old.attributes.get("schedule_data")
        ):
            return True
        # A switch point of the weekday that the holiday does not have
        return (
            matches(now + CLOCK_TOLERANCE)
            and not matches(now - LATE_REPORT)
            and (
                len(set(planned)) == 1
                or all(abs(value - wanted) >= SAME_TEMPERATURE for wanted in planned)
            )
        )

    def _planned(
        self, entity_id: str, now: datetime, days: Mapping[date, int] | None = None
    ) -> list[float]:
        """Return the planned temperatures around now."""
        state = self.hass.states.get(entity_id)
        plan = state.attributes.get("schedule_data") if state else None
        return [
            temperature
            for at in (now - CLOCK_TOLERANCE, now, now + CLOCK_TOLERANCE)
            if (temperature := schedule.temperature_at(plan, at, days)) is not None
        ]

    # --- Calculation --------------------------------------------------------

    def _person_level(self, entity_id: str, zones: set[str]) -> int:
        state = self.hass.states.get(entity_id)
        kilometers = None
        if state is not None:
            latitude = number(state.attributes.get("latitude"))
            longitude = number(state.attributes.get("longitude"))
            config = self.hass.config
            if latitude is not None and longitude is not None:
                meters = distance(
                    config.latitude, config.longitude, latitude, longitude
                )
                kilometers = None if meters is None else meters / 1000
        return presence.person_level(
            state.state if state is not None and is_usable(state) else None,
            kilometers,
            zones,
            self.value(CONF_FAR_DISTANCE),
        )

    def _home(self, persons: list[str]) -> dict[str, bool]:
        """Return who is at home, without persons whose place is unknown."""
        return {
            entity_id: state.state == "home"
            for entity_id in persons
            if (state := self.hass.states.get(entity_id)) is not None
            and is_usable(state)
        }

    def _absent(self, room_id: str, persons: list[str]) -> dict[str, Any] | None:
        """Return the absence set by hand, if nobody came or went since."""
        room = self._room(room_id)
        absent: dict[str, Any] | None = room.get("absent")
        if absent is None:
            return None
        home = self._home(persons)
        if any(home.get(p, was) != was for p, was in absent["home"].items()):
            self.clear_absent(room_id)
            return None
        return absent

    def _preheating(self, persons: list[str], now: datetime) -> bool:
        for entity_id, until in list(self._preheat.items()):
            end = dt_util.parse_datetime(until)
            if end is None or end <= now:
                del self._preheat[entity_id]
                self._changed()
        return any(person in self._preheat for person in persons)

    @callback
    def update(
        self, room_id: str, now: datetime, heating: bool, cooling: bool = False
    ) -> dict[str, Any]:
        """Bring the room up to date. Returns the requests and the details."""
        data = self._hub.rooms[room_id].data
        room = self._room(room_id)
        requests: dict[str, engine.Request] = {}

        zones = self._work_zones()
        persons = self.persons(data)
        level = presence.room_level(self._person_level(p, zones) for p in persons)
        # Guests count like persons at home.
        if self.guests_present(data):
            level = presence.HOME
        since = dt_util.parse_datetime(room.get("absent_since") or "")
        if level == presence.HOME:
            if since:
                del room["absent_since"]
                self._changed()
        elif since is None:
            since = now
            room["absent_since"] = now.isoformat()
            if self._conditions_of(room_id, room.get("override")).absence:
                room.pop("override", None)
            self._changed()

        absent = self._absent(room_id, persons)
        vacation = self._vacation_of(room_id, now)
        override = self._override(room_id, now)
        if override:
            if override["kind"] in (HOLD, WARMER, COLDER):
                reason = f"override_{override['kind']}"
            elif override["until"]:
                reason = "override"
            else:
                reason = "override_absence" if override["absence"] else "override_open"
            requests[engine.OVERRIDE] = engine.Request(
                override["value"], reason=reason, params={"until": override["until"]}
            )
        party = self._party(room, now)
        if party:
            requests[engine.PARTY] = engine.Request(
                party["value"], params={"until": party["until"]}
            )
        if heating:
            if self._window_open(data, now):
                requests[engine.WINDOW] = engine.Request(
                    self.value(CONF_WINDOW_TEMPERATURE, data)
                )
            if vacation["active"]:
                requests[engine.VACATION] = engine.Request(
                    self.value(CONF_VACATION_TEMPERATURE, data)
                )
            if self._hub.switch(SWITCH_ABSENCE, room_id) and (
                request := self._presence(data, level, since, persons, now)
            ):
                requests[engine.PRESENCE] = request
            if self._raised(room_id, now):
                requests[engine.SURPLUS] = self._surplus(data)
        elif cooling:
            # Mirrored: absence makes it warmer, the energy management cooler.
            if self._window_open(data, now):
                requests[engine.WINDOW] = engine.Request(
                    NO_COOLING, reason="window_cooling"
                )
            if vacation["active"]:
                requests[engine.VACATION] = engine.Request(
                    NO_COOLING, reason="vacation_cooling"
                )
            if self._hub.switch(SWITCH_ABSENCE, room_id) and (
                request := self._presence(data, level, since, persons, now)
            ):
                if request.relative:
                    request = engine.Request(
                        -request.value, relative=True, reason=request.reason
                    )
                else:
                    request = engine.Request(NO_COOLING, reason="presence_far_cooling")
                requests[engine.PRESENCE] = request
            if self._raised(room_id, now):
                warmer = self._surplus(data)
                requests[engine.SURPLUS] = engine.Request(
                    -warmer.value,
                    relative=True,
                    reason=warmer.reason,
                    params={k: v for k, v in warmer.params.items() if k != "max"},
                )
        # What the automatic alone would do
        automatic = {
            key: request
            for key, request in requests.items()
            if key not in (engine.OVERRIDE, engine.PARTY)
        }
        if absent and (heating or cooling) and level != presence.FAR:
            # Lowered at once, also where absence is not considered otherwise.
            delta = self.value(CONF_AWAY_DELTA, data) or DEFAULTS[CONF_AWAY_DELTA]
            requests[engine.PRESENCE] = engine.Request(
                delta if heating else -delta, relative=True, reason="presence_manual"
            )
        return {
            "requests": requests,
            "automatic": automatic,
            "override": override,
            "party": party,
            "absent": {**absent, "open": not absent["home"]} if absent else None,
            "vacation": vacation,
        }

    def _presence(
        self,
        data: Mapping[str, Any],
        level: int,
        since: datetime | None,
        persons: list[str],
        now: datetime,
    ) -> engine.Request | None:
        if level == presence.HOME:
            return None
        if level == presence.FAR:
            return engine.Request(
                self.value(CONF_FAR_TEMPERATURE, data), reason="presence_far"
            )
        delay = timedelta(hours=self.value(CONF_AWAY_DELAY, data))
        if since is not None and now - since < delay:
            return None
        key, reason = (
            (CONF_WORK_DELTA, "presence_work")
            if level == presence.WORK
            else (CONF_AWAY_DELTA, "presence_away")
        )
        delta = self.value(key, data)
        if delta == 0:
            return None
        if self._preheating(persons, now):
            return engine.Request(delta / 2, relative=True, reason="presence_preheat")
        params = {}
        if level == presence.AWAY and data.get(CONF_ROOM_PERSONS):
            # Only the persons of this room count: name them.
            params["persons"] = ", ".join(self._first_name(p) for p in persons)
        return engine.Request(delta, relative=True, reason=reason, params=params)

    def _first_name(self, entity_id: str) -> str:
        state = self.hass.states.get(entity_id)
        name = state.name if state is not None else entity_id.split(".", 1)[-1]
        return name.split()[0] if name.split() else name

    @property
    def vacation(self) -> bool:
        """Return if the whole house is on vacation."""
        now = dt_util.now()
        return self._vacation_switched or bool(
            (plan := self._current(self._vacation, now)) and plan["active"]
        )

    @property
    def _vacation_switched(self) -> bool:
        """Return if the vacation switch or calendar is on."""
        return self._hub.switch(SWITCH_VACATION) or self._calendar_on(
            CONF_VACATION_CALENDAR
        )

    @staticmethod
    def _current(
        plan: Mapping[str, str] | None, now: datetime
    ) -> dict[str, Any] | None:
        """Return a planned vacation that is not over."""
        if not plan:
            return None
        start = dt_util.parse_datetime(plan["from"])
        until = dt_util.parse_datetime(plan["until"])
        if start is None or until is None or until <= now:
            return None
        return {
            "active": start <= now,
            "from": dt_util.as_local(start).isoformat(),
            "until": dt_util.as_local(until).isoformat(),
        }

    def _vacation_of(self, room_id: str, now: datetime) -> dict[str, Any]:
        """Return the vacation of a room: its own, that of the house, or none."""
        room = self._room(room_id)
        found: list[dict[str, Any]] = []
        if room.get("vacation"):
            if own := self._current(room["vacation"], now):
                found.append({**own, "scope": "room"})
            else:
                del room["vacation"]
                self._changed()
        house = self._current(self._vacation, now)
        if house and room.get("vacation_skip") != (self._vacation or {}).get("until"):
            found.append({**house, "scope": "house"})
        # A running one before one that is only planned
        plan = next((v for v in found if v["active"]), found[0] if found else None)
        if self._vacation_switched and not (plan and plan["active"]):
            return {"active": True, "from": None, "until": None, "scope": "switch"}
        if plan is None:
            return {"active": False, "from": None, "until": None, "scope": None}
        if plan["active"] and room.get("vacation_seen") != plan["until"]:
            # It starts: what was set by hand before is over.
            room["vacation_seen"] = plan["until"]
            for key in ("override", "party", "absent"):
                room.pop(key, None)
            self._changed()
        return plan

    def guests_present(self, data: Mapping[str, Any]) -> bool:
        """Return if the room has guests according to the calendar."""
        return bool(data.get(CONF_GUEST_ROOM)) and self._calendar_on(
            CONF_GUEST_CALENDAR
        )

    def _calendar_on(self, key: str) -> bool:
        entity_id = self._hub.config_entry.options.get(key)
        state = self.hass.states.get(entity_id) if entity_id else None
        return state is not None and state.state == "on"

    def _surplus(self, data: Mapping[str, Any]) -> engine.Request:
        cap = data.get(CONF_SURPLUS_MAX)
        if cap is None:
            return engine.Request(self.value(CONF_SURPLUS_DELTA, data), relative=True)
        stage = max(self.stage, 1)
        return engine.Request(
            stage * STAGE_STEP,
            relative=True,
            reason="surplus_stage",
            params={"stage": stage, "max": float(cap)},
        )

    @property
    def surplus_on(self) -> bool:
        """Return if the energy management reports “warmer”."""
        entity_id = self._hub.config_entry.options.get(CONF_SURPLUS_ENTITY)
        state = self.hass.states.get(entity_id) if entity_id else None
        return state is not None and state.state == "on"

    @callback
    def advance(self, rooms: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
        """Go to the next step when half of the raised rooms reached their target.

        Returns the progress for the card.
        """
        raised = []
        for room in rooms.values():
            step = next((s for s in room["steps"] if s["key"] == engine.SURPLUS), None)
            if step and step["state"] == "active" and "stage" in step["params"]:
                raised.append((room, step))
        reached = [
            room
            for room, _ in raised
            if (value := room["temperature"]["result"]) is not None
            and room["target"] is not None
            and (
                value <= room["target"] + 0.1
                if room.get("cooling")
                else value >= room["target"] - 0.1
            )
        ]
        stage = self.stage
        if not self.surplus_on or not raised:
            stage = 0 if not self.surplus_on else stage
        elif stage == 0:
            stage = 1
        elif 2 * len(reached) >= len(raised) and any(
            room["target"] is not None
            and step["params"]["stage"] == stage
            and (
                # cooling: the dew point limit ends the steps
                room["target"] > room["limits"]["min"]
                if room.get("cooling")
                else room["target"] < step["params"]["max"]
            )
            for room, step in raised
        ):
            stage += 1
        if stage != self.stage:
            self.stage = stage
            self._changed()
        return {
            "active": self.surplus_on,
            "stage": self.stage,
            "raised": len(raised),
            "reached": len(reached),
        }

    def _raised(self, room_id: str, now: datetime) -> bool:
        entity_id = self._hub.config_entry.options.get(CONF_SURPLUS_ENTITY)
        state = self.hass.states.get(entity_id) if entity_id else None
        mode = self.raise_mode(room_id)
        return (
            state is not None
            and state.state == "on"
            and mode != RAISE_OFF
            and (mode != RAISE_DAY or self._is_day(now))
        )

    def _override(self, room_id: str, now: datetime) -> dict[str, Any] | None:
        override = self._room(room_id).get("override")
        if not override:
            return None
        kind = override.get("kind", MANUAL)
        if kind == HOLD and override.get("mode") != self._hub.room_mode(room_id)[0]:
            self.clear_override(room_id)
            return None
        conditions = self._conditions_of(room_id, override)
        start = dt_util.parse_datetime(override["start"])
        switch_at = dt_util.parse_datetime(override["switch_at"] or "")
        end = override_end(start, switch_at, conditions) if start else now
        if end is not None and end <= now:
            self.clear_override(room_id)
            return None
        return {
            "value": override["value"],
            "kind": kind,
            "start": override["start"],
            "until": dt_util.as_local(end).isoformat() if end else None,
            "absence": conditions.absence,
        }

    def _party(self, room: dict[str, Any], now: datetime) -> dict[str, Any] | None:
        party: dict[str, Any] | None = room.get("party")
        if not party:
            return None
        end = dt_util.parse_datetime(party["until"])
        if end is None or end <= now:
            del room["party"]
            self._changed()
            return None
        return party

    def _contacts(self, data: Mapping[str, Any]) -> list[str]:
        """Return the contacts of a room: entered ones and those linked in the CCU."""
        linked = self._hub.falmot.contacts(self._hub._thermostats(data))  # noqa: SLF001
        return [*data.get(CONF_WINDOWS, []), *linked]

    def _window_open(
        self, data: Mapping[str, Any], now: datetime, delayed: bool = True
    ) -> bool:
        delay = timedelta(minutes=self.value(CONF_WINDOW_DELAY, data) if delayed else 0)
        return any(
            (state := self.hass.states.get(e)) is not None
            and window_open(state)
            and now - state.last_changed >= delay
            for e in self._contacts(data)
        )

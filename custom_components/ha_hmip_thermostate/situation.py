"""Presence, windows, manual changes and party mode of the rooms.

Only calculates. What has to survive a restart is stored.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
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
        # Raise in steps: how many steps all rooms are raised by
        self.stage = 0

    async def async_load(self) -> None:
        """Load the stored state."""
        stored = await self._store.async_load() or {}
        rooms = stored.get("rooms", {})
        self._rooms = {key: rooms[key] for key in self._hub.rooms if key in rooms}
        self._preheat = stored.get("preheat", {})
        self.stage = int(stored.get("stage", 0))

    async def async_save(self) -> None:
        """Save at once, e.g. before a reload."""
        await self._store.async_save(self._as_dict())

    @callback
    def _changed(self) -> None:
        self._store.async_delay_save(self._as_dict, 1)

    @callback
    def _as_dict(self) -> dict[str, Any]:
        return {"rooms": self._rooms, "preheat": self._preheat, "stage": self.stage}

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
    def set_override(self, room_id: str, temperature: float, now: datetime) -> None:
        """Start a manual change."""
        data = self._hub.rooms[room_id].data
        state = self.hass.states.get(data[CONF_CLIMATE])
        plan = state.attributes.get("schedule_data") if state else None
        point = schedule.next_switch_point(plan, now)
        self._room(room_id)["override"] = {
            "value": temperature,
            "start": now.isoformat(),
            "switch_at": point.at.isoformat() if point else None,
        }
        self._changed()

    @callback
    def clear_override(self, room_id: str) -> None:
        """End a manual change."""
        if self._room(room_id).pop("override", None):
            self._changed()

    @callback
    def start_party(self, room_id: str, temperature: float, until: datetime) -> None:
        """Start the party mode."""
        room = self._room(room_id)
        room.pop("override", None)
        room["party"] = {"value": temperature, "until": until.isoformat()}
        self._changed()

    @callback
    def stop_party(self, room_id: str) -> None:
        """End the party mode."""
        if self._room(room_id).pop("party", None):
            self._changed()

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
        if old is None or new is None or new.state == "off":
            return
        value = number(new.attributes.get("temperature"))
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
        now = dt_util.now()
        for room_id, sub in self._hub.rooms.items():
            group = sub.data[CONF_CLIMATE]
            if new.entity_id == group:
                if to_manual:
                    self.set_override(room_id, value, now)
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
            planned = self._planned(group, now)
            if not planned:
                continue
            if any(abs(value - plan) < SAME_TEMPERATURE for plan in planned):
                # A switch point, or somebody went back to the plan.
                self.clear_override(room_id)
            elif new.entity_id != group and any(
                abs(value - plan) < SAME_TEMPERATURE
                for plan in self._planned(new.entity_id, now)
            ):
                # The panel follows a week program of its own.
                continue
            elif changed:
                self.set_override(room_id, value, now)

    def _planned(self, entity_id: str, now: datetime) -> list[float]:
        """Return the planned temperatures around now."""
        state = self.hass.states.get(entity_id)
        plan = state.attributes.get("schedule_data") if state else None
        return [
            temperature
            for at in (now - CLOCK_TOLERANCE, now, now + CLOCK_TOLERANCE)
            if (temperature := schedule.temperature_at(plan, at)) is not None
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
            if self.conditions(room_id).absence:
                room.pop("override", None)
            self._changed()

        override = self._override(room_id, now)
        if override:
            if override["until"]:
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
            if self.vacation:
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
            if self.vacation:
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
        return {"requests": requests, "override": override, "party": party}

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
        """Return if the vacation switch or calendar is on."""
        return self._hub.switch(SWITCH_VACATION) or self._calendar_on(
            CONF_VACATION_CALENDAR
        )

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
        conditions = self.conditions(room_id)
        start = dt_util.parse_datetime(override["start"])
        switch_at = dt_util.parse_datetime(override["switch_at"] or "")
        end = override_end(start, switch_at, conditions) if start else now
        if end is not None and end <= now:
            self.clear_override(room_id)
            return None
        return {
            "value": override["value"],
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

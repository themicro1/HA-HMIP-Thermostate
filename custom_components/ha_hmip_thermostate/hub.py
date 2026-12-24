"""Collects the states, runs the chain and publishes one snapshot."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict, replace
from datetime import datetime, timedelta
import logging
import math
import statistics
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.core import (
    Event,
    EventStateChangedData,
    HomeAssistant,
    State,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
    floor_registry as fr,
)
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.event import (
    TrackStates,
    async_track_state_change_event,
    async_track_state_change_filtered,
    async_track_time_change,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import (
    CONF_AREA,
    CONF_MORE_AREAS,
    CONF_AWAY_DELTA,
    CONF_BRIGHT_ABOVE,
    CONF_BRIGHTNESS,
    CONF_CLIMATE,
    CONF_CODE,
    CONF_CONTROL_THERMOSTAT,
    CONF_COOLING,
    CONF_COOLING_MODE,
    CONF_DARK_BELOW,
    CONF_DEW_MARGIN,
    CONF_GLAZING,
    CONF_GUEST_CALENDAR,
    CONF_GUEST_ROOM,
    CONF_HOLIDAY_CALENDARS,
    CONF_HEATING_TYPE,
    CONF_HUMIDITY_AGGREGATION,
    CONF_HUMIDITY_BELOW,
    CONF_HUMIDITY_FLOOR,
    CONF_HUMIDITY_LIMIT,
    CONF_HUMIDITY_SENSORS,
    CONF_MAX,
    CONF_MIN,
    CONF_MIN_RADIATION,
    CONF_MODE_ENTITY,
    CONF_OUTDOOR_DEW_POINT,
    CONF_OUTDOOR_TEMPERATURE,
    CONF_PANELS,
    CONF_PERSONS,
    CONF_ROOM_MODE_ENTITY,
    CONF_ROOM_PERSONS,
    CONF_SOLAR_RADIATION,
    CONF_SURPLUS_ENTITY,
    CONF_SURPLUS_MAX,
    CONF_TEMPERATURE_AGGREGATION,
    CONF_TEMPERATURE_SENSORS,
    CONF_VACATION_CALENDAR,
    CONF_VACATION_TEMPERATURE,
    CONF_WINDOWS,
    CONF_WORK_DELTA,
    CONF_WORK_ZONES,
    COOLING_ALONE,
    COOLING_FILL_DELTA,
    COOLING_PROFILE,
    DEFAULT_GLAZING,
    DOMAIN,
    GLAZING,
    MODE_COOLING,
    MODE_HEATING,
    OFFSET_MAX_SPREAD,
    SHADING_HOLD,
    SUBENTRY_ROOM,
    SWITCH_ABSENCE,
    SWITCH_ACTIVE,
    SWITCH_AUTOMATIC,
    SWITCH_COOLING,
    SWITCH_DEFAULTS,
    SWITCH_DISPLAY_ONLY,
    SWITCH_HIDE,
    SWITCH_HUMIDITY,
    SWITCH_OFFSET,
    SWITCH_PANEL_SYNC,
    SWITCH_VACATION,
    SWITCH_WATCHDOG,
    SWITCH_WRITE,
    WEATHER_DOMAIN,
)
from .core import climate_math, engine, profiles, schedule, shading
from .falmot import Falmot
from .hiding import Hider
from .holidays import Holidays
from .humidity import Humidity
from .modes import control_of
from .room_properties import RoomPropertiesLink
from .situation import Situation
from .values import is_usable, number, window_open
from .valves import room_valves, valve_sensors
from .watchdog import Watchdog
from .writer import Writer

_LOGGER = logging.getLogger(__name__)
OFFSET_WINDOW = timedelta(minutes=30)
# A mean over a few minutes after a restart is no basis for a suggestion.
OFFSET_MIN_SPAN = timedelta(minutes=25)

type HubConfigEntry = ConfigEntry[Hub]


def sensor_value(state: State | None, quantity: str) -> float | None:
    """Read temperature or humidity from a sensor or climate entity."""
    if state is None or not is_usable(state):
        return None
    if state.domain == "climate":
        return number(state.attributes.get(f"current_{quantity}"))
    return number(state.state)


def _known(values: Iterable[float | None]) -> list[float]:
    return [value for value in values if value is not None]


def _week(plan: Any) -> list[list[list[float]]]:
    return [
        [[b.start, b.end, b.temperature] for b in schedule.day_blocks(plan, day)]
        for day in range(7)
    ]


class Hub(DataUpdateCoordinator[dict[str, Any]]):
    """Central object of the config entry."""

    config_entry: HubConfigEntry

    def __init__(self, hass: HomeAssistant, entry: HubConfigEntry) -> None:
        """Initialize."""
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=None
        )
        self.rooms: dict[str, ConfigSubentry] = {
            key: sub
            for key, sub in entry.subentries.items()
            if sub.subentry_type == SUBENTRY_ROOM
        }
        self._store: Store[dict[str, bool]] = Store(hass, 1, f"{DOMAIN}.switches")
        self._switches: dict[str, bool] = {}
        self.situation = Situation(hass, self)
        self.writer = Writer(hass, self)
        self.watchdog = Watchdog(hass, self)
        self.humidity = Humidity(hass, self)
        self.hider = Hider(hass, self)
        # Days that run the program of a Sunday
        self.holidays = Holidays(hass, self)
        # Heating or cooling of the floor heating actuators
        self.falmot = Falmot(hass, self._on_falmot)
        # Windows from Room Properties, if it is set up
        self.room_properties = RoomPropertiesLink(hass, self)
        self._falmot_tracker: Callable[[], None] | None = None
        # The normal plan P1 of every room, also while another profile is active
        self._p1_store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.p1")
        self._p1: dict[str, Any] = {}
        self._fetching: set[str] = set()
        # The cooling program P4 of every room
        self._p4: dict[str, Any] = {}
        self._fetching_p4: set[str] = set()
        # Shown blind recommendation per window: shown, since, (pending, since)
        self._shades: dict[str, tuple[Any, datetime, Any]] = {}
        self._surplus: dict[str, Any] = {"active": False, "stage": 0}
        self._offset_samples: dict[str, deque[tuple[datetime, float]]] = {
            key: deque() for key in self.rooms
        }
        self._refresh = Debouncer(
            hass, _LOGGER, cooldown=1, immediate=False, function=self.recalculate
        )

    # --- Switches -----------------------------------------------------------

    @staticmethod
    def _switch_id(key: str, room_id: str | None) -> str:
        return f"{room_id or 'global'}:{key}"

    def switch(self, key: str, room_id: str | None = None) -> bool:
        """Return the position of a switch."""
        return self._switches.get(self._switch_id(key, room_id), SWITCH_DEFAULTS[key])

    async def async_set_switch(self, key: str, room_id: str | None, on: bool) -> None:
        """Change and store a switch."""
        self._switches[self._switch_id(key, room_id)] = on
        await self._store.async_save(self._switches)
        if key == SWITCH_HIDE:
            await self.hider.async_apply(on)
        self.recalculate()

    # --- Life cycle ---------------------------------------------------------

    async def async_start(self) -> None:
        """Load the switches and start listening."""
        self._switches = await self._store.async_load() or {}
        await self.situation.async_load()
        await self.situation.async_load_users()
        await self.writer.async_load()
        await self.humidity.async_load()
        await self.holidays.async_load()
        self._p1 = await self._p1_store.async_load() or {}
        await self.room_properties.async_load()
        entry = self.config_entry
        entry.async_on_unload(self.room_properties.async_start(entry))
        if entities := self._watched_entities():
            entry.async_on_unload(
                async_track_state_change_event(self.hass, entities, self._on_state)
            )
        if not entry.options.get(CONF_OUTDOOR_DEW_POINT):
            # The dew point outside comes from any weather entity, which may
            # also appear only after the start.
            tracker = async_track_state_change_filtered(
                self.hass, TrackStates(False, set(), {WEATHER_DOMAIN}), self._on_state
            )
            entry.async_on_unload(tracker.async_remove)
        # Switch points of the schedules are always on full minutes.
        entry.async_on_unload(
            async_track_time_change(self.hass, self._on_minute, second=1)
        )
        entry.async_on_unload(self._refresh.async_shutdown)
        entry.async_on_unload(self.writer.async_start())
        entry.async_on_unload(self.watchdog.async_start())
        self.recalculate()
        entry.async_on_unload(async_at_started(self.hass, self._on_started))

    @callback
    def _on_started(self, _hass: HomeAssistant) -> None:
        # The links of the actuators are known only once everything runs.
        self.config_entry.async_on_unload(self.falmot.async_start())
        self.config_entry.async_on_unload(self._stop_falmot_tracker)
        # The thermostats of the groups are known only once everything runs.
        self.config_entry.async_create_background_task(
            self.hass,
            self.hider.async_apply(self.switch(SWITCH_HIDE)),
            "hide thermostats",
        )
        # The calendars may load after us.
        self._refresh_holidays()
        self.recalculate()

    @callback
    def _refresh_holidays(self) -> None:
        if self.holidays.calendars:
            self.config_entry.async_create_background_task(
                self.hass, self.holidays.async_refresh(), "read holidays"
            )

    @callback
    def _stop_falmot_tracker(self) -> None:
        if self._falmot_tracker is not None:
            self._falmot_tracker()
            self._falmot_tracker = None

    @callback
    def _on_falmot(self) -> None:
        """Follow the modes of the actuators found."""
        self._stop_falmot_tracker()
        # The actuators and the window contacts linked in the CCU
        entities = {*self.falmot.entities, *self.falmot.valve_entities}
        for sub in self.rooms.values():
            thermostats = self._thermostats(sub.data)
            entities.update(self.falmot.contacts(thermostats))
            # Tells which thermostat of a group was turned
            entities.update(thermostats)
        if entities := sorted(entities - set(self._watched_entities())):
            self._falmot_tracker = async_track_state_change_event(
                self.hass, entities, self._on_state
            )
        self.recalculate()

    @callback
    def _on_state(self, event: Event[EventStateChangedData]) -> None:
        self.situation.on_state(event)
        if event.data["entity_id"] in self.holidays.calendars:
            self._refresh_holidays()
        self._refresh.async_schedule_call()

    @callback
    def _on_minute(self, now: datetime) -> None:
        if now.minute == 0:
            self._refresh_holidays()
        for room_id, sub in self.rooms.items():
            self._sample_offset(room_id, sub.data, now)
            if now.minute == 0:
                self._refresh_programs(room_id, sub.data)
            if (offset := self._offset(room_id, sub.data)) is not None:
                self.config_entry.async_create_background_task(
                    self.hass,
                    self.humidity.async_write_offset(room_id, sub.data, offset),
                    "write offset",
                )
        self.recalculate()
        # The steps of the raise change only once a minute.
        if self.data:
            stage = self.situation.stage
            self._surplus = self.situation.advance(self.data["rooms"])
            if self.situation.stage != stage:
                self.recalculate()

    def _watched_entities(self) -> list[str]:
        options = self.config_entry.options
        found: set[str] = {
            *options.get(CONF_PERSONS, []),
            *options.get(CONF_WORK_ZONES, []),
            *options.get(CONF_HOLIDAY_CALENDARS, []),
        }
        if outdoor := options.get(CONF_OUTDOOR_DEW_POINT):
            found.add(outdoor)
        for key in (
            CONF_MODE_ENTITY,
            CONF_SURPLUS_ENTITY,
            CONF_VACATION_CALENDAR,
            CONF_GUEST_CALENDAR,
        ):
            if options.get(key):
                found.add(options[key])
        for sub in self.rooms.values():
            data = sub.data
            found.add(data[CONF_CLIMATE])
            for key in (
                CONF_PANELS,
                CONF_TEMPERATURE_SENSORS,
                CONF_HUMIDITY_SENSORS,
                CONF_ROOM_PERSONS,
                CONF_WINDOWS,
            ):
                found.update(data.get(key, []))
            if data.get(CONF_CONTROL_THERMOSTAT):
                found.add(data[CONF_CONTROL_THERMOSTAT])
            if data.get(CONF_ROOM_MODE_ENTITY):
                found.add(data[CONF_ROOM_MODE_ENTITY])
            found.update(valve_sensors(self.hass, self._thermostats(data)))
        return sorted(found)

    # --- Calculation --------------------------------------------------------

    @callback
    def recalculate(self) -> None:
        """Calculate everything and inform the listeners."""
        now = dt_util.now()
        options = self.config_entry.options
        rooms = {
            room_id: self._room(room_id, sub, now)
            for room_id, sub in self.rooms.items()
        }
        self._surplus["stage"] = self.situation.stage
        self.async_set_updated_data(
            {
                "time": now.isoformat(),
                "mode": self.mode,
                "active": self.switch(SWITCH_ACTIVE),
                "display_only": self.switch(SWITCH_DISPLAY_ONLY),
                "vacation": self.situation.vacation,
                "vacation_switch": self.switch(SWITCH_VACATION),
                "watchdog": self.switch(SWITCH_WATCHDOG),
                "externals": [
                    {"key": key, "state": self._state_text(options[conf])}
                    for key, conf in (
                        ("mode", CONF_MODE_ENTITY),
                        ("surplus", CONF_SURPLUS_ENTITY),
                    )
                    if options.get(conf)
                ],
                "persons": [self._person(e) for e in options.get(CONF_PERSONS, [])],
                "rooms": rooms,
                "surplus": dict(self._surplus),
                "heat_pump_raise": any(
                    step["key"] == engine.SURPLUS
                    and step["state"] == "active"
                    and (value := room["temperature"]["result"]) is not None
                    and room["target"] is not None
                    and (
                        value > room["target"] + 0.1
                        if room["cooling"]
                        else value < room["target"] - 0.1
                    )
                    for room in rooms.values()
                    for step in room["steps"]
                ),
                "holidays": self.holidays.upcoming(now),
                "calendars": {
                    key: self._state_text(options[conf])
                    for key, conf in (
                        ("vacation", CONF_VACATION_CALENDAR),
                        ("guests", CONF_GUEST_CALENDAR),
                    )
                    if options.get(conf)
                },
            }
        )

    @property
    def mode(self) -> str:
        """Return heating or cooling as decided by the external entity."""
        return self._mode_of(self.config_entry.options.get(CONF_MODE_ENTITY))

    def _mode_of(self, entity_id: str | None) -> str:
        text = self._state_text(entity_id)
        if text is not None and text.casefold() in ("cooling", "cool", "kühlen", "on"):
            return MODE_COOLING
        return MODE_HEATING

    def _thermostats(self, data: Mapping[str, Any]) -> list[str]:
        """Return the thermostats of a room, the group's members included."""
        from .config_flow import find_members  # noqa: PLC0415, the flow imports us

        found = [
            data.get(CONF_CONTROL_THERMOSTAT),
            *data.get(CONF_PANELS, []),
            *(
                e
                for e in data.get(CONF_TEMPERATURE_SENSORS, [])
                if e.startswith("climate.")
            ),
            data[CONF_CLIMATE],
            *find_members(self.hass, data[CONF_CLIMATE]),
        ]
        return [e for e in dict.fromkeys(found) if e]

    def members(self, group: str) -> list[str]:
        """Return the thermostats in a heating group."""
        from .config_flow import find_members  # noqa: PLC0415, the flow imports us

        return find_members(self.hass, group)

    def room_mode(self, room_id: str) -> tuple[str, str, str | None]:
        """Return heating or cooling of a room, where it comes from and the entity.

        Off: never cooling. An actuator linked to the thermostats of the room
        decides for it. Without one the room follows the global entity, or
        its own one if it cools alone.
        """
        room = self.rooms.get(room_id)
        data = room.data if room else {}
        if not data.get(CONF_COOLING, True):
            return MODE_HEATING, "off", None
        if room and (falmot := self.falmot.of(self._thermostats(data))):
            return self._mode_of(falmot), "falmot", falmot
        if data.get(CONF_COOLING_MODE) == COOLING_ALONE:
            own = data.get(CONF_ROOM_MODE_ENTITY)
            return self._mode_of(own), "alone", own
        entity = self.config_entry.options.get(CONF_MODE_ENTITY)
        return self.mode, "global", entity

    def _state_text(self, entity_id: str | None) -> str | None:
        state = self.hass.states.get(entity_id) if entity_id else None
        return state.state if state is not None and is_usable(state) else None

    def _name(self, entity_id: str) -> str:
        state = self.hass.states.get(entity_id)
        return state.name if state else entity_id

    def _person(self, entity_id: str) -> dict[str, Any]:
        return {
            "entity_id": entity_id,
            "name": self._name(entity_id),
            # "home", "not_home", a zone name or None for unknown
            "state": self._state_text(entity_id),
        }

    def _floor(self, data: Mapping[str, Any]) -> dict[str, Any] | None:
        area = room_area(self.hass, data)
        if area is None or area.floor_id is None:
            return None
        floor = fr.async_get(self.hass).async_get_floor(area.floor_id)
        return {"name": floor.name, "level": floor.level} if floor else None

    def _areas(self, data: Mapping[str, Any]) -> list[str]:
        """Return all areas of a room, an open plan room has several."""
        own = room_area(self.hass, data)
        areas = [own.id if own else None, *data.get(CONF_MORE_AREAS, [])]
        for entity_id in (
            data[CONF_CLIMATE],
            data.get(CONF_CONTROL_THERMOSTAT),
            *data.get(CONF_PANELS, []),
        ):
            areas.append(area_of(self.hass, entity_id) if entity_id else None)
        return list(dict.fromkeys(a for a in areas if a))

    def _profiles(
        self,
        data: Mapping[str, Any],
        plan: Any,
        low: float | None,
        high: float | None,
    ) -> list[dict[str, Any]]:
        """Return the profiles made from the normal plan."""
        found = []
        for name, key in (("P2", CONF_WORK_DELTA), ("P3", CONF_AWAY_DELTA)):
            delta = self.situation.value(key, data)
            week = profiles.shifted(plan, delta, low, high)
            if week is None or delta == 0:
                continue
            found.append(
                {
                    "profile": name,
                    "kind": "work" if key == CONF_WORK_DELTA else "away",
                    "delta": delta,
                    "week": _week(week),
                    "schedule": week,
                }
            )
        return found

    def _normal_plan(
        self, room_id: str, data: Mapping[str, Any], attributes: Mapping[str, Any]
    ) -> Any:
        """Return P1, also while another profile is active."""
        plan = attributes.get("schedule_data")
        if attributes.get("current_schedule_profile", "P1") == "P1":
            if plan and self._p1.get(room_id) != plan:
                self._p1[room_id] = plan
                self._p1_store.async_delay_save(lambda: self._p1, 1)
            return plan
        if room_id not in self._p1 and room_id not in self._fetching:
            self._fetching.add(room_id)
            self.config_entry.async_create_background_task(
                self.hass, self._fetch_p1(room_id, data[CONF_CLIMATE]), "fetch P1"
            )
        return self._p1.get(room_id)

    async def _fetch_p1(self, room_id: str, entity_id: str) -> None:
        entity = er.async_get(self.hass).async_get(entity_id)
        if entity is None or entity.device_id is None:
            return
        try:
            plan = await self.hass.services.async_call(
                "homematicip_local",
                "get_schedule_profile",
                {"device_id": entity.device_id, "profile": "P1"},
                blocking=True,
                return_response=True,
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not read P1 of %s: %s", entity_id, err)
            return
        finally:
            self._fetching.discard(room_id)
        if plan:
            self._p1[room_id] = dict(plan)
            self._p1_store.async_delay_save(lambda: self._p1, 1)
            self.recalculate()

    @callback
    def _refresh_programs(self, room_id: str, data: Mapping[str, Any]) -> None:
        """Read P1 and P4 again every hour if they are not the active profile.

        The user may change them in the CCU at any time.
        """
        state = self.hass.states.get(data[CONF_CLIMATE])
        active = state.attributes.get("current_schedule_profile") if state else None
        if state is None or not is_usable(state):
            return
        if active != "P1" and room_id not in self._fetching:
            self._fetching.add(room_id)
            self.config_entry.async_create_background_task(
                self.hass, self._fetch_p1(room_id, data[CONF_CLIMATE]), "fetch P1"
            )
        if active != COOLING_PROFILE and room_id not in self._fetching_p4:
            self._fetching_p4.add(room_id)
            self.config_entry.async_create_background_task(
                self.hass, self.async_fetch_p4(room_id), "fetch P4"
            )

    def _cooling_plan(
        self, room_id: str, data: Mapping[str, Any], attributes: Mapping[str, Any]
    ) -> Any:
        """Return P4, read once and whenever it is the active profile."""
        if attributes.get("current_schedule_profile") == COOLING_PROFILE:
            plan = attributes.get("schedule_data")
            if plan:
                self._p4[room_id] = plan
        elif room_id not in self._p4 and room_id not in self._fetching_p4:
            self._fetching_p4.add(room_id)
            self.config_entry.async_create_background_task(
                self.hass, self.async_fetch_p4(room_id), "fetch P4"
            )
        return self._p4.get(room_id)

    async def async_fetch_p4(self, room_id: str) -> None:
        """Read the cooling program of a room from the CCU."""
        entity_id = self.rooms[room_id].data[CONF_CLIMATE]
        entity = er.async_get(self.hass).async_get(entity_id)
        try:
            if entity is None or entity.device_id is None:
                return
            plan = await self.hass.services.async_call(
                "homematicip_local",
                "get_schedule_profile",
                {"device_id": entity.device_id, "profile": COOLING_PROFILE},
                blocking=True,
                return_response=True,
            )
        except HomeAssistantError as err:
            _LOGGER.debug("Could not read P4 of %s: %s", entity_id, err)
            plan = None
        finally:
            self._fetching_p4.discard(room_id)
        self._p4[room_id] = dict(plan or {})
        self.recalculate()

    async def async_fill_cooling(
        self, room_id: str, delta: float = COOLING_FILL_DELTA
    ) -> None:
        """Fill P4 of a room from P1 plus a difference (2 K by default)."""
        sub = self.rooms[room_id]
        p1 = self._p1.get(room_id)
        state = self.hass.states.get(sub.data[CONF_CLIMATE])
        high = number(state.attributes.get("max_temp")) if state else None
        low = number(state.attributes.get("min_temp")) if state else None
        week = profiles.shifted(p1, delta, low, high)
        if week is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="no_plan",
                translation_placeholders={"room": sub.title},
            )
        await self.async_write_program(room_id, COOLING_PROFILE, week)

    async def async_write_program(
        self, room_id: str, profile: str, week: dict[str, Any]
    ) -> None:
        """Write a week program to the group and the panels of a room.

        Only on request of the user: P1 and P4 belong to the user, the
        integration itself writes only P2 and P3 and copies to the panels.
        """
        sub = self.rooms[room_id]
        registry = er.async_get(self.hass)
        for entity_id in (sub.data[CONF_CLIMATE], *sub.data.get(CONF_PANELS, [])):
            entity = registry.async_get(entity_id)
            # Only Homematic IP thermostats have week programs.
            if (
                entity is None
                or entity.device_id is None
                or entity.platform != "homematicip_local"
            ):
                continue
            await self.hass.services.async_call(
                "homematicip_local",
                "set_schedule_profile",
                {
                    "device_id": entity.device_id,
                    "profile": profile,
                    "simple_profile_data": week,
                },
                blocking=True,
            )
        if profile == COOLING_PROFILE:
            self._p4[room_id] = week
        elif profile == "P1":
            self._p1[room_id] = week
            self._p1_store.async_delay_save(lambda: self._p1, 1)
        self.recalculate()

    def _sensors(self, data: Mapping[str, Any], quantity: str) -> dict[str, Any]:
        conf, conf_how = (
            (CONF_TEMPERATURE_SENSORS, CONF_TEMPERATURE_AGGREGATION)
            if quantity == "temperature"
            else (CONF_HUMIDITY_SENSORS, CONF_HUMIDITY_AGGREGATION)
        )
        values = {
            e: sensor_value(self.hass.states.get(e), quantity)
            for e in data.get(conf) or [data[CONF_CLIMATE]]
        }
        how = data.get(conf_how, climate_math.MEAN)
        return {
            "aggregation": how,
            "result": climate_math.aggregate(values.values(), how),
            "items": [
                {"entity_id": e, "name": self._name(e), "value": v}
                for e, v in values.items()
            ],
        }

    def _sample_offset(
        self, room_id: str, data: Mapping[str, Any], now: datetime
    ) -> None:
        control = data.get(CONF_CONTROL_THERMOSTAT)
        if not control:
            return
        samples = self._offset_samples[room_id]
        room = self._sensors(data, "temperature")["result"]
        measured = sensor_value(self.hass.states.get(control), "temperature")
        if room is not None and measured is not None:
            samples.append((now, room - measured))
        while samples and now - samples[0][0] > OFFSET_WINDOW:
            samples.popleft()

    def _offset(self, room_id: str, data: Mapping[str, Any]) -> dict[str, Any] | None:
        control = data.get(CONF_CONTROL_THERMOSTAT)
        samples = self._offset_samples[room_id]
        if not control or not samples:
            return None
        state = self.hass.states.get(control)
        current = number(state.attributes.get("temperature_offset")) if state else None
        if current is None or samples[-1][0] - samples[0][0] < OFFSET_MIN_SPAN:
            return None
        # The median ignores short outliers like cooking or sun.
        differences = sorted(d for _, d in samples)
        difference = statistics.median(differences)
        suggestion = climate_math.suggest_offset(current, difference)
        return {
            "thermostat": self._name(control),
            "current": suggestion.current,
            "suggested": suggestion.suggested,
            "difference": round(suggestion.difference, 2),
            "limit_reached": suggestion.limit_reached,
            "stable": differences[-1] - differences[0] <= OFFSET_MAX_SPREAD,
        }

    def _humidity_floor(
        self,
        room_id: str,
        data: Mapping[str, Any],
        humidity: Mapping[str, Any],
        temperature: Mapping[str, Any],
    ) -> engine.Request | None:
        """Damp rooms stay at least this warm while heating.

        Only in cool rooms and only if the air outside is drier, otherwise
        heating does not help against the humidity.
        """
        value = humidity["result"]
        room = temperature["result"]
        limit = self.situation.value(CONF_HUMIDITY_LIMIT, data)
        if (
            self.room_mode(room_id)[0] != MODE_HEATING
            or value is None
            or value <= limit
            or room is None
            or room >= self.situation.value(CONF_HUMIDITY_BELOW, data)
            or not self.outdoor_drier(data)
            or not self.switch(SWITCH_HUMIDITY, room_id)
        ):
            return None
        return engine.Request(
            self.situation.value(CONF_HUMIDITY_FLOOR, data),
            reason="humidity",
            params={"humidity": round(value), "limit": limit},
        )

    def outdoor_dew_point_entity(self) -> str | None:
        """Return the entity for the dew point outside.

        Without a choice under Konfigurieren the first weather entity that
        provides a dew point (or temperature and humidity) is used, e.g. the
        Met.no weather entity every Home Assistant has.
        """
        if entity_id := self.config_entry.options.get(CONF_OUTDOOR_DEW_POINT):
            return entity_id
        states = sorted(
            self.hass.states.async_all(WEATHER_DOMAIN), key=lambda s: s.entity_id
        )
        # A dew point from the weather service first, then calculated ones
        for state in states:
            if number(state.attributes.get("dew_point")) is not None:
                return state.entity_id
        for state in states:
            if climate_math.weather_dew_point(state.attributes) is not None:
                return state.entity_id
        return None

    def _shading(
        self,
        room_id: str,
        data: Mapping[str, Any],
        cooling: bool,
        room: float | None,
        target: float | None,
    ) -> dict[str, Any] | None:
        """Recommend what the blinds of a room should do."""
        windows, _source = self.room_properties.windows(room_id, data)
        if not windows:
            return None
        sun = self.hass.states.get("sun.sun")
        options = self.config_entry.options
        radiation_id = options.get(CONF_SOLAR_RADIATION)
        radiation_state = self.hass.states.get(radiation_id) if radiation_id else None
        radiation = number(radiation_state.state) if radiation_state else None
        brightness_id = options.get(CONF_BRIGHTNESS)
        brightness_state = (
            self.hass.states.get(brightness_id) if brightness_id else None
        )
        brightness = number(brightness_state.state) if brightness_state else radiation
        clouds = self.cloud_coverage()
        outdoor = self.outdoor_temperature()
        now = dt_util.utcnow()
        results: list[shading.Recommendation] = []
        items: list[dict[str, Any]] = []
        for index, window in enumerate(windows):
            key = f"{room_id}:{index}"
            shown = self._shades.get(key)
            glazing = window.glazing or options.get(CONF_GLAZING)
            u_value, g_value = GLAZING.get(glazing or "", GLAZING[DEFAULT_GLAZING])
            if window.u_value is not None and window.g_value is not None:
                # Own values from Room Properties
                u_value, g_value = window.u_value, window.g_value
            found = shading.recommend(
                [window],
                number(sun.attributes.get("elevation")) if sun else None,
                number(sun.attributes.get("azimuth")) if sun else None,
                cooling=cooling,
                room=room,
                target=target,
                radiation=radiation,
                min_radiation=self.situation.value(CONF_MIN_RADIATION, data),
                outdoor=outdoor,
                u_value=u_value,
                g_value=g_value,
                clouds=clouds,
                brightness=brightness,
                dark_below=self.situation.value(CONF_DARK_BELOW, data),
                bright_above=self.situation.value(CONF_BRIGHT_ABOVE, data),
                previous=shown[0] if shown else None,
            )
            if found is None:
                return None
            # A new state must last a while before it is shown.
            if shown is None or found.state == shown[0].state:
                shown = (found, now, None)
            elif shown[2] is None or shown[2][0].state != found.state:
                shown = (shown[0], shown[1], (found, now))
            elif now - shown[2][1] >= SHADING_HOLD:
                shown = (found, now, None)
            else:
                shown = (
                    replace(shown[0], gain=found.gain, loss=found.loss),
                    shown[1],
                    shown[2],
                )
            self._shades[key] = shown
            result = shown[0]
            results.append(result)
            items.append(
                {
                    "window": index + 1,
                    "azimuth": window.azimuth,
                    "tilt": window.tilt,
                    "name": window.name,
                    "glazing": glazing or DEFAULT_GLAZING,
                    "state": result.state,
                    "reason": result.reason,
                    "sunny": bool(result.sunny_windows),
                    "gain": result.gain,
                    "loss": result.loss,
                    "pending": shown[2][0].state if shown[2] else None,
                }
            )
        room_result = shading.combine(results)
        if room_result is None:
            return None
        return {
            "state": room_result.state,
            "reason": room_result.reason,
            "sunny_windows": [i["window"] - 1 for i in items if i["sunny"]],
            "gain": round(
                sum(i["gain"] for i in items if i["gain"] is not None) / len(items)
            )
            if any(i["gain"] is not None for i in items)
            else None,
            "loss": round(
                sum(i["loss"] for i in items if i["loss"] is not None) / len(items)
            )
            if any(i["loss"] is not None for i in items)
            else None,
            "clouds": clouds,
            "windows": items,
        }

    def cloud_coverage(self) -> float | None:
        """Return the cloud cover in % from the first weather entity having it."""
        for state in sorted(
            self.hass.states.async_all(WEATHER_DOMAIN), key=lambda s: s.entity_id
        ):
            if (value := number(state.attributes.get("cloud_coverage"))) is not None:
                return value
        return None

    def outdoor_temperature(self) -> float | None:
        """Return the temperature outside from a sensor or a weather entity.

        Without a choice the first weather entity is used, e.g. Met.no.
        """
        entity_id = self.config_entry.options.get(CONF_OUTDOOR_TEMPERATURE)
        if entity_id:
            state = self.hass.states.get(entity_id)
        else:
            state = next(
                iter(
                    sorted(
                        self.hass.states.async_all(WEATHER_DOMAIN),
                        key=lambda s: s.entity_id,
                    )
                ),
                None,
            )
        if not is_usable(state):
            return None
        if state.domain != WEATHER_DOMAIN:
            return number(state.state)
        value = number(state.attributes.get("temperature"))
        if value is not None and str(
            state.attributes.get("temperature_unit", "")
        ).endswith("F"):
            value = (value - 32) * 5 / 9
        return value

    def outdoor_dew_point(self) -> float | None:
        """Return the dew point outside from a sensor or a weather entity."""
        entity_id = self.outdoor_dew_point_entity()
        state = self.hass.states.get(entity_id) if entity_id else None
        if not is_usable(state):
            return None
        if state.domain == WEATHER_DOMAIN:
            return climate_math.weather_dew_point(state.attributes)
        return number(state.state)

    def outdoor_drier(self, data: Mapping[str, Any]) -> bool:
        """Return if the dew point outside is below the one of the room."""
        outdoor = self.outdoor_dew_point()
        room = self.room_dew_point(data)
        return outdoor is not None and room is not None and outdoor < room

    def name_of(self, entity_id: str) -> str:
        """Return the friendly name of an entity."""
        return self._name(entity_id)

    def room_humidity(self, data: Mapping[str, Any]) -> float | None:
        """Return the humidity of a room."""
        return self._sensors(data, "humidity")["result"]

    def room_dew_point(self, data: Mapping[str, Any]) -> float | None:
        """Return the worst dew point of a room."""
        dew = self._dew_point(
            self._sensors(data, "temperature"), self._sensors(data, "humidity")
        )
        return dew["value"] if dew else None

    def _dew_point(
        self, temperature: dict[str, Any], humidity: dict[str, Any]
    ) -> dict[str, Any] | None:
        names = {
            i["entity_id"]: i["name"]
            for i in (*temperature["items"], *humidity["items"])
        }
        dew = climate_math.worst_dew_point(
            {i["entity_id"]: i["value"] for i in temperature["items"]},
            {i["entity_id"]: i["value"] for i in humidity["items"]},
        )
        if dew is None:
            return None
        absolute = dew.absolute_humidity
        return {
            "value": round(dew.value, 1),
            "temperature_source": names[dew.temperature_source],
            "humidity_source": names[dew.humidity_source],
            "absolute_humidity": None if absolute is None else round(absolute, 1),
        }

    @staticmethod
    def _felt(temperature: float | None, humidity: float | None) -> float | None:
        if temperature is None or humidity is None:
            return None
        felt = climate_math.felt_temperature(temperature, humidity)
        return None if felt is None else round(felt, 1)

    def _room(self, room_id: str, sub: ConfigSubentry, now: datetime) -> dict[str, Any]:
        data = sub.data
        state = self.hass.states.get(data[CONF_CLIMATE])
        usable = is_usable(state)
        attributes: Mapping[str, Any] = state.attributes if state else {}
        plan_data = self._normal_plan(room_id, data, attributes) if usable else None
        mode, mode_source, mode_entity = self.room_mode(room_id)
        cooling_mode = mode == MODE_COOLING
        cooling = cooling_mode and self.switch(SWITCH_COOLING, room_id)
        p4 = self._cooling_plan(room_id, data, attributes) if usable else None
        normal_plan = plan_data
        if cooling:
            plan_data = p4
        temperature = self._sensors(data, "temperature")
        humidity = self._sensors(data, "humidity")
        dew = self._dew_point(temperature, humidity)
        days = self.holidays.weekdays(data, now)
        holiday = self.holidays.today(data, now)

        low = max(
            _known((number(attributes.get("min_temp")), data.get(CONF_MIN))),
            default=None,
        )
        high = min(
            _known((number(attributes.get("max_temp")), data.get(CONF_MAX))),
            default=None,
        )
        if cooling and dew is not None:
            # Never cool below the dew point plus a margin.
            floor = (
                math.ceil(
                    (dew["value"] + self.situation.value(CONF_DEW_MARGIN, data)) * 2
                )
                / 2
            )
            low = floor if low is None else max(low, floor)
        plan = schedule.temperature_at(plan_data, now, days) if usable else None
        if cooling_mode and not cooling:
            plan = None
        point = schedule.next_switch_point(plan_data, now, days) if usable else None
        situation = self.situation.update(room_id, now, mode == MODE_HEATING, cooling)
        result, automatic = (
            engine.calculate(
                plan,
                situation[requests],
                minimum=low,
                maximum=high,
                step=number(attributes.get("target_temp_step")) or 0.5,
                floor=self._humidity_floor(room_id, data, humidity, temperature),
            )
            for requests in ("requests", "automatic")
        )
        device_target = number(attributes.get("temperature")) if usable else None
        hvac = state.state if state is not None and usable else None
        control = data.get(CONF_CONTROL_THERMOSTAT)
        thermostats = self._thermostats(data)

        params: dict[str, Any] = {}
        if hvac is None:
            reason = "no_data"
        elif hvac == "off":
            reason = "off"
        elif cooling_mode and not cooling:
            reason = "cooling_off"
        elif plan is None:
            reason = "plan_missing"
        elif damp := next(
            (
                step
                for step in result.steps
                if step.state == "active" and step.key == engine.HUMIDITY
            ),
            None,
        ):
            # The floor has the last word.
            reason = damp.reason
            params = dict(damp.params)
        elif decided := next(
            (
                step
                for step in result.steps
                if step.state == "active" and step.key in engine.DEFAULT_ORDER
            ),
            None,
        ):
            reason = decided.reason
            params = dict(decided.params)
            # The energy management may still add on top, e.g. while away.
            if surplus := next(
                (
                    step
                    for step in result.steps
                    if step.state == "active" and step.key == engine.SURPLUS
                ),
                None,
            ):
                params["surplus"] = {
                    "value": surplus.params.get("value"),
                    "stage": surplus.params.get("stage"),
                }
        elif surplus := next(
            (
                step
                for step in result.steps
                if step.state == "active" and step.key == engine.SURPLUS
            ),
            None,
        ):
            reason = surplus.reason
            params = dict(surplus.params)
        elif hvac != "auto" and device_target is not None:
            # HmIP reports manual mode as heat (or cool).
            reason = "manual"
        elif holiday:
            reason = f"plan_holiday_{holiday['like']}"
            params = {"holiday": holiday["name"], "holiday_key": holiday["key"]}
        else:
            reason = "plan"

        return {
            "id": room_id,
            "name": sub.title,
            "code": data.get(CONF_CODE) or "",
            "floor": self._floor(data),
            "areas": self._areas(data),
            "climate": data[CONF_CLIMATE],
            "climate_name": self._name(data[CONF_CLIMATE]),
            "control_thermostat": self._name(control) if control else None,
            "control_entity": control,
            "heating_type": self.room_properties.heating_type(data)
            or data.get(CONF_HEATING_TYPE),
            "available": usable,
            "hvac_mode": hvac,
            "automatic": self.switch(SWITCH_AUTOMATIC, room_id),
            "absence": self.switch(SWITCH_ABSENCE, room_id),
            "panel_sync": self.switch(SWITCH_PANEL_SYNC, room_id),
            "target": result.target,
            "device_target": device_target,
            "reason": reason,
            "reason_params": params,
            "steps": [step.as_dict() for step in result.steps],
            "plan": plan,
            # The target without anything set by hand
            "automatic_target": automatic.target,
            "control": control_of(situation, hvac, mode),
            "vacation": {
                **situation["vacation"],
                "temperature": self.situation.value(CONF_VACATION_TEMPERATURE, data),
            },
            "log": self.situation.log(room_id),
            "profile": "P1",
            "active_profile": attributes.get("current_schedule_profile"),
            "write": self.switch(SWITCH_WRITE, room_id),
            "writing": self.writer.allowed(room_id),
            "humidity_advice": self.humidity.advice(room_id, data),
            "shading": self._shading(
                room_id, data, cooling_mode, temperature["result"], result.target
            ),
            "humidity_switch": self.switch(SWITCH_HUMIDITY, room_id),
            "offset_switch": self.switch(SWITCH_OFFSET, room_id),
            "p1": p1 if schedule.day_blocks(p1 := self._p1.get(room_id), 0) else None,
            "p4": p4 if schedule.day_blocks(p4, 0) else None,
            "cooling": cooling,
            "mode": mode,
            "mode_source": mode_source,
            "mode_entity": mode_entity,
            "cooling_switch": self.switch(SWITCH_COOLING, room_id),
            "next_switch": (
                {"at": point.at.isoformat(), "temperature": point.temperature}
                if point
                else None
            ),
            "week": _week(plan_data),
            "holiday": holiday,
            "limits": {"min": low, "max": high},
            "override": situation["override"],
            "party": situation["party"],
            "raise_mode": self.situation.raise_mode(room_id),
            "raise_max": data.get(CONF_SURPLUS_MAX),
            "guest_room": bool(data.get(CONF_GUEST_ROOM)),
            "guests": self.situation.guests_present(data),
            "conditions": asdict(self.situation.conditions(room_id)),
            "profiles": self._profiles(
                data, normal_plan if usable else None, low, high
            ),
            "windows": [
                {
                    "entity_id": e,
                    "name": self._name(e),
                    "state": (
                        ("on" if window_open(state) else "off")
                        if is_usable(state := self.hass.states.get(e))
                        else None
                    ),
                }
                for e in self.situation._contacts(data)  # noqa: SLF001
            ],
            "temperature": temperature,
            "humidity": humidity,
            "dew_point": dew,
            "felt": self._felt(temperature["result"], humidity["result"]),
            "valves": room_valves(
                self.hass, thermostats, self.falmot.valves(thermostats)
            ),
            "offset": self._offset(room_id, data),
            "persons": [self._person(e) for e in self.situation.persons(data)],
            "panels": [
                {
                    "entity_id": e,
                    "name": self._name(e),
                    "target": (
                        number(panel.attributes.get("temperature"))
                        if (panel := self.hass.states.get(e))
                        else None
                    ),
                }
                for e in data.get(CONF_PANELS, [])
            ],
        }


def room_area(hass: HomeAssistant, data: Mapping[str, Any]) -> ar.AreaEntry | None:
    """Return the area of a room: the chosen one or that of its thermostat."""
    area_id = data.get(CONF_AREA) or area_of(hass, data[CONF_CLIMATE])
    return ar.async_get(hass).async_get_area(area_id) if area_id else None


def area_of(hass: HomeAssistant, entity_id: str) -> str | None:
    """Return the area of an entity or its device."""
    entity = er.async_get(hass).async_get(entity_id)
    if entity is None:
        return None
    if entity.area_id:
        return entity.area_id
    device = (
        dr.async_get(hass).async_get(entity.device_id) if entity.device_id else None
    )
    return device.area_id if device else None

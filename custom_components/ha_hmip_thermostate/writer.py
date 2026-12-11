"""Writes what the chain decided to the thermostats.

Plannable states run as week programs in the CCU: P1 is the normal plan,
P2 work/school and P3 away are made from it. Only the active profile is
switched. Everything short term is a target temperature on top of it, which
HmIP keeps until the next switch point. So it is set again after that.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
import hashlib
import json
import logging
from time import monotonic
from typing import TYPE_CHECKING, Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CLIMATE,
    CONF_PANELS,
    DOMAIN,
    MODE_HEATING,
    SWITCH_ACTIVE,
    SWITCH_AUTOMATIC,
    SWITCH_DISPLAY_ONLY,
    SWITCH_WRITE,
)
from .core import schedule
from .values import is_usable, number

if TYPE_CHECKING:
    from .hub import Hub

_LOGGER = logging.getLogger(__name__)
HMIP = "homematicip_local"
PROFILES = {"P1": "week_program_1", "P2": "week_program_2", "P3": "week_program_3"}
MIN_DIFFERENCE = 0.5
# Protects the duty cycle. A change that comes too early is written later.
MIN_INTERVAL = 20
# Our own changes come back from the CCU a few seconds later.
OWN_WINDOW = 90
# The clocks of the CCU and Home Assistant may differ a little.
CLOCK_TOLERANCE = timedelta(minutes=3)
DEBOUNCE = 5


def _hash(data: Any) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]


def wanted_profile(room: Mapping[str, Any]) -> str:
    """Return the profile that fits the presence."""
    for step in room["steps"]:
        if step["key"] == "presence" and step["state"] != "inactive":
            return {"presence_work": "P2", "presence_away": "P3"}.get(
                step["reason"], "P1"
            )
    return "P1"


class Writer:
    """Writes the rooms that are allowed to."""

    def __init__(self, hass: HomeAssistant, hub: Hub) -> None:
        """Initialize."""
        self.hass = hass
        self._hub = hub
        self._store: Store[dict[str, str]] = Store(hass, 1, f"{DOMAIN}.written")
        # "entity:profile" -> hash of the week program written last
        self._profiles: dict[str, str] = {}
        # (entity, kind) -> value and time of our own last write
        self._written: dict[tuple[str, str], tuple[Any, float]] = {}
        self._cancel: CALLBACK_TYPE | None = None
        self._running = False

    async def async_load(self) -> None:
        """Load what was written before."""
        self._profiles = await self._store.async_load() or {}

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        """Run after every calculation."""
        remove = self._hub.async_add_listener(self._schedule)

        @callback
        def stop() -> None:
            remove()
            if self._cancel:
                self._cancel()
                self._cancel = None

        return stop

    @callback
    def _schedule(self) -> None:
        if self._cancel is None:
            self._cancel = async_call_later(self.hass, DEBOUNCE, self._run)

    def allowed(self, room_id: str) -> bool:
        """Return if a room may be written."""
        hub = self._hub
        return (
            hub.switch(SWITCH_ACTIVE)
            and not hub.switch(SWITCH_DISPLAY_ONLY)
            and hub.switch(SWITCH_AUTOMATIC, room_id)
            and hub.switch(SWITCH_WRITE, room_id)
            and hub.mode == MODE_HEATING
        )

    def is_own(self, entity_id: str, value: float | None) -> bool:
        """Return if a change of a thermostat comes from us."""
        now = monotonic()
        for kind in ("temperature", "profile", "mode"):
            written = self._written.get((entity_id, kind))
            if written is None or now - written[1] > OWN_WINDOW:
                continue
            # A new profile or mode brings its own temperature.
            if kind != "temperature" or written[0] == value:
                return True
        return False

    # --- Running ------------------------------------------------------------

    async def _run(self, _now: datetime) -> None:
        self._cancel = None
        if self._running or not self._hub.data:
            return
        self._running = True
        try:
            for room_id, room in self._hub.data["rooms"].items():
                if room_id in self._hub.rooms and self.allowed(room_id):
                    await self._room(room_id, room)
        finally:
            self._running = False

    async def _room(self, room_id: str, room: Mapping[str, Any]) -> None:
        data = self._hub.rooms[room_id].data
        group = data[CONF_CLIMATE]
        state = self.hass.states.get(group)
        if state is None or not is_usable(state) or state.state == "off":
            return
        entities = [group, *data.get(CONF_PANELS, [])]
        if room["p1"] is None:
            return

        # 1. Week programs: P1 for the panels, P2 and P3 for everybody.
        programs: dict[str, Any] = {
            item["profile"]: item["schedule"] for item in room["profiles"]
        }
        for entity_id in entities:
            wanted = dict(programs)
            if entity_id != group:
                wanted["P1"] = room["p1"]
            for profile, program in wanted.items():
                await self._program(entity_id, profile, program)

        # 2. The profile that fits the presence
        profile = wanted_profile(room)
        if profile not in programs and profile != "P1":
            profile = "P1"
        switched = False
        for entity_id in entities:
            current = self.hass.states.get(entity_id)
            preset = current.attributes.get("preset_mode") if current else None
            if (
                current is not None
                and is_usable(current)
                and current.state != "off"
                and preset != "boost"
                and preset != PROFILES[profile]
                and PROFILES[profile] in (current.attributes.get("preset_modes") or ())
            ):
                switched |= await self._call(
                    entity_id, "profile", PROFILES[profile], "set_preset_mode"
                )
        if switched:
            # The thermostats first take over the new plan.
            return

        # 3. Back to the plan after a manual change has ended
        if state.attributes.get("preset_mode") == "boost":
            return
        if state.state != "auto":
            if not room["override"] and not room["party"]:
                await self._call(group, "mode", "auto", "set_hvac_mode")
            return

        # 4. Short term values on top of the profile
        target = room["target"]
        device = number(state.attributes.get("temperature"))
        if target is None or device is None or abs(device - target) < MIN_DIFFERENCE:
            return
        planned = self._planned(room, profile)
        if target in planned and self._near_switch_point(room):
            # The CCU switches by itself, maybe a little later or earlier.
            return
        await self._call(group, "temperature", target, "set_temperature")

    def _planned(self, room: Mapping[str, Any], profile: str) -> set[float]:
        """Return what the active profile wants around now."""
        program = room["p1"]
        for item in room["profiles"]:
            if item["profile"] == profile:
                program = item["schedule"]
        now = dt_util.now()
        return {
            value
            for at in (now - CLOCK_TOLERANCE, now, now + CLOCK_TOLERANCE)
            if (value := schedule.temperature_at(program, at)) is not None
        }

    @staticmethod
    def _near_switch_point(room: Mapping[str, Any]) -> bool:
        point = room["next_switch"]
        at = dt_util.parse_datetime(point["at"]) if point else None
        return at is not None and at - dt_util.now() < CLOCK_TOLERANCE

    async def _program(self, entity_id: str, profile: str, program: Any) -> None:
        key = f"{entity_id}:{profile}"
        digest = _hash(program)
        if self._profiles.get(key) == digest:
            return
        device_id = self._device_id(entity_id)
        if device_id is None:
            return
        try:
            await self.hass.services.async_call(
                HMIP,
                "set_schedule_profile",
                {
                    "device_id": device_id,
                    "profile": profile,
                    "simple_profile_data": program,
                },
                blocking=True,
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not write %s of %s: %s", profile, entity_id, err)
            return
        self._written[(entity_id, "profile")] = (profile, monotonic())
        self._profiles[key] = digest
        await self._store.async_save(self._profiles)

    def _device_id(self, entity_id: str) -> str | None:
        entity = er.async_get(self.hass).async_get(entity_id)
        return entity.device_id if entity else None

    async def _call(self, entity_id: str, kind: str, value: Any, service: str) -> bool:
        """Write one value, at most every 20 seconds. Return if it was written."""
        written = self._written.get((entity_id, kind))
        if written and (wait := MIN_INTERVAL - (monotonic() - written[1])) > 0:
            if self._cancel is None:
                self._cancel = async_call_later(self.hass, wait + 1, self._run)
            return False
        state = self.hass.states.get(entity_id)
        if kind == "temperature" and state is not None:
            low = number(state.attributes.get("min_temp"))
            high = number(state.attributes.get("max_temp"))
            if (low is not None and value < low) or (high is not None and value > high):
                return False
        field = {
            "temperature": "temperature",
            "profile": "preset_mode",
            "mode": "hvac_mode",
        }[kind]
        self._written[(entity_id, kind)] = (value, monotonic())
        try:
            await self.hass.services.async_call(
                "climate",
                service,
                {"entity_id": entity_id, field: value},
                blocking=True,
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not set %s of %s: %s", kind, entity_id, err)
            return False
        _LOGGER.debug("Set %s of %s to %s", kind, entity_id, value)
        return True

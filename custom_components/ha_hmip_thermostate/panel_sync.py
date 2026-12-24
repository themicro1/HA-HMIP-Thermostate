"""Keeps a group and its extra thermostats equal: temperature, mode and boost."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
from time import monotonic
from typing import Any

from homeassistant.core import (
    CALLBACK_TYPE,
    Event,
    EventStateChangedData,
    HomeAssistant,
    State,
    callback,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.util import dt as dt_util

from .const import (
    SWITCH_ACTIVE,
    SWITCH_AUTOMATIC,
    SWITCH_DISPLAY_ONLY,
    SWITCH_PANEL_SYNC,
)
from .core import schedule
from .hub import Hub
from .values import is_usable, number

_LOGGER = logging.getLogger(__name__)
DEBOUNCE = 5
MIN_INTERVAL = 60
# The CCU reports values written by us a few seconds later.
ECHO_WINDOW = 30
MIN_DIFFERENCE = 0.5
# After a change of mode the thermostats first settle on their own plan.
SETTLE = 15
CLOCK_TOLERANCE = timedelta(minutes=2)
MODES = ("auto", "heat")
BOOST = "boost"


def _preset(state: State) -> bool:
    return state.attributes.get("preset_mode") == BOOST


class PanelSync:
    """Synchronises one room."""

    def __init__(
        self, hass: HomeAssistant, hub: Hub, room_id: str, entities: list[str]
    ) -> None:
        """Initialize with the group first, then the panels."""
        self.hass = hass
        self._hub = hub
        self._room_id = room_id
        self._entities = entities
        # "temperature", "mode" or "boost" -> value and where it came from
        self._wanted: dict[str, tuple[Any, str]] = {}
        # (entity, kind) -> value and time of our own last write
        self._written: dict[tuple[str, str], tuple[Any, float]] = {}
        self._cancel: CALLBACK_TYPE | None = None

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        """Start listening."""
        unsub = async_track_state_change_event(
            self.hass, self._entities, self._on_change
        )

        @callback
        def stop() -> None:
            unsub()
            self._cancel_timer()

        return stop

    @property
    def allowed(self) -> bool:
        """Return if writing is allowed."""
        hub = self._hub
        return (
            hub.switch(SWITCH_ACTIVE)
            and not hub.switch(SWITCH_DISPLAY_ONLY)
            and hub.switch(SWITCH_AUTOMATIC, self._room_id)
            and hub.switch(SWITCH_PANEL_SYNC, self._room_id)
        )

    @callback
    def _cancel_timer(self) -> None:
        if self._cancel:
            self._cancel()
            self._cancel = None

    @callback
    def _on_change(self, event: Event[EventStateChangedData]) -> None:
        old, new = event.data["old_state"], event.data["new_state"]
        # No sync after a restart or a lost connection.
        if old is None or new is None or not is_usable(old) or not is_usable(new):
            return
        if not self.allowed:
            return
        entity_id = new.entity_id
        for kind, before, after in (
            ("mode", old.state, new.state),
            ("boost", _preset(old), _preset(new)),
        ):
            if kind == "mode" and not {before, after} <= set(MODES):
                continue
            if before != after and not self._is_echo(entity_id, kind, after):
                self._wanted[kind] = (after, entity_id)
                self._schedule(DEBOUNCE)
        value = number(new.attributes.get("temperature"))
        if (
            value is None
            or value == number(old.attributes.get("temperature"))
            or new.state == "off"
            # The boost function has a temperature of its own.
            or _preset(old)
            or _preset(new)
            or self._is_echo(entity_id, "temperature", value)
            or self._is_settling(entity_id)
            or self._is_own_plan(new, value)
            # On a holiday the writer corrects what the CCU switched.
            or self._hub.situation.is_weekday_program(
                self._room_id, old, new, value, dt_util.now()
            )
        ):
            return
        self._wanted["temperature"] = (value, entity_id)
        self._schedule(DEBOUNCE)

    def _is_echo(self, entity_id: str, kind: str, value: Any) -> bool:
        """Return if we have just written this value ourselves."""
        written = self._written.get((entity_id, kind))
        return (
            written is not None
            and written[0] == value
            and monotonic() - written[1] < ECHO_WINDOW
        )

    def _is_settling(self, entity_id: str) -> bool:
        """Return if the temperature may only follow from our change of mode."""
        return any(
            (written := self._written.get((entity_id, kind))) is not None
            and monotonic() - written[1] < ECHO_WINDOW
            for kind in ("mode", "boost")
        )

    def _is_own_plan(self, state: State, value: float) -> bool:
        """Return if a panel has only followed a week program of its own."""
        group = self._entities[0]
        if state.entity_id == group or state.state != "auto":
            return False
        return value in self._planned(state.entity_id) and value not in self._planned(
            group
        )

    def _planned(self, entity_id: str) -> set[float | None]:
        state = self.hass.states.get(entity_id)
        plan = state.attributes.get("schedule_data") if state else None
        now = dt_util.now()
        return {
            schedule.temperature_at(plan, at)
            for at in (now - CLOCK_TOLERANCE, now, now + CLOCK_TOLERANCE)
        }

    @callback
    def _schedule(self, delay: float) -> None:
        self._cancel_timer()
        self._cancel = async_call_later(self.hass, delay, self._run)

    async def _run(self, _now: datetime) -> None:
        self._cancel = None
        if not self.allowed:
            return
        wait = 0.0
        changed = False
        for kind in ("mode", "boost", "temperature"):
            if kind not in self._wanted:
                continue
            value, source = wanted = self._wanted[kind]
            if value is None:
                group = self.hass.states.get(source)
                value = number(group.attributes.get("temperature")) if group else None
                if value is None or (group is not None and _preset(group)):
                    del self._wanted[kind]
                    continue
            done = True
            for entity_id in self._entities:
                if entity_id == source or not self._accepts(entity_id, kind, value):
                    continue
                if written := self._written.get((entity_id, kind)):
                    rest = MIN_INTERVAL - (monotonic() - written[1])
                    if rest > 0:
                        wait = max(wait, rest)
                        done = False
                        continue
                changed |= kind != "temperature"
                await self._write(entity_id, kind, value)
            # A newer change may have come meanwhile.
            if done and self._wanted.get(kind) == wanted:
                del self._wanted[kind]
        if changed:
            # Then the group decides about the temperature.
            self._wanted["temperature"] = (None, self._entities[0])
            wait = SETTLE
        if wait and self._cancel is None:
            self._schedule(wait)

    async def _write(self, entity_id: str, kind: str, value: Any) -> None:
        self._written[(entity_id, kind)] = (value, monotonic())
        service, data = {
            "mode": ("set_hvac_mode", {"hvac_mode": value}),
            "boost": ("set_preset_mode", {"preset_mode": BOOST if value else "none"}),
            "temperature": ("set_temperature", {"temperature": value}),
        }[kind]
        try:
            await self.hass.services.async_call(
                "climate", service, {"entity_id": entity_id, **data}, blocking=True
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not set %s to %s: %s", entity_id, value, err)

    def _accepts(self, entity_id: str, kind: str, wanted: Any) -> bool:
        """Return if the thermostat differs and may get the value."""
        state = self.hass.states.get(entity_id)
        if state is None or not is_usable(state) or state.state == "off":
            return False
        if kind == "mode":
            return state.state != wanted and wanted in (
                state.attributes.get("hvac_modes") or ()
            )
        if kind == "boost":
            return _preset(state) != wanted and BOOST in (
                state.attributes.get("preset_modes") or ()
            )
        if _preset(state):
            return False
        current = number(state.attributes.get("temperature"))
        low = number(state.attributes.get("min_temp"))
        high = number(state.attributes.get("max_temp"))
        return (
            current is not None
            and abs(current - wanted) >= MIN_DIFFERENCE
            and (low is None or wanted >= low)
            and (high is None or wanted <= high)
        )

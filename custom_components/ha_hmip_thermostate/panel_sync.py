"""Keeps the target temperature of a group and its extra thermostats equal."""

from __future__ import annotations

from datetime import datetime
import logging
from time import monotonic

from homeassistant.core import (
    CALLBACK_TYPE,
    Event,
    EventStateChangedData,
    HomeAssistant,
    callback,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later, async_track_state_change_event

from .const import (
    SWITCH_ACTIVE,
    SWITCH_AUTOMATIC,
    SWITCH_DISPLAY_ONLY,
    SWITCH_PANEL_SYNC,
)
from .hub import Hub, is_usable, number

_LOGGER = logging.getLogger(__name__)
DEBOUNCE = 5
MIN_INTERVAL = 60
# The CCU reports values written by us a few seconds later.
ECHO_WINDOW = 30
MIN_DIFFERENCE = 0.5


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
        self._wanted: float | None = None
        self._source: str | None = None
        # entity -> value and time of our own last write
        self._written: dict[str, tuple[float, float]] = {}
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
        value = number(new.attributes.get("temperature"))
        if value is None or value == number(old.attributes.get("temperature")):
            return
        if new.state == "off" or not self.allowed:
            return
        written = self._written.get(new.entity_id)
        if written and written[0] == value and monotonic() - written[1] < ECHO_WINDOW:
            return
        self._wanted, self._source = value, new.entity_id
        self._schedule(DEBOUNCE)

    @callback
    def _schedule(self, delay: float) -> None:
        self._cancel_timer()
        self._cancel = async_call_later(self.hass, delay, self._run)

    async def _run(self, _now: datetime) -> None:
        self._cancel = None
        wanted, source = self._wanted, self._source
        if wanted is None or not self.allowed:
            return
        wait = 0.0
        for entity_id in self._entities:
            if entity_id == source or not self._accepts(entity_id, wanted):
                continue
            if written := self._written.get(entity_id):
                rest = MIN_INTERVAL - (monotonic() - written[1])
                if rest > 0:
                    wait = max(wait, rest)
                    continue
            self._written[entity_id] = (wanted, monotonic())
            try:
                await self.hass.services.async_call(
                    "climate",
                    "set_temperature",
                    {"entity_id": entity_id, "temperature": wanted},
                    blocking=True,
                )
            except HomeAssistantError as err:
                _LOGGER.warning("Could not set %s to %s: %s", entity_id, wanted, err)
        # A newer change may have started its own timer meanwhile.
        if wait and self._cancel is None:
            self._schedule(wait)

    def _accepts(self, entity_id: str, wanted: float) -> bool:
        """Return if the thermostat differs and may get the value."""
        state = self.hass.states.get(entity_id)
        if state is None or not is_usable(state) or state.state == "off":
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

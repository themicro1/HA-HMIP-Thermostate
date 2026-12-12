"""Heating or cooling from the floor heating actuators (FALMOT).

A FALMOT switches between heating and cooling for the thermostats linked to
it. The CCU names these links, so the actuator of a room is found from the
addresses of its thermostats. Only read: nothing is written to the CCU.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import datetime, timedelta
import logging

from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.event import async_track_time_interval

_LOGGER = logging.getLogger(__name__)

HMIP = "homematicip_local"
MODEL = "FALMOT"
REFRESH = timedelta(hours=6)
COOLING = "cooling"


def _serial(address: str) -> str:
    return address.split(":", 1)[0].upper()


class Falmot:
    """The actuators and the thermostats linked to them."""

    def __init__(self, hass: HomeAssistant, on_change: Callable[[], None]) -> None:
        """Start empty."""
        self.hass = hass
        self._on_change = on_change
        # Serial of a thermostat -> select entity of its actuator
        self._by_serial: dict[str, str] = {}

    @property
    def entities(self) -> list[str]:
        """Return the mode entities of all actuators."""
        return sorted(set(self._by_serial.values()))

    @callback
    def async_start(self) -> Callable[[], None]:
        """Read the links now and every few hours."""
        self.hass.async_create_task(self.async_refresh())

        @callback
        def _again(_now: datetime) -> None:
            self.hass.async_create_task(self.async_refresh())

        return async_track_time_interval(self.hass, _again, REFRESH)

    def _actuators(self) -> list[tuple[str, str]]:
        """Return device id and mode entity of every actuator."""
        devices = dr.async_get(self.hass)
        entities = er.async_get(self.hass)
        found = []
        for device in devices.devices:
            if MODEL not in (device.model or "").upper():
                continue
            for entry in er.async_entries_for_device(entities, device.id):
                state = self.hass.states.get(entry.entity_id)
                if (
                    entry.domain == "select"
                    and state is not None
                    and COOLING in (state.attributes.get("options") or [])
                ):
                    found.append((device.id, entry.entity_id))
                    break
        return found

    async def async_refresh(self) -> None:
        """Ask the CCU which thermostats belong to which actuator."""
        if not self.hass.services.has_service(HMIP, "get_link_peers"):
            return
        found: dict[str, str] = {}
        for device_id, mode in self._actuators():
            try:
                response = await self.hass.services.async_call(
                    HMIP,
                    "get_link_peers",
                    {"device_id": device_id},
                    blocking=True,
                    return_response=True,
                )
            except (HomeAssistantError, ValueError) as err:
                _LOGGER.debug("Links of %s not readable: %s", mode, err)
                continue
            for peers in (response or {}).values():
                for peer in peers or []:
                    found.setdefault(_serial(str(peer)), mode)
        if found != self._by_serial:
            self._by_serial = found
            self._on_change()

    def of(self, entity_ids: Iterable[str]) -> str | None:
        """Return the mode entity of the actuator of these thermostats."""
        for entity_id in entity_ids:
            state = self.hass.states.get(entity_id)
            address = state.attributes.get("address") if state else None
            if address and (mode := self._by_serial.get(_serial(str(address)))):
                return mode
        return None

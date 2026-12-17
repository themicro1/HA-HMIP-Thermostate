"""Direct links of the CCU: floor heating actuators and window contacts.

A FALMOT switches between heating and cooling for the thermostats linked to
it. Each of its channels drives the valves of one zone; the channel says
which thermostat it follows and how far its valves are open. Window contacts linked to a thermostat lower it by themselves. The CCU
names these links, so both are found from the addresses of the thermostats
of a room. Only read: nothing is written to the CCU.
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
LEVEL = "LEVEL"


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
        # Serial of a thermostat -> serials of the devices linked to it
        self._peers: dict[str, set[str]] = {}
        # Serial of a thermostat -> valve level entities of the channels it drives
        self._valves: dict[str, set[str]] = {}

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

    def _thermostat_devices(self) -> set[str]:
        """Return the devices of the thermostats, without the groups."""
        entities = er.async_get(self.hass)
        found = set()
        for entry in entities.entities.values():
            if (
                entry.domain != "climate"
                or entry.platform != HMIP
                or not entry.device_id
            ):
                continue
            state = self.hass.states.get(entry.entity_id)
            address = str(state.attributes.get("address") or "") if state else ""
            if address and not address.upper().startswith("INT"):
                found.add(entry.device_id)
        return found

    def _levels(self, device_id: str) -> list[tuple[str, str]]:
        """Return the valve level entities of an actuator and their channel."""
        entities = er.async_get(self.hass)
        found = []
        for entry in er.async_entries_for_device(entities, device_id):
            state = self.hass.states.get(entry.entity_id)
            if (
                state is not None
                and entry.domain in ("number", "sensor")
                and state.attributes.get("parameter") == LEVEL
                and ":" in (address := str(state.attributes.get("address") or ""))
            ):
                found.append((entry.entity_id, address))
        return found

    async def _peers_of(
        self, device_id: str | None = None, channel: str | None = None
    ) -> dict[str, list[str]]:
        if channel is not None:
            serial, number = channel.split(":", 1)
            data: dict[str, object] = {
                "device_address": serial,
                "channel": int(number),
            }
        else:
            data = {"device_id": device_id}
        try:
            response = await self.hass.services.async_call(
                HMIP,
                "get_link_peers",
                data,
                blocking=True,
                return_response=True,
            )
        except (HomeAssistantError, ValueError) as err:
            _LOGGER.debug("Links of %s not readable: %s", channel or device_id, err)
            return {}
        return {str(k): list(v or []) for k, v in (response or {}).items()}

    async def async_refresh(self) -> None:
        """Ask the CCU which devices are linked to which."""
        if not self.hass.services.has_service(HMIP, "get_link_peers"):
            return
        found: dict[str, str] = {}
        valves: dict[str, set[str]] = {}
        for device_id, mode in self._actuators():
            for peers in (await self._peers_of(device_id)).values():
                for peer in peers:
                    found.setdefault(_serial(str(peer)), mode)
            for level, channel in self._levels(device_id):
                for peers in (await self._peers_of(channel=channel)).values():
                    for peer in peers:
                        valves.setdefault(_serial(str(peer)), set()).add(level)
        links: dict[str, set[str]] = {}
        for device_id in self._thermostat_devices():
            for own, peers in (await self._peers_of(device_id)).items():
                links.setdefault(_serial(own), set()).update(_serial(p) for p in peers)
        if found != self._by_serial or links != self._peers or valves != self._valves:
            self._by_serial = found
            self._peers = links
            self._valves = valves
            self._on_change()

    def contacts(self, entity_ids: Iterable[str]) -> list[str]:
        """Return the window contacts linked to these thermostats in the CCU."""
        linked: set[str] = set()
        for entity_id in entity_ids:
            state = self.hass.states.get(entity_id)
            address = state.attributes.get("address") if state else None
            if address:
                linked |= self._peers.get(_serial(str(address)), set())
        if not linked:
            return []
        return sorted(
            state.entity_id
            for state in self.hass.states.async_all("binary_sensor")
            if state.attributes.get("device_class") in ("window", "opening")
            and _serial(str(state.attributes.get("address") or "")) in linked
        )

    def of(self, entity_ids: Iterable[str]) -> str | None:
        """Return the mode entity of the actuator of these thermostats."""
        for entity_id in entity_ids:
            state = self.hass.states.get(entity_id)
            address = state.attributes.get("address") if state else None
            if address and (mode := self._by_serial.get(_serial(str(address)))):
                return mode
        return None

    def valves(self, entity_ids: Iterable[str]) -> list[str]:
        """Return the valve levels of the channels these thermostats drive."""
        found: set[str] = set()
        for entity_id in entity_ids:
            state = self.hass.states.get(entity_id)
            address = state.attributes.get("address") if state else None
            if address:
                found |= self._valves.get(_serial(str(address)), set())
        return sorted(found)

    @property
    def valve_entities(self) -> list[str]:
        """Return the valve levels of all channels linked to a thermostat."""
        return sorted({e for levels in self._valves.values() for e in levels})

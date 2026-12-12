"""Damp rooms and the offset of the control thermostats.

Ventilation and dehumidifiers run while a room is too damp. Automatic windows
open only if the air outside is drier and it does not rain. Only what was
switched here is switched back.

The offset of the control thermostat follows the room sensors, at most every
six hours and only where the user allowed it.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.components import persistent_notification
from homeassistant.const import STATE_ON
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    ACTUATOR_INTERVAL,
    CONF_AUTO_WINDOWS,
    CONF_CONTROL_THERMOSTAT,
    CONF_DEHUMIDIFIER,
    CONF_HUMIDITY_LIMIT,
    CONF_OUTDOOR_DEW_POINT,
    CONF_RAIN_SENSOR,
    CONF_VENTILATION,
    DOMAIN,
    HUMIDITY_HYSTERESIS,
    OFFSET_INTERVAL,
    SWITCH_ACTIVE,
    SWITCH_DISPLAY_ONLY,
    SWITCH_HUMIDITY,
    SWITCH_OFFSET,
)
from .values import number

if TYPE_CHECKING:
    from .hub import Hub

_LOGGER = logging.getLogger(__name__)
HMIP = "homematicip_local"
OFFSET_PARAMETER = "TEMPERATURE_OFFSET"


def window_allowed(
    room_dew: float | None, outdoor_dew: float | None, raining: bool
) -> bool:
    """Return if airing helps: drier air outside and no rain."""
    return (
        not raining
        and room_dew is not None
        and outdoor_dew is not None
        and outdoor_dew < room_dew
    )


class Humidity:
    """Switches humidity devices and writes offsets."""

    def __init__(self, hass: HomeAssistant, hub: Hub) -> None:
        """Remember the hub."""
        self.hass = hass
        self._hub = hub
        # What was switched on here, and when anything was last switched
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.humidity")
        self._ours: dict[str, str] = {}
        self._offsets: dict[str, str] = {}
        self._switched: dict[str, datetime] = {}
        self._running = False

    async def async_load(self) -> None:
        """Load what was switched before a restart."""
        stored = await self._store.async_load() or {}
        self._ours = dict(stored.get("ours", {}))
        self._offsets = dict(stored.get("offsets", {}))

    async def _save(self) -> None:
        await self._store.async_save({"ours": self._ours, "offsets": self._offsets})

    def async_start(self) -> CALLBACK_TYPE:
        """Run after every calculation."""
        return self._hub.async_add_listener(self._schedule)

    @callback
    def _schedule(self) -> None:
        if not self._running:
            self._hub.config_entry.async_create_background_task(
                self.hass, self._run(), "humidity devices"
            )

    def _allowed(self, room_id: str | None = None) -> bool:
        hub = self._hub
        return hub.switch(SWITCH_ACTIVE) and not hub.switch(SWITCH_DISPLAY_ONLY)

    # --- Devices ------------------------------------------------------------

    def state(self, room_id: str, data: Mapping[str, Any]) -> dict[str, Any] | None:
        """Return what the card shows, None without devices."""
        devices = self._devices(data)
        if not any(devices.values()):
            return None
        return {
            "devices": [
                {
                    "entity_id": entity_id,
                    "kind": kind,
                    "name": self._hub.name_of(entity_id),
                    "on": self._is_on(entity_id),
                    "ours": entity_id in self._ours,
                }
                for kind, entities in devices.items()
                for entity_id in entities
            ],
            "window_allowed": self._window_allowed(data),
        }

    @staticmethod
    def _devices(data: Mapping[str, Any]) -> dict[str, list[str]]:
        return {
            "ventilation": list(data.get(CONF_VENTILATION) or []),
            "dehumidifier": list(data.get(CONF_DEHUMIDIFIER) or []),
            "window": list(data.get(CONF_AUTO_WINDOWS) or []),
        }

    def _is_on(self, entity_id: str) -> bool:
        state = self.hass.states.get(entity_id)
        if state is None:
            return False
        return state.state in (STATE_ON, "open", "opening")

    def _window_allowed(self, data: Mapping[str, Any]) -> bool:
        options = self._hub.config_entry.options
        outdoor = options.get(CONF_OUTDOOR_DEW_POINT)
        rain = options.get(CONF_RAIN_SENSOR)
        outdoor_state = self.hass.states.get(outdoor) if outdoor else None
        rain_state = self.hass.states.get(rain) if rain else None
        room = self._hub.room_dew_point(data)
        return window_allowed(
            room,
            number(outdoor_state.state) if outdoor_state else None,
            rain_state is not None and rain_state.state == STATE_ON,
        )

    async def _run(self) -> None:
        self._running = True
        try:
            for room_id, sub in self._hub.rooms.items():
                await self._room(room_id, sub.data)
        finally:
            self._running = False

    async def _room(self, room_id: str, data: Mapping[str, Any]) -> None:
        devices = self._devices(data)
        if not any(devices.values()):
            return
        hub = self._hub
        humidity = hub.room_humidity(data)
        limit = hub.situation.value(CONF_HUMIDITY_LIMIT, data)
        allowed = self._allowed() and hub.switch(SWITCH_HUMIDITY, room_id)
        damp = allowed and humidity is not None and humidity > limit
        dry = not allowed or humidity is None or humidity < limit - HUMIDITY_HYSTERESIS
        window_ok = self._window_allowed(data)
        for kind, entities in devices.items():
            for entity_id in entities:
                ours = entity_id in self._ours
                on = self._is_on(entity_id)
                # Airing helps only with drier air outside.
                wanted_on = damp and (
                    kind == "dehumidifier"
                    or (kind == "window" and window_ok)
                    or (kind == "ventilation" and hub.outdoor_drier(data))
                )
                stop = ours and (dry or (kind == "window" and not window_ok))
                if wanted_on and not on and not ours:
                    await self._switch(entity_id, True, room_id)
                elif stop and (on or not allowed):
                    await self._switch(entity_id, False, room_id)
                elif ours and not on and not damp:
                    # Someone else switched it off.
                    self._ours.pop(entity_id, None)
                    await self._save()

    async def _switch(self, entity_id: str, on: bool, room_id: str) -> None:
        now = dt_util.utcnow()
        last = self._switched.get(entity_id)
        # Switching on waits, switching off (rain!) never does.
        if on and (
            not self._allowed() or (last is not None and now - last < ACTUATOR_INTERVAL)
        ):
            return
        domain = entity_id.split(".", 1)[0]
        if domain == "cover":
            service = "open_cover" if on else "close_cover"
        else:
            domain, service = "homeassistant", "turn_on" if on else "turn_off"
        self._switched[entity_id] = now
        try:
            await self.hass.services.async_call(
                domain, service, {"entity_id": entity_id}, blocking=True
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not switch %s: %s", entity_id, err)
            return
        if on:
            self._ours[entity_id] = room_id
        else:
            self._ours.pop(entity_id, None)
        await self._save()

    # --- Offset -------------------------------------------------------------

    def offset_due(self, room_id: str, now: datetime) -> bool:
        """Return if the offset of a room may be written again."""
        last = dt_util.parse_datetime(self._offsets.get(room_id, ""))
        return last is None or now - last >= OFFSET_INTERVAL

    async def async_write_offset(
        self, room_id: str, data: Mapping[str, Any], offset: Mapping[str, Any]
    ) -> None:
        """Write the suggested offset if the user allowed it."""
        hub = self._hub
        now = dt_util.utcnow()
        if (
            not self._allowed()
            or not hub.switch(SWITCH_OFFSET, room_id)
            or not offset["stable"]
            or offset["suggested"] == offset["current"]
            or not self.offset_due(room_id, now)
        ):
            return
        control = data.get(CONF_CONTROL_THERMOSTAT)
        entity = er.async_get(self.hass).async_get(control) if control else None
        if entity is None or entity.device_id is None:
            return
        self._offsets[room_id] = now.isoformat()
        await self._save()
        try:
            paramset = await self.hass.services.async_call(
                HMIP,
                "get_paramset",
                {"device_id": entity.device_id, "channel": 1, "paramset_key": "MASTER"},
                blocking=True,
                return_response=True,
            )
            if OFFSET_PARAMETER not in (paramset or {}):
                _LOGGER.warning("%s has no %s", control, OFFSET_PARAMETER)
                return
            await self.hass.services.async_call(
                HMIP,
                "put_paramset",
                {
                    "device_id": entity.device_id,
                    "channel": 1,
                    "paramset_key": "MASTER",
                    "paramset": {OFFSET_PARAMETER: offset["suggested"]},
                },
                blocking=True,
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not write the offset of %s: %s", control, err)
            return
        _LOGGER.info(
            "Offset of %s set from %s to %s",
            control,
            offset["current"],
            offset["suggested"],
        )
        if offset["limit_reached"]:
            persistent_notification.async_create(
                self.hass,
                f"Der Offset von {hub.name_of(control)} steht am Anschlag "
                f"({offset['suggested']:+.1f} K). Der Fühler sitzt vermutlich "
                "ungünstig.",
                title="HMIP Thermostate",
                notification_id=f"{DOMAIN}_offset_{room_id}",
            )

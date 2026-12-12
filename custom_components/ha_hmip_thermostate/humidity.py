"""Damp rooms and the offset of the control thermostats.

For damp rooms airing and dehumidifying are only recommended, as entities of
the room. Someone else decides and switches.

The offset of the control thermostat follows the room sensors, at most every
six hours and only where the user allowed it.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.components import persistent_notification
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CONTROL_THERMOSTAT,
    CONF_HUMIDITY_LIMIT,
    DOMAIN,
    HUMIDITY_HYSTERESIS,
    OFFSET_INTERVAL,
    SWITCH_ACTIVE,
    SWITCH_DISPLAY_ONLY,
    SWITCH_OFFSET,
)

if TYPE_CHECKING:
    from .hub import Hub

_LOGGER = logging.getLogger(__name__)
HMIP = "homematicip_local"
OFFSET_PARAMETER = "TEMPERATURE_OFFSET"


class Humidity:
    """Recommends airing and dehumidifying, writes offsets.

    Ventilation, dehumidifiers and windows are not switched here: the
    integration only switches what belongs to the heating.
    """

    def __init__(self, hass: HomeAssistant, hub: Hub) -> None:
        """Remember the hub."""
        self.hass = hass
        self._hub = hub
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.humidity")
        self._offsets: dict[str, str] = {}
        # Rooms that are too damp, kept until the humidity has dropped clearly
        self._damp: set[str] = set()

    async def async_load(self) -> None:
        """Load the offsets written before a restart."""
        stored = await self._store.async_load() or {}
        self._offsets = dict(stored.get("offsets", {}))
        if ours := stored.get("ours"):
            # Switched on by an older version: they are not switched any more.
            persistent_notification.async_create(
                self.hass,
                "HA HMIP Thermostate schaltet Lüftung, Entfeuchter und Fenster "
                "nicht mehr, es empfiehlt nur noch. Diese Geräte hatte es "
                "eingeschaltet, bitte prüfen und bei Bedarf selbst ausschalten: "
                + ", ".join(sorted(ours)),
                title="HA HMIP Thermostate",
                notification_id=f"{DOMAIN}_humidity_devices",
            )
            await self._save()

    async def _save(self) -> None:
        await self._store.async_save({"offsets": self._offsets})

    # --- Advice -------------------------------------------------------------

    def advice(self, room_id: str, data: Mapping[str, Any]) -> dict[str, Any]:
        """Return if airing or dehumidifying is recommended."""
        hub = self._hub
        humidity = hub.room_humidity(data)
        limit = hub.situation.value(CONF_HUMIDITY_LIMIT, data)
        if humidity is None:
            self._damp.discard(room_id)
        elif humidity > limit:
            self._damp.add(room_id)
        elif humidity < limit - HUMIDITY_HYSTERESIS:
            self._damp.discard(room_id)
        damp = room_id in self._damp
        drier = hub.outdoor_drier(data)
        return {
            "damp": damp,
            "humidity": humidity,
            "limit": limit,
            "outdoor_drier": drier,
            "ventilate": damp and drier,
            "dehumidify": damp,
        }

    # --- Offset -------------------------------------------------------------

    def _allowed(self) -> bool:
        hub = self._hub
        return hub.switch(SWITCH_ACTIVE) and not hub.switch(SWITCH_DISPLAY_ONLY)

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

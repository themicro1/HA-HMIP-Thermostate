"""Binary sensors."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import HubEntity
from .hub import HubConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HubConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors."""
    hub = entry.runtime_data
    async_add_entities([HeatPumpRaise(hub, "heat_pump_raise")])
    for room_id in hub.rooms:
        async_add_entities(
            [
                HumidityAdvice(hub, "ventilate", room_id),
                HumidityAdvice(hub, "dehumidify", room_id),
            ],
            config_subentry_id=room_id,
        )


class HeatPumpRaise(HubEntity, BinarySensorEntity):
    """On while a raised room has not reached its target yet.

    The energy management can use it to let the heat pump work harder.
    """

    @property
    def is_on(self) -> bool:
        """Return if more heat is wanted."""
        return bool(self.coordinator.data["heat_pump_raise"])

    @property
    def extra_state_attributes(self) -> dict[str, int]:
        """Return the progress of the steps."""
        surplus = self.coordinator.data["surplus"]
        return {
            "stage": surplus.get("stage", 0),
            "raised_rooms": surplus.get("raised", 0),
            "rooms_at_target": surplus.get("reached", 0),
        }


class HumidityAdvice(HubEntity, BinarySensorEntity):
    """On while airing or dehumidifying is recommended.

    Only a recommendation: an automation decides and switches.
    """

    @property
    def is_on(self) -> bool | None:
        """Return if it is recommended."""
        advice = self.room.get("humidity_advice")
        return bool(advice[self._key]) if advice else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return why."""
        advice = self.room.get("humidity_advice") or {}
        return {key: advice.get(key) for key in ("humidity", "limit", "outdoor_drier")}

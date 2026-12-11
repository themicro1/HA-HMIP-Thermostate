"""Binary sensors."""

from __future__ import annotations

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
    async_add_entities([HeatPumpRaise(entry.runtime_data, "heat_pump_raise")])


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

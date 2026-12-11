"""Selects."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import RAISE_MODES
from .entity import HubEntity
from .hub import HubConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HubConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the selects."""
    hub = entry.runtime_data
    for room_id in hub.rooms:
        async_add_entities(
            [RaiseSelect(hub, "raise", room_id)], config_subentry_id=room_id
        )


class RaiseSelect(HubEntity, SelectEntity):
    """When the energy management may raise the temperature."""

    _attr_options = RAISE_MODES

    @property
    def current_option(self) -> str:
        """Return the mode."""
        return self.room["raise_mode"]

    async def async_select_option(self, option: str) -> None:
        """Change the mode."""
        assert self._room_id is not None
        self.coordinator.situation.set_raise(self._room_id, option)
        self.coordinator.recalculate()

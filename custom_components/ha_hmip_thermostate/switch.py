"""Switches."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    CONF_CONTROL_THERMOSTAT,
    CONF_PANELS,
    SWITCH_ABSENCE,
    SWITCH_ACTIVE,
    SWITCH_AUTOMATIC,
    SWITCH_COOLING,
    SWITCH_DISPLAY_ONLY,
    SWITCH_HUMIDITY,
    SWITCH_OFFSET,
    SWITCH_PANEL_SYNC,
    SWITCH_VACATION,
    SWITCH_WATCHDOG,
    SWITCH_WRITE,
)
from .entity import HubEntity
from .hub import HubConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HubConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the switches."""
    hub = entry.runtime_data
    async_add_entities(
        HubSwitch(hub, key)
        for key in (
            SWITCH_ACTIVE,
            SWITCH_DISPLAY_ONLY,
            SWITCH_VACATION,
            SWITCH_WATCHDOG,
        )
    )
    for room_id, room in hub.rooms.items():
        keys = [SWITCH_AUTOMATIC, SWITCH_WRITE, SWITCH_ABSENCE, SWITCH_COOLING]
        if room.data.get(CONF_PANELS):
            keys.append(SWITCH_PANEL_SYNC)
        keys.append(SWITCH_HUMIDITY)
        if room.data.get(CONF_CONTROL_THERMOSTAT):
            keys.append(SWITCH_OFFSET)
        async_add_entities(
            [HubSwitch(hub, key, room_id) for key in keys],
            config_subentry_id=room_id,
        )


class HubSwitch(HubEntity, SwitchEntity):
    """Switch stored by the hub, so it survives a restart."""

    @property
    def is_on(self) -> bool:
        """Return the position."""
        return self.coordinator.switch(self._key, self._room_id)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on."""
        await self.coordinator.async_set_switch(self._key, self._room_id, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off."""
        await self.coordinator.async_set_switch(self._key, self._room_id, False)

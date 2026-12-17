"""Switches."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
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
    SWITCH_HIDE,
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
            SWITCH_HIDE,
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


# Set once per room and rarely changed: on the device page under
# "Configuration", not as tiles on the dashboard of the area.
CONFIG_SWITCHES = {
    SWITCH_WRITE,
    SWITCH_ABSENCE,
    SWITCH_COOLING,
    SWITCH_PANEL_SYNC,
    SWITCH_HUMIDITY,
    SWITCH_OFFSET,
    SWITCH_WATCHDOG,
    SWITCH_HIDE,
}


class HubSwitch(HubEntity, SwitchEntity):
    """Switch stored by the hub, so it survives a restart."""

    def __init__(self, hub: Any, key: str, room_id: str | None = None) -> None:
        """Initialize."""
        super().__init__(hub, key, room_id)
        if key in CONFIG_SWITCHES:
            self._attr_entity_category = EntityCategory.CONFIG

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

"""HA HMIP Thermostate: explains the target temperatures of rooms."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .card import async_register_card
from .const import CONF_CLIMATE, CONF_PANELS, DOMAIN
from .hub import Hub, HubConfigEntry
from .panel_sync import PanelSync
from .websocket import async_register_commands

PLATFORMS = [Platform.SENSOR, Platform.SWITCH]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the card and its commands."""
    async_register_commands(hass)
    await async_register_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HubConfigEntry) -> bool:
    """Set up the config entry."""
    hub = Hub(hass, entry)
    entry.runtime_data = hub
    await hub.async_start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    for room_id, room in hub.rooms.items():
        if panels := room.data.get(CONF_PANELS):
            sync = PanelSync(hass, hub, room_id, [room.data[CONF_CLIMATE], *panels])
            entry.async_on_unload(sync.async_start())
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HubConfigEntry) -> bool:
    """Unload the config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_reload(hass: HomeAssistant, entry: HubConfigEntry) -> None:
    """Reload after a change of the options or the rooms."""
    await hass.config_entries.async_reload(entry.entry_id)

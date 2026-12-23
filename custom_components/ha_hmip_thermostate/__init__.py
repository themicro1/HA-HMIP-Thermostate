"""HA HMIP Thermostate: explains the target temperatures of rooms."""

from __future__ import annotations

from datetime import timedelta
from functools import partial
import logging

from homeassistant.const import Platform
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    entity_registry as er,
)
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from .card import async_register_card
from .const import (
    CONF_CLIMATE,
    CONF_PANELS,
    CONF_RAIN_SENSOR,
    DOMAIN,
    REMOVED_ROOM_KEYS,
    SIGNAL_LOADED,
    SUBENTRY_ROOM,
)
from .hiding import async_restore
from .hub import Hub, HubConfigEntry, room_area
from .panel_sync import PanelSync
from .repairs import async_check_group_sources, async_check_sources
from .services import async_register_services
from .websocket import async_register_commands

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.CLIMATE,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
]
_LOGGER = logging.getLogger(__name__)
SOURCES_COOLDOWN = timedelta(minutes=1).total_seconds()
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the card and its commands."""
    async_register_commands(hass)
    async_register_services(hass)
    await async_register_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HubConfigEntry) -> bool:
    """Set up the config entry."""
    _drop_devices(hass, entry)
    hub = Hub(hass, entry)
    entry.runtime_data = hub
    await hub.async_start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    for room_id, room in hub.rooms.items():
        if panels := room.data.get(CONF_PANELS):
            sync = PanelSync(hass, hub, room_id, [room.data[CONF_CLIMATE], *panels])
            entry.async_on_unload(sync.async_start())
    entry.async_on_unload(entry.add_update_listener(_async_reload))

    @callback
    def _check(_hass: HomeAssistant) -> None:
        # The thermostats of the groups are known only once everything runs.
        async_check_group_sources(hass, entry)
        hass.async_create_task(async_check_sources(hass, entry))

    entry.async_on_unload(async_at_started(hass, _check))

    @callback
    def _changed(_event: Event) -> None:
        # Sensors and contacts come, go or move to another area.
        if hass.is_running:
            debounce.async_schedule_call()

    debounce = Debouncer(
        hass,
        _LOGGER,
        cooldown=SOURCES_COOLDOWN,
        immediate=False,
        function=partial(async_check_sources, hass, entry),
    )
    entry.async_on_unload(debounce.async_cancel)
    for event in (er.EVENT_ENTITY_REGISTRY_UPDATED, dr.EVENT_DEVICE_REGISTRY_UPDATED):
        entry.async_on_unload(hass.bus.async_listen(event, _changed))
    async_dispatcher_send(hass, SIGNAL_LOADED)
    return True


@callback
def _drop_devices(hass: HomeAssistant, entry: HubConfigEntry) -> None:
    """Forget the devices against humidity, they are not switched any more."""
    for room in list(entry.subentries.values()):
        if any(key in room.data for key in REMOVED_ROOM_KEYS):
            data = {k: v for k, v in room.data.items() if k not in REMOVED_ROOM_KEYS}
            hass.config_entries.async_update_subentry(entry, room, data=data)
    if CONF_RAIN_SENSOR in entry.options:
        options = {k: v for k, v in entry.options.items() if k != CONF_RAIN_SENSOR}
        hass.config_entries.async_update_entry(entry, options=options)


async def async_migrate_entry(hass: HomeAssistant, entry: HubConfigEntry) -> bool:
    """Migrate older config entries."""
    if entry.version > 1:
        return False
    if entry.minor_version < 2:
        # Rooms created before 0.1.2 have devices without an area.
        registry = dr.async_get(hass)
        for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
            for _, room_id in device.identifiers:
                room = entry.subentries.get(room_id)
                if room is None or room.subentry_type != SUBENTRY_ROOM:
                    continue
                area = room_area(hass, room.data)
                if area and device.area_id is None:
                    registry.async_update_device(device.id, area_id=area.id)
        hass.config_entries.async_update_entry(entry, minor_version=2)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HubConfigEntry) -> bool:
    """Unload the config entry."""
    await entry.runtime_data.situation.async_save()
    await entry.runtime_data.room_properties.async_save()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: HubConfigEntry) -> None:
    """Show the hidden thermostats again."""
    await async_restore(hass)


async def _async_reload(hass: HomeAssistant, entry: HubConfigEntry) -> None:
    """Reload after a change of the options or the rooms."""
    await hass.config_entries.async_reload(entry.entry_id)

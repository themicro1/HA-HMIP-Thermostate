"""Base entity."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .hub import Hub, room_area


class HubEntity(CoordinatorEntity[Hub]):
    """Entity of the whole system (room_id None) or of a room."""

    _attr_has_entity_name = True

    def __init__(self, hub: Hub, key: str, room_id: str | None = None) -> None:
        """Initialize."""
        super().__init__(hub)
        self._key = key
        self._room_id = room_id
        entry_id = hub.config_entry.entry_id
        self._attr_translation_key = key
        self._attr_unique_id = f"{room_id or entry_id}_{key}"
        if room_id is None:
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, entry_id)},
                name="HMIP Thermostate",
                entry_type=DeviceEntryType.SERVICE,
            )
        else:
            room = hub.rooms[room_id]
            area = room_area(hub.hass, room.data)
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, room_id)},
                name=f"HMIP {room.title}",
                # only used when the device is created
                suggested_area=area.name if area else None,
                entry_type=DeviceEntryType.SERVICE,
            )

    @property
    def room(self) -> dict[str, Any]:
        """Return the room's part of the snapshot."""
        return self.coordinator.data["rooms"][self._room_id]

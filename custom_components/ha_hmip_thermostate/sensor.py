"""Sensors."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import reasons
from .const import CONF_WINDOW_DIRECTIONS, MODE_COOLING, MODE_HEATING
from .core import shading
from .entity import HubEntity
from .hub import Hub, HubConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HubConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    hub = entry.runtime_data
    texts = await reasons.async_load(hass)
    async_add_entities([ModeSensor(hub, "mode")])
    for room_id in hub.rooms:
        entities: list[SensorEntity] = [
            TargetSensor(hub, "target", room_id),
            ReasonSensor(hub, room_id, texts),
            DewPointSensor(hub, "dew_point", room_id),
        ]
        if directions := hub.rooms[room_id].data.get(CONF_WINDOW_DIRECTIONS):
            entities.append(ShadingSensor(hub, "shading", room_id))
            try:
                windows = shading.parse_windows(directions)
            except ValueError:
                windows = []
            if len(windows) > 1:
                entities.extend(
                    WindowShadingSensor(hub, room_id, index, window)
                    for index, window in enumerate(windows)
                )
        async_add_entities(entities, config_subentry_id=room_id)


class ModeSensor(HubEntity, SensorEntity):
    """Heating or cooling."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = [MODE_HEATING, MODE_COOLING]

    @property
    def native_value(self) -> str:
        """Return the mode."""
        return self.coordinator.data["mode"]


class TargetSensor(HubEntity, SensorEntity):
    """Calculated target temperature."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 1
    _unrecorded_attributes = frozenset({"steps", "dew_point", "offset", "next_switch"})

    @property
    def native_value(self) -> float | None:
        """Return the target."""
        return self.room["target"]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the chain and the measured values."""
        room = self.room
        return {
            "steps": room["steps"],
            "plan": room["plan"],
            "next_switch": room["next_switch"],
            "device_target": room["device_target"],
            "room_temperature": room["temperature"]["result"],
            "room_humidity": room["humidity"]["result"],
            "dew_point": room["dew_point"],
            "offset": room["offset"],
        }


class ReasonSensor(HubEntity, SensorEntity):
    """Short text why the target applies."""

    def __init__(self, hub: Hub, room_id: str, texts: dict[str, str]) -> None:
        """Initialize."""
        super().__init__(hub, "reason", room_id)
        self._texts = texts

    @property
    def native_value(self) -> str:
        """Return the text."""
        return reasons.room_reason(self._texts, self.room)


class DewPointSensor(HubEntity, SensorEntity):
    """Worst case dew point."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 1

    @property
    def native_value(self) -> float | None:
        """Return the dew point."""
        dew = self.room["dew_point"]
        return dew["value"] if dew else None


class ShadingSensor(HubEntity, SensorEntity):
    """What the blinds should do. Only a recommendation."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = shading.STATES

    @property
    def native_value(self) -> str | None:
        """Return open, closed or shade."""
        found = self.room["shading"]
        return found["state"] if found else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return why."""
        found = self.room["shading"] or {}
        return {
            "reason": found.get("reason"),
            "sunny_windows": found.get("sunny_windows", []),
            "gain": found.get("gain"),
            "loss": found.get("loss"),
            "clouds": found.get("clouds"),
            "windows": found.get("windows", []),
        }


class WindowShadingSensor(HubEntity, SensorEntity):
    """What the blind of one window should do."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = shading.STATES

    def __init__(
        self, hub: Hub, room_id: str, index: int, window: shading.Window
    ) -> None:
        """Initialize."""
        super().__init__(hub, "shading_window", room_id)
        self._index = index
        self._attr_unique_id = f"{room_id}_shading_window_{index}"
        self._attr_translation_placeholders = {
            "number": str(index + 1),
            "direction": f"{window.azimuth:.0f}"
            + (f"/{window.tilt:.0f}" if window.tilt < 90 else ""),
        }

    def _window(self) -> dict[str, Any]:
        found = self.room["shading"] or {}
        items = found.get("windows", [])
        return items[self._index] if self._index < len(items) else {}

    @property
    def native_value(self) -> str | None:
        """Return open, closed or shade."""
        return self._window().get("state")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return why."""
        item = self._window()
        return {key: item.get(key) for key in ("reason", "gain", "loss", "pending")}

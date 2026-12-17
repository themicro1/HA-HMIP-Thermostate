"""How far the valves of a room are open.

Three kinds of source report it, and they can differ:

- the heating group of the CCU (one value for the whole group),
- a floor heating actuator (FALMOT), one value per channel,
- a radiator thermostat (TRV), one value per device.

The values come from the entities of Homematic IP Local. Its valve sensors
of groups and TRVs are disabled by default; a disabled one is reported, so
that the card can say where to switch it on. A group only reports a value
when it has radiator thermostats; with a FALMOT alone it stays empty, so
its disabled sensor is then not worth a mention. Only read, never written.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .values import is_usable, number

HMIP = "homematicip_local"
GROUP = "group"
FALMOT = "falmot"
TRV = "trv"
# Valve sensor of a heating group or a radiator thermostat
PIPE_LEVEL = "pipe_level"
LEVEL_SUFFIX = "_level_sensor"


def _value(hass: HomeAssistant, entity_id: str) -> float | None:
    state = hass.states.get(entity_id)
    return number(state.state) if state is not None and is_usable(state) else None


def _is_group(hass: HomeAssistant, entity_id: str) -> bool:
    state = hass.states.get(entity_id)
    address = str(state.attributes.get("address") or "") if state else ""
    return address.upper().startswith("INT")


def _is_valve_sensor(entry: er.RegistryEntry) -> bool:
    return (
        entry.domain == "sensor"
        and entry.platform == HMIP
        and (
            entry.translation_key == PIPE_LEVEL
            or entry.unique_id.endswith(LEVEL_SUFFIX)
        )
    )


def _device_name(hass: HomeAssistant, device_id: str | None) -> str | None:
    device = dr.async_get(hass).async_get(device_id) if device_id else None
    return (device.name_by_user or device.name) if device else None


def valve_sensors(hass: HomeAssistant, thermostats: Iterable[str]) -> list[str]:
    """Return the valve sensors of groups and TRVs of these thermostats.

    Disabled ones too: once enabled they report without a reload.
    """
    entities = er.async_get(hass)
    found = []
    for climate in thermostats:
        entry = entities.async_get(climate)
        if entry is None or not entry.device_id:
            continue
        found.extend(
            sensor.entity_id
            for sensor in er.async_entries_for_device(
                entities, entry.device_id, include_disabled_entities=True
            )
            if _is_valve_sensor(sensor)
        )
    return sorted(set(found))


def room_valves(
    hass: HomeAssistant, thermostats: Iterable[str], falmot_levels: Iterable[str]
) -> dict[str, Any] | None:
    """Return the valve levels of a room: every source and the largest value.

    ``single`` is true when only one valve device belongs to the room (one
    FALMOT, however many channels, or one TRV). Then the largest value says
    it all. With several devices each one is listed.
    """
    entities = er.async_get(hass)
    items: list[dict[str, Any]] = []
    disabled: list[str] = []
    disabled_groups: list[str] = []
    has_trv = False
    seen: set[str] = set()
    for climate in thermostats:
        entry = entities.async_get(climate)
        if entry is None or not entry.device_id or entry.device_id in seen:
            continue
        seen.add(entry.device_id)
        for sensor in er.async_entries_for_device(
            entities, entry.device_id, include_disabled_entities=True
        ):
            if not _is_valve_sensor(sensor):
                continue
            group = _is_group(hass, climate)
            has_trv = has_trv or not group
            if sensor.disabled_by is not None:
                (disabled_groups if group else disabled).append(sensor.entity_id)
                continue
            items.append(
                {
                    "kind": GROUP if group else TRV,
                    "entity_id": sensor.entity_id,
                    "name": _device_name(hass, entry.device_id) or sensor.entity_id,
                    "value": _value(hass, sensor.entity_id),
                    "channels": [],
                }
            )

    by_device: dict[str | None, list[str]] = {}
    for level in falmot_levels:
        entry = entities.async_get(level)
        by_device.setdefault(entry.device_id if entry else None, []).append(level)
    for device_id, levels in by_device.items():
        channels = [
            {
                "entity_id": level,
                "channel": str(
                    (state := hass.states.get(level))
                    and state.attributes.get("address")
                    or ""
                ).rpartition(":")[2],
                "value": _value(hass, level),
            }
            for level in sorted(levels)
        ]
        known = [c["value"] for c in channels if c["value"] is not None]
        items.append(
            {
                "kind": FALMOT,
                "entity_id": levels[0] if len(levels) == 1 else None,
                "name": _device_name(hass, device_id) or levels[0],
                "value": max(known, default=None),
                "channels": channels,
            }
        )

    if has_trv:
        disabled.extend(disabled_groups)
    if not items and not disabled:
        return None
    order = (GROUP, FALMOT, TRV)
    items.sort(key=lambda i: order.index(i["kind"]))
    known = [i["value"] for i in items if i["value"] is not None]
    devices = sum(1 for i in items if i["kind"] != GROUP)
    return {
        "max": max(known, default=None),
        "single": len(items) <= 1 or devices <= 1,
        "items": items,
        "disabled": sorted(disabled),
    }

"""The modes a room can be switched to by hand, e.g. on its card."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import Context, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

from .const import CONF_CLIMATE, DOMAIN, MODE_COOLING, SWITCH_AUTOMATIC
from .situation import COLDER, HOLD, WARMER
from .values import is_usable

if TYPE_CHECKING:
    from .hub import Hub

AUTO = "auto"
HEAT = "heat"
COOL = "cool"
OFF = "off"
ABSENT = "absent"
PARTY = "party"
VACATION = "vacation"
# One step back: ends what decides the target now
RESET = "reset"
MODES = (AUTO, HEAT, COOL, OFF, WARMER, COLDER, ABSENT, PARTY, RESET)
# "Warmer" and "colder" change the target by this
SHIFT_DELTA = 2.0
# Closer than this it is the target of the automatic
SAME = 0.25


def control_of(
    situation: Mapping[str, Any], hvac: str | None, mode: str
) -> dict[str, Any]:
    """Return the mode of a room as its card shows it, and what ends it.

    "ends" is "time", "presence" (somebody comes or goes), "absence" (everybody
    leaves), "open" or None for the automatic.
    """
    override, party = situation["override"], situation["party"]
    absent, vacation = situation["absent"], situation["vacation"]

    def control(
        name: str, ends: str | None, item: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        item = item or {}
        return {
            "mode": name,
            "ends": ends,
            "start": item.get("start") or item.get("from"),
            "until": item.get("until"),
            "reset": ends is not None,
        }

    if hvac == "off":
        return control(OFF, "open")
    if override:
        name = override["kind"]
        if name == HOLD:
            name = COOL if mode == MODE_COOLING else HEAT
        ends = "absence" if override["absence"] else "open"
        return control(name, "time" if override["until"] else ends, override)
    if party:
        return control(PARTY, "time", party)
    if vacation["active"]:
        if vacation["scope"] == "switch":
            # Only its switch or calendar ends it.
            return control(VACATION, None)
        return control(VACATION, "time", vacation)
    if absent:
        return control(ABSENT, "open" if absent["open"] else "presence", absent)
    if hvac not in (None, "auto"):
        return control("manual", "open")
    return control(AUTO, None)


async def async_group_mode(
    hass: HomeAssistant, entity_id: str, mode: str, context: Context | None = None
) -> None:
    """Switch a heating group to auto, manual or off."""
    group = hass.states.get(entity_id)
    if group is None or not is_usable(group) or group.state == mode:
        return
    known = group.attributes.get("hvac_modes") or ()
    if mode not in known:
        # A group in cooling may know only "cool", or only "heat".
        mode = next((m for m in (HEAT, COOL) if m in known), mode)
    await hass.services.async_call(
        "climate",
        "set_hvac_mode",
        {"entity_id": entity_id, "hvac_mode": mode},
        blocking=True,
        context=context,
    )


@callback
def set_target(
    hub: Hub, room_id: str, temperature: float, source: Mapping[str, Any] | None
) -> None:
    """Change the target. The one of the automatic means: back to it."""
    situation = hub.situation
    room = hub.data["rooms"][room_id]
    automatic = room["automatic_target"]
    keeps = (room["override"] or {}).get("kind") == HOLD
    if not keeps and automatic is not None and abs(temperature - automatic) < SAME:
        situation.clear_modes(room_id)
    else:
        situation.set_override(room_id, temperature, dt_util.now(), source=source)


async def async_set_target(
    hub: Hub, room_id: str, temperature: float, source: Mapping[str, Any] | None
) -> None:
    """Change the target on the card, also of a room that is switched off."""
    group = hub.rooms[room_id].data[CONF_CLIMATE]
    if hub.data["rooms"][room_id]["hvac_mode"] == OFF:
        await async_group_mode(hub.hass, group, AUTO)
    set_target(hub, room_id, temperature, source)
    hub.recalculate()


def _shifted(room: Mapping[str, Any], delta: float) -> float:
    # A second tap, or colder after warmer, starts from the plan again.
    shifted = (room["override"] or {}).get("kind") in (WARMER, COLDER)
    from_plan = shifted or room["hvac_mode"] == OFF
    base = room["automatic_target"] if from_plan else room["target"]
    if base is None:
        base = room["device_target"]
    if base is None:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="no_target"
        )
    low, high = room["limits"]["min"], room["limits"]["max"]
    value = base + delta
    if high is not None:
        value = min(value, high)
    return value if low is None else max(value, low)


async def async_set_mode(
    hub: Hub,
    room_id: str,
    mode: str,
    source: Mapping[str, Any] | None = None,
    *,
    temperature: float | None = None,
    hours: float | None = None,
) -> None:
    """Switch a room to a mode."""
    situation = hub.situation
    room = hub.data["rooms"][room_id]
    group = hub.rooms[room_id].data[CONF_CLIMATE]
    now: datetime = dt_util.now()

    if mode == RESET:
        await _reset(hub, room_id, room, group)
    elif mode == AUTO:
        situation.clear_modes(room_id)
        if room["vacation"]["active"]:
            situation.end_vacation(room_id)
        if not hub.switch(SWITCH_AUTOMATIC, room_id):
            await hub.async_set_switch(SWITCH_AUTOMATIC, room_id, True)
        await async_group_mode(hub.hass, group, AUTO)
    elif mode == OFF:
        situation.clear_modes(room_id)
        situation.log_off(room_id, now, source)
        await async_group_mode(hub.hass, group, OFF)
    else:
        # Checked before anything changes
        cooling = room["mode"] == MODE_COOLING
        if mode == (HEAT if cooling else COOL) or (
            mode == COOL and not room["cooling"]
        ):
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="wrong_mode"
            )
        if mode == PARTY and (temperature is None or hours is None):
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="no_target"
            )
        value = None
        if mode in (HEAT, COOL, WARMER, COLDER):
            value = _shifted(
                room, {WARMER: SHIFT_DELTA, COLDER: -SHIFT_DELTA}.get(mode, 0)
            )
        if room["hvac_mode"] == OFF:
            await async_group_mode(hub.hass, group, AUTO)
        situation.clear_modes(room_id)
        if mode == PARTY and temperature is not None and hours is not None:
            situation.start_party(
                room_id, temperature, now + timedelta(hours=hours), source
            )
        elif mode == ABSENT:
            situation.set_absent(room_id, now, source)
        elif value is not None:
            kind = HOLD if mode in (HEAT, COOL) else mode
            situation.set_override(room_id, value, now, kind=kind, source=source)
    hub.recalculate()


async def _reset(hub: Hub, room_id: str, room: Mapping[str, Any], group: str) -> None:
    """End what decides now. What was going on below it goes on."""
    situation = hub.situation
    if room["hvac_mode"] == OFF:
        await async_group_mode(hub.hass, group, AUTO)
        return
    if room["override"]:
        situation.clear_override(room_id)
    elif room["party"]:
        situation.stop_party(room_id)
    elif room["vacation"]["active"]:
        situation.end_vacation(room_id)
    else:
        situation.clear_absent(room_id)
    if room["hvac_mode"] != AUTO and not (room["override"] and room["party"]):
        # The group itself is in manual mode.
        await async_group_mode(hub.hass, group, AUTO)

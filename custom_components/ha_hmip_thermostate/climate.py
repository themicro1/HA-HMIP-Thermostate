"""One climate entity per room.

It shows the room as the integration sees it: the temperature of its sensors
and the target the integration wants. Tapping it opens the thermostat dialog
of Home Assistant on the device page of the room.

Changes go the same way as on the room card. A new target is a manual change
with the end conditions of the room, which the integration then writes. If the
integration may not write in the room, the change goes straight to the HmIP
heating group, like a change in the HmIP app.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    PRESET_BOOST,
    PRESET_NONE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import CONF_CLIMATE, MODE_COOLING
from .entity import HubEntity
from .hub import HubConfigEntry
from .values import is_usable, number
from .writer import PROFILES, wanted_profile

DEFAULT_MIN = 5.0
DEFAULT_MAX = 30.5


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HubConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up one climate entity per room."""
    hub = entry.runtime_data
    for room_id in hub.rooms:
        async_add_entities(
            [RoomClimate(hub, "room", room_id)], config_subentry_id=room_id
        )


class RoomClimate(HubEntity, ClimateEntity):
    """The room as one thermostat."""

    # The main entity of the room device: it carries the name of the device.
    _attr_name = None
    _attr_temperature_unit = UnitOfTemperature.CELSIUS

    # --- Helpers --------------------------------------------------------------

    @property
    def _group_id(self) -> str:
        assert self._room_id is not None
        return self.coordinator.rooms[self._room_id].data[CONF_CLIMATE]

    @property
    def _group(self) -> State | None:
        state = self.hass.states.get(self._group_id)
        return state if is_usable(state) else None

    @property
    def _manual_mode(self) -> HVACMode:
        return HVACMode.COOL if self.room["mode"] == MODE_COOLING else HVACMode.HEAT

    async def _call(self, service: str, **data: Any) -> None:
        await self.hass.services.async_call(
            "climate",
            service,
            {"entity_id": self._group_id, **data},
            blocking=True,
            context=self._context,
        )

    async def _group_mode(self, mode: str) -> None:
        group = self._group
        if group is None or group.state == mode:
            return
        if mode not in (group.attributes.get("hvac_modes") or ()):
            # A group in cooling may know only "cool", or only "heat".
            mode = next(
                (
                    m
                    for m in ("heat", "cool")
                    if m in (group.attributes.get("hvac_modes") or ())
                ),
                mode,
            )
        await self._call("set_hvac_mode", hvac_mode=mode)

    def _writing(self) -> bool:
        assert self._room_id is not None
        return self.coordinator.writer.allowed(self._room_id)

    # --- State ------------------------------------------------------------------

    @property
    def available(self) -> bool:
        """Return if the heating group answers."""
        return super().available and bool(self.room["available"])

    @property
    def supported_features(self) -> ClimateEntityFeature:
        """Return what can be changed."""
        features = (
            ClimateEntityFeature.TARGET_TEMPERATURE
            | ClimateEntityFeature.TURN_ON
            | ClimateEntityFeature.TURN_OFF
        )
        if self.preset_modes:
            features |= ClimateEntityFeature.PRESET_MODE
        return features

    @property
    def current_temperature(self) -> float | None:
        """Return the temperature of the room's sensors."""
        return self.room["temperature"]["result"]

    @property
    def current_humidity(self) -> float | None:
        """Return the humidity of the room's sensors."""
        return self.room["humidity"]["result"]

    @property
    def target_temperature(self) -> float | None:
        """Return what the integration wants, or what the group has."""
        if self.hvac_mode == HVACMode.OFF:
            return None
        if self._writing() and self.room["target"] is not None:
            return self.room["target"]
        return self.room["device_target"]

    @property
    def target_temperature_step(self) -> float:
        """Return the step of the group."""
        group = self._group
        return (
            number(group.attributes.get("target_temp_step")) if group else None
        ) or 0.5

    @property
    def min_temp(self) -> float:
        """Return the lower limit of the room."""
        return self.room["limits"]["min"] or DEFAULT_MIN

    @property
    def max_temp(self) -> float:
        """Return the upper limit of the room."""
        return self.room["limits"]["max"] or DEFAULT_MAX

    @property
    def hvac_modes(self) -> list[HVACMode]:
        """Return automatic, manual and off."""
        return [HVACMode.AUTO, self._manual_mode, HVACMode.OFF]

    @property
    def hvac_mode(self) -> HVACMode | None:
        """Return the mode of the room."""
        room = self.room
        if room["hvac_mode"] is None:
            return None
        if room["hvac_mode"] == "off":
            return HVACMode.OFF
        if room["override"] or room["party"] or room["hvac_mode"] != "auto":
            return self._manual_mode
        return HVACMode.AUTO

    @property
    def hvac_action(self) -> HVACAction | None:
        """Return if the valves are open, else what the group says."""
        if self.hvac_mode == HVACMode.OFF:
            return HVACAction.OFF
        valves = self.room["valves"]
        if valves and valves["max"] is not None:
            if valves["max"] <= 0:
                return HVACAction.IDLE
            return HVACAction.COOLING if self.room["cooling"] else HVACAction.HEATING
        group = self._group
        action = group.attributes.get("hvac_action") if group else None
        try:
            return HVACAction(action) if action else None
        except ValueError:
            return None

    @property
    def preset_modes(self) -> list[str] | None:
        """Return boost if the group knows it."""
        group = self._group
        if group and PRESET_BOOST in (group.attributes.get("preset_modes") or ()):
            return [PRESET_NONE, PRESET_BOOST]
        return None

    @property
    def preset_mode(self) -> str | None:
        """Return if the group boosts."""
        if not self.preset_modes:
            return None
        group = self._group
        boost = (
            group is not None and group.attributes.get("preset_mode") == PRESET_BOOST
        )
        return PRESET_BOOST if boost else PRESET_NONE

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return why the target is what it is and until when."""
        room = self.room
        override = room["override"] or {}
        party = room["party"] or {}
        return {
            "reason": room["reason"],
            "until": override.get("until") or party.get("until"),
            "device_target": room["device_target"],
            "writing": room["writing"],
        }

    # --- Commands -------------------------------------------------------------

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Change the target like a manual change on the room card."""
        if (mode := kwargs.get(ATTR_HVAC_MODE)) is not None:
            if mode == HVACMode.OFF:
                await self.async_set_hvac_mode(HVACMode.OFF)
                return
            if mode == HVACMode.AUTO:
                await self.async_set_hvac_mode(HVACMode.AUTO)
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return
        await self._set_target(float(temperature))

    async def _set_target(self, temperature: float) -> None:
        assert self._room_id is not None
        hub = self.coordinator
        group = self._group
        if group is not None and group.state == "off":
            await self._group_mode("auto")
        if self._writing():
            hub.situation.set_override(self._room_id, temperature, dt_util.now())
            hub.recalculate()
        else:
            await self._call("set_temperature", temperature=temperature)

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Back to the plan, hold the target, or off."""
        assert self._room_id is not None
        hub = self.coordinator
        situation = hub.situation
        if hvac_mode == HVACMode.OFF:
            situation.clear_override(self._room_id)
            situation.stop_party(self._room_id)
            await self._group_mode("off")
        elif hvac_mode == HVACMode.AUTO:
            situation.clear_override(self._room_id)
            situation.stop_party(self._room_id)
            await self._group_mode("auto")
        else:
            target = self.target_temperature or self.room["device_target"]
            if self._writing() and target is not None:
                group = self._group
                if group is not None and group.state == "off":
                    await self._group_mode("auto")
                situation.set_override(self._room_id, target, dt_util.now())
            else:
                await self._group_mode(self._manual_mode.value)
        hub.recalculate()

    async def async_turn_on(self) -> None:
        """Back to the plan."""
        await self.async_set_hvac_mode(HVACMode.AUTO)

    async def async_turn_off(self) -> None:
        """Switch the heating group off."""
        await self.async_set_hvac_mode(HVACMode.OFF)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Start or end the boost of the group."""
        if preset_mode == PRESET_BOOST:
            await self._call("set_preset_mode", preset_mode=PRESET_BOOST)
            return
        if self.preset_mode != PRESET_BOOST:
            return
        # Back to the week program that fits the presence.
        group = self._group
        known = (group.attributes.get("preset_modes") or ()) if group else ()
        preset = PROFILES.get(wanted_profile(self.room), PROFILES["P1"])
        await self._call(
            "set_preset_mode",
            preset_mode=preset if preset in known else PRESET_NONE,
        )

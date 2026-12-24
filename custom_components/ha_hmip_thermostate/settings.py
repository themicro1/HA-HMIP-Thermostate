"""The settings of a room that can be changed on its card."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

import voluptuous as vol

from homeassistant.exceptions import ServiceValidationError

from .const import (
    CONF_AWAY_DELAY,
    CONF_AWAY_DELTA,
    CONF_CLIMATE,
    CONF_FAR_TEMPERATURE,
    CONF_GUEST_ROOM,
    CONF_HEATING_TYPE,
    CONF_HOLIDAY,
    CONF_HUMIDITY_FLOOR,
    CONF_HUMIDITY_LIMIT,
    CONF_MAX,
    CONF_MIN,
    CONF_SURPLUS_DELTA,
    CONF_SURPLUS_MAX,
    CONF_VACATION_TEMPERATURE,
    CONF_WINDOW_TEMPERATURE,
    CONF_WORK_DELTA,
    DEFAULTS,
    DOMAIN,
    HEATING_TYPES,
    HOLIDAY_MODES,
    HOLIDAY_SUNDAY,
)
from .values import number

if TYPE_CHECKING:
    from .hub import Hub

# Lowest and highest value and the step, as in the setup of the room.
# The delay is stored in hours and shown in minutes.
FIELDS: dict[str, tuple[float, float, float]] = {
    CONF_MIN: (4.5, 30.5, 0.5),
    CONF_MAX: (4.5, 30.5, 0.5),
    CONF_WORK_DELTA: (-10, 0, 0.5),
    CONF_AWAY_DELTA: (-10, 0, 0.5),
    CONF_FAR_TEMPERATURE: (4.5, 30.5, 0.5),
    CONF_VACATION_TEMPERATURE: (4.5, 30.5, 0.5),
    CONF_AWAY_DELAY: (0, 2880, 15),
    CONF_WINDOW_TEMPERATURE: (4.5, 30.5, 0.5),
    CONF_SURPLUS_DELTA: (0, 5, 0.5),
    CONF_SURPLUS_MAX: (4.5, 30.5, 0.5),
    CONF_HUMIDITY_LIMIT: (40, 90, 1),
    CONF_HUMIDITY_FLOOR: (4.5, 30.5, 0.5),
}

# None: the field is empty, the default applies.
VALUES_SCHEMA = vol.Schema(
    {
        **{
            vol.Optional(key): vol.Any(
                None, vol.All(vol.Coerce(float), vol.Range(min=low, max=high))
            )
            for key, (low, high, _step) in FIELDS.items()
        },
        vol.Optional(CONF_GUEST_ROOM): bool,
        vol.Optional(CONF_HEATING_TYPE): vol.In(HEATING_TYPES),
        vol.Optional(CONF_HOLIDAY): vol.In(HOLIDAY_MODES),
    }
)


def room_settings(hub: Hub, room_id: str) -> dict[str, Any]:
    """Return the own values of a room and what applies to empty fields."""
    data = hub.rooms[room_id].data
    state = hub.hass.states.get(data[CONF_CLIMATE])
    attributes: Mapping[str, Any] = state.attributes if state else {}
    thermostat = {CONF_MIN: "min_temp", CONF_MAX: "max_temp"}
    fields = {}
    for key, (low, high, step) in FIELDS.items():
        value = number(data.get(key))
        if key in thermostat:
            default = number(attributes.get(thermostat[key]))
        else:
            # Without a maximum the raise is fixed, there is no default.
            default = hub.situation.value(key) if key in DEFAULTS else None
        if key == CONF_AWAY_DELAY:
            value = None if value is None else round(value * 60)
            default = round((default or 0) * 60)
        fields[key] = {
            "value": value,
            "default": default,
            "min": low,
            "max": high,
            "step": step,
        }
    return {
        "fields": fields,
        "guests": bool(data.get(CONF_GUEST_ROOM)),
        "holiday": data.get(CONF_HOLIDAY, HOLIDAY_SUNDAY),
        "holiday_modes": HOLIDAY_MODES,
        "heating_type": hub.room_properties.heating_type(data)
        or data.get(CONF_HEATING_TYPE)
        or HEATING_TYPES[0],
        # Room Properties keeps the heating type, it is only shown here.
        "heating_type_managed": hub.room_properties.heating_type(data) is not None,
        "heating_types": HEATING_TYPES,
    }


def changed_data(data: Mapping[str, Any], values: Mapping[str, Any]) -> dict[str, Any]:
    """Return the data of a room with the changed values."""
    result = dict(data)
    for key, value in values.items():
        if value is None:
            result.pop(key, None)
        elif key == CONF_AWAY_DELAY:
            result[key] = value / 60
        else:
            result[key] = value
    low, high = result.get(CONF_MIN), result.get(CONF_MAX)
    if low is not None and high is not None and low > high:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="max_below_min"
        )
    return result

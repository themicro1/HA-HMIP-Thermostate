"""Constants."""

from typing import Final

DOMAIN: Final = "ha_hmip_thermostate"
VERSION: Final = "0.5.0"
SUBENTRY_ROOM: Final = "room"

# Global options
CONF_PERSONS: Final = "persons"
CONF_MODE_ENTITY: Final = "mode_entity"
CONF_SURPLUS_ENTITY: Final = "surplus_entity"
CONF_GROUPS: Final = "groups"
CONF_WORK_ZONES: Final = "work_zones"
CONF_WORK_DELTA: Final = "work_delta"
CONF_AWAY_DELTA: Final = "away_delta"
CONF_FAR_DISTANCE: Final = "far_distance"
CONF_FAR_TEMPERATURE: Final = "far_temperature"
CONF_VACATION_TEMPERATURE: Final = "vacation_temperature"
CONF_PREHEAT: Final = "preheat_minutes"
CONF_SURPLUS_DELTA: Final = "surplus_delta"
CONF_DAY_START: Final = "day_start"
CONF_DAY_END: Final = "day_end"
CONF_VACATION_CALENDAR: Final = "vacation_calendar"
CONF_GUEST_CALENDAR: Final = "guest_calendar"
CONF_DEW_MARGIN: Final = "dew_margin"
CONF_WATCHDOG_MINUTES: Final = "watchdog_minutes"
DEFAULT_DAY_START: Final = "06:00:00"
DEFAULT_DAY_END: Final = "22:00:00"

# Room
CONF_NAME: Final = "name"
CONF_CODE: Final = "code"
CONF_CLIMATE: Final = "climate"
CONF_CONTROL_THERMOSTAT: Final = "control_thermostat"
CONF_PANELS: Final = "panels"
CONF_AREA: Final = "area"
CONF_HEATING_TYPE: Final = "heating_type"
CONF_ROOM_PERSONS: Final = "room_persons"
CONF_TEMPERATURE_SENSORS: Final = "temperature_sensors"
CONF_TEMPERATURE_AGGREGATION: Final = "temperature_aggregation"
CONF_HUMIDITY_SENSORS: Final = "humidity_sensors"
CONF_HUMIDITY_AGGREGATION: Final = "humidity_aggregation"
CONF_GUEST_ROOM: Final = "guests"
CONF_SURPLUS_MAX: Final = "surplus_max"
CONF_MIN: Final = "min_temperature"
CONF_MAX: Final = "max_temperature"
CONF_AWAY_DELAY: Final = "away_delay"
CONF_WINDOWS: Final = "windows"
CONF_WINDOW_DELAY: Final = "window_delay"
CONF_WINDOW_TEMPERATURE: Final = "window_temperature"

DEFAULTS: Final = {
    CONF_WORK_DELTA: -1.0,
    CONF_AWAY_DELTA: -1.5,
    CONF_FAR_DISTANCE: 30.0,
    CONF_FAR_TEMPERATURE: 17.0,
    CONF_VACATION_TEMPERATURE: 17.0,
    CONF_PREHEAT: 30.0,
    CONF_SURPLUS_DELTA: 1.0,
    CONF_DEW_MARGIN: 3.0,
    CONF_WATCHDOG_MINUTES: 10.0,
    CONF_AWAY_DELAY: 0.0,
    CONF_WINDOW_DELAY: 1.0,
    CONF_WINDOW_TEMPERATURE: 12.0,
}

# When the energy management may raise the temperature of a room
RAISE_OFF: Final = "off"
RAISE_ALWAYS: Final = "always"
RAISE_DAY: Final = "day"
# Raise in steps of 1 K up to the maximum of the room
STAGE_STEP: Final = 1.0
RAISE_MODES: Final = [RAISE_OFF, RAISE_ALWAYS, RAISE_DAY]

HEATING_TYPES: Final = ["underfloor", "radiator", "split"]
MODEL_HEATING_GROUP: Final = "HmIP-HEATING"

MODE_HEATING: Final = "heating"
MODE_COOLING: Final = "cooling"
# The week program for cooling, kept by the user in the CCU
COOLING_PROFILE: Final = "P4"
# P4 is filled once from P1 plus this
COOLING_FILL_DELTA: Final = 2.0
# Window open, vacation or far away while cooling: as warm as allowed
NO_COOLING: Final = 30.0

# Global switches
SWITCH_ACTIVE: Final = "active"
SWITCH_DISPLAY_ONLY: Final = "display_only"
SWITCH_VACATION: Final = "vacation"
SWITCH_COOLING: Final = "cooling"
SWITCH_WATCHDOG: Final = "watchdog"
# Room switches
SWITCH_AUTOMATIC: Final = "automatic"
SWITCH_ABSENCE: Final = "absence"
SWITCH_PANEL_SYNC: Final = "panel_sync"
SWITCH_WRITE: Final = "write"

# Nothing is written until the user allows it.
SWITCH_DEFAULTS: Final = {
    SWITCH_ACTIVE: True,
    SWITCH_DISPLAY_ONLY: True,
    SWITCH_VACATION: False,
    SWITCH_COOLING: True,
    SWITCH_WATCHDOG: False,
    SWITCH_WRITE: False,
    SWITCH_AUTOMATIC: True,
    SWITCH_ABSENCE: True,
    SWITCH_PANEL_SYNC: False,
}

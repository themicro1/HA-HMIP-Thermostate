"""Constants."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "ha_hmip_thermostate"
VERSION: Final = "0.17.1"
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
CONF_HOLIDAY_CALENDARS: Final = "holiday_calendars"
# Christmas Eve and New Year's Eve count as holidays
CONF_HOLIDAY_EVES: Final = "holiday_eves"
CONF_DEW_MARGIN: Final = "dew_margin"
CONF_HUMIDITY_LIMIT: Final = "humidity_limit"
CONF_HUMIDITY_FLOOR: Final = "humidity_floor"
CONF_HUMIDITY_BELOW: Final = "humidity_below"
CONF_OUTDOOR_DEW_POINT: Final = "outdoor_dew_point"
CONF_RAIN_SENSOR: Final = "rain_sensor"
CONF_SOLAR_RADIATION: Final = "solar_radiation"
CONF_MIN_RADIATION: Final = "min_radiation"
CONF_OUTDOOR_TEMPERATURE: Final = "outdoor_temperature"
CONF_GLAZING: Final = "glazing"
CONF_BRIGHTNESS: Final = "brightness"
CONF_DARK_BELOW: Final = "dark_below"
CONF_BRIGHT_ABOVE: Final = "bright_above"
CONF_WATCHDOG_MINUTES: Final = "watchdog_minutes"
WEATHER_DOMAIN: Final = "weather"
DEFAULT_DAY_START: Final = "06:00:00"
DEFAULT_DAY_END: Final = "22:00:00"

# Room
CONF_NAME: Final = "name"
CONF_CODE: Final = "code"
CONF_CLIMATE: Final = "climate"
CONF_CONTROL_THERMOSTAT: Final = "control_thermostat"
CONF_PANELS: Final = "panels"
CONF_AREA: Final = "area"
# More areas of an open plan room; windows of all its areas count
CONF_MORE_AREAS: Final = "more_areas"
CONF_HEATING_TYPE: Final = "heating_type"
CONF_ROOM_PERSONS: Final = "room_persons"
CONF_TEMPERATURE_SENSORS: Final = "temperature_sensors"
CONF_TEMPERATURE_AGGREGATION: Final = "temperature_aggregation"
CONF_HUMIDITY_SENSORS: Final = "humidity_sensors"
CONF_HUMIDITY_AGGREGATION: Final = "humidity_aggregation"
CONF_GUEST_ROOM: Final = "guests"
# Which program runs on a holiday
CONF_HOLIDAY: Final = "holiday"
CONF_SURPLUS_MAX: Final = "surplus_max"
CONF_MIN: Final = "min_temperature"
CONF_MAX: Final = "max_temperature"
CONF_AWAY_DELAY: Final = "away_delay"
CONF_WINDOWS: Final = "windows"
CONF_VENTILATION: Final = "ventilation"
CONF_DEHUMIDIFIER: Final = "dehumidifier"
CONF_AUTO_WINDOWS: Final = "auto_windows"
# Devices against humidity of older versions, no longer switched
REMOVED_ROOM_KEYS: Final = ("ventilation", "dehumidifier", "auto_windows")
CONF_WINDOW_DIRECTIONS: Final = "window_directions"
# Windows of a room: list of {azimuth, tilt, glazing}
CONF_WINDOW_LIST: Final = "window_list"
CONF_EDIT_WINDOWS: Final = "edit_windows"
CONF_AZIMUTH: Final = "azimuth"
CONF_TILT: Final = "tilt"
CONF_REMOVE: Final = "remove"
CONF_WINDOW_NAME: Final = "window_name"
CONF_WINDOW_ENTITIES: Final = "window_entities"
CONF_SUGGESTIONS: Final = "suggestions"
# Own words removed from names of contacts and blinds, comma separated
CONF_NAME_WORDS: Final = "window_name_words"
CONF_WINDOW_DELAY: Final = "window_delay"
# Cooling per room: off, or heating/cooling from the actuator of the room, the
# global entity or an own one
CONF_COOLING: Final = "cooling"
# Fill in sensors and contacts of the area, and report new ones, only on wish
CONF_AUTO_FILL: Final = "auto_fill"
# Per window: does the sun reach it
CONF_SUN: Final = "sun"
CONF_COOLING_MODE: Final = "cooling_mode"
CONF_ROOM_MODE_ENTITY: Final = "room_mode_entity"
COOLING_GROUP: Final = "group"
COOLING_ALONE: Final = "alone"
COOLING_MODES: Final = (COOLING_GROUP, COOLING_ALONE)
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
    CONF_HUMIDITY_LIMIT: 65.0,
    CONF_HUMIDITY_FLOOR: 18.0,
    CONF_HUMIDITY_BELOW: 20.0,
    CONF_MIN_RADIATION: 200.0,
    # In W/m² of the radiation sensor; set lux values for a light sensor
    CONF_DARK_BELOW: 10.0,
    CONF_BRIGHT_ABOVE: 60.0,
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

HOLIDAY_SUNDAY: Final = "sunday"
HOLIDAY_SATURDAY: Final = "saturday"
HOLIDAY_IGNORE: Final = "ignore"
HOLIDAY_MODES: Final = [HOLIDAY_SUNDAY, HOLIDAY_SATURDAY, HOLIDAY_IGNORE]
# Monday is 0
HOLIDAY_WEEKDAYS: Final = {HOLIDAY_SATURDAY: 5, HOLIDAY_SUNDAY: 6}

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

# Below the limit minus this the humidity counts as normal again
HUMIDITY_HYSTERESIS: Final = 5.0
# The offset of a thermostat is written at most this often
OFFSET_INTERVAL: Final = timedelta(hours=6)
# Sensors that differ more than this within 30 minutes are not trusted
OFFSET_MAX_SPREAD: Final = 1.5

# Kinds of windows: U value in W/m²K and g value
GLAZING: Final = {
    "single": (5.8, 0.85),
    "box_window": (2.5, 0.75),
    "old_double": (2.8, 0.75),
    "double": (1.1, 0.60),
    "triple": (0.6, 0.50),
    "solar_double": (1.1, 0.35),
    "solar_triple": (0.6, 0.30),
}
DEFAULT_GLAZING: Final = "double"

# A new recommendation for the blinds must last this long
SHADING_HOLD: Final = timedelta(minutes=15)

# Global switches
SWITCH_ACTIVE: Final = "active"
SWITCH_DISPLAY_ONLY: Final = "display_only"
SWITCH_VACATION: Final = "vacation"
SWITCH_COOLING: Final = "cooling"
SWITCH_WATCHDOG: Final = "watchdog"
SWITCH_HIDE: Final = "hide_thermostats"
# Room switches
SWITCH_AUTOMATIC: Final = "automatic"
SWITCH_ABSENCE: Final = "absence"
SWITCH_PANEL_SYNC: Final = "panel_sync"
SWITCH_WRITE: Final = "write"
SWITCH_HUMIDITY: Final = "humidity"
SWITCH_OFFSET: Final = "offset_write"

# Nothing is written until the user allows it.
# Sent when the entry is loaded (again), so that open cards go on
SIGNAL_LOADED: Final = f"{DOMAIN}_loaded"

SWITCH_DEFAULTS: Final = {
    SWITCH_ACTIVE: True,
    SWITCH_DISPLAY_ONLY: True,
    SWITCH_VACATION: False,
    SWITCH_COOLING: True,
    SWITCH_WATCHDOG: False,
    SWITCH_HIDE: True,
    SWITCH_WRITE: False,
    SWITCH_AUTOMATIC: True,
    SWITCH_ABSENCE: True,
    SWITCH_PANEL_SYNC: False,
    SWITCH_HUMIDITY: True,
    SWITCH_OFFSET: False,
}

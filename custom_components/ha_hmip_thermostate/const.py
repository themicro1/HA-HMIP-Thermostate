"""Constants."""

from typing import Final

DOMAIN: Final = "ha_hmip_thermostate"
VERSION: Final = "0.1.0"
SUBENTRY_ROOM: Final = "room"

# Global options
CONF_PERSONS: Final = "persons"
CONF_MODE_ENTITY: Final = "mode_entity"
CONF_SURPLUS_ENTITY: Final = "surplus_entity"
CONF_CHEAP_ENTITY: Final = "cheap_entity"
CONF_GROUPS: Final = "groups"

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
CONF_MIN: Final = "min_temperature"
CONF_MAX: Final = "max_temperature"

HEATING_TYPES: Final = ["underfloor", "radiator", "split"]
MODEL_HEATING_GROUP: Final = "HmIP-HEATING"

MODE_HEATING: Final = "heating"
MODE_COOLING: Final = "cooling"

# Global switches
SWITCH_ACTIVE: Final = "active"
SWITCH_DISPLAY_ONLY: Final = "display_only"
# Room switches
SWITCH_AUTOMATIC: Final = "automatic"
SWITCH_PANEL_SYNC: Final = "panel_sync"

# Nothing is written until the user allows it.
SWITCH_DEFAULTS: Final = {
    SWITCH_ACTIVE: True,
    SWITCH_DISPLAY_ONLY: True,
    SWITCH_AUTOMATIC: True,
    SWITCH_PANEL_SYNC: False,
}

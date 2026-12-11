"""Config flow: one global entry, one subentry per room."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryData,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
    selector as sel,
)

from .const import (
    CONF_AREA,
    CONF_CHEAP_ENTITY,
    CONF_CLIMATE,
    CONF_CODE,
    CONF_CONTROL_THERMOSTAT,
    CONF_GROUPS,
    CONF_HEATING_TYPE,
    CONF_HUMIDITY_AGGREGATION,
    CONF_HUMIDITY_SENSORS,
    CONF_MAX,
    CONF_MIN,
    CONF_MODE_ENTITY,
    CONF_NAME,
    CONF_PANELS,
    CONF_PERSONS,
    CONF_ROOM_PERSONS,
    CONF_SURPLUS_ENTITY,
    CONF_TEMPERATURE_AGGREGATION,
    CONF_TEMPERATURE_SENSORS,
    DOMAIN,
    HEATING_TYPES,
    MODEL_HEATING_GROUP,
    SUBENTRY_ROOM,
)
from .core.climate_math import AGGREGATIONS, MEAN
from .hub import area_of

SWITCH_DOMAINS = ["binary_sensor", "input_boolean", "switch", "person"]


def _entity(
    domains: str | list[str], *, multiple: bool = False, device_class: str | None = None
) -> sel.EntitySelector:
    config = sel.EntitySelectorConfig(domain=domains, multiple=multiple)
    if device_class:
        config = sel.EntitySelectorConfig(
            multiple=multiple,
            filter=[
                sel.EntityFilterSelectorConfig(
                    domain="sensor", device_class=device_class
                ),
                sel.EntityFilterSelectorConfig(domain="climate"),
            ],
        )
    return sel.EntitySelector(config)


def _choice(options: list[str], key: str) -> sel.SelectSelector:
    return sel.SelectSelector(
        sel.SelectSelectorConfig(
            options=options,
            translation_key=key,
            mode=sel.SelectSelectorMode.DROPDOWN,
        )
    )


def _temperature() -> sel.NumberSelector:
    return sel.NumberSelector(
        sel.NumberSelectorConfig(
            min=4.5,
            max=30.5,
            step=0.5,
            unit_of_measurement="°C",
            mode=sel.NumberSelectorMode.BOX,
        )
    )


GLOBAL_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_PERSONS): _entity("person", multiple=True),
        vol.Optional(CONF_MODE_ENTITY): _entity(
            ["select", "sensor", "binary_sensor", "input_boolean", "input_select"]
        ),
        vol.Optional(CONF_SURPLUS_ENTITY): _entity(SWITCH_DOMAINS),
        vol.Optional(CONF_CHEAP_ENTITY): _entity(SWITCH_DOMAINS),
    }
)

ROOM_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_NAME): sel.TextSelector(),
        vol.Optional(CONF_CODE): sel.TextSelector(),
        vol.Required(CONF_CLIMATE): _entity("climate"),
        vol.Optional(CONF_CONTROL_THERMOSTAT): _entity("climate"),
        vol.Optional(CONF_PANELS): _entity("climate", multiple=True),
        vol.Optional(CONF_AREA): sel.AreaSelector(),
        vol.Required(CONF_HEATING_TYPE, default=HEATING_TYPES[0]): _choice(
            HEATING_TYPES, "heating_type"
        ),
        vol.Optional(CONF_ROOM_PERSONS): _entity("person", multiple=True),
        vol.Optional(CONF_TEMPERATURE_SENSORS): _entity(
            "sensor", multiple=True, device_class="temperature"
        ),
        vol.Required(CONF_TEMPERATURE_AGGREGATION, default=MEAN): _choice(
            list(AGGREGATIONS), "aggregation"
        ),
        vol.Optional(CONF_HUMIDITY_SENSORS): _entity(
            "sensor", multiple=True, device_class="humidity"
        ),
        vol.Required(CONF_HUMIDITY_AGGREGATION, default=MEAN): _choice(
            list(AGGREGATIONS), "aggregation"
        ),
        vol.Optional(CONF_MIN): _temperature(),
        vol.Optional(CONF_MAX): _temperature(),
    }
)


def _model(hass: HomeAssistant, entity_id: str) -> str | None:
    entity = er.async_get(hass).async_get(entity_id)
    device = (
        dr.async_get(hass).async_get(entity.device_id)
        if entity and entity.device_id
        else None
    )
    return device.model if device else None


def find_groups(hass: HomeAssistant) -> list[str]:
    """Return the HmIP heating groups."""
    return sorted(
        entity_id
        for entity_id in hass.states.async_entity_ids("climate")
        if _model(hass, entity_id) == MODEL_HEATING_GROUP
    )


def room_from_group(hass: HomeAssistant, group: str) -> ConfigSubentryData:
    """Prepare a room from a heating group as far as it can be told."""
    state = hass.states.get(group)
    label = state.name if state else group
    for word in ("Heizungsgruppe", "Heating group"):
        label = label.replace(word, "")
    label = label.strip() or group
    data: dict[str, Any] = {
        CONF_CLIMATE: group,
        CONF_CODE: label,
        CONF_HEATING_TYPE: HEATING_TYPES[0],
        CONF_TEMPERATURE_AGGREGATION: MEAN,
        CONF_HUMIDITY_AGGREGATION: MEAN,
    }
    title = label
    if area_id := area_of(hass, group):
        if area := ar.async_get(hass).async_get_area(area_id):
            title = area.name
        # Only if there is no doubt which thermostat belongs to the group.
        others = [
            e
            for e in hass.states.async_entity_ids("climate")
            if area_of(hass, e) == area_id and e != group
        ]
        if len(others) == 1 and _model(hass, others[0]) != MODEL_HEATING_GROUP:
            data[CONF_CONTROL_THERMOSTAT] = others[0]
    return ConfigSubentryData(
        data=data, subentry_type=SUBENTRY_ROOM, title=title, unique_id=group
    )


class HmipThermostateConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up the integration."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize."""
        self._options: dict[str, Any] = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return HmipThermostateOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Return the room flow."""
        return {SUBENTRY_ROOM: RoomFlow}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the global settings."""
        if user_input is not None:
            self._options = user_input
            if find_groups(self.hass):
                return await self.async_step_groups()
            return self._create([])
        return self.async_show_form(step_id="user", data_schema=GLOBAL_SCHEMA)

    async def async_step_groups(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Offer the heating groups as rooms."""
        if user_input is not None:
            return self._create(user_input.get(CONF_GROUPS, []))
        groups = find_groups(self.hass)
        return self.async_show_form(
            step_id="groups",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_GROUPS, default=groups): sel.EntitySelector(
                        sel.EntitySelectorConfig(include_entities=groups, multiple=True)
                    )
                }
            ),
        )

    def _create(self, groups: list[str]) -> ConfigFlowResult:
        return self.async_create_entry(
            title="HA HMIP Thermostate",
            data={},
            options=self._options,
            subentries=[room_from_group(self.hass, group) for group in groups],
        )


class HmipThermostateOptionsFlow(OptionsFlow):
    """Change the global settings."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the form."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                GLOBAL_SCHEMA, self.config_entry.options
            ),
        )


class RoomFlow(ConfigSubentryFlow):
    """Add or change a room."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Add a room."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = self._check(user_input, None)
            if not errors:
                title, data = _split(user_input)
                return self.async_create_entry(
                    title=title, data=data, unique_id=data[CONF_CLIMATE]
                )
        return self._form("user", user_input or {}, errors)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Change a room."""
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = self._check(user_input, subentry.subentry_id)
            if not errors:
                title, data = _split(user_input)
                # The update listener reloads the entry.
                return self.async_update_and_abort(
                    self._get_entry(),
                    subentry,
                    title=title,
                    data=data,
                    unique_id=data[CONF_CLIMATE],
                )
        values = user_input or {CONF_NAME: subentry.title, **subentry.data}
        return self._form("reconfigure", values, errors)

    def _form(
        self, step: str, values: Mapping[str, Any], errors: dict[str, str]
    ) -> SubentryFlowResult:
        return self.async_show_form(
            step_id=step,
            data_schema=self.add_suggested_values_to_schema(ROOM_SCHEMA, values),
            errors=errors,
        )

    def _check(self, data: Mapping[str, Any], own_id: str | None) -> dict[str, str]:
        for sub in self._get_entry().subentries.values():
            if (
                sub.subentry_id != own_id
                and sub.data.get(CONF_CLIMATE) == data[CONF_CLIMATE]
            ):
                return {CONF_CLIMATE: "already_used"}
        if data[CONF_CLIMATE] in data.get(CONF_PANELS, []):
            return {CONF_PANELS: "panel_is_group"}
        low, high = data.get(CONF_MIN), data.get(CONF_MAX)
        if low is not None and high is not None and low > high:
            return {CONF_MAX: "max_below_min"}
        return {}


def _split(user_input: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    data = dict(user_input)
    return data.pop(CONF_NAME), data

"""Config flow: one global entry, one subentry per room."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
import re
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
    translation,
)

from .const import (
    CONF_AREA,
    CONF_MORE_AREAS,
    CONF_AUTO_FILL,
    CONF_AWAY_DELAY,
    CONF_AWAY_DELTA,
    CONF_AZIMUTH,
    CONF_BRIGHT_ABOVE,
    CONF_BRIGHTNESS,
    CONF_CLIMATE,
    CONF_CODE,
    CONF_CONTROL_THERMOSTAT,
    CONF_COOLING,
    CONF_COOLING_MODE,
    CONF_DARK_BELOW,
    CONF_DAY_END,
    CONF_DAY_START,
    CONF_DEW_MARGIN,
    CONF_EDIT_WINDOWS,
    CONF_FAR_DISTANCE,
    CONF_FAR_TEMPERATURE,
    CONF_GLAZING,
    CONF_GROUPS,
    CONF_GUEST_CALENDAR,
    CONF_GUEST_ROOM,
    CONF_HEATING_TYPE,
    CONF_HOLIDAY,
    CONF_HOLIDAY_CALENDARS,
    CONF_HOLIDAY_EVES,
    CONF_HUMIDITY_AGGREGATION,
    CONF_HUMIDITY_BELOW,
    CONF_HUMIDITY_FLOOR,
    CONF_HUMIDITY_LIMIT,
    CONF_HUMIDITY_SENSORS,
    CONF_MAX,
    CONF_MIN,
    CONF_MIN_RADIATION,
    CONF_MODE_ENTITY,
    CONF_NAME,
    CONF_NAME_WORDS,
    CONF_OUTDOOR_DEW_POINT,
    CONF_OUTDOOR_TEMPERATURE,
    CONF_PANELS,
    CONF_PERSONS,
    CONF_PREHEAT,
    CONF_REMOVE,
    CONF_ROOM_MODE_ENTITY,
    CONF_ROOM_PERSONS,
    CONF_SOLAR_RADIATION,
    CONF_SUGGESTIONS,
    CONF_SUN,
    CONF_SURPLUS_DELTA,
    CONF_SURPLUS_ENTITY,
    CONF_SURPLUS_MAX,
    CONF_TEMPERATURE_AGGREGATION,
    CONF_TEMPERATURE_SENSORS,
    CONF_TILT,
    CONF_VACATION_CALENDAR,
    CONF_VACATION_TEMPERATURE,
    CONF_WATCHDOG_MINUTES,
    CONF_WINDOW_DELAY,
    CONF_WINDOW_DIRECTIONS,
    CONF_WINDOW_ENTITIES,
    CONF_WINDOW_LIST,
    CONF_WINDOW_NAME,
    CONF_WINDOW_TEMPERATURE,
    CONF_WINDOWS,
    CONF_WORK_DELTA,
    CONF_WORK_ZONES,
    COOLING_GROUP,
    COOLING_MODES,
    DEFAULT_DAY_END,
    DEFAULT_DAY_START,
    DEFAULT_GLAZING,
    DEFAULTS,
    DOMAIN,
    GLAZING,
    HEATING_TYPES,
    HOLIDAY_MODES,
    HOLIDAY_SUNDAY,
    MODEL_HEATING_GROUP,
    SUBENTRY_ROOM,
)
from .core import shading, window_names
from .core.climate_math import AGGREGATIONS, MEAN
from .hub import area_of, room_area
from .known import async_get_known
from .room_properties import OWN, URL_PANEL, async_notice
from .values import number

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


def _sensor(
    device_classes: list[str], *, domains: tuple[str, ...] = (), multiple: bool = False
) -> sel.EntitySelector:
    """Return sensors of the given device classes, and entities of other domains."""
    return sel.EntitySelector(
        sel.EntitySelectorConfig(
            multiple=multiple,
            filter=[
                *(
                    sel.EntityFilterSelectorConfig(domain="sensor", device_class=c)
                    for c in device_classes
                ),
                *(sel.EntityFilterSelectorConfig(domain=d) for d in domains),
            ],
        )
    )


TEMPERATURE_UNITS = ("°C", "°F")


def check_units(
    hass: HomeAssistant,
    data: Mapping[str, Any],
    wanted: Mapping[str, tuple[str, ...]],
) -> dict[str, str]:
    """Return an error for sensors with another unit, e.g. K for a difference."""
    for key, units in wanted.items():
        value = data.get(key)
        for entity_id in [value] if isinstance(value, str) else value or []:
            if not entity_id.startswith("sensor."):
                continue
            state = hass.states.get(entity_id)
            unit = state.attributes.get("unit_of_measurement") if state else None
            if unit is not None and unit not in units:
                return {key: "wrong_unit"}
    return {}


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


def _number(low: float, high: float, step: float, unit: str) -> sel.NumberSelector:
    return sel.NumberSelector(
        sel.NumberSelectorConfig(
            min=low,
            max=high,
            step=step,
            unit_of_measurement=unit,
            mode=sel.NumberSelectorMode.BOX,
        )
    )


def _default(key: str) -> vol.Required:
    return vol.Required(key, default=DEFAULTS[key])


def _persons(hass: HomeAssistant, selected: Iterable[str]) -> sel.SelectSelector:
    """Return the persons as check boxes."""
    # Saved persons stay visible, even if they are missing right now.
    entity_ids = sorted({*hass.states.async_entity_ids("person"), *selected})
    return sel.SelectSelector(
        sel.SelectSelectorConfig(
            options=[
                sel.SelectOptionDict(
                    value=e, label=state.name if (state := hass.states.get(e)) else e
                )
                for e in entity_ids
            ],
            multiple=True,
            mode=sel.SelectSelectorMode.LIST,
        )
    )


def global_schema(hass: HomeAssistant, selected: Iterable[str] = ()) -> vol.Schema:
    """Return the form of the global settings."""
    return vol.Schema(
        {
            vol.Optional(CONF_PERSONS): _persons(hass, selected),
            vol.Optional(CONF_MODE_ENTITY): _entity(
                ["select", "sensor", "binary_sensor", "input_boolean", "input_select"]
            ),
            vol.Optional(CONF_SURPLUS_ENTITY): _entity(SWITCH_DOMAINS),
        }
    )


def options_schema(hass: HomeAssistant, selected: Iterable[str] = ()) -> vol.Schema:
    """Return all global settings."""
    return global_schema(hass, selected).extend(
        {
            vol.Optional(CONF_WORK_ZONES): _entity("zone", multiple=True),
            _default(CONF_WORK_DELTA): _number(-10, 0, 0.5, "K"),
            _default(CONF_AWAY_DELTA): _number(-10, 0, 0.5, "K"),
            _default(CONF_FAR_DISTANCE): _number(1, 2000, 1, "km"),
            _default(CONF_FAR_TEMPERATURE): _temperature(),
            _default(CONF_VACATION_TEMPERATURE): _temperature(),
            _default(CONF_PREHEAT): _number(0, 240, 5, "min"),
            _default(CONF_SURPLUS_DELTA): _number(0, 5, 0.5, "K"),
            _default(CONF_DEW_MARGIN): _number(1, 6, 0.5, "K"),
            _default(CONF_HUMIDITY_LIMIT): _number(40, 90, 1, "%"),
            _default(CONF_HUMIDITY_FLOOR): _temperature(),
            _default(CONF_HUMIDITY_BELOW): _temperature(),
            vol.Optional(CONF_OUTDOOR_DEW_POINT): _sensor(
                ["temperature"], domains=("weather",)
            ),
            vol.Optional(CONF_VACATION_CALENDAR): _entity("calendar"),
            vol.Optional(CONF_GUEST_CALENDAR): _entity("calendar"),
            vol.Optional(CONF_HOLIDAY_CALENDARS): _entity("calendar", multiple=True),
            vol.Optional(CONF_HOLIDAY_EVES, default=False): bool,
            vol.Required(CONF_DAY_START, default=DEFAULT_DAY_START): sel.TimeSelector(),
            vol.Required(CONF_DAY_END, default=DEFAULT_DAY_END): sel.TimeSelector(),
            _default(CONF_WATCHDOG_MINUTES): _number(5, 1440, 1, "min"),
            vol.Optional(CONF_SOLAR_RADIATION): _sensor(["irradiance"]),
            _default(CONF_MIN_RADIATION): _number(0, 1000, 10, "W/m²"),
            vol.Optional(CONF_OUTDOOR_TEMPERATURE): _sensor(
                ["temperature"], domains=("weather",)
            ),
            vol.Optional(CONF_BRIGHTNESS): _sensor(["illuminance", "irradiance"]),
            _default(CONF_DARK_BELOW): _number(0, 100000, 1, ""),
            _default(CONF_BRIGHT_ABOVE): _number(0, 100000, 1, ""),
            vol.Optional(CONF_NAME_WORDS): sel.TextSelector(),
            vol.Required(CONF_GLAZING, default=DEFAULT_GLAZING): _choice(
                list(GLAZING), "glazing"
            ),
        }
    )


def room_schema(hass: HomeAssistant, selected: Iterable[str] = ()) -> vol.Schema:
    """Return the form of a room.

    The climate entities of our own rooms are never a source of a room.
    """
    own = own_climates(hass)
    schema = dict(ROOM_SCHEMA.schema)
    for marker in list(schema):
        selector = schema[marker]
        if isinstance(selector, sel.EntitySelector) and own:
            config = dict(selector.config)
            config["exclude_entities"] = own
            schema[marker] = sel.EntitySelector(sel.EntitySelectorConfig(**config))
    return vol.Schema(
        {
            **schema,
            vol.Optional(CONF_ROOM_PERSONS): _persons(hass, selected),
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
        vol.Optional(CONF_MORE_AREAS): sel.AreaSelector(
            sel.AreaSelectorConfig(multiple=True)
        ),
        vol.Required(CONF_HEATING_TYPE, default=HEATING_TYPES[0]): _choice(
            HEATING_TYPES, "heating_type"
        ),
        vol.Optional(CONF_ROOM_PERSONS): object,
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
        vol.Optional(CONF_WORK_DELTA): _number(-10, 0, 0.5, "K"),
        vol.Optional(CONF_AWAY_DELTA): _number(-10, 0, 0.5, "K"),
        vol.Optional(CONF_FAR_TEMPERATURE): _temperature(),
        vol.Optional(CONF_VACATION_TEMPERATURE): _temperature(),
        vol.Optional(CONF_SURPLUS_DELTA): _number(0, 5, 0.5, "K"),
        vol.Optional(CONF_SURPLUS_MAX): _temperature(),
        vol.Optional(CONF_GUEST_ROOM, default=False): bool,
        vol.Required(CONF_HOLIDAY, default=HOLIDAY_SUNDAY): _choice(
            HOLIDAY_MODES, "holiday"
        ),
        # Stored in hours, shown in minutes
        vol.Optional(CONF_AWAY_DELAY): _number(0, 2880, 15, "min"),
        vol.Optional(CONF_WINDOWS): _entity(["binary_sensor", "cover"], multiple=True),
        vol.Optional(CONF_WINDOW_DELAY): _number(0, 60, 1, "min"),
        vol.Optional(CONF_WINDOW_TEMPERATURE): _temperature(),
        vol.Optional(CONF_COOLING, default=True): bool,
        vol.Optional(CONF_AUTO_FILL, default=False): bool,
        vol.Required(CONF_COOLING_MODE, default=COOLING_GROUP): _choice(
            list(COOLING_MODES), "cooling_mode"
        ),
        vol.Optional(CONF_ROOM_MODE_ENTITY): _entity(
            [
                "select",
                "input_select",
                "switch",
                "input_boolean",
                "binary_sensor",
                "sensor",
            ]
        ),
        vol.Optional(CONF_DEW_MARGIN): _number(1, 6, 0.5, "K"),
        vol.Optional(CONF_HUMIDITY_LIMIT): _number(40, 90, 1, "%"),
        vol.Optional(CONF_HUMIDITY_FLOOR): _temperature(),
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


def _label(hass: HomeAssistant, entity_id: str) -> str:
    """Return the name without the words every device has in it."""
    state = hass.states.get(entity_id)
    label = state.name if state else entity_id
    for word in ("Heizungsgruppe", "Heating group", "Thermostat"):
        label = label.replace(word, "")
    return label.strip() or entity_id


def _codes(label: str) -> set[str]:
    """Return the room codes of a name: "E 2,3,4" is E 2, E 3 and E 4."""
    match = re.match(r"([A-Z]+) ?(\d+(?:, ?\d+)*)\b", label)
    if not match:
        return set()
    return {f"{match[1]} {n.strip()}" for n in match[2].split(",")}


def own_climates(hass: HomeAssistant) -> list[str]:
    """Return the climate entities of the rooms of this integration."""
    return sorted(
        entry.entity_id
        for entry in er.async_get(hass).entities.values()
        if entry.platform == DOMAIN and entry.domain == "climate"
    )


def find_members(hass: HomeAssistant, group: str) -> list[str]:
    """Return the thermostats in the room of a heating group."""
    if _model(hass, group) != MODEL_HEATING_GROUP:
        return []
    area = area_of(hass, group)
    codes = _codes(_label(hass, group))
    own = set(own_climates(hass))
    return sorted(
        e
        for e in hass.states.async_entity_ids("climate")
        if e != group
        and e not in own
        and _model(hass, e) != MODEL_HEATING_GROUP
        and (
            (area is not None and area_of(hass, e) == area)
            or codes & _codes(_label(hass, e))
        )
    )


def _control_of(hass: HomeAssistant, group: str, members: list[str]) -> str | None:
    """Return the member whose measured values the group has taken over."""
    if len(members) == 1:
        return members[0]
    keys = ("current_temperature", "current_humidity", "min_temp", "max_temp")
    state = hass.states.get(group)
    if state is None or state.attributes.get("current_temperature") is None:
        return None
    equal = [
        e
        for e in members
        if (s := hass.states.get(e))
        and all(s.attributes.get(k) == state.attributes.get(k) for k in keys)
    ]
    return equal[0] if len(equal) == 1 else None


def group_sources(hass: HomeAssistant, group: str) -> list[str]:
    """Return the thermostats of a heating group that measure temperature.

    Only if there are at least two: one thermostat is what the group shows
    anyway, from two on their mean describes the room better.
    """
    found = [
        e
        for e in find_members(hass, group)
        if (s := hass.states.get(e))
        and number(s.attributes.get("current_temperature")) is not None
    ]
    return found if len(found) > 1 else []


def suggest_room(hass: HomeAssistant, climate: str) -> tuple[str, dict[str, Any]]:
    """Derive name, area, control sensor and panels from a thermostat."""
    label = _label(hass, climate)
    members = find_members(hass, climate)
    control = _control_of(hass, climate, members)
    data: dict[str, Any] = {
        CONF_CLIMATE: climate,
        CONF_CODE: label,
        CONF_HEATING_TYPE: HEATING_TYPES[0],
        CONF_TEMPERATURE_AGGREGATION: MEAN,
        CONF_HUMIDITY_AGGREGATION: MEAN,
    }
    if control:
        data[CONF_CONTROL_THERMOSTAT] = control
        if panels := [e for e in members if e != control]:
            data[CONF_PANELS] = panels

    registry = ar.async_get(hass)
    own = area_of(hass, climate)
    area_ids = [own] if own else [area_of(hass, e) for e in members]
    areas = [
        a for i in dict.fromkeys(area_ids) if i and (a := registry.async_get_area(i))
    ]
    if areas and own is None:
        # A group without an area: take the one of its control sensor.
        main = area_of(hass, control) if control else None
        data[CONF_AREA] = main or areas[0].id
    return " · ".join(a.name for a in areas) or label, prefill(hass, data)


def room_from_group(hass: HomeAssistant, group: str) -> ConfigSubentryData:
    """Prepare a room from a heating group."""
    title, data = suggest_room(hass, group)
    return ConfigSubentryData(
        data=data, subentry_type=SUBENTRY_ROOM, title=title, unique_id=group
    )


class HmipThermostateConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up the integration."""

    VERSION = 1
    MINOR_VERSION = 2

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
        return self.async_show_form(
            step_id="user",
            description_placeholders={"room_properties": await async_notice(self.hass)},
            data_schema=self.add_suggested_values_to_schema(
                global_schema(self.hass),
                {CONF_PERSONS: sorted(self.hass.states.async_entity_ids("person"))},
            ),
        )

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
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = check_units(
                self.hass,
                user_input,
                {
                    CONF_OUTDOOR_DEW_POINT: TEMPERATURE_UNITS,
                    CONF_OUTDOOR_TEMPERATURE: TEMPERATURE_UNITS,
                },
            )
            if not errors:
                return self.async_create_entry(data=user_input)
        return self.async_show_form(
            errors=errors,
            step_id="init",
            description_placeholders={"room_properties": await async_notice(self.hass)},
            data_schema=self.add_suggested_values_to_schema(
                options_schema(
                    self.hass, self.config_entry.options.get(CONF_PERSONS, [])
                ),
                self.config_entry.options,
            ),
        )


class RoomFlow(ConfigSubentryFlow):
    """Add or change a room."""

    def __init__(self) -> None:
        """Initialize."""
        self._windows: list[shading.Window] | None = None
        self._last_glazing: str | None = None
        self._suggestions: list[window_names.Suggestion] | None = None
        # Suggested windows still to be entered
        self._queue: list[window_names.Suggestion] = []
        # The room while it is edited, with its name
        self._values: dict[str, Any] | None = None
        self._own_id: str | None = None
        # Pages still to show for "everything"
        self._sequence: list[str] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Choose the thermostat, everything else is derived from it."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = self._check(user_input, None)
            if not errors:
                title, data = suggest_room(self.hass, user_input[CONF_CLIMATE])
                self._values = {
                    CONF_NAME: title,
                    **data,
                    **_hmip_limits(self.hass, data),
                }
                return await self.async_step_room_all()
        used = [
            e
            for s in self._get_entry().subentries.values()
            for e in (
                s.data.get(CONF_CLIMATE),
                s.data.get(CONF_CONTROL_THERMOSTAT),
                *s.data.get(CONF_PANELS, []),
            )
            if e
        ]
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_CLIMATE): sel.EntitySelector(
                        sel.EntitySelectorConfig(
                            domain="climate", exclude_entities=used
                        )
                    )
                }
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Change a room: choose a page."""
        if self._values is None:
            subentry = self._get_reconfigure_subentry()
            self._values = {
                CONF_NAME: subentry.title,
                # Empty fields are filled in only on wish.
                **(
                    prefill(self.hass, subentry.data)
                    if subentry.data.get(CONF_AUTO_FILL)
                    else _area_only(self.hass, subentry.data)
                ),
            }
            self._values.update(_hmip_limits(self.hass, self._values))
            self._own_id = subentry.subentry_id
        return self.async_show_menu(
            step_id="reconfigure",
            menu_options=[ALL_PAGES, *self._pages(), SAVE],
            description_placeholders={"room": self._values[CONF_NAME]},
        )

    async def async_step_room_all(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Go through every page."""
        self._sequence = self._pages()
        return await self._next()

    def _pages(self) -> list[str]:
        """Return the pages, cooling only if the room may cool."""
        cooling = (self._values or {}).get(CONF_COOLING, True)
        return [p for p in PAGES if p != "cooling" or cooling]

    def _falmot(self) -> str | None:
        """Return the mode entity of the actuator of the room, if one is found."""
        hub = getattr(self._get_entry(), "runtime_data", None)
        if hub is None or self._values is None or CONF_CLIMATE not in self._values:
            return None
        return hub.falmot.of(hub._thermostats(self._values))  # noqa: SLF001

    def _shared_heating(self) -> bool:
        """Return if the kind of heating comes from Room Properties."""
        hub = getattr(self._get_entry(), "runtime_data", None)
        return (
            hub is not None
            and self._values is not None
            and hub.room_properties.heating_type(self._values) is not None
        )

    async def _next(self) -> SubentryFlowResult:
        """Show the next page of "everything", or the menu, or save."""
        if self._sequence:
            return await self._page(self._sequence.pop(0), None)
        if self.source == "reconfigure":
            return await self.async_step_reconfigure()
        return await self.async_step_room_save()

    async def async_step_general(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Name, group, kind, area and limits."""
        return await self._page("general", user_input)

    async def async_step_sensors(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Control sensor, panels, temperature and humidity."""
        return await self._page("sensors", user_input)

    async def async_step_presence(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Persons, guests and setbacks."""
        return await self._page("presence", user_input)

    async def async_step_comfort(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Raises and humidity."""
        return await self._page("comfort", user_input)

    async def async_step_cooling(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Where heating or cooling comes from, dew point margin."""
        return await self._page("cooling", user_input)

    async def async_step_window_sensors(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Window contacts, then the windows for the blinds."""
        return await self._page("window_sensors", user_input)

    async def _page(
        self, page: str, user_input: dict[str, Any] | None
    ) -> SubentryFlowResult:
        """Show one page of the room, or take it over."""
        assert self._values is not None
        keys = PAGES[page]
        shared_heating = page == "general" and self._shared_heating()
        if shared_heating:
            # Changed in Room Properties; the own value stays for without it.
            keys = tuple(k for k in keys if k != CONF_HEATING_TYPE)
        errors: dict[str, str] = {}
        if user_input is not None:
            values = {k: v for k, v in self._values.items() if k not in keys}
            values.update({k: v for k, v in user_input.items() if k in keys})
            if (delay := user_input.get(CONF_AWAY_DELAY)) is not None:
                values[CONF_AWAY_DELAY] = float(delay) / 60
            errors = self._check(values, self._own_id)
            if not errors:
                self._values = values
                if (
                    page == "general"
                    and self._sequence
                    and not values.get(CONF_COOLING, True)
                ):
                    self._sequence = [p for p in self._sequence if p != "cooling"]
                if page == "general" and values.get(CONF_COOLING, True):
                    # Switched on: the cooling page comes along with "everything".
                    if self._sequence and "cooling" not in self._sequence:
                        self._sequence.insert(
                            self._sequence.index("window_sensors")
                            if "window_sensors" in self._sequence
                            else len(self._sequence),
                            "cooling",
                        )
                if page == "window_sensors":
                    # Read once: a second visit keeps what was added or removed.
                    if self._windows is None:
                        self._windows = shading.windows_of(values)
                    self._suggestions = None
                    return await self.async_step_windows()
                return await self._next()
        shown = dict(user_input or self._values)
        if user_input is None and (delay := shown.get(CONF_AWAY_DELAY)) is not None:
            shown[CONF_AWAY_DELAY] = round(float(delay) * 60)
        schema = room_schema(
            self.hass,
            [
                *self._get_entry().options.get(CONF_PERSONS, []),
                *self._values.get(CONF_ROOM_PERSONS, []),
            ],
        )
        falmot = self._falmot() if page == "cooling" else None
        if falmot:
            # The actuator decides, nothing to choose.
            keys = (CONF_DEW_MARGIN,)
        schema = vol.Schema({k: v for k, v in schema.schema.items() if k in keys})
        source = ""
        if shared_heating:
            source = (
                "Die Heizart wird in Raumeigenschaften verwaltet."
                if self.hass.config.language.startswith("de")
                else "The heating type is managed in Room Properties."
            )
        if page == "window_sensors":
            linked = linked_contacts(self.hass, self._values)
            german = self.hass.config.language.startswith("de")
            source = (
                (
                    "In der CCU schon mit den Thermostaten verknüpft, zählen dort von selbst: "
                    if german
                    else "Already linked to the thermostats in the CCU, they count there by themselves: "
                )
                + ", ".join(self._entity_name(e) for e in linked)
                if linked
                else (
                    "In der CCU ist kein Fensterkontakt mit den Thermostaten verknüpft."
                    if german
                    else "No window contact is linked to the thermostats in the CCU."
                )
            )
        if page == "cooling":
            german = self.hass.config.language.startswith("de")
            if falmot:
                source = (
                    f"Heizen oder Kühlen kommt vom FALMOT {self._entity_name(falmot)}."
                    if german
                    else f"Heating or cooling comes from the actuator {self._entity_name(falmot)}."
                )
            else:
                source = (
                    "Kein FALMOT gefunden. „Gruppe“ folgt dem globalen Heizen/Kühlen, „Allein“ einer eigenen Entität."
                    if german
                    else "No actuator found. “Group” follows the global heating/cooling, “Alone” an own entity."
                )
        return self.async_show_form(
            step_id=page,
            data_schema=self.add_suggested_values_to_schema(schema, shown),
            description_placeholders={
                "room": self._values[CONF_NAME],
                "source": source,
            },
            errors=errors,
        )

    async def async_step_room_save(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Save the room."""
        assert self._values is not None
        title, data = _split(self._values)
        return self._store(title, data)

    def _check(self, data: Mapping[str, Any], own_id: str | None) -> dict[str, str]:
        for sub in self._get_entry().subentries.values():
            if (
                sub.subentry_id != own_id
                and sub.data.get(CONF_CLIMATE) == data[CONF_CLIMATE]
            ):
                return {CONF_CLIMATE: "already_used"}
        if data[CONF_CLIMATE] in data.get(CONF_PANELS, []):
            return {CONF_PANELS: "panel_is_group"}
        if errors := check_units(
            self.hass,
            data,
            {
                CONF_TEMPERATURE_SENSORS: TEMPERATURE_UNITS,
                CONF_HUMIDITY_SENSORS: ("%",),
            },
        ):
            return errors
        low, high = data.get(CONF_MIN), data.get(CONF_MAX)
        if low is not None and high is not None and low > high:
            return {CONF_MAX: "max_below_min"}
        return {}

    def _store(self, title: str, data: dict[str, Any]) -> SubentryFlowResult:
        """Create or change the room."""
        # What the form showed counts as offered.
        sources = room_sources(self.hass, data)
        self.hass.async_create_task(self._remember(data[CONF_CLIMATE], sources))
        if self._windows is not None:
            data[CONF_WINDOW_LIST] = shading.window_items(self._windows)
            for key in (CONF_WINDOW_DIRECTIONS, CONF_GLAZING):
                data.pop(key, None)
        if self.source == "reconfigure":
            # The update listener reloads the entry.
            return self.async_update_and_abort(
                self._get_entry(),
                self._get_reconfigure_subentry(),
                title=title,
                data=data,
                unique_id=data[CONF_CLIMATE],
            )
        return self.async_create_entry(
            title=title, data=data, unique_id=data[CONF_CLIMATE]
        )

    async def _remember(self, climate: str, sources: dict[str, list[str]]) -> None:
        known = await async_get_known(self.hass)
        await known.async_add(climate, (e for ids in sources.values() for e in ids))

    async def async_step_windows(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Show the windows of the room, add or remove one."""
        assert self._windows is not None
        hub = getattr(self._get_entry(), "runtime_data", None)
        managed: list[shading.Window] = []
        source = OWN
        if hub is not None and self._values is not None:
            managed, source = hub.room_properties.windows(
                self._own_id or "", self._values, remember=False
            )
        if source != OWN:
            # Kept in Room Properties: shown here, changed there. The own list
            # stays as it is, for when Room Properties is not set up.
            own, self._windows = self._windows, managed
            try:
                listed = await self._list()
            finally:
                self._windows = own
            german = self.hass.config.language.startswith("de")
            note = (
                f"**Verwaltet in Raumeigenschaften** ([Panel öffnen]({URL_PANEL})). Die Fenster aller Bereiche dieses Raums zählen.\n\n"
                if german
                else f"**Managed in Room Properties** ([open panel]({URL_PANEL})). The windows of all areas of this room count.\n\n"
            )
            return self.async_show_menu(
                step_id="windows",
                menu_options=["windows_done"],
                description_placeholders={"windows": note + listed},
            )
        # Always offered: without suggestions it says why.
        options = ["window_suggest", "window_add"]
        if self._suggestions is None:
            self._suggestions = self._suggest()
        if self._windows:
            options.append("window_remove")
        options.append("windows_done")
        return self.async_show_menu(
            step_id="windows",
            menu_options=options,
            description_placeholders={
                "windows": f"{await self._list()}\n\n{await async_notice(self.hass)}"
            },
        )

    async def async_step_window_add(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Add a window."""
        assert self._windows is not None
        if user_input is not None:
            self._last_glazing = user_input[CONF_GLAZING]
            current = self._queue.pop(0) if self._queue else None
            self._windows.append(
                shading.Window(
                    float(user_input[CONF_AZIMUTH]) % 360,
                    float(user_input[CONF_TILT]),
                    user_input[CONF_GLAZING],
                    (user_input.get(CONF_WINDOW_NAME) or "").strip() or None,
                    tuple(user_input.get(CONF_WINDOW_ENTITIES) or ()),
                    bool(user_input.get(CONF_SUN, True)),
                )
            )
            if current is not None and self._suggestions:
                self._suggestions = [s for s in self._suggestions if s is not current]
            if self._queue:
                return await self.async_step_window_add()
            return await self.async_step_windows()
        current = self._queue[0] if self._queue else None
        name = (
            vol.Required(CONF_WINDOW_NAME, default=current.name)
            if current
            else vol.Optional(CONF_WINDOW_NAME)
        )
        return self.async_show_form(
            step_id="window_add",
            description_placeholders={"source": self._source(current)},
            data_schema=vol.Schema(
                {
                    name: sel.TextSelector(),
                    # Several contacts per window (tilted, open), and one
                    # blind may cover several windows.
                    vol.Optional(
                        CONF_WINDOW_ENTITIES,
                        default=list(current.entity_ids) if current else [],
                    ): _entity(["binary_sensor", "cover"], multiple=True),
                    vol.Optional(CONF_SUN, default=True): bool,
                    vol.Required(CONF_AZIMUTH, default=180): _number(0, 359, 1, "°"),
                    vol.Required(CONF_TILT, default=90): _number(0, 90, 1, "°"),
                    vol.Required(CONF_GLAZING, default=self._glazing()): _choice(
                        list(GLAZING), "glazing"
                    ),
                }
            ),
        )

    async def async_step_window_remove(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Remove windows."""
        assert self._windows is not None
        if user_input is not None:
            remove = {int(i) for i in user_input.get(CONF_REMOVE, [])}
            self._windows = [w for i, w in enumerate(self._windows) if i not in remove]
            return await self.async_step_windows()
        labels = await self._labels()
        return self.async_show_form(
            step_id="window_remove",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_REMOVE): sel.SelectSelector(
                        sel.SelectSelectorConfig(
                            options=[
                                sel.SelectOptionDict(value=str(i), label=label)
                                for i, label in enumerate(labels)
                            ],
                            multiple=True,
                            mode=sel.SelectSelectorMode.LIST,
                        )
                    )
                }
            ),
        )

    async def async_step_window_suggest(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Choose windows suggested from contacts and blinds of the room."""
        suggestions = self._suggestions or []
        if user_input is not None:
            chosen = {int(i) for i in user_input.get(CONF_SUGGESTIONS, [])}
            self._queue = [s for i, s in enumerate(suggestions) if i in chosen]
            if self._queue:
                return await self.async_step_window_add()
            return await self.async_step_windows()
        if not suggestions:
            return self.async_show_form(
                step_id="window_suggest_none",
                description_placeholders={"area": self._area_name()},
            )
        options = [
            sel.SelectOptionDict(
                value=str(i),
                label=f"{s.name} ({', '.join(self._entity_name(e) for e in s.entity_ids)})",
            )
            for i, s in enumerate(suggestions)
        ]
        return self.async_show_form(
            step_id="window_suggest",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_SUGGESTIONS, default=[o["value"] for o in options]
                    ): sel.SelectSelector(
                        sel.SelectSelectorConfig(
                            options=options,
                            multiple=True,
                            mode=sel.SelectSelectorMode.LIST,
                        )
                    )
                }
            ),
        )

    def _source(self, current: window_names.Suggestion | None) -> str:
        """Return where a suggested window comes from, empty for an own one."""
        if current is None:
            return ""
        names = ", ".join(self._entity_name(e) for e in current.entity_ids)
        german = self.hass.config.language.startswith("de")
        return f"{'Vorschlag aus' if german else 'Suggested from'}: {names}"

    async def async_step_window_suggest_none(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Nothing to suggest: back to the windows."""
        return await self.async_step_windows()

    def _area_name(self) -> str:
        area = room_area(self.hass, self._values or {})
        return area.name if area else "–"

    def _entity_name(self, entity_id: str) -> str:
        state = self.hass.states.get(entity_id)
        return state.name if state else entity_id

    def _suggest(self) -> list[window_names.Suggestion]:
        """Suggest windows from the contacts and blinds of the room."""
        assert self._values is not None
        title, data = self._values[CONF_NAME], self._values
        entity_ids = [
            *window_entities(self.hass, data),
            *(
                e
                for e in data.get(CONF_WINDOWS, [])
                if e.split(".", 1)[0] in WINDOW_DOMAINS
            ),
        ]
        used = {e for w in self._windows or [] for e in w.entities}
        entity_ids = [
            e
            for i, e in enumerate(entity_ids)
            if e not in used and e not in entity_ids[:i]
        ]
        area = room_area(self.hass, data)
        remove = [title, *(data.get(CONF_CODE) or "").split(",")]
        if area:
            remove += [area.name, *area.name.split(" - ")]
        # Commas or semicolons, quotes are forgiven.
        words = [
            w.strip(" \"'„“”")
            for w in re.split(
                r"[,;]", self._get_entry().options.get(CONF_NAME_WORDS) or ""
            )
        ]
        fallback = "Fenster" if self.hass.config.language.startswith("de") else "Window"
        return window_names.suggest(
            [(e, self._entity_name(e)) for e in entity_ids],
            remove=[r.strip() for r in remove if r and r.strip()],
            extra_words=[w for w in words if w],
            # A window without contacts or blinds hides no suggestion.
            known=[w.name for w in self._windows or [] if w.name and w.entities],
            fallback=fallback,
        )

    async def async_step_windows_done(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Back to the menu, or on to the next page."""
        return await self._next()

    def _glazing(self) -> str:
        """Return the glazing chosen last, for a new window."""
        if self._last_glazing:
            return self._last_glazing
        for window in reversed(self._windows or []):
            if window.glazing:
                return window.glazing
        for sub in reversed(list(self._get_entry().subentries.values())):
            for window in reversed(shading.windows_of(sub.data)):
                if window.glazing:
                    return window.glazing
        return self._get_entry().options.get(CONF_GLAZING, DEFAULT_GLAZING)

    async def _labels(self) -> list[str]:
        """Return a line per window in the language of the user."""
        language = self.hass.config.language
        texts = await translation.async_get_translations(
            self.hass, language, "selector", [DOMAIN]
        )
        default = self._get_entry().options.get(CONF_GLAZING, DEFAULT_GLAZING)
        roof = "Dachfenster" if language.startswith("de") else "roof window"
        lines = []
        for i, w in enumerate(self._windows or []):
            glazing = w.glazing or default
            name = texts.get(
                f"component.{DOMAIN}.selector.glazing.options.{glazing}", glazing
            )
            tilt = f", {roof} {w.tilt:.0f}°" if w.tilt < 90 else ""
            if not w.sun:
                tilt += ", ohne Sonne" if language.startswith("de") else ", no sun"
            title = f"{w.name} – " if w.name else ""
            points = (
                (
                    "Nord",
                    "Nordost",
                    "Ost",
                    "Südost",
                    "Süd",
                    "Südwest",
                    "West",
                    "Nordwest",
                )
                if language.startswith("de")
                else (
                    "north",
                    "northeast",
                    "east",
                    "southeast",
                    "south",
                    "southwest",
                    "west",
                    "northwest",
                )
            )
            point = points[round(w.azimuth / 45) % 8]
            lines.append(f"{i + 1}: {title}{point} ({w.azimuth:.0f}°){tilt}, {name}")
        return lines

    async def _list(self) -> str:
        lines = await self._labels()
        return "\n".join(f"- {line}" for line in lines) if lines else "–"


WINDOW_DOMAINS = ("cover", "binary_sensor")
COVER_CLASSES = (None, "window", "shutter", "blind", "awning", "curtain", "shade")
CONTACT_CLASSES = ("window", "opening")


def _in_area(
    hass: HomeAssistant, data: Mapping[str, Any], domains: Iterable[str]
) -> list[tuple[er.RegistryEntry, str | None]]:
    """Return the entities in the area of a room with their device class."""
    area = room_area(hass, data)
    if area is None:
        return []
    entities = er.async_get(hass)
    devices = dr.async_get(hass)
    found: list[tuple[er.RegistryEntry, str | None]] = []
    for entry in entities.entities.values():
        if entry.domain not in domains or entry.disabled_by:
            continue
        area_id = entry.area_id
        if area_id is None and entry.device_id:
            device = devices.async_get(entry.device_id)
            area_id = device.area_id if device else None
        if area_id != area.id:
            continue
        state = hass.states.get(entry.entity_id)
        device_class = (
            (state.attributes.get("device_class") if state else None)
            or entry.device_class
            or entry.original_device_class
        )
        found.append((entry, device_class))
    return sorted(found, key=lambda f: f[0].entity_id)


def window_entities(hass: HomeAssistant, data: Mapping[str, Any]) -> list[str]:
    """Return the contacts and blinds in the area of a room."""
    return [
        entry.entity_id
        for entry, device_class in _in_area(hass, data, WINDOW_DOMAINS)
        if device_class
        in (COVER_CLASSES if entry.domain == "cover" else CONTACT_CLASSES)
    ]


# Sensors that measure something else than the air of the room
NOT_ROOM_AIR = (
    "taupunkt",
    "dew",
    "frost",
    "hitze",
    "heat",
    "humidex",
    "index",
    "gefühlt",
    "gefuhlt",
    "feels",
    "apparent",
    "soll",
    "target",
    "setpoint",
    "aussen",
    "außen",
    "outdoor",
    "outside",
    "abluft",
    "zuluft",
    "fortluft",
    "exhaust",
    "supply",
    "lüfter",
    "lufter",
    "luefter",
    "spreizung",
    "absolut",
    "min",
    "max",
    "durchschnitt",
    "average",
    "mean",
    "wasser",
    "water",
    "vorlauf",
    "rücklauf",
    "rucklauf",
    "flow",
    "cpu",
    "battery",
    "batterie",
    "chip",
    "board",
)
# Integrations whose sensors are calculated from others
DERIVED_PLATFORMS = (
    DOMAIN,
    "thermal_comfort",
    "derivative",
    "statistics",
    "min_max",
    "filter",
    "trend",
    "utility_meter",
    "integration",
)


def _room_air(hass: HomeAssistant, entry: er.RegistryEntry) -> bool:
    """Return if a sensor plausibly measures the air of the room."""
    if entry.platform in DERIVED_PLATFORMS:
        return False
    state = hass.states.get(entry.entity_id)
    text = " ".join(
        filter(
            None,
            (
                entry.entity_id,
                state.name if state else None,
                entry.original_name,
                entry.name,
            ),
        )
    ).casefold()
    tokens = set(re.split(r"[^0-9a-zäöüß]+", text))
    for word in NOT_ROOM_AIR:
        if (len(word) <= 5 and word in tokens) or (len(word) > 5 and word in text):
            return False
    if entry.device_id:
        # Thermostats count through their climate entity.
        for other in er.async_entries_for_device(er.async_get(hass), entry.device_id):
            if other.domain == "climate":
                return False
    return True


def room_sources(hass: HomeAssistant, data: Mapping[str, Any]) -> dict[str, list[str]]:
    """Return the sensors and contacts that suit a room.

    Temperature: the heating group, or its thermostats if two or more
    measure, and further sensors of the room air in its area. Humidity: the
    group if it measures, and such sensors. Window contacts: contacts and
    motorized windows in its area.
    """
    group = data[CONF_CLIMATE]
    group_state = hass.states.get(group)
    temperature = group_sources(hass, group) or [group]
    humidity = (
        [group]
        if group_state is not None
        and number(group_state.attributes.get("current_humidity")) is not None
        else []
    )
    for entry, device_class in _in_area(hass, data, ("sensor",)):
        state = hass.states.get(entry.entity_id)
        unit = state.attributes.get("unit_of_measurement") if state else None
        if not _room_air(hass, entry):
            continue
        if device_class == "temperature" and unit in TEMPERATURE_UNITS:
            temperature.append(entry.entity_id)
        elif device_class == "humidity" and unit == "%":
            humidity.append(entry.entity_id)
    linked = set(linked_contacts(hass, data))
    windows = [
        entry.entity_id
        for entry, device_class in _in_area(hass, data, WINDOW_DOMAINS)
        if entry.platform != DOMAIN
        # Linked to a thermostat in the CCU: they count there by themselves.
        and entry.entity_id not in linked
        and (
            (entry.domain == "binary_sensor" and device_class in CONTACT_CLASSES)
            or (entry.domain == "cover" and device_class == "window")
        )
    ]
    return {
        CONF_TEMPERATURE_SENSORS: temperature,
        CONF_HUMIDITY_SENSORS: humidity,
        CONF_WINDOWS: windows,
    }


def _area_only(hass: HomeAssistant, data: Mapping[str, Any]) -> dict[str, Any]:
    """Return the room with only its area filled in."""
    filled = dict(data)
    if not filled.get(CONF_AREA) and (area := room_area(hass, data)):
        filled[CONF_AREA] = area.id
    return filled


def linked_contacts(hass: HomeAssistant, data: Mapping[str, Any]) -> list[str]:
    """Return the window contacts linked to the thermostats of a room in the CCU."""
    if CONF_CLIMATE not in data:
        return []
    for entry in hass.config_entries.async_entries(DOMAIN):
        hub = getattr(entry, "runtime_data", None)
        if hub is not None and hasattr(hub, "falmot"):
            return hub.falmot.contacts(hub._thermostats(data))  # noqa: SLF001
    return []


def prefill(hass: HomeAssistant, data: Mapping[str, Any]) -> dict[str, Any]:
    """Return the room with its empty fields filled in, for the form."""
    filled = dict(data)
    if not filled.get(CONF_AREA) and (area := room_area(hass, data)):
        filled[CONF_AREA] = area.id
    for key, entity_ids in room_sources(hass, data).items():
        if not filled.get(key) and entity_ids:
            filled[key] = entity_ids
    return filled


# The pages of a room, in the order of "everything"
PAGES: dict[str, tuple[str, ...]] = {
    "general": (
        CONF_NAME,
        CONF_CODE,
        CONF_CLIMATE,
        CONF_HEATING_TYPE,
        CONF_AREA,
        CONF_MORE_AREAS,
        CONF_MIN,
        CONF_MAX,
        CONF_COOLING,
    ),
    "sensors": (
        CONF_CONTROL_THERMOSTAT,
        CONF_PANELS,
        CONF_TEMPERATURE_SENSORS,
        CONF_TEMPERATURE_AGGREGATION,
        CONF_HUMIDITY_SENSORS,
        CONF_HUMIDITY_AGGREGATION,
        CONF_AUTO_FILL,
    ),
    "presence": (
        CONF_ROOM_PERSONS,
        CONF_GUEST_ROOM,
        CONF_HOLIDAY,
        CONF_WORK_DELTA,
        CONF_AWAY_DELTA,
        CONF_FAR_TEMPERATURE,
        CONF_VACATION_TEMPERATURE,
        CONF_AWAY_DELAY,
        CONF_WINDOW_TEMPERATURE,
    ),
    "comfort": (
        CONF_SURPLUS_DELTA,
        CONF_SURPLUS_MAX,
        CONF_HUMIDITY_LIMIT,
        CONF_HUMIDITY_FLOOR,
    ),
    # Only with cooling on; without an actuator found, also where heating or
    # cooling comes from
    "cooling": (CONF_COOLING_MODE, CONF_ROOM_MODE_ENTITY, CONF_DEW_MARGIN),
    "window_sensors": (CONF_WINDOWS, CONF_WINDOW_DELAY),
}
ALL_PAGES = "room_all"
SAVE = "room_save"


def _hmip_limits(hass: HomeAssistant, data: Mapping[str, Any]) -> dict[str, float]:
    """Return min and max of the thermostat, for empty fields."""
    state = hass.states.get(data.get(CONF_CLIMATE, ""))
    if state is None:
        return {}
    found = {
        CONF_MIN: number(state.attributes.get("min_temp")),
        CONF_MAX: number(state.attributes.get("max_temp")),
    }
    return {k: v for k, v in found.items() if v is not None and data.get(k) is None}


def _split(user_input: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    data = dict(user_input)
    data.pop(CONF_EDIT_WINDOWS, None)
    return data.pop(CONF_NAME), data

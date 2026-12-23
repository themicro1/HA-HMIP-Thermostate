"""Aggregation, dew point and offset calculations."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
import math

MEAN = "mean"
MINIMUM = "min"
MAXIMUM = "max"
AGGREGATIONS = (MEAN, MINIMUM, MAXIMUM)

OFFSET_STEP = 0.5
OFFSET_LIMIT = 3.5


def round_step(value: float, step: float = 0.5) -> float:
    """Round half up to the step of the thermostat."""
    return math.floor(value / step + 0.5) * step


def aggregate(values: Iterable[float | None], how: str) -> float | None:
    """Combine sensor values and ignore missing ones."""
    valid = [value for value in values if value is not None and math.isfinite(value)]
    if not valid:
        return None
    if how == MINIMUM:
        return min(valid)
    if how == MAXIMUM:
        return max(valid)
    return sum(valid) / len(valid)


def dew_point(temperature: float, humidity: float) -> float | None:
    """Return the dew point in °C (Magnus formula)."""
    if not 0 < humidity <= 100:
        return None
    gamma = math.log(humidity / 100) + 17.62 * temperature / (243.12 + temperature)
    return 243.12 * gamma / (17.62 - gamma)


def felt_temperature(temperature: float, humidity: float) -> float | None:
    """Return the apparent temperature indoors in °C (Steadman, without wind)."""
    if not 0 < humidity <= 100:
        return None
    saturation = 6.105 * math.exp(17.27 * temperature / (237.7 + temperature))
    return temperature + 0.33 * humidity / 100 * saturation - 4.0


def weather_dew_point(attributes: Mapping[str, object]) -> float | None:
    """Return the dew point in °C from the attributes of a weather entity.

    Uses the attribute dew_point if the weather integration provides it
    (Met.no does), otherwise the Magnus formula on temperature and humidity.
    """

    def finite(value: object) -> float | None:
        try:
            result = float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return None
        return result if math.isfinite(result) else None

    fahrenheit = str(attributes.get("temperature_unit", "")).endswith("F")

    def celsius(value: float) -> float:
        return (value - 32) * 5 / 9 if fahrenheit else value

    dew = finite(attributes.get("dew_point"))
    if dew is not None:
        return celsius(dew)
    temperature = finite(attributes.get("temperature"))
    humidity = finite(attributes.get("humidity"))
    if temperature is None or humidity is None:
        return None
    return dew_point(celsius(temperature), humidity)


def absolute_humidity(temperature: float, humidity: float) -> float | None:
    """Return the absolute humidity in g/m³."""
    if not 0 < humidity <= 100:
        return None
    pressure = 6.112 * math.exp(17.62 * temperature / (243.12 + temperature))
    return 216.7 * pressure * humidity / 100 / (273.15 + temperature)


@dataclass(frozen=True, slots=True)
class DewPoint:
    """Worst case dew point and the sensors it comes from."""

    value: float
    temperature_source: str
    humidity_source: str
    absolute_humidity: float | None


def worst_dew_point(
    temperatures: Mapping[str, float | None], humidities: Mapping[str, float | None]
) -> DewPoint | None:
    """Return the highest dew point of all sensor combinations."""
    best: DewPoint | None = None
    for t_source, temperature in temperatures.items():
        for h_source, humidity in humidities.items():
            if temperature is None or humidity is None:
                continue
            value = dew_point(temperature, humidity)
            if value is not None and (best is None or value > best.value):
                best = DewPoint(
                    value, t_source, h_source, absolute_humidity(temperature, humidity)
                )
    return best


@dataclass(frozen=True, slots=True)
class OffsetSuggestion:
    """Suggested TEMPERATURE_OFFSET of the control thermostat."""

    current: float
    suggested: float
    difference: float
    limit_reached: bool


def suggest_offset(current: float, difference: float) -> OffsetSuggestion:
    """Suggest an offset.

    difference is room temperature minus control sensor, where the control
    sensor already includes the current offset.
    """
    if abs(difference) < OFFSET_STEP:
        return OffsetSuggestion(current, current, difference, False)
    wanted = round_step(current + difference, OFFSET_STEP)
    suggested = max(-OFFSET_LIMIT, min(OFFSET_LIMIT, wanted))
    return OffsetSuggestion(current, suggested, difference, suggested != wanted)

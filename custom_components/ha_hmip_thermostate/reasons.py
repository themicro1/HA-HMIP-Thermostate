"""Reason texts in the language of Home Assistant."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from .const import DOMAIN


async def async_load(hass: HomeAssistant) -> dict[str, str]:
    """Load the texts, English fills the gaps."""
    texts = await async_get_translations(hass, hass.config.language, "common", [DOMAIN])
    prefix = f"component.{DOMAIN}.common."
    return {key.removeprefix(prefix): text for key, text in texts.items()}


def _temperature(value: float | None, separator: str) -> str:
    return (
        "–"
        if value is None
        else f"{value:.1f}".replace(".", separator).replace("-", "−")
    )


def room_reason(texts: Mapping[str, str], room: Mapping[str, Any]) -> str:
    """Return the short reason of a room."""
    params = room["reason_params"]
    key = f"reason_{room['reason']}"
    if params.get("persons") and f"{key}_persons" in texts:
        key = f"{key}_persons"
    separator = texts.get("decimal_separator", ".")
    text = texts.get(key, key)
    value = params.get("value")
    holiday = params.get("holiday") or texts.get(
        f"holiday_{params.get('holiday_key')}", ""
    )
    until = dt_util.parse_datetime(params.get("until") or "")
    for name, shown in (
        ("plan", _temperature(room["plan"], separator)),
        ("device", _temperature(room["device_target"], separator)),
        ("value", _temperature(value, separator)),
        ("until", f"{until:%H:%M}" if until else ""),
        ("stage", str(params.get("stage", ""))),
        ("persons", str(params.get("persons", ""))),
        ("holiday", holiday),
    ):
        text = text.replace(f"{{{name}}}", shown)
    if surplus := params.get("surplus"):
        text += " · " + _surplus(texts, surplus, separator)
    return text


def _surplus(
    texts: Mapping[str, str], surplus: Mapping[str, Any], separator: str
) -> str:
    """Return the part for a raise on top of the deciding step."""
    if stage := surplus.get("stage"):
        key = "reason_add_surplus_stage"
        return texts.get(key, key).replace("{stage}", str(stage))
    value = surplus.get("value")
    shown = _temperature(value, separator)
    if value is not None and value > 0:
        shown = f"+{shown}"
    key = "reason_add_surplus"
    return texts.get(key, key).replace("{value}", shown)

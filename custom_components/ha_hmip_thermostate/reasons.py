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
    key = f"reason_{room['reason']}"
    separator = texts.get("decimal_separator", ".")
    text = texts.get(key, key)
    params = room["reason_params"]
    value = params.get("value")
    until = dt_util.parse_datetime(params.get("until") or "")
    for name, shown in (
        ("plan", _temperature(room["plan"], separator)),
        ("device", _temperature(room["device_target"], separator)),
        ("value", _temperature(value, separator)),
        ("until", f"{until:%H:%M}" if until else ""),
        ("stage", str(params.get("stage", ""))),
    ):
        text = text.replace(f"{{{name}}}", shown)
    return text

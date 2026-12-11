"""Reason texts in the language of Home Assistant."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.translation import async_get_translations

from .const import DOMAIN


async def async_load(hass: HomeAssistant) -> dict[str, str]:
    """Load the texts, English fills the gaps."""
    texts = await async_get_translations(hass, hass.config.language, "common", [DOMAIN])
    prefix = f"component.{DOMAIN}.common."
    return {key.removeprefix(prefix): text for key, text in texts.items()}


def _temperature(value: float | None, separator: str) -> str:
    return "–" if value is None else f"{value:.1f}".replace(".", separator)


def room_reason(texts: Mapping[str, str], room: Mapping[str, Any]) -> str:
    """Return the short reason of a room."""
    key = f"reason_{room['reason']}"
    separator = texts.get("decimal_separator", ".")
    text = texts.get(key, key)
    for name, value in (("plan", room["plan"]), ("device", room["device_target"])):
        text = text.replace(f"{{{name}}}", _temperature(value, separator))
    return text

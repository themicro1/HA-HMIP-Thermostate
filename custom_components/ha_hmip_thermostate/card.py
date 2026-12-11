"""Delivers the Lovelace card."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN, VERSION

CARD = "hmip-thermostate-card.js"


async def async_register_card(hass: HomeAssistant) -> None:
    """Serve the card and load it in every dashboard."""
    from homeassistant.components.frontend import add_extra_js_url  # noqa: PLC0415

    url = f"/{DOMAIN}/{CARD}"
    path = Path(__file__).parent / "www" / CARD
    await hass.http.async_register_static_paths(
        [StaticPathConfig(url, str(path), cache_headers=True)]
    )
    add_extra_js_url(hass, f"{url}?v={VERSION}")

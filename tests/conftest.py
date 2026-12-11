"""Shared fixtures."""

from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ha_hmip_thermostate.const import DOMAIN
from homeassistant.config_entries import ConfigSubentryData

GROUP = "climate.group"
PANEL = "climate.panel"
SCHEDULE = {
    day: {
        "base_temperature": 17.0,
        "periods": [{"starttime": "06:00", "endtime": "22:00", "temperature": 20.0}],
    }
    for day in (
        "MONDAY",
        "TUESDAY",
        "WEDNESDAY",
        "THURSDAY",
        "FRIDAY",
        "SATURDAY",
        "SUNDAY",
    )
}


@pytest.fixture(autouse=True)
def _integration(hass, enable_custom_integrations):
    """Load the integration without a real frontend."""
    hass.config.components.update(
        {"frontend", "http", "websocket_api", "homematicip_local"}
    )
    with (
        patch("custom_components.ha_hmip_thermostate.async_register_card"),
        patch("custom_components.ha_hmip_thermostate.async_register_commands"),
    ):
        yield


def set_climate(hass, entity_id, target, state="heat", **attributes):
    """Create or change a thermostat."""
    hass.states.async_set(
        entity_id,
        state,
        {
            "temperature": target,
            "current_temperature": 21.0,
            "current_humidity": 45,
            "min_temp": 5.0,
            "max_temp": 23.0,
            "target_temp_step": 0.5,
            "schedule_data": SCHEDULE,
            "current_schedule_profile": "P1",
            "temperature_offset": 0.0,
            **attributes,
        },
    )


@pytest.fixture
async def entry(hass, freezer):
    """Set up one room with a panel."""
    # A fixed start, so that timers of the setup are not in the future of
    # the times the tests move to.
    freezer.move_to("2026-12-11 09:00:00+00:00")
    await hass.config.async_set_time_zone("Europe/Berlin")
    hass.config.language = "de"
    set_climate(hass, GROUP, 21.5)
    set_climate(hass, PANEL, 21.5, max_temp=22.0)
    config = MockConfigEntry(
        domain=DOMAIN,
        subentries_data=[
            ConfigSubentryData(
                data={"climate": GROUP, "panels": [PANEL]},
                subentry_type="room",
                title="Wohnen",
                unique_id=GROUP,
            )
        ],
    )
    config.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config.entry_id)
    await hass.async_block_till_done()
    return config

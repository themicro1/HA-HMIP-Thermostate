"""Blinds recommendation."""

import pytest

from custom_components.ha_hmip_thermostate.core import shading

from .conftest import GROUP, set_climate
from .test_integration import room_of, set_options, tick

SOUTH = shading.Window(180)


def test_parse_windows():
    assert shading.parse_windows("180, 225/35") == [
        shading.Window(180),
        shading.Window(225, 35),
    ]
    assert shading.parse_windows("") == []
    with pytest.raises(ValueError):
        shading.parse_windows("süd")


def test_incidence():
    # Noon in winter, low sun from the south
    assert shading.incidence(SOUTH, 17, 180) > 0.9
    # Sun from the north does not hit a south window.
    assert shading.incidence(SOUTH, 30, 0) == 0
    # A roof window facing north still gets the high summer sun.
    assert shading.incidence(shading.Window(0, 35), 60, 180) > 0.2
    assert shading.incidence(SOUTH, -5, 180) == 0


def recommend(**kwargs):
    values = {
        "cooling": False,
        "room": 20.0,
        "target": 21.0,
        "radiation": 500.0,
        "u_value": 1.1,
        "g_value": 0.6,
    } | kwargs
    elevation = values.pop("elevation", 20)
    azimuth = values.pop("azimuth", 180)
    return shading.recommend([SOUTH], elevation, azimuth, **values)


def test_recommend():
    assert recommend().state == shading.OPEN
    assert recommend().reason == "sun_heats"
    assert recommend(room=21.5).state == shading.SHADE
    assert recommend(cooling=True).state == shading.SHADE
    assert recommend(radiation=50).reason == "cloudy"
    assert recommend(azimuth=0).reason == "no_sun"
    assert recommend(elevation=-3).state == shading.CLOSED
    assert recommend(elevation=-3, cooling=True).state == shading.OPEN
    assert shading.recommend([], 20, 180, cooling=False, room=None, target=None) is None


async def test_shading_sensor(hass, freezer, entry):
    room = next(iter(entry.subentries.values()))
    hass.states.async_set("sun.sun", "above_horizon", {"elevation": 15, "azimuth": 180})
    hass.states.async_set("sensor.radiation", "400")
    hass.config_entries.async_update_subentry(
        entry, room, data={**room.data, "window_directions": "180"}
    )
    await set_options(hass, freezer, entry, solar_radiation="sensor.radiation")
    freezer.move_to("2026-12-11 11:00:00+00:00")
    set_climate(hass, GROUP, 20.0, "auto", current_temperature=19.0)
    await tick(hass, freezer, 61)
    state = hass.states.get("sensor.hmip_wohnen_rollo_empfehlung")
    assert state.state == "open"
    assert state.attributes["reason"] == "sun_heats"
    assert room_of(entry)["shading"]["sunny_windows"] == [0]

    set_climate(hass, GROUP, 20.0, "auto", current_temperature=21.0)
    await tick(hass, freezer, 6)
    assert hass.states.get("sensor.hmip_wohnen_rollo_empfehlung").state == "shade"


def test_balance():
    # Winter noon, sun from the south, 0 °C outside: the sun wins clearly.
    sunny = recommend(elevation=17, radiation=300, outdoor=0.0)
    assert sunny.state == shading.OPEN
    assert sunny.gain > 300 and sunny.loss == 24
    # Sun just grazing the window and a cold night outside: the loss wins.
    grazing = recommend(
        azimuth=100, elevation=5, radiation=210, outdoor=-15.0, u_value=2.8
    )
    assert grazing.reason == "loss_exceeds_gain"
    assert grazing.state == shading.CLOSED
    # Overcast and cold: only light from the sky
    grey = recommend(radiation=60, outdoor=-5.0)
    assert grey.state == shading.CLOSED
    assert (grey.gain, grey.loss) == (18, 31)
    # Overcast but mild: the sky light is enough.
    assert recommend(radiation=150, outdoor=15.0).state == shading.OPEN
    # Warm enough: the balance does not matter.
    assert recommend(radiation=60, outdoor=-5.0, room=22.0).state == shading.OPEN


def test_clear_sky_draws_heat():
    def loss(tilt, clouds):
        window = [shading.Window(180, tilt)]
        return shading.diffuse_balance(window, 0, 20, 1.1, 0.6, clouds)[1]

    # Overcast or fog: only the U value
    assert loss(90, 100) == loss(35, 100) == 22
    # Clear sky: the roof window loses clearly more than the upright one.
    assert loss(90, 0) == 27
    assert loss(35, 0) == 31
    assert loss(0, 0) == 32

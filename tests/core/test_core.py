"""Tests of the pure calculation code."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from custom_components.ha_hmip_thermostate.core.climate_math import (
    aggregate,
    dew_point,
    round_step,
    suggest_offset,
    weather_dew_point,
    worst_dew_point,
)
from custom_components.ha_hmip_thermostate.core.engine import Request, calculate
from custom_components.ha_hmip_thermostate.core.override import (
    Conditions,
    override_end,
    party_end,
)
from custom_components.ha_hmip_thermostate.core.presence import person_level, room_level
from custom_components.ha_hmip_thermostate.core.profiles import shifted
from custom_components.ha_hmip_thermostate.core.schedule import (
    WEEKDAYS,
    day_blocks,
    next_switch_point,
    temperature_at,
)

TZ = ZoneInfo("Europe/Berlin")
WORKDAY = {
    "base_temperature": 17.0,
    "periods": [
        {"starttime": "06:00", "endtime": "09:00", "temperature": 21.0},
        {"starttime": "17:00", "endtime": "22:00", "temperature": 21.0},
    ],
}
WEEKEND = {
    "base_temperature": 21.0,
    "periods": [
        {"starttime": "00:00", "endtime": "06:00", "temperature": 17.0},
        {"starttime": "22:00", "endtime": "24:00", "temperature": 17.0},
    ],
}
PLAN = {day: WORKDAY for day in WEEKDAYS[:5]} | {day: WEEKEND for day in WEEKDAYS[5:]}
CONSTANT = {day: {"base_temperature": 20.0, "periods": []} for day in WEEKDAYS}


def at(day: int, hour: int, minute: int = 0) -> datetime:
    """December 2026: the 11th is a Friday."""
    return datetime(2026, 12, day, hour, minute, tzinfo=TZ)


@pytest.mark.parametrize(
    ("when", "expected"),
    [
        (at(11, 5, 59), 17.0),
        (at(11, 6), 21.0),
        (at(11, 9), 17.0),
        (at(11, 23, 59), 17.0),
        (at(12, 12), 21.0),
        (at(12, 22), 17.0),
    ],
)
def test_temperature_at(when, expected):
    assert temperature_at(PLAN, when) == expected


def test_blocks_are_gapless():
    blocks = day_blocks(PLAN, 5)
    assert [(b.start, b.end, b.temperature) for b in blocks] == [
        (0, 360, 17.0),
        (360, 1320, 21.0),
        (1320, 1440, 17.0),
    ]


def test_next_switch_point():
    point = next_switch_point(PLAN, at(11, 14))
    assert (point.at, point.temperature) == (at(11, 17), 21.0)
    # Friday 22:00 to Saturday 06:00 stays at 17, midnight is no switch point.
    assert next_switch_point(PLAN, at(11, 23)).at == at(12, 6)
    assert next_switch_point(CONSTANT, at(11, 14)) is None


@pytest.mark.parametrize(
    "bad",
    [
        None,
        {},
        "x",
        {"FRIDAY": None},
        {"FRIDAY": {"base_temperature": "x"}},
        {"FRIDAY": {"base_temperature": 17, "periods": [{"starttime": "25:00"}]}},
    ],
)
def test_unreadable_schedule(bad):
    assert temperature_at(bad, at(11, 12)) is None
    assert next_switch_point(bad, at(11, 12)) is None


def test_aggregate():
    assert aggregate([20.0, None, 22.0], "mean") == 21.0
    assert aggregate([20.0, 22.0], "min") == 20.0
    assert aggregate([20.0, 22.0], "max") == 22.0
    assert aggregate([None, float("nan")], "mean") is None


def test_dew_point():
    assert dew_point(20, 50) == pytest.approx(9.3, abs=0.1)
    assert dew_point(20, 0) is None
    worst = worst_dew_point({"a": 20.0, "b": 21.9}, {"a": 42.0, "fan": 46.0, "x": None})
    assert (worst.temperature_source, worst.humidity_source) == ("b", "fan")
    assert worst.value == pytest.approx(dew_point(21.9, 46))
    assert worst_dew_point({"a": None}, {"a": 42.0}) is None


def test_round_step():
    assert [round_step(v) for v in (20.24, 20.25, 20.75, -0.75)] == [
        20.0,
        20.5,
        21.0,
        -0.5,
    ]


def test_offset():
    assert suggest_offset(0.0, -0.7).suggested == -0.5
    assert suggest_offset(1.5, 0.4).suggested == 1.5
    limit = suggest_offset(3.0, 2.0)
    assert (limit.suggested, limit.limit_reached) == (3.5, True)


def step(result, key):
    return next(s for s in result.steps if s.key == key)


def test_plan_only():
    result = calculate(20.5, minimum=7, maximum=23)
    assert result.target == 20.5
    assert step(result, "limits").reason == "limits_ok"


def test_no_plan():
    result = calculate(None, {"presence": Request(-1, relative=True)})
    assert result.target is None
    assert step(result, "plan").reason == "plan_missing"


def test_precedence():
    result = calculate(
        21.0,
        {"window": Request(12), "presence": Request(-1.5, relative=True)},
    )
    assert result.target == 12
    assert step(result, "presence").state == "superseded"
    result = calculate(
        21.0,
        {"window": Request(12), "presence": Request(-1.5, relative=True)},
        order=("presence", "window"),
    )
    assert result.target == 19.5


def test_surplus():
    assert calculate(20.0, {"surplus": Request(1)}).target == 21.0
    away = {"presence": Request(-1.5, relative=True), "surplus": Request(1)}
    assert calculate(20.0, away).target == 19.5
    manual = {"override": Request(19), "surplus": Request(1)}
    assert calculate(20.0, manual).target == 19.0


def test_limits():
    result = calculate(22.5, {"surplus": Request(2)}, minimum=7, maximum=23)
    assert result.target == 23
    assert step(result, "limits").reason == "limits_max"
    result = calculate(22.0, {"override": Request(4.5)}, minimum=7, maximum=23)
    assert result.target == 7
    assert step(result, "limits").reason == "limits_min"


def test_first_condition_ends_the_override():
    start, switch = at(11, 13), at(11, 17)
    assert override_end(start, switch, Conditions(hours=3)) == at(11, 16)
    assert override_end(start, switch, Conditions(hours=5)) == switch
    assert override_end(start, switch, Conditions(None, switch_point=False)) is None


def test_party_over_midnight():
    assert party_end(at(11, 20), 1, 0) == at(12, 1)
    assert party_end(at(11, 20), 23, 30) == at(11, 23, 30)


def test_presence():
    assert person_level(None, 500, {"EFAG"}, 30) == 0
    assert person_level("EFAG", 10, {"EFAG"}, 30) == 1
    assert person_level("not_home", None, {"EFAG"}, 30) == 2
    assert person_level("EFAG", 40, {"EFAG"}, 30) == 3
    assert room_level([3, 1, 2]) == 1
    assert room_level([]) == 0


def test_shifted_profile():
    work = shifted(PLAN, -1.0, 5, 23)
    assert work["MONDAY"] == {
        "base_temperature": 16.0,
        "periods": [
            {"starttime": "06:00", "endtime": "09:00", "temperature": 20.0},
            {"starttime": "17:00", "endtime": "22:00", "temperature": 20.0},
        ],
    }
    assert work["SATURDAY"]["periods"][-1]["endtime"] == "24:00"
    assert day_blocks(shifted(PLAN, 0, None, None), 5) == day_blocks(PLAN, 5)
    assert shifted(PLAN, -1.5, 18, None)["MONDAY"]["base_temperature"] == 18
    assert shifted({"MONDAY": WORKDAY}, -1, None, None) is None


def test_weather_dew_point():
    # Met.no provides the dew point directly.
    assert weather_dew_point(
        {"temperature": 1.7, "humidity": 80, "dew_point": -1.4}
    ) == pytest.approx(-1.4)
    # Otherwise from temperature and humidity
    assert weather_dew_point({"temperature": 20.0, "humidity": 50}) == pytest.approx(
        dew_point(20.0, 50)
    )
    # Fahrenheit
    assert weather_dew_point(
        {"temperature_unit": "°F", "dew_point": 41.0}
    ) == pytest.approx(5.0)
    assert weather_dew_point(
        {"temperature_unit": "°F", "temperature": 68.0, "humidity": 50}
    ) == pytest.approx(dew_point(20.0, 50))
    # Not enough data
    assert weather_dew_point({"temperature": 2.1}) is None
    assert weather_dew_point({"temperature": "x", "humidity": 80}) is None

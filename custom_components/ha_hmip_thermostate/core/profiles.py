"""Week programs made from the normal one, e.g. 1 K lower while at work."""

from __future__ import annotations

from typing import Any

from .climate_math import round_step
from .schedule import WEEKDAYS, day_blocks


def _time(minutes: int) -> str:
    return f"{minutes // 60:02}:{minutes % 60:02}"


def shifted(
    schedule: Any, delta: float, minimum: float | None, maximum: float | None
) -> dict[str, Any] | None:
    """Return the week program with other temperatures, None if unreadable."""

    def convert(temperature: float) -> float:
        value = round_step(temperature + delta)
        if maximum is not None:
            value = min(value, maximum)
        if minimum is not None:
            value = max(value, minimum)
        return value

    week: list[list[tuple[int, int, float]]] = []
    for index in range(len(WEEKDAYS)):
        blocks = day_blocks(schedule, index)
        if not blocks:
            return None
        week.append([(b.start, b.end, convert(b.temperature)) for b in blocks])
    return from_blocks(week)


def from_blocks(week: Any) -> dict[str, Any]:
    """Return the simple week program of seven days of [start, end, temperature].

    The blocks of a day must be gapless from 0 to 1440 minutes.
    """
    result: dict[str, Any] = {}
    for weekday, blocks in zip(WEEKDAYS, week, strict=True):
        # The longest temperature of a day needs no periods of its own.
        length: dict[float, int] = {}
        for start, end, temperature in blocks:
            length[temperature] = length.get(temperature, 0) + end - start
        base = max(length, key=lambda value: length[value])
        result[weekday] = {
            "base_temperature": base,
            "periods": [
                {
                    "starttime": _time(start),
                    "endtime": _time(end),
                    "temperature": temperature,
                }
                for start, end, temperature in blocks
                if temperature != base
            ],
        }
    return result


def valid_week(week: Any, step: int = 5, most: int = 13) -> bool:
    """Check seven gapless days of [start, end, temperature] blocks.

    Times on a grid of `step` minutes, at most `most` blocks a day (the
    thermostats store 13 switch points per day), 5 to 30 degrees in steps of 0.5.
    """
    if not isinstance(week, list | tuple) or len(week) != len(WEEKDAYS):
        return False
    for blocks in week:
        if not isinstance(blocks, list | tuple) or not 1 <= len(blocks) <= most:
            return False
        position = 0
        for block in blocks:
            if not isinstance(block, list | tuple) or len(block) != 3:
                return False
            start, end, temperature = block
            if start != position or end <= start or end % step or end > 1440:
                return False
            if not 5 <= temperature <= 30 or (temperature * 2) % 1:
                return False
            position = end
        if position != 1440:
            return False
    return True

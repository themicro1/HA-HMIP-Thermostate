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

    result: dict[str, Any] = {}
    for index, weekday in enumerate(WEEKDAYS):
        blocks = day_blocks(schedule, index)
        if not blocks:
            return None
        # The longest temperature of a day needs no periods of its own.
        length: dict[float, int] = {}
        for block in blocks:
            value = convert(block.temperature)
            length[value] = length.get(value, 0) + block.end - block.start
        base = max(length, key=lambda value: length[value])
        result[weekday] = {
            "base_temperature": base,
            "periods": [
                {
                    "starttime": _time(block.start),
                    "endtime": _time(block.end),
                    "temperature": convert(block.temperature),
                }
                for block in blocks
                if convert(block.temperature) != base
            ],
        }
    return result

"""Read CCU week programs as delivered by Homematic(IP) Local (schedule API v2.0).

Format: {"MONDAY": {"base_temperature": 17.0, "periods": [
    {"starttime": "06:00", "endtime": "09:00", "temperature": 21.0}]}, ...}
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any

WEEKDAYS = (
    "MONDAY",
    "TUESDAY",
    "WEDNESDAY",
    "THURSDAY",
    "FRIDAY",
    "SATURDAY",
    "SUNDAY",
)
MINUTES_PER_DAY = 24 * 60


@dataclass(frozen=True, slots=True)
class Block:
    """A part of a day with a constant temperature (minutes since midnight)."""

    start: int
    end: int
    temperature: float


@dataclass(frozen=True, slots=True)
class SwitchPoint:
    """The next change of the planned temperature."""

    at: datetime
    temperature: float


def _minutes(value: Any) -> int:
    """Convert "HH:MM" (up to "24:00") to minutes."""
    hours, minutes = str(value).split(":")[:2]
    result = int(hours) * 60 + int(minutes)
    if not 0 <= result <= MINUTES_PER_DAY:
        raise ValueError(f"time out of range: {value}")
    return result


def day_blocks(schedule: Any, weekday: int) -> list[Block]:
    """Return the gapless blocks of a day, or an empty list if unreadable."""
    if not isinstance(schedule, Mapping):
        return []
    day = schedule.get(WEEKDAYS[weekday])
    if not isinstance(day, Mapping):
        return []
    try:
        base = float(day["base_temperature"])
        periods = sorted(
            (
                _minutes(period["starttime"]),
                _minutes(period["endtime"]),
                float(period["temperature"]),
            )
            for period in day.get("periods") or []
        )
    except (KeyError, TypeError, ValueError):
        return []

    raw: list[Block] = []
    position = 0
    for start, end, temperature in periods:
        start = max(start, position)
        if end <= start:
            continue
        if start > position:
            raw.append(Block(position, start, base))
        raw.append(Block(start, end, temperature))
        position = end
    if position < MINUTES_PER_DAY:
        raw.append(Block(position, MINUTES_PER_DAY, base))

    merged: list[Block] = []
    for block in raw:
        if merged and merged[-1].temperature == block.temperature:
            merged[-1] = Block(merged[-1].start, block.end, block.temperature)
        else:
            merged.append(block)
    return merged


def _weekday(day: date, days: Mapping[date, int] | None) -> int:
    """Return whose program runs on a day, e.g. that of a Sunday on a holiday."""
    return (days or {}).get(day, day.weekday())


def temperature_at(
    schedule: Any, when: datetime, days: Mapping[date, int] | None = None
) -> float | None:
    """Return the planned temperature at a local point in time.

    `days` are days that run the program of another weekday.
    """
    minute = when.hour * 60 + when.minute
    for block in day_blocks(schedule, _weekday(when.date(), days)):
        if block.start <= minute < block.end:
            return block.temperature
    return None


def next_switch_point(
    schedule: Any, when: datetime, days: Mapping[date, int] | None = None
) -> SwitchPoint | None:
    """Return the next point in time at which the planned temperature changes."""
    current = temperature_at(schedule, when, days)
    if current is None:
        return None
    minute = when.hour * 60 + when.minute
    for offset in range(8):
        day = when.date() + timedelta(days=offset)
        for block in day_blocks(schedule, _weekday(day, days)):
            if offset == 0 and block.start <= minute:
                continue
            if block.temperature != current:
                # Wall clock time, so that the switch point is right across DST.
                return SwitchPoint(
                    datetime(
                        day.year,
                        day.month,
                        day.day,
                        block.start // 60,
                        block.start % 60,
                        tzinfo=when.tzinfo,
                    ),
                    block.temperature,
                )
    return None

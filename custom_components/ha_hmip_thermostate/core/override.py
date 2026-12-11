"""End of manual changes and of the party mode."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True, slots=True)
class Conditions:
    """What ends a manual change. The first one that applies counts."""

    hours: float | None = 3.0
    switch_point: bool = True
    absence: bool = True


def override_end(
    start: datetime, switch_at: datetime | None, conditions: Conditions
) -> datetime | None:
    """Return the point in time of the end, None if there is none."""
    ends = []
    if conditions.hours is not None:
        ends.append(start + timedelta(hours=conditions.hours))
    if conditions.switch_point and switch_at is not None:
        ends.append(switch_at)
    return min(ends, default=None)


def party_end(now: datetime, hour: int, minute: int) -> datetime:
    """Return the next point in time with this time of day."""
    end = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return end if end > now else end + timedelta(days=1)

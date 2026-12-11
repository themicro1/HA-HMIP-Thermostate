"""How far away are the persons of a room?"""

from __future__ import annotations

from collections.abc import Collection, Iterable

HOME = 0
WORK = 1
AWAY = 2
FAR = 3


def person_level(
    state: str | None,
    distance_km: float | None,
    work_zones: Collection[str],
    far_km: float,
) -> int:
    """Return the level of a person. Unknown counts as at home."""
    if state is None or state == "home":
        return HOME
    if distance_km is not None and distance_km >= far_km:
        return FAR
    return WORK if state in work_zones else AWAY


def room_level(levels: Iterable[int]) -> int:
    """Return the level of a room: the nearest person counts."""
    return min(levels, default=HOME)

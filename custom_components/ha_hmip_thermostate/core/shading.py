"""Recommendation for the blinds of a room.

Only a recommendation: the automation of the blinds decides itself.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

OPEN = "open"
CLOSED = "closed"
SHADE = "shade"
STATES = [OPEN, CLOSED, SHADE]

# The sun counts on a window above this share of full incidence.
MIN_INCIDENCE = 0.2
# Warmer than the target by this: the room needs no sun.
WARM_MARGIN = 0.5


@dataclass(frozen=True, slots=True)
class Window:
    """A window: compass direction it faces and tilt from the horizontal."""

    azimuth: float
    tilt: float = 90.0


@dataclass(frozen=True, slots=True)
class Recommendation:
    """What to do with the blinds and why."""

    state: str
    reason: str
    sunny_windows: tuple[int, ...] = ()


def parse_windows(text: str | None) -> list[Window]:
    """Read "180, 225/35": azimuth per window, optionally / tilt for roof windows."""
    windows: list[Window] = []
    for part in (text or "").replace(";", ",").split(","):
        part = part.strip()
        if not part:
            continue
        azimuth, _, tilt = part.partition("/")
        try:
            windows.append(
                Window(float(azimuth) % 360, float(tilt) if tilt.strip() else 90.0)
            )
        except ValueError as err:
            raise ValueError(part) from err
    return windows


def incidence(window: Window, elevation: float, azimuth: float) -> float:
    """Return the cosine of the angle between the sun and the window normal."""
    if elevation <= 0:
        return 0.0
    elevation_r = math.radians(elevation)
    tilt = math.radians(window.tilt)
    difference = math.radians(azimuth - window.azimuth)
    value = math.cos(elevation_r) * math.cos(difference) * math.sin(tilt) + math.sin(
        elevation_r
    ) * math.cos(tilt)
    return max(0.0, value)


def recommend(
    windows: list[Window],
    elevation: float | None,
    azimuth: float | None,
    *,
    cooling: bool,
    room: float | None,
    target: float | None,
    radiation: float | None = None,
    min_radiation: float = 200.0,
) -> Recommendation | None:
    """Recommend open, closed or shade."""
    if not windows or elevation is None or azimuth is None:
        return None
    if elevation <= 0:
        # At night closed blinds keep the heat in.
        if not cooling:
            return Recommendation(CLOSED, "night_insulate")
        return Recommendation(OPEN, "night")
    sunny = tuple(
        i
        for i, window in enumerate(windows)
        if incidence(window, elevation, azimuth) >= MIN_INCIDENCE
    )
    if not sunny:
        return Recommendation(OPEN, "no_sun")
    if radiation is not None and radiation < min_radiation:
        return Recommendation(OPEN, "cloudy", sunny)
    warm = room is not None and target is not None and room >= target + WARM_MARGIN
    if cooling or warm:
        return Recommendation(SHADE, "sun_too_warm", sunny)
    return Recommendation(OPEN, "sun_heats", sunny)

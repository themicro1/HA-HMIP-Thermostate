"""Recommendation for the blinds of a room.

Only a recommendation: the automation of the blinds decides itself.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math
from typing import Any

OPEN = "open"
CLOSED = "closed"
SHADE = "shade"
STATES = [OPEN, CLOSED, SHADE]

# The sun counts on a window above this share of full incidence.
MIN_INCIDENCE = 0.2
# Warmer than the target by this: the room needs no sun.
WARM_MARGIN = 0.5
# The sensors measure on a horizontal area. The direct sun on a window is
# estimated from that, at most this much.
MAX_DIRECT = 900.0
MIN_SIN_ELEVATION = 0.1
# A clear sky is colder than the air: the glass radiates heat to it, the
# more sky it sees the more. Extra loss in W/m²K for a window that sees the
# whole clear sky; a wall window sees half of it.
SKY_U_EXTRA = 0.5
# Cloud cover in % when it is not known
DEFAULT_CLOUDS = 50.0
# By day or when bright the blinds rather stay open: they close only when the
# window loses this much more than it gains (W/m²).
BRIGHT_BIAS = 20.0
# A change of the recommendation needs this much more (W/m²).
HYSTERESIS = 5.0


@dataclass(frozen=True, slots=True)
class Window:
    """A window: compass direction it faces and tilt from the horizontal."""

    azimuth: float
    tilt: float = 90.0
    # Kind of glazing, None: as the room or the global setting
    glazing: str | None = None
    name: str | None = None
    # Contacts and blinds the window was suggested from
    entities: tuple[str, ...] = ()
    # False: no sun reaches it (basement, built over, shaded), only its loss counts
    sun: bool = True
    # Own U and g value instead of a kind of glazing (from Room Properties)
    u_value: float | None = None
    g_value: float | None = None


@dataclass(frozen=True, slots=True)
class Recommendation:
    """What to do with the blinds and why."""

    state: str
    reason: str
    sunny_windows: tuple[int, ...] = ()
    # W per m² of window, if they could be calculated
    gain: float | None = None
    loss: float | None = None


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


def _float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def windows_of(data: Mapping[str, Any]) -> list[Window]:
    """Return the windows of a room.

    Stored as a list with the glazing of each window; rooms from before have
    the directions as text and one glazing for all.
    """
    if (items := data.get("window_list")) is not None:
        return [
            Window(
                float(item["azimuth"]) % 360,
                float(item.get("tilt", 90.0)),
                item.get("glazing"),
                item.get("name"),
                tuple(item.get("entities", ())),
                bool(item.get("sun", True)),
                _float(item.get("u_value")),
                _float(item.get("g_value")),
            )
            for item in items
        ]
    try:
        windows = parse_windows(data.get("window_directions"))
    except ValueError:
        return []
    glazing = data.get("glazing")
    return [Window(w.azimuth, w.tilt, glazing) for w in windows]


def window_items(windows: list[Window]) -> list[dict[str, Any]]:
    """Return the windows as they are stored."""
    items: list[dict[str, Any]] = []
    for w in windows:
        item: dict[str, Any] = {
            "azimuth": w.azimuth,
            "tilt": w.tilt,
            "glazing": w.glazing,
        }
        if w.name:
            item["name"] = w.name
        if w.entities:
            item["entities"] = list(w.entities)
        if not w.sun:
            item["sun"] = False
        if w.u_value is not None and w.g_value is not None:
            item["u_value"] = w.u_value
            item["g_value"] = w.g_value
        items.append(item)
    return items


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
    outdoor: float | None = None,
    u_value: float = 1.1,
    g_value: float = 0.6,
    clouds: float | None = None,
    brightness: float | None = None,
    dark_below: float = 10.0,
    bright_above: float = 60.0,
    previous: Recommendation | None = None,
) -> Recommendation | None:
    """Recommend open, closed or shade.

    Rather closed at night or when dark, rather open by day or when bright.
    Between the two thresholds of the brightness the last state stays.
    """
    if not windows or elevation is None or azimuth is None:
        return None
    dark = elevation <= 0
    bright = not dark
    if brightness is not None:
        was_dark = previous is not None and previous.reason == "dark"
        dark = (
            dark or brightness < dark_below or (was_dark and brightness < bright_above)
        )
        bright = not dark and brightness >= bright_above
    if dark:
        return Recommendation(CLOSED, "dark")
    bias = BRIGHT_BIAS if bright else 0.0
    if previous is not None and previous.state == OPEN:
        bias += HYSTERESIS
    elif previous is not None and previous.state == CLOSED:
        bias -= HYSTERESIS
    sunny = tuple(
        i
        for i, window in enumerate(windows)
        if window.sun and incidence(window, elevation, azimuth) >= MIN_INCIDENCE
    )
    known = radiation is not None and outdoor is not None and room is not None
    warm = room is not None and target is not None and room >= target + WARM_MARGIN
    if not any(w.sun for w in windows):
        # No sun at all: the blind only keeps the heat in when it is cold.
        if cooling or warm or outdoor is None or room is None:
            return Recommendation(OPEN, "no_sun")
        loss = round(_loss(windows, u_value, room - outdoor, clouds))
        if bias > loss:
            return Recommendation(OPEN, "no_sun", (), 0, loss)
        return Recommendation(CLOSED, "loss_exceeds_gain", (), 0, loss)
    weak = radiation is not None and radiation < min_radiation
    if not sunny or weak:
        reason = "cloudy" if sunny else "no_sun"
        if cooling or warm or not known:
            return Recommendation(OPEN, reason, sunny)
        # Only light from the sky: does it bring more than the window loses?
        gain, loss = diffuse_balance(
            windows,
            radiation,
            room - outdoor,
            u_value,
            g_value,  # type: ignore[arg-type,operator]
        )
        if gain + bias > loss:
            return Recommendation(OPEN, reason, sunny, gain, loss)
        return Recommendation(CLOSED, "loss_exceeds_gain", sunny, gain, loss)
    if cooling or warm:
        return Recommendation(SHADE, "sun_too_warm", sunny)
    if not known:
        return Recommendation(OPEN, "sun_heats", sunny)
    # Energy balance of the sunny windows, per m² of window
    gain, loss = balance(
        [windows[i] for i in sunny],
        elevation,
        azimuth,
        radiation,
        room - outdoor,
        u_value,
        g_value,
        clouds,
    )
    if gain + bias > loss:
        return Recommendation(OPEN, "sun_heats", sunny, gain, loss)
    # The blind keeps more heat in than the sun brings.
    return Recommendation(CLOSED, "loss_exceeds_gain", sunny, gain, loss)


def diffuse_balance(
    windows: list[Window],
    radiation: float,
    difference: float,
    u_value: float,
    g_value: float,
    clouds: float | None = None,
) -> tuple[float, float]:
    """Gain from the light of the sky against the loss, in W per m² of window.

    A window sees the part of the sky its tilt allows, a wall window half.
    """
    views = [sky_view(w) for w in windows]
    gain = radiation * sum(views) / len(views) * g_value
    return round(gain), round(_loss(windows, u_value, difference, clouds))


def sky_view(window: Window) -> float:
    """Return the share of the sky a window sees: 1 flat, 0.5 upright."""
    return (1 + math.cos(math.radians(window.tilt))) / 2


def _loss(
    windows: list[Window],
    u_value: float,
    difference: float,
    clouds: float | None = None,
) -> float:
    """Mean loss of the windows.

    Clouds and fog hold the radiation back, a clear sky draws it off; flat
    roof windows the most.
    """
    clear = 1 - min(100.0, max(0.0, DEFAULT_CLOUDS if clouds is None else clouds)) / 100
    values = [u_value + SKY_U_EXTRA * sky_view(w) * clear for w in windows]
    return sum(values) / len(values) * max(0.0, difference) if values else 0.0


def balance(
    windows: list[Window],
    elevation: float,
    azimuth: float,
    radiation: float,
    difference: float,
    u_value: float,
    g_value: float,
    clouds: float | None = None,
) -> tuple[float, float]:
    """Return gain and loss through the windows in W per m² of window.

    The area cancels out, the frame is neglected.
    Gain: direct sun on the window times g value.
    Loss: U value times the difference inside minus outside.
    """
    direct = min(
        MAX_DIRECT,
        radiation / max(MIN_SIN_ELEVATION, math.sin(math.radians(elevation))),
    )
    gains = [
        direct * incidence(window, elevation, azimuth) * g_value for window in windows
    ]
    gain = sum(gains) / len(gains) if gains else 0.0
    return round(gain), round(_loss(windows, u_value, difference, clouds))


def combine(results: list[Recommendation]) -> Recommendation | None:
    """Return the recommendation of the room from the one of each window.

    Shade as soon as one window needs it, open as soon as one brings more
    than it loses, closed only if all are closed.
    """
    for state in (SHADE, OPEN, CLOSED):
        found = [r for r in results if r.state == state]
        if found:
            sunny = tuple(sorted({i for r in results for i in r.sunny_windows}))
            return Recommendation(state, found[0].reason, sunny)
    return None

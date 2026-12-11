"""Reading of states."""

from __future__ import annotations

import math
from typing import Any

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import State


def number(value: Any) -> float | None:
    """Return a finite float or None."""
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def is_usable(state: State | None) -> bool:
    """Return if a state carries a value."""
    return state is not None and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)

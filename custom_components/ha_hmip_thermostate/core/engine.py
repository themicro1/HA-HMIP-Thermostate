"""The calculation chain of a room.

The chain returns language independent reason keys with parameters. Texts are
made from the translations, never here.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from .climate_math import round_step

PLAN = "plan"
OVERRIDE = "override"
PARTY = "party"
WINDOW = "window"
VACATION = "vacation"
PRESENCE = "presence"
GUESTS = "guests"
SURPLUS = "surplus"
HUMIDITY = "humidity"
LIMITS = "limits"

# Steps in order of precedence. The first active one sets the value.
DEFAULT_ORDER = (OVERRIDE, PARTY, WINDOW, VACATION, PRESENCE, GUESTS)
# Surplus is only added on top of these.
SURPLUS_BASES = (PLAN, PRESENCE)


@dataclass(frozen=True, slots=True)
class Request:
    """What a step wants: an absolute temperature or a change of the plan."""

    value: float
    relative: bool = False
    reason: str | None = None
    params: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Step:
    """One link of the chain as shown on the card."""

    key: str
    state: str  # "inactive" | "active" | "superseded"
    reason: str
    params: Mapping[str, Any] = field(default_factory=dict)
    result: float | None = None

    def as_dict(self) -> dict[str, Any]:
        """Return a JSON compatible form."""
        return {
            "key": self.key,
            "state": self.state,
            "reason": self.reason,
            "params": dict(self.params),
            "result": self.result,
        }


@dataclass(frozen=True, slots=True)
class Result:
    """Result of the chain."""

    target: float | None
    steps: tuple[Step, ...]


def calculate(
    plan: float | None,
    requests: Mapping[str, Request] | None = None,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
    step: float = 0.5,
    order: Sequence[str] = DEFAULT_ORDER,
    floor: Request | None = None,
) -> Result:
    """Run the chain."""
    requests = requests or {}
    steps: list[Step] = []
    value = plan
    source = PLAN
    if plan is None:
        steps.append(Step(PLAN, "inactive", "plan_missing"))
    else:
        steps.append(Step(PLAN, "active", "plan", {"temperature": plan}, plan))

    decided = False
    for key in order:
        request = requests.get(key)
        if request is None:
            steps.append(Step(key, "inactive", f"{key}_none"))
            continue
        params = {"value": request.value, "relative": request.relative}
        params.update(request.params)
        reason = request.reason or key
        if decided or (request.relative and plan is None):
            steps.append(Step(key, "superseded", reason, params))
            continue
        value = plan + request.value if request.relative else request.value  # type: ignore[operator]
        decided = True
        source = key
        steps.append(Step(key, "active", reason, params, value))

    surplus = requests.get(SURPLUS)
    if surplus is None:
        steps.append(Step(SURPLUS, "inactive", "surplus_none"))
    else:
        params = {"value": surplus.value, "relative": True, **surplus.params}
        if value is None or source not in SURPLUS_BASES:
            steps.append(Step(SURPLUS, "superseded", surplus.reason or SURPLUS, params))
        else:
            base = value
            value += surplus.value
            # A cap never lowers the value below the base.
            if (cap := surplus.params.get("max")) is not None:
                value = max(base, min(value, cap))
            steps.append(
                Step(SURPLUS, "active", surplus.reason or SURPLUS, params, value)
            )

    # Damp rooms do not get colder than this, also when nobody is home.
    if floor is None:
        steps.append(Step(HUMIDITY, "inactive", "humidity_none"))
    else:
        params = {"value": floor.value, **floor.params}
        reason = floor.reason or HUMIDITY
        if value is None or source == WINDOW:
            steps.append(Step(HUMIDITY, "superseded", reason, params))
        elif value < floor.value:
            value = floor.value
            steps.append(Step(HUMIDITY, "active", reason, params, value))
        else:
            steps.append(Step(HUMIDITY, "inactive", "humidity_none", params))

    params = {"min": minimum, "max": maximum}
    if value is None:
        steps.append(Step(LIMITS, "inactive", "limits_none", params))
        return Result(None, tuple(steps))

    rounded = round_step(value, step)
    limited = rounded
    reason = "limits_ok"
    if maximum is not None and limited > maximum:
        limited, reason = maximum, "limits_max"
    if minimum is not None and limited < minimum:
        limited, reason = minimum, "limits_min"
    steps.append(
        Step(
            LIMITS,
            "inactive" if reason == "limits_ok" else "active",
            reason,
            params,
            limited,
        )
    )
    return Result(limited, tuple(steps))

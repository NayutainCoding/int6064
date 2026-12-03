"""
SafeDrive Lab -- a computational model of how far a car needs to stop.
=====================================================================

Teaching module: "Stop in Time" (INT6064 Coding and Computational Thinking)
Target learners: Secondary 3-4 (ages 14-16)
Dependency policy: standard library only, so the project runs on any school
machine without pip install. This is a deliberate design decision --
see README.md, "Design decisions", for the reasoning and its cost.

The physical model
------------------
A driver stops in two phases:

  1. Thinking phase   -- the car keeps travelling at full speed while the
                         driver notices, decides and moves a foot.
  2. Braking phase    -- the brakes remove kinetic energy. Work done by
                         friction over distance d equals kinetic energy:

                             mu * m * g * d = 0.5 * m * v^2

                         The mass cancels, which is why a loaded van and a
                         light hatchback need (almost) the same distance.

  stopping_distance = v * t_reaction + v^2 / (2 * mu * g)

Why the model matters pedagogically
-----------------------------------
The second term is quadratic in v. Doubling speed roughly quadruples the
braking part. Learners who only "know the formula" still predict a linear
relationship, so the model exposes the misconception numerically and then
visually.

Author: <student name>   Version: 1.0   Licence: classroom use
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, Sequence

# --------------------------------------------------------------------------
# 1. Physical constants and the abstraction of "a road"
# --------------------------------------------------------------------------
#: Gravitational field strength near the Earth's surface (m/s^2).
GRAVITY = 9.81

#: Default driver reaction time (s). 0.67 s is the value used by the UK
#: Highway Code for its published stopping distances, kept here so that the
#: model can be compared against a real, externally published dataset.
DEFAULT_REACTION_TIME_S = 0.67


@dataclass(frozen=True)
class RoadCondition:
    """An ABSTRACTION of the road surface, reduced to a single number.

    Everything a learner might notice about a road -- texture, water film,
    temperature, tyre tread, load -- is collapsed into the coefficient of
    friction ``mu``. Deciding what to throw away is the modelling decision
    that this class makes explicit.
    """

    key: str
    label: str
    mu: float
    description: str


#: The four conditions the lesson works with. ``mu`` values follow standard
#: textbook ranges for tyre-on-road friction and are deliberately round
#: numbers, so learners can sanity-check products in their heads.
ROAD_CONDITIONS: dict[str, RoadCondition] = {
    "dry_asphalt": RoadCondition(
        "dry_asphalt", "Dry asphalt", 0.80, "Summer, dry, good tread."
    ),
    "wet_asphalt": RoadCondition(
        "wet_asphalt", "Wet asphalt", 0.50, "After rain; water film on the road."
    ),
    "snow": RoadCondition(
        "snow", "Packed snow", 0.30, "Compacted snow, winter tyres."
    ),
    "ice": RoadCondition(
        "ice", "Ice", 0.15, "Black ice; steering and braking both degrade."
    ),
}

DEFAULT_CONDITION = "dry_asphalt"


# --------------------------------------------------------------------------
# 2. Unit conversion -- the single most common source of bugs
# --------------------------------------------------------------------------
def kph_to_ms(speed_kph: float) -> float:
    """Convert km/h to m/s. (Divide by 3.6, not by 60.)"""
    return speed_kph / 3.6


def ms_to_kph(speed_ms: float) -> float:
    """Convert m/s to km/h."""
    return speed_ms * 3.6


def mph_to_ms(speed_mph: float) -> float:
    """Convert miles per hour to m/s (used for the UK reference dataset)."""
    return speed_mph * 0.44704


# --------------------------------------------------------------------------
# 3. The two phases, one function each  (DECOMPOSITION)
# --------------------------------------------------------------------------
def reaction_distance(speed_ms: float, reaction_time_s: float = DEFAULT_REACTION_TIME_S) -> float:
    """Distance covered while the driver is still reacting, in metres."""
    _require_non_negative(speed_ms, "speed_ms")
    _require_positive(reaction_time_s, "reaction_time_s")
    return speed_ms * reaction_time_s


def braking_distance(speed_ms: float, mu: float) -> float:
    """Distance covered while braking, in metres.

    Derived from work-energy:  mu * g * d = v^2 / 2.
    """
    _require_non_negative(speed_ms, "speed_ms")
    _require_positive(mu, "mu")
    return (speed_ms ** 2) / (2.0 * mu * GRAVITY)


# --------------------------------------------------------------------------
# 4. The composed result
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class StopResult:
    """One row of an answer: an input speed and what came out of the model."""

    speed_kph: float
    condition_key: str
    reaction_time_s: float
    reaction_m: float
    braking_m: float
    total_m: float

    @property
    def reaction_share(self) -> float:
        """Fraction of the total distance spent thinking, 0.0-1.0."""
        return self.reaction_m / self.total_m if self.total_m else 0.0

    def as_dict(self) -> dict:
        row = asdict(self)
        row["reaction_share_pct"] = round(self.reaction_share * 100, 1)
        return row

    def __str__(self) -> str:
        return (
            f"{self.speed_kph:5.0f} km/h  ->  "
            f"thinking {self.reaction_m:5.1f} m + braking {self.braking_m:5.1f} m "
            f"= {self.total_m:5.1f} m  ({self.condition_key})"
        )


def stopping_distance(
    speed_kph: float,
    condition_key: str = DEFAULT_CONDITION,
    reaction_time_s: float = DEFAULT_REACTION_TIME_S,
) -> StopResult:
    """Run both phases and return the full breakdown."""
    condition = get_condition(condition_key)
    speed_ms = kph_to_ms(speed_kph)
    thinking = reaction_distance(speed_ms, reaction_time_s)
    braking = braking_distance(speed_ms, condition.mu)
    return StopResult(
        speed_kph=float(speed_kph),
        condition_key=condition.key,
        reaction_time_s=float(reaction_time_s),
        reaction_m=thinking,
        braking_m=braking,
        total_m=thinking + braking,
    )


def stopping_table(
    speeds_kph: Iterable[float],
    condition_key: str = DEFAULT_CONDITION,
    reaction_time_s: float = DEFAULT_REACTION_TIME_S,
) -> list[StopResult]:
    """Iterate the model over many speeds. (ITERATION + ALGORITHM DESIGN)"""
    return [
        stopping_distance(speed, condition_key, reaction_time_s)
        for speed in speeds_kph
    ]


# --------------------------------------------------------------------------
# 5. Turning the model into an answer a driver could act on
# --------------------------------------------------------------------------
def safe_speed_kph(
    sight_distance_m: float,
    condition_key: str = DEFAULT_CONDITION,
    reaction_time_s: float = DEFAULT_REACTION_TIME_S,
) -> float:
    """Highest speed whose stopping distance still fits inside ``sight_distance_m``.

    Solve  a*v^2 + b*v + c = 0  with
        a = 1 / (2 * mu * g),  b = t_reaction,  c = -sight_distance.

    Take the positive root. Returns 0.0 when even walking pace will not stop
    in time -- a result learners find genuinely surprising on ice.
    """
    _require_positive(sight_distance_m, "sight_distance_m")
    mu = get_condition(condition_key).mu
    a = 1.0 / (2.0 * mu * GRAVITY)
    b = reaction_time_s
    c = -float(sight_distance_m)
    discriminant = b * b - 4.0 * a * c
    v_ms = (-b + math.sqrt(discriminant)) / (2.0 * a)
    return max(0.0, ms_to_kph(v_ms))


def safe_speed_kph_by_search(
    sight_distance_m: float,
    condition_key: str = DEFAULT_CONDITION,
    reaction_time_s: float = DEFAULT_REACTION_TIME_S,
    low: float = 0.0,
    high: float = 300.0,
    tolerance: float = 1e-4,
) -> float:
    """Same answer, found by bisection instead of algebra.

    Exists so learners can practise SEQUENCE, CONDITION and ITERATION before
    they meet the quadratic formula, and so the two methods can be tested
    against each other (a cheap equivalence test -- see tests/).
    """
    for _ in range(200):
        mid = (low + high) / 2.0
        if stopping_distance(mid, condition_key, reaction_time_s).total_m <= sight_distance_m:
            low = mid
        else:
            high = mid
        if high - low < tolerance:
            break
    return low


# --------------------------------------------------------------------------
# 6. Evaluation: check the model against published reality
# --------------------------------------------------------------------------
def implied_mu(speed_ms: float, measured_braking_m: float) -> float:
    """Back-calculate the friction coefficient a real braking distance implies."""
    _require_positive(measured_braking_m, "measured_braking_m")
    return (speed_ms ** 2) / (2.0 * GRAVITY * measured_braking_m)


def load_reference(path: str | Path) -> list[dict]:
    """Read the UK Highway Code stopping-distance table from CSV.

    Columns: speed_mph, thinking_m, braking_m, total_m
    """
    rows: list[dict] = []
    # utf-8-sig, not utf-8: a spreadsheet-saved CSV usually carries a byte
    # order mark, which would otherwise end up inside the first column name.
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            rows.append(
                {
                    "speed_mph": float(raw["speed_mph"]),
                    "thinking_m": float(raw["thinking_m"]),
                    "braking_m": float(raw["braking_m"]),
                    "total_m": float(raw["total_m"]),
                }
            )
    return rows


def compare_with_reference(
    reference_rows: Sequence[dict],
    condition_key: str = DEFAULT_CONDITION,
    reaction_time_s: float = DEFAULT_REACTION_TIME_S,
) -> list[dict]:
    """Pair each published row with the model's prediction and the error.

    This is the EVALUATION step of the lesson: the model is not accepted
    because it "looks right", but because it can be measured against data
    the class did not invent.
    """
    comparison: list[dict] = []
    for row in reference_rows:
        speed_kph = ms_to_kph(mph_to_ms(row["speed_mph"]))
        model = stopping_distance(speed_kph, condition_key, reaction_time_s)
        comparison.append(
            {
                "speed_mph": row["speed_mph"],
                "published_total_m": row["total_m"],
                "model_total_m": round(model.total_m, 1),
                "difference_m": round(model.total_m - row["total_m"], 1),
                "error_pct": round(
                    100.0 * (model.total_m - row["total_m"]) / row["total_m"], 1
                ),
                "implied_mu": round(
                    implied_mu(mph_to_ms(row["speed_mph"]), row["braking_m"]), 3
                ),
            }
        )
    return comparison


# --------------------------------------------------------------------------
# 7. Guard rails -- fail loudly and early
# --------------------------------------------------------------------------
def get_condition(condition_key: str) -> RoadCondition:
    """Look up a road condition, with an error message a 14-year-old can act on."""
    try:
        return ROAD_CONDITIONS[condition_key]
    except KeyError:
        valid = ", ".join(sorted(ROAD_CONDITIONS))
        raise ValueError(
            f"Unknown road condition {condition_key!r}. Choose one of: {valid}"
        ) from None


def _require_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than 0 (got {value!r})")


def _require_non_negative(value: float, name: str) -> None:
    if value < 0:
        raise ValueError(f"{name} must be 0 or greater (got {value!r})")


if __name__ == "__main__":
    # A five-line self-demonstration: run `python braking_model.py`.
    for result in stopping_table(range(20, 141, 20)):
        print(result)

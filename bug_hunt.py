"""
bug_hunt.py -- three deliberate faults, one per lesson phase.

This file is the DEBUGGING station of the lesson. It looks like a finished
feature (a school-zone warning generator for the local council) but three
functions are wrong in three different ways, and the module refuses to run
until they are fixed.

The three faults are chosen because they are the three mistakes learners
actually make, not because they are easy to spot:

  1. a UNIT fault      -- km/h fed into a formula that expects m/s
  2. a BOUNDARY fault  -- a loop that silently skips the last case
  3. a LOGIC fault     -- one half of a two-part model left out

Each fault is announced by a self-test at the bottom of this file. Run

    python bug_hunt.py

and read the failure messages before touching any code.

Answer key: teacher_notes.docx, section 7. Please do not read it first.
"""

from __future__ import annotations

import braking_model as bm


# --------------------------------------------------------------------------
# Fault 1 -- the unit fault
# --------------------------------------------------------------------------
def distance_travelled_m(speed_kph: float, seconds: float) -> float:
    """Distance covered at a constant speed while the driver reacts.

    Claim: 50 km/h for 1 second should be about 13.9 m.
    """
    return speed_kph * seconds          # <-- find the fault


# --------------------------------------------------------------------------
# Fault 2 -- the boundary fault
# --------------------------------------------------------------------------
def first_unsafe_speed(condition_key: str, sight_m: float) -> float:
    """The lowest speed (in 10 km/h steps) that is no longer safe.

    Speeds considered run from 10 to 130 km/h inclusive. If no speed in
    that range is unsafe, return -1.0.
    """
    for speed in range(10, 130, 10):     # <-- find the fault
        if bm.stopping_distance(speed, condition_key).total_m > sight_m:
            return float(speed)
    return -1.0


# --------------------------------------------------------------------------
# Fault 3 -- the logic fault
# --------------------------------------------------------------------------
def warning_needed(speed_kph: float, condition_key: str, sight_m: float) -> bool:
    """Should the council put a warning sign at this spot?

    Claim: at 60 km/h on a wet road with only 35 m of visibility a sign is
    essential. The model says the car needs about 39.5 m, so this must be
    True.
    """
    thinking_m = bm.stopping_distance(speed_kph, condition_key).reaction_m
    return thinking_m > sight_m          # <-- find the fault


# --------------------------------------------------------------------------
# Self-test: three claims, three failures
# --------------------------------------------------------------------------
def _check(label: str, claimed, expected, tolerance: float = 0.05) -> bool:
    if isinstance(expected, bool):
        ok = claimed is expected
    elif isinstance(expected, float) and abs(expected) > 1:
        ok = abs(claimed - expected) <= tolerance * abs(expected)
    else:
        ok = abs(claimed - expected) <= tolerance
    print(f"[{'PASS' if ok else 'FAIL'}] {label}: got {claimed!r}, expected {expected!r}")
    return ok


def main() -> int:
    print("-" * 62)
    print(" bug_hunt.py -- three claims, three verdicts")
    print("-" * 62)
    results = [
        _check("1. 50 km/h for 1 s covers ~13.9 m", distance_travelled_m(50, 1.0), 13.9),
        _check("2. first unsafe speed, dry road, 100 m sight", first_unsafe_speed("dry_asphalt", 100.0), 130.0),
        _check("3. warning needed, 60 km/h wet, 35 m", warning_needed(60, "wet_asphalt", 35.0), True),
    ]
    print("-" * 62)
    print(f" {sum(results)}/3 claims hold.")
    if all(results):
        print(" Ready to ship. Now break it on purpose and see if the tests catch you.")
    else:
        print(" Fix the code, not the claims. The claims are the specification.")
    print("-" * 62)
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

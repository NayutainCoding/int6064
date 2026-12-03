# SafeDrive Lab

A computational model of how far a car travels before it stops.
Teaching module for INT6064 Coding and Computational Thinking, Secondary 3–4 (ages 14–16).

**Runs on any machine with Python 3.9 or later. Nothing to install.**

> Read the [descriptive paragraph and teacher notes](DESCRIPTIVE_PARAGRAPH.md) for the
> pedagogical rationale, the learning objectives, and where each computational thinking
> concept lives in this codebase.

---

## Run it

```
python quick_check.py            # interactive: one question at a time
python quick_check.py --table    # stopping distance by speed and road surface
python quick_check.py --compare  # the model against the UK Highway Code
python bug_hunt.py               # the debugging station (three claims, all failing)
python analyser.py               # writes out/stopping_curves.svg and a CSV
python -m unittest discover tests   # twenty automated tests
```

## What is in here

| File | What it does |
|---|---|
| `braking_model.py` | The model. Two phase functions, a composed result, a safe-speed solver, a validation routine. |
| `quick_check.py` | The command-line application. This is the part learners actually run. |
| `bug_hunt.py` | A school-zone feature with three deliberately seeded faults. Fails on purpose. |
| `analyser.py` | Emits an SVG chart and a CSV without any plotting library. |
| `tests/test_braking_model.py` | Twenty tests — one per claim the model makes. |
| `data/road_conditions.csv` | Friction coefficients for four surfaces. |
| `data/highway_code_uk.csv` | The published UK Highway Code stopping distances. External ground truth. |
| `out/` | Generated: the chart and the comparison table. |

## The model

A driver stops in two phases:

```
thinking distance  = v * t_reaction
braking distance   = v^2 / (2 * mu * g)
stopping distance  = the sum
```

The braking term is quadratic in v, which is the entire point of the lesson: double the
speed and the braking distance roughly quadruples. Mass cancels out of the derivation,
which is why a loaded van and a light hatchback stop in similar distances.

## Design decisions

**Standard library only.** School machines are locked down and `pip install` fails in
front of thirty learners. The chart is therefore assembled as SVG text rather than
through matplotlib. The cost is that the axes are hand-rolled; the benefit is that the
project runs anywhere and learners can read the code that draws the picture.

**Two functions, not one.** The split into `reaction_distance` and `braking_distance` is
pedagogically load-bearing, not stylistic. Decomposition becomes visible in the file
structure instead of being asserted in a worksheet.

**Every function is short enough to read aloud.** A learner who can only run the code
cannot defend it.

**Ground truth is external.** The comparison uses the published Highway Code table, so
"correct" is a document learners can look up, not an answer key.

## Known limitations

Fixed 0.67 s reaction time; constant deceleration and constant friction; no
aerodynamics, gradient or steering. Real stopping distances are dominated by human
variability, which this model deliberately ignores — and that omission is itself the
final teaching point.

See `teacher notes` for the full list and the classroom handling of each.

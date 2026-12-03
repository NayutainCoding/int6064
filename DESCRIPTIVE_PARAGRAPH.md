# SafeDrive Lab — Descriptive Paragraph & Teacher Notes

Companion to the codebase in this repository. This is the material referenced as
"Shareable link to your codebase with Descriptive Paragraph" in the INT6064 submission.

---

## Short Descriptive Paragraph (271 words)

*SafeDrive Lab* is a small, fully working Python program that models how far a car travels
before it stops. A learner enters a speed, a road surface and a reaction time; the program
splits the journey into a thinking phase and a braking phase, computes each, and returns a
breakdown, a total, and a safety verdict measured against the distance the driver can
actually see.

It is written for Secondary 3–4 learners (ages 14–16) studying physics and computing within
a STEM timetable, and assumes only that they can write and call a function.

The computational thinking focus is deliberate and auditable. Decomposition: the two phases
are separate functions composed by a third. Abstraction: an entire road surface is reduced to
one friction coefficient. Pattern recognition: the braking term is quadratic, so doubling
speed quadruples distance — a claim learners must predict before they run the code. Algorithm
design: the safe speed is found by bisection and by algebra, and the two implementations are
tested against each other. Evaluation: the model is checked against the published UK Highway
Code table. Debugging: three faults are seeded in a separate module, each exposed by a failing
claim.

Two design decisions shape the artifact. It uses only the standard library, so it runs on
locked-down school machines, and the chart is emitted as SVG rather than through a plotting
library. And every function is short enough to read aloud in class, because a learner who can
only run the code cannot defend it.

The main limitation is the fixed 0.67-second reaction time. Real stopping distances are
dominated by human variability, which this model deliberately ignores.

---

## Teacher Notes

**Target learners:** Secondary 3–4 students (ages 14–16)

**Learning objectives**

- Decompose a stopping-distance problem into a thinking phase and a braking phase, and
  implement each as a separate function.
- Choose which real-world factors to model and which to discard, and justify the cost of each
  discarded factor.
- Recognise and explain the quadratic relationship between speed and braking distance.
- Evaluate the model against published stopping distances, and attribute the discrepancy to a
  parameter rather than to the model itself.
- Locate and repair faults in a working program by using failing tests rather than trial and
  error.

**Computational thinking focus:** decomposition in the two-function structure; abstraction in
reducing a road surface to a single friction coefficient; pattern recognition in the quadratic
growth of braking distance; algorithm design in a bisection solver paired with its closed form;
evaluation in a comparison against external data; debugging in the three seeded faults.

**Classroom use:** Across two 60-minute lessons, students first draw the journey from seeing a
hazard to standing still, and predict on paper what happens to stopping distance when speed
doubles. They then build the two phase functions in Python, run the model across four road
surfaces, and confront the gap between their prediction and the output. In the second lesson
they repair three deliberately seeded faults in a school-zone warning feature, then validate
the model against the published UK Highway Code table. A tiered extension replaces the fixed
reaction time with a distribution and runs a Monte Carlo simulation.

---

## Where each computational thinking concept lives in this codebase

| Concept | File | What the learner does there |
|---|---|---|
| Decomposition | `braking_model.py` — `reaction_distance()` and `braking_distance()`, composed by `stopping_distance()` | Draws the two-box timeline before writing any code |
| Abstraction | `RoadCondition` — a road surface reduced to one number, `mu` | Chooses the surviving parameters and defends what was discarded |
| Pattern recognition | `--table` output and the SVG chart | Predicts the multiplier wrongly, then explains why the term is squared |
| Algorithm design | `safe_speed_kph()` beside `safe_speed_kph_by_search()` | Builds a converging search, then meets the closed form |
| Evaluation | `compare_with_reference()` and `implied_mu()` | Measures error against an external table and explains its direction |
| Debugging | `bug_hunt.py` | Reads a failure message, forms a hypothesis, repairs the cause |

---

## The three seeded faults (answer key — for the teacher, not the class)

Run `python bug_hunt.py`; it reports 0/3 on purpose.

| # | Failure message | Cause | Fix |
|---|---|---|---|
| 1 | `got 50.0, expected 13.9` | Speed in km/h multiplied by seconds | Divide by 3.6 first |
| 2 | `got -1.0, expected 130.0` | `range(10, 130, 10)` never tests 130 | Change the stop value |
| 3 | `got False, expected True` | Compares `.reaction_m` instead of `.total_m` | Compare the total |

Fault 3 is the centre of the lesson: it runs, it answers, and it is wrong. The question
learners are taught to ask is not "does it work?" but "which half of the problem did you
measure?"

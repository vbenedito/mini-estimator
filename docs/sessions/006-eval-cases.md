# Session 006 - Eval case format and first 10 cases

Date: 2026-12-26

## Done
- `evals/case_format.py`: `EvalCase`, `ExpectedItem` and `reference_problems()` (ADR 0009).
- `evals/cases.py`: 10 cases. Three come from failures seen in S04, S05 and the code tour; seven test
  other abilities.
- `evals` added to the pytest path in `pyproject.toml`.
- Tests: 153 passing, 27 new. The agent was not run and nothing in it changed.

| Case | What it tests |
|---|---|
| `paint-bedroom-walls` | Invented markup, smallest case |
| `bathroom-6m2-floor-walls-sink` | Miscopied quantity, false assumption, invented markup |
| `bedroom-lvp-baseboards` | Invented markup, area and perimeter |
| `living-room-paint-and-windows` | Item missing from the catalog |
| `carpet-bedroom-user-markup` | Markup given by the user |
| `sink-room-not-given` | More than one right answer |
| `bathroom-mixed-units` | Area in meters, height in feet |
| `kitchen-counter-and-backsplash` | Missing item with similar search candidates |
| `outlets-and-lights` | Exact counts, region alias |
| `paint-two-bedrooms` | Same item in two rooms |

## Learned
- A unit test asks if our code works and must always pass. An eval asks if the model decides well and gives a rate.
- A wrong case is worse than a missing one: it blames the agent for our mistake. So the cases are tested too.
- Regression cases show if a fix worked; capability cases look for failures we have not seen.
- A case must separate right from wrong: the error it looks for has to be larger than the tolerance.
- Never take the reference from the agent's answer. The "right" bathroom total in the S04 and S05 logs
  (2,792.09 USD) used a 2.5 m ceiling that is not in the request. With the 8 ft default it is 2,767.51 USD.

## Open
- Ten cases show which failures exist, but are too few to compare two versions. S08 grows the set.
- A request with nothing in the catalog does not fit the format yet (see ADR 0009).

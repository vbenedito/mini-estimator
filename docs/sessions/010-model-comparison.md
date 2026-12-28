# Session 010 - Markup schema and model comparison

Date: 2026-12-27 and 2026-12-28

## Done
- `markup_pct` and `height` reach the LLM as `number`, not as `{}`. The 15% example is gone from the description of `markup_pct`.
- Two metrics in every report: "Fully right" and "Invented markup".
- Three runs of 30 cases, and `qwen3.5:9b` is the new default model (ADR 0013).
- Fixed: a dot in the label of a report cut its file name.
- Tests: 304 passing.

## Results (30 cases, temperature 0, one run per case)
| | S09 | Type only | Type, no example | `qwen3.5:9b` |
|---|---|---|---|---|
| Report | `assumptions-list-schema` | `optional-number-schema` | `markup-without-example` | `model-qwen3.5-9b` |
| Fully right | 10 of 30 | 8 of 30 | 12 of 30 | **23 of 30** |
| Markup accuracy | 65.4% | 48.1% | 74.1% | 100.0% |
| Invented markup | 10 of 23 | 15 of 24 | 10 of 24 | 0 of 22 |
| Valid output (28 cases) | 92.9% | 96.4% | 96.4% | 89.3% |
| Latency p50 | 21.9 s | 19.8 s | 20.3 s | 26.0 s |

The first three columns are `qwen3:8b`. The last one has the same prompt and tools as the third.

**Expected before the runs, and what happened:**
- Type only: a small gain. Wrong: markup accuracy went down (-19.2 points on the pairs, interval -38.5 to 0.0, not clear).
- No example: the 15% goes away. Right. But the invention stayed: the value became mostly 30%, as often as in S09.
- `qwen3.5:9b`: more cases right, less invention, slower. Right.

## What changed with `qwen3.5:9b`
- 12 cases became fully right and 1 stopped being (`oak-floor-and-stairs`). No item that nobody asked for, in the paired cases.
- **New failure: a search loop.** 4 cases with missing work reach the step limit: `kitchen-counter-and-backsplash`,
  `oak-floor-and-stairs`, `bathtub-and-water-heater`, `roof-and-gutters`. One was replayed: `search_catalog("water heater")`
  returns a toilet, the model does not accept it, and searches the same words until the limit. The old model took the wrong item.
- Still wrong: `wooden-deck` priced as oak floor, `bathroom-mixed-units` (wall area with a ceiling height given in feet and the
  floor area in m2), `paint-two-bedrooms` (752 for both rooms plus 400 for one of them).

## Learned
- An example in a prompt is also a suggestion. The model copied it as an answer.
- A metric can get better while the behavior stays: 3 invented markups were 20% and counted as right.
- Fixing a real defect can make the result worse. Change one thing at a time, or the cause stays hidden.
- A more careful model fails in new places. Failing without an answer is better than a wrong price that looks right.

## Open
- The search loop. It is the next experiment.
- No valid way to decline a request with nothing in the catalog (session 008).
- Latency was measured while the Mac was using swap.

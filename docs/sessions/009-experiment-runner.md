# Session 009 - Experiment runner and the lost tool call

Date: 2026-12-26 and 2026-12-27

## Done
- `evals/compare.py`: paired difference and bootstrap interval. `evals/compare_report.py` and `evals/run_compare.py`: the
  A vs B report.
- `run_evals.py`: `--temperature` and `--repeats`, one seed per repetition. Averages are now taken per case first.
- First experiment: `assumptions` is a plain list in the schema of `build_estimate` (ADR 0012). Fix kept.
- Reports: `evals/reports/2026-12-27-assumptions-list-schema.md` and the `compare-...` file next to it.
- Tests: 278 passing.

## Result (A = 30-case baseline, B = fix, same cases, temperature 0)
| Metric | A | B | B - A (points) | 95% interval | Cases |
|---|---|---|---|---|---|
| Valid output (main) | 60.7% | 92.9% | +32.1 | +14.3 to +50.0 | 28 |
| Item precision | 93.1% | 90.2% | -2.9 | -8.8 to 0.0 | 17 |
| Quantity accuracy | 86.3% | 74.5% | -11.8 | -29.4 to 0.0 | 17 |
| Markup accuracy | 35.3% | 52.9% | +17.6 | -5.9 to +41.2 | 17 |
| Total cost error | 74.2% | 85.6% | +11.4 | +1.2 to +24.3 | 17 |

Right in every metric: 5 cases before, 10 now. These averages use only the pairs. Over all finished runs, precision went from
93.1% (17 cases) to 86.5% (26 cases).

**Expected before the run:** valid output near 90%, precision may fall, the two bedrooms still fail. All three happened.

## What changed, case by case
- **9 of the 11 lost calls are now estimates.** 4 of them have an item that should not be there: a dishwasher priced as a
  vanity, a water heater as a toilet, a backsplash as wall tile removal, 2 GFCI outlets.
- **`paint-two-bedrooms`** still ends with an empty answer. In S08 its cause was `"quantity": 352+400`; not checked again.
- **`swap-wall-cabinets`** now reaches the step limit: it sends the 2 right items plus 2 items with quantity 0, gets an error,
  and repeats the same call 9 times.
- **Not expected: 3 good cases got worse.** Carpet in meters used 14 (m2) instead of the 150.69 sq ft that the tool returned.
  Oak floor got 100 invented sq ft for the stairs. Three bedrooms got a floor removal that nobody asked for.

## Learned
- The tool schema is prompt. Check what reaches the LLM, not what the code says.
- A small change in the prompt changes answers in cases that have nothing to do with it.
- "Not clear" is not "equal".
- With 3 seeds at temperature 0.7, the kitchen sink case lost its call every time, and the bedroom case gave 25%, 25% and 15%
  of markup. One case each: a hint, not a measure.

## Open
- `markup_pct` still reaches the LLM as `{}`. Maybe it helps to explain the invented markups. Not tested.
- "Missing work reported" is too generous: it looks for a keyword, so a backsplash priced as tile removal counts as reported.
- The latency of B cannot be compared with A: the machine was slow at times (67 s for one short answer).
- The B report says "uncommitted changes" because of an unrelated untracked file. The agent code is exactly `a32e459`.
- Everything still open from session 008 except the lost tool call.

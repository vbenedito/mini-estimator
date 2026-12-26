# Session 008 - Larger eval set and failure modes

Date: 2026-12-26

## Done
- Error analysis of the 10-case baseline, from its traces.
- `empty_answer` stop reason, `declined_correctly` metric, case tags and averages by group (ADR 0011).
- 20 new cases, 30 in total.
- New baseline with `qwen3:8b`, prompt and tools unchanged: `evals/reports/2026-12-26-baseline-30-cases.md`.
- Tests: 251 passing.

| Metric | 30 cases | Cases |
|---|---|---|
| Valid output | 60.7% | 28 |
| Item recall | 60.7% | 28 |
| Item precision | 93.1% | 17 |
| Quantity accuracy | 86.3% | 17 |
| Markup accuracy | 35.3% | 17 |
| Missing work reported | 100.0% | 2 |
| Declined correctly | 0.0% | 2 |
| Total cost error (absolute) | 74.2% (median 4.2%) | 17 |
| Latency p50 / p95 | 17.7 s / 30.0 s | 30 |

5 of 30 cases are right in every metric. The 10 original cases gave the same estimates and scores as in S07.

## Failure types
- **Lost tool call (11 of 28).** The last `build_estimate` call has invalid JSON and Ollama drops it without an error. All 11
  were confirmed: the exact request was rendered by Ollama and sent again in raw mode, with the same token counts.
  - 10 wrote `"assumptions": {"text"}` instead of `["text"]`. The other (two bedrooms) wrote `"quantity": 352+400`.
  - All 10 are runs without a room tool. With a room tool, 1 of 18 runs was lost. Hypothesis, not tested: the room tools
    return an `assumptions` list and the model copies its format.
  - In 5 of the 11 the lost content was right. Others hid more errors: a dishwasher priced as a vanity, a water heater as a
    toilet, a backsplash as wall tile removal, 2 invented GFCI outlets, 4 invented doors.
- **Invented markup (11 of 14 finished runs where the user gave none).** Mostly 25% for painting and 15% for flooring.
  When the user gives a markup, it is right (3 of 3).
- **Cannot decline (2 of 2).** Roof: the agent saw that nothing fits and called `build_estimate` with an empty list 9 times,
  until the step limit. Deck: priced as indoor oak floor.
- **Wrong measurement.** Inches sent as feet (200 instead of 16.67 sq ft), feet sent as meters, 6.458 instead of 64.58.
- **Items nobody asked for.** Baseboards in 2 cases, one where the request says that they stay. A door to paint in another.
- **False assumptions (not measured).** "Carpet includes underpadding", "old flooring removed as part of the scope".
  They also appear in cases with perfect scores.

## Learned
- A group can measure something else than its name: "similar items" scored 0 of 6 because of the lost call, not the search.
- One outlier can own an average: without the countertop (+1050%), the total error falls from 74% to 13%.
- The same symptom can have a model cause and a design cause. In the roof case the model was right and had no way to say it.
- At temperature 0 the 10 original cases gave identical estimates in two runs. Repeating a run may show no variation.

## Open
- Nothing in the agent was fixed. First candidate: the lost tool call, because it hides the other failures. Fixing it should
  raise recall and may lower precision.
- S09 must decide where the variation comes from: repeated runs at temperature 0 may all be equal.
- Consider the median next to the average for the total error.

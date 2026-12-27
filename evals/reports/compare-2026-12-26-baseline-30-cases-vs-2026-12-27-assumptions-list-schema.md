# A vs B: baseline-30-cases vs assumptions-list-schema

| | A | B |
|---|---|---|
| Date | 2026-12-26 16:54 UTC | 2026-12-27 12:55 UTC |
| Code | `15a2157` | `a32e459` + uncommitted changes |
| Model | `qwen3:8b`, temperature 0, thinking off | `qwen3:8b`, temperature 0, thinking off |
| Runs | 30 | 30 |

## Summary

Each metric uses only the cases that have a value in both A and B, so an average here can differ from the one in the report of A or B.

- **Interval**: where the average difference could be with other cases like these (95%). If it touches zero, the data does not show a difference. That is not proof that A and B are equal.
- No interval is shown for a metric with fewer than 10 cases, or when no case changed.
- With many metrics, one can look clear by chance. Trust most the one chosen before the run.

| Metric | A | B | B - A (points) | 95% interval (points) | Cases | Better / worse | Reading |
|---|---|---|---|---|---|---|---|
| Valid output | 60.7% | 92.9% | +32.1 | +14.3 to +50.0 | 28 | 9 / 0 | **B is better** |
| Item recall | 60.7% | 92.9% | +32.1 | +14.3 to +50.0 | 28 | 9 / 0 | **B is better** |
| Item precision | 93.1% | 90.2% | -2.9 | -8.8 to +0.0 | 17 | 0 / 1 | not clear |
| Quantity accuracy | 86.3% | 74.5% | -11.8 | -29.4 to +0.0 | 17 | 0 / 2 | not clear |
| Markup accuracy | 35.3% | 52.9% | +17.6 | -5.9 to +41.2 | 17 | 4 / 1 | not clear |
| Missing work reported | 100.0% | 100.0% | +0.0 | - | 2 | 0 / 0 | no case changed |
| Declined correctly | 0.0% | 0.0% | +0.0 | - | 2 | 0 / 0 | no case changed |
| Total cost error (absolute) | 74.2% | 85.6% | +11.4 | +1.2 to +24.3 | 17 | 3 / 4 | **B is worse** |

## Cost of one run

| | A | B |
|---|---|---|
| Latency p50 (s) | 17.7 | 21.9 |
| Latency p95 (s) | 30.0 | 93.9 |
| Input tokens (average) | 3,514 | 4,336 |
| Output tokens (average) | 188 | 214 |
| LLM calls (average) | 3.0 | 3.4 |

## Estimates that exist only in A or only in B

They have no pair, so they are not in the summary (except in valid output and recall). New estimates can show mistakes that a failed run was hiding.

| Case | Only in | Item precision | Quantity accuracy | Markup accuracy | Missing work reported | Total cost error (absolute) |
|---|---|---|---|---|---|---|
| sink-room-not-given | B | 100.0% | 100.0% | 100.0% | - | 0.0% |
| kitchen-counter-and-backsplash | B | 50.0% | 100.0% | 100.0% | 100.0% | 4.7% |
| outlets-and-lights | B | 66.7% | 50.0% | 100.0% | - | 10.0% |
| toilet-and-towel-rack | B | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% |
| base-cabinets-and-dishwasher | B | 50.0% | 100.0% | 100.0% | 100.0% | 28.6% |
| bathtub-and-water-heater | B | 50.0% | 100.0% | 100.0% | 100.0% | 25.0% |
| gfci-outlets | B | 100.0% | 100.0% | 100.0% | - | 0.0% |
| kitchen-sink-and-faucet | B | 100.0% | 100.0% | 100.0% | - | 0.0% |
| doors-and-trim | B | 100.0% | 100.0% | 0.0% | - | 4.2% |

## Cases that changed

| Case | Metric | A | B | |
|---|---|---|---|---|
| sink-room-not-given | Valid output | 0.0% | 100.0% | better |
| kitchen-counter-and-backsplash | Valid output | 0.0% | 100.0% | better |
| outlets-and-lights | Valid output | 0.0% | 100.0% | better |
| toilet-and-towel-rack | Valid output | 0.0% | 100.0% | better |
| base-cabinets-and-dishwasher | Valid output | 0.0% | 100.0% | better |
| bathtub-and-water-heater | Valid output | 0.0% | 100.0% | better |
| gfci-outlets | Valid output | 0.0% | 100.0% | better |
| kitchen-sink-and-faucet | Valid output | 0.0% | 100.0% | better |
| doors-and-trim | Valid output | 0.0% | 100.0% | better |
| sink-room-not-given | Item recall | 0.0% | 100.0% | better |
| kitchen-counter-and-backsplash | Item recall | 0.0% | 100.0% | better |
| outlets-and-lights | Item recall | 0.0% | 100.0% | better |
| toilet-and-towel-rack | Item recall | 0.0% | 100.0% | better |
| base-cabinets-and-dishwasher | Item recall | 0.0% | 100.0% | better |
| bathtub-and-water-heater | Item recall | 0.0% | 100.0% | better |
| gfci-outlets | Item recall | 0.0% | 100.0% | better |
| kitchen-sink-and-faucet | Item recall | 0.0% | 100.0% | better |
| doors-and-trim | Item recall | 0.0% | 100.0% | better |
| carpet-three-bedrooms | Item precision | 100.0% | 50.0% | **worse** |
| oak-floor-and-stairs | Quantity accuracy | 100.0% | 0.0% | **worse** |
| carpet-metric-bedroom | Quantity accuracy | 100.0% | 0.0% | **worse** |
| oak-floor-and-stairs | Markup accuracy | 100.0% | 0.0% | **worse** |
| carpet-metric-bedroom | Markup accuracy | 0.0% | 100.0% | better |
| bedroom-10-ft-ceiling | Markup accuracy | 0.0% | 100.0% | better |
| countertop-in-inches | Markup accuracy | 0.0% | 100.0% | better |
| only-the-walls | Markup accuracy | 0.0% | 100.0% | better |
| living-room-paint-and-windows | Total cost error (absolute) | 19.4% | 15.8% | better |
| oak-floor-and-stairs | Total cost error (absolute) | 0.0% | 38.6% | **worse** |
| carpet-metric-bedroom | Total cost error (absolute) | 4.2% | 90.7% | **worse** |
| bedroom-10-ft-ceiling | Total cost error (absolute) | 4.2% | 0.0% | better |
| countertop-in-inches | Total cost error (absolute) | 1050.0% | 1100.0% | **worse** |
| only-the-walls | Total cost error (absolute) | 4.2% | 0.0% | better |
| carpet-three-bedrooms | Total cost error (absolute) | 4.2% | 34.2% | **worse** |

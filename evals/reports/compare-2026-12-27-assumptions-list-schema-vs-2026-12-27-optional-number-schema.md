# A vs B: assumptions-list-schema vs optional-number-schema

| | A | B |
|---|---|---|
| Date | 2026-12-27 12:55 UTC | 2026-12-27 14:57 UTC |
| Code | `a32e459` + uncommitted changes | `e437e8d` + uncommitted changes |
| Model | `qwen3:8b`, temperature 0, thinking off | `qwen3:8b`, temperature 0, thinking off |
| Runs | 30 | 30 |

## Summary

Each metric uses only the cases that have a value in both A and B, so an average here can differ from the one in the report of A or B.

- **Interval**: where the average difference could be with other cases like these (95%). If it touches zero, the data does not show a difference. That is not proof that A and B are equal.
- No interval is shown for a metric with fewer than 10 cases, or when no case changed.
- With many metrics, one can look clear by chance. Trust most the one chosen before the run.

| Metric | A | B | B - A (points) | 95% interval (points) | Cases | Better / worse | Reading |
|---|---|---|---|---|---|---|---|
| Valid output | 92.9% | 96.4% | +3.6 | +0.0 to +10.7 | 28 | 1 / 0 | not clear |
| Item recall | 92.9% | 96.4% | +3.6 | +0.0 to +10.7 | 28 | 1 / 0 | not clear |
| Item precision | 86.5% | 87.8% | +1.3 | -5.1 to +7.7 | 26 | 2 / 2 | not clear |
| Quantity accuracy | 81.4% | 81.4% | +0.0 | -11.5 to +11.5 | 26 | 1 / 1 | not clear |
| Markup accuracy | 65.4% | 46.2% | -19.2 | -38.5 to +0.0 | 26 | 1 / 6 | not clear |
| Missing work reported | 100.0% | 100.0% | +0.0 | - | 6 | 0 / 0 | no case changed |
| Declined correctly | 0.0% | 0.0% | +0.0 | - | 2 | 0 / 0 | no case changed |
| Total cost error (absolute) | 58.7% | 56.8% | -1.9 | -9.3 to +5.9 | 26 | 5 / 5 | not clear |

## Cost of one run

| | A | B |
|---|---|---|
| Latency p50 (s) | 21.9 | 19.8 |
| Latency p95 (s) | 93.9 | 27.9 |
| Input tokens (average) | 4,336 | 3,895 |
| Output tokens (average) | 214 | 191 |
| LLM calls (average) | 3.4 | 3.3 |

## Estimates that exist only in A or only in B

They have no pair, so they are not in the summary (except in valid output and recall). New estimates can show mistakes that a failed run was hiding.

| Case | Only in | Item precision | Quantity accuracy | Markup accuracy | Missing work reported | Total cost error (absolute) |
|---|---|---|---|---|---|---|
| swap-wall-cabinets | B | 100.0% | 100.0% | 100.0% | - | 0.0% |

## Cases that changed

| Case | Metric | A | B | |
|---|---|---|---|---|
| swap-wall-cabinets | Valid output | 0.0% | 100.0% | better |
| swap-wall-cabinets | Item recall | 0.0% | 100.0% | better |
| living-room-paint-and-windows | Item precision | 66.7% | 50.0% | **worse** |
| sink-room-not-given | Item precision | 100.0% | 50.0% | **worse** |
| vinyl-floor-old-one-removed | Item precision | 50.0% | 100.0% | better |
| carpet-three-bedrooms | Item precision | 50.0% | 100.0% | better |
| oak-floor-and-stairs | Quantity accuracy | 0.0% | 100.0% | better |
| only-the-walls | Quantity accuracy | 100.0% | 0.0% | **worse** |
| sink-room-not-given | Markup accuracy | 100.0% | 0.0% | **worse** |
| oak-floor-and-stairs | Markup accuracy | 0.0% | 100.0% | better |
| bedroom-10-ft-ceiling | Markup accuracy | 100.0% | 0.0% | **worse** |
| countertop-in-inches | Markup accuracy | 100.0% | 0.0% | **worse** |
| gfci-outlets | Markup accuracy | 100.0% | 0.0% | **worse** |
| only-the-walls | Markup accuracy | 100.0% | 0.0% | **worse** |
| two-rooms-two-floors | Markup accuracy | 100.0% | 0.0% | **worse** |
| living-room-paint-and-windows | Total cost error (absolute) | 15.8% | 23.1% | **worse** |
| sink-room-not-given | Total cost error (absolute) | 0.0% | 65.0% | **worse** |
| oak-floor-and-stairs | Total cost error (absolute) | 38.6% | 0.0% | better |
| bedroom-10-ft-ceiling | Total cost error (absolute) | 0.0% | 4.2% | **worse** |
| countertop-in-inches | Total cost error (absolute) | 1100.0% | 1050.0% | better |
| gfci-outlets | Total cost error (absolute) | 0.0% | 4.2% | **worse** |
| only-the-walls | Total cost error (absolute) | 0.0% | 17.2% | **worse** |
| vinyl-floor-old-one-removed | Total cost error (absolute) | 23.2% | 4.2% | better |
| carpet-three-bedrooms | Total cost error (absolute) | 34.2% | 4.2% | better |
| two-rooms-two-floors | Total cost error (absolute) | 10.7% | 1.3% | better |

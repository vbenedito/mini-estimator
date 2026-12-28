# A vs B: optional-number-schema vs markup-without-example

| | A | B |
|---|---|---|
| Date | 2026-12-27 14:57 UTC | 2026-12-28 09:57 UTC |
| Code | `e437e8d` + uncommitted changes | `35e10ea` + uncommitted changes |
| Model | `qwen3:8b`, temperature 0, thinking off | `qwen3:8b`, temperature 0, thinking off |
| Runs | 30 | 30 |

## Summary

Each metric uses only the cases that have a value in both A and B, so an average here can differ from the one in the report of A or B.

- **Interval**: where the average difference could be with other cases like these (95%). If it touches zero, the data does not show a difference. That is not proof that A and B are equal.
- No interval is shown for a metric with fewer than 10 cases, or when no case changed.
- With many metrics, one can look clear by chance. Trust most the one chosen before the run.

| Metric | A | B | B - A (points) | 95% interval (points) | Cases | Better / worse | Reading |
|---|---|---|---|---|---|---|---|
| Valid output | 96.4% | 96.4% | +0.0 | - | 28 | 0 / 0 | no case changed |
| Item recall | 96.4% | 96.4% | +0.0 | - | 28 | 0 / 0 | no case changed |
| Item precision | 88.3% | 88.9% | +0.6 | -4.9 to +6.2 | 27 | 2 / 1 | not clear |
| Quantity accuracy | 82.1% | 82.1% | +0.0 | - | 27 | 0 / 0 | no case changed |
| Markup accuracy | 48.1% | 74.1% | +25.9 | +7.4 to +44.4 | 27 | 8 / 1 | **B is better** |
| Missing work reported | 100.0% | 100.0% | +0.0 | - | 6 | 0 / 0 | no case changed |
| Declined correctly | 0.0% | 0.0% | +0.0 | - | 2 | 0 / 0 | no case changed |
| Total cost error (absolute) | 54.7% | 55.9% | +1.1 | -6.0 to +7.6 | 27 | 8 / 7 | not clear |

## Cost of one run

| | A | B |
|---|---|---|
| Latency p50 (s) | 19.8 | 20.3 |
| Latency p95 (s) | 27.9 | 32.2 |
| Input tokens (average) | 3,895 | 3,876 |
| Output tokens (average) | 191 | 185 |
| LLM calls (average) | 3.3 | 3.3 |

## Estimates that exist only in A or only in B

They have no pair, so they are not in the summary (except in valid output and recall). New estimates can show mistakes that a failed run was hiding.

None.

## Cases that changed

| Case | Metric | A | B | |
|---|---|---|---|---|
| living-room-paint-and-windows | Item precision | 50.0% | 66.7% | better |
| sink-room-not-given | Item precision | 50.0% | 100.0% | better |
| vinyl-floor-old-one-removed | Item precision | 100.0% | 50.0% | **worse** |
| bedroom-lvp-baseboards | Markup accuracy | 0.0% | 100.0% | better |
| sink-room-not-given | Markup accuracy | 0.0% | 100.0% | better |
| ceiling-from-area | Markup accuracy | 100.0% | 0.0% | **worse** |
| countertop-in-inches | Markup accuracy | 0.0% | 100.0% | better |
| gfci-outlets | Markup accuracy | 0.0% | 100.0% | better |
| doors-and-trim | Markup accuracy | 0.0% | 100.0% | better |
| only-the-walls | Markup accuracy | 0.0% | 100.0% | better |
| vinyl-floor-old-one-removed | Markup accuracy | 0.0% | 100.0% | better |
| carpet-three-bedrooms | Markup accuracy | 0.0% | 100.0% | better |
| paint-bedroom-walls | Total cost error (absolute) | 4.2% | 8.3% | **worse** |
| bathroom-6m2-floor-walls-sink | Total cost error (absolute) | 33.7% | 28.0% | better |
| bedroom-lvp-baseboards | Total cost error (absolute) | 4.2% | 0.0% | better |
| living-room-paint-and-windows | Total cost error (absolute) | 23.1% | 15.6% | better |
| sink-room-not-given | Total cost error (absolute) | 65.0% | 0.0% | better |
| bathroom-mixed-units | Total cost error (absolute) | 99.1% | 125.1% | **worse** |
| bedroom-10-ft-ceiling | Total cost error (absolute) | 4.2% | 8.3% | **worse** |
| ceiling-from-area | Total cost error (absolute) | 0.0% | 8.3% | **worse** |
| countertop-in-inches | Total cost error (absolute) | 1050.0% | 1100.0% | **worse** |
| gfci-outlets | Total cost error (absolute) | 4.2% | 0.0% | better |
| doors-and-trim | Total cost error (absolute) | 4.2% | 0.0% | better |
| only-the-walls | Total cost error (absolute) | 17.2% | 12.5% | better |
| vinyl-floor-old-one-removed | Total cost error (absolute) | 4.2% | 28.6% | **worse** |
| carpet-three-bedrooms | Total cost error (absolute) | 4.2% | 0.0% | better |
| two-rooms-two-floors | Total cost error (absolute) | 1.3% | 14.5% | **worse** |

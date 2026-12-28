# A vs B: assumptions-list-schema vs markup-without-example

| | A | B |
|---|---|---|
| Date | 2026-12-27 12:55 UTC | 2026-12-28 09:57 UTC |
| Code | `a32e459` + uncommitted changes | `35e10ea` + uncommitted changes |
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
| Item precision | 86.5% | 88.5% | +1.9 | +0.0 to +5.8 | 26 | 1 / 0 | not clear |
| Quantity accuracy | 81.4% | 81.4% | +0.0 | -11.5 to +11.5 | 26 | 1 / 1 | not clear |
| Markup accuracy | 65.4% | 73.1% | +7.7 | -11.5 to +26.9 | 26 | 5 / 3 | not clear |
| Missing work reported | 100.0% | 100.0% | +0.0 | - | 6 | 0 / 0 | no case changed |
| Declined correctly | 0.0% | 0.0% | +0.0 | - | 2 | 0 / 0 | no case changed |
| Total cost error (absolute) | 58.7% | 58.0% | -0.7 | -5.7 to +3.4 | 26 | 6 / 7 | not clear |

## Cost of one run

| | A | B |
|---|---|---|
| Latency p50 (s) | 21.9 | 20.3 |
| Latency p95 (s) | 93.9 | 32.2 |
| Input tokens (average) | 4,336 | 3,876 |
| Output tokens (average) | 214 | 185 |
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
| carpet-three-bedrooms | Item precision | 50.0% | 100.0% | better |
| oak-floor-and-stairs | Quantity accuracy | 0.0% | 100.0% | better |
| only-the-walls | Quantity accuracy | 100.0% | 0.0% | **worse** |
| bedroom-lvp-baseboards | Markup accuracy | 0.0% | 100.0% | better |
| oak-floor-and-stairs | Markup accuracy | 0.0% | 100.0% | better |
| bedroom-10-ft-ceiling | Markup accuracy | 100.0% | 0.0% | **worse** |
| ceiling-from-area | Markup accuracy | 100.0% | 0.0% | **worse** |
| doors-and-trim | Markup accuracy | 0.0% | 100.0% | better |
| vinyl-floor-old-one-removed | Markup accuracy | 0.0% | 100.0% | better |
| carpet-three-bedrooms | Markup accuracy | 0.0% | 100.0% | better |
| two-rooms-two-floors | Markup accuracy | 100.0% | 0.0% | **worse** |
| paint-bedroom-walls | Total cost error (absolute) | 4.2% | 8.3% | **worse** |
| bathroom-6m2-floor-walls-sink | Total cost error (absolute) | 33.7% | 28.0% | better |
| bedroom-lvp-baseboards | Total cost error (absolute) | 4.2% | 0.0% | better |
| living-room-paint-and-windows | Total cost error (absolute) | 15.8% | 15.6% | better |
| bathroom-mixed-units | Total cost error (absolute) | 99.1% | 125.1% | **worse** |
| oak-floor-and-stairs | Total cost error (absolute) | 38.6% | 0.0% | better |
| bedroom-10-ft-ceiling | Total cost error (absolute) | 0.0% | 8.3% | **worse** |
| ceiling-from-area | Total cost error (absolute) | 0.0% | 8.3% | **worse** |
| doors-and-trim | Total cost error (absolute) | 4.2% | 0.0% | better |
| only-the-walls | Total cost error (absolute) | 0.0% | 12.5% | **worse** |
| vinyl-floor-old-one-removed | Total cost error (absolute) | 23.2% | 28.6% | **worse** |
| carpet-three-bedrooms | Total cost error (absolute) | 34.2% | 0.0% | better |
| two-rooms-two-floors | Total cost error (absolute) | 10.7% | 14.5% | **worse** |

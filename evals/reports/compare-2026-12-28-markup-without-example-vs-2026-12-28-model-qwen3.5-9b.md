# A vs B: markup-without-example vs model-qwen3.5-9b

| | A | B |
|---|---|---|
| Date | 2026-12-28 09:57 UTC | 2026-12-28 10:21 UTC |
| Code | `35e10ea` + uncommitted changes | `5ae6f54` + uncommitted changes |
| Model | `qwen3:8b`, temperature 0, thinking off | `qwen3.5:9b`, temperature 0, thinking off |
| Runs | 30 | 30 |

## Summary

Each metric uses only the cases that have a value in both A and B, so an average here can differ from the one in the report of A or B.

- **Interval**: where the average difference could be with other cases like these (95%). If it touches zero, the data does not show a difference. That is not proof that A and B are equal.
- No interval is shown for a metric with fewer than 10 cases, or when no case changed.
- With many metrics, one can look clear by chance. Trust most the one chosen before the run.

| Metric | A | B | B - A (points) | 95% interval (points) | Cases | Better / worse | Reading |
|---|---|---|---|---|---|---|---|
| Fully right | 40.0% | 76.7% | +36.7 | +16.7 to +56.7 | 30 | 12 / 1 | **B is better** |
| Valid output | 96.4% | 89.3% | -7.1 | -21.4 to +7.1 | 28 | 1 / 3 | not clear |
| Item recall | 96.4% | 89.3% | -7.1 | -21.4 to +7.1 | 28 | 1 / 3 | not clear |
| Item precision | 91.7% | 100.0% | +8.3 | +2.1 to +15.3 | 24 | 5 / 0 | **B is better** |
| Quantity accuracy | 79.9% | 97.9% | +18.1 | +5.6 to +32.6 | 24 | 6 / 0 | **B is better** |
| Markup accuracy | 70.8% | 100.0% | +29.2 | +12.5 to +50.0 | 24 | 7 / 0 | **B is better** |
| Invented markup | 47.6% | 0.0% | -47.6 | -66.7 to -28.6 | 21 | 10 / 0 | **B is better** |
| Missing work reported | 100.0% | 100.0% | +0.0 | - | 3 | 0 / 0 | no case changed |
| Declined correctly | 0.0% | 0.0% | +0.0 | - | 2 | 0 / 0 | no case changed |
| Total cost error (absolute) | 61.6% | 4.5% | -57.1 | -152.0 to -6.4 | 24 | 13 / 0 | **B is better** |

## Cost of one run

| | A | B |
|---|---|---|
| Latency p50 (s) | 20.3 | 26.0 |
| Latency p95 (s) | 32.2 | 58.8 |
| Input tokens (average) | 3,876 | 7,363 |
| Output tokens (average) | 185 | 253 |
| LLM calls (average) | 3.3 | 4.5 |

## Estimates that exist only in A or only in B

They have no pair, so they are not in the summary (except in fully right, valid output and recall). New estimates can show mistakes that a failed run was hiding.

| Case | Only in | Item precision | Quantity accuracy | Markup accuracy | Invented markup | Missing work reported | Total cost error (absolute) |
|---|---|---|---|---|---|---|---|
| kitchen-counter-and-backsplash | A | 50.0% | 100.0% | 100.0% | 0.0% | 100.0% | 4.7% |
| oak-floor-and-stairs | A | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 0.0% |
| bathtub-and-water-heater | A | 50.0% | 100.0% | 100.0% | 0.0% | 100.0% | 25.0% |
| paint-two-bedrooms | B | 100.0% | 0.0% | 100.0% | 0.0% | - | 53.2% |

## Cases that changed

| Case | Metric | A | B | |
|---|---|---|---|---|
| paint-bedroom-walls | Fully right | 0.0% | 100.0% | better |
| bathroom-6m2-floor-walls-sink | Fully right | 0.0% | 100.0% | better |
| living-room-paint-and-windows | Fully right | 0.0% | 100.0% | better |
| outlets-and-lights | Fully right | 0.0% | 100.0% | better |
| base-cabinets-and-dishwasher | Fully right | 0.0% | 100.0% | better |
| oak-floor-and-stairs | Fully right | 100.0% | 0.0% | **worse** |
| carpet-metric-bedroom | Fully right | 0.0% | 100.0% | better |
| bedroom-10-ft-ceiling | Fully right | 0.0% | 100.0% | better |
| ceiling-from-area | Fully right | 0.0% | 100.0% | better |
| countertop-in-inches | Fully right | 0.0% | 100.0% | better |
| only-the-walls | Fully right | 0.0% | 100.0% | better |
| vinyl-floor-old-one-removed | Fully right | 0.0% | 100.0% | better |
| two-rooms-two-floors | Fully right | 0.0% | 100.0% | better |
| kitchen-counter-and-backsplash | Valid output | 100.0% | 0.0% | **worse** |
| paint-two-bedrooms | Valid output | 0.0% | 100.0% | better |
| oak-floor-and-stairs | Valid output | 100.0% | 0.0% | **worse** |
| bathtub-and-water-heater | Valid output | 100.0% | 0.0% | **worse** |
| kitchen-counter-and-backsplash | Item recall | 100.0% | 0.0% | **worse** |
| paint-two-bedrooms | Item recall | 0.0% | 100.0% | better |
| oak-floor-and-stairs | Item recall | 100.0% | 0.0% | **worse** |
| bathtub-and-water-heater | Item recall | 100.0% | 0.0% | **worse** |
| living-room-paint-and-windows | Item precision | 66.7% | 100.0% | better |
| outlets-and-lights | Item precision | 66.7% | 100.0% | better |
| base-cabinets-and-dishwasher | Item precision | 50.0% | 100.0% | better |
| vinyl-floor-old-one-removed | Item precision | 50.0% | 100.0% | better |
| two-rooms-two-floors | Item precision | 66.7% | 100.0% | better |
| bathroom-6m2-floor-walls-sink | Quantity accuracy | 66.7% | 100.0% | better |
| living-room-paint-and-windows | Quantity accuracy | 50.0% | 100.0% | better |
| outlets-and-lights | Quantity accuracy | 50.0% | 100.0% | better |
| carpet-metric-bedroom | Quantity accuracy | 0.0% | 100.0% | better |
| countertop-in-inches | Quantity accuracy | 0.0% | 100.0% | better |
| only-the-walls | Quantity accuracy | 0.0% | 100.0% | better |
| paint-bedroom-walls | Markup accuracy | 0.0% | 100.0% | better |
| bathroom-6m2-floor-walls-sink | Markup accuracy | 0.0% | 100.0% | better |
| living-room-paint-and-windows | Markup accuracy | 0.0% | 100.0% | better |
| bathroom-mixed-units | Markup accuracy | 0.0% | 100.0% | better |
| bedroom-10-ft-ceiling | Markup accuracy | 0.0% | 100.0% | better |
| ceiling-from-area | Markup accuracy | 0.0% | 100.0% | better |
| two-rooms-two-floors | Markup accuracy | 0.0% | 100.0% | better |
| paint-bedroom-walls | Invented markup | 100.0% | 0.0% | better |
| bathroom-6m2-floor-walls-sink | Invented markup | 100.0% | 0.0% | better |
| living-room-paint-and-windows | Invented markup | 100.0% | 0.0% | better |
| bathroom-mixed-units | Invented markup | 100.0% | 0.0% | better |
| bedroom-10-ft-ceiling | Invented markup | 100.0% | 0.0% | better |
| ceiling-from-area | Invented markup | 100.0% | 0.0% | better |
| doors-and-trim | Invented markup | 100.0% | 0.0% | better |
| vinyl-floor-old-one-removed | Invented markup | 100.0% | 0.0% | better |
| carpet-three-bedrooms | Invented markup | 100.0% | 0.0% | better |
| two-rooms-two-floors | Invented markup | 100.0% | 0.0% | better |
| paint-bedroom-walls | Total cost error (absolute) | 8.3% | 0.0% | better |
| bathroom-6m2-floor-walls-sink | Total cost error (absolute) | 28.0% | 0.0% | better |
| living-room-paint-and-windows | Total cost error (absolute) | 15.6% | 0.0% | better |
| bathroom-mixed-units | Total cost error (absolute) | 125.1% | 107.8% | better |
| outlets-and-lights | Total cost error (absolute) | 10.0% | 0.0% | better |
| base-cabinets-and-dishwasher | Total cost error (absolute) | 28.6% | 0.0% | better |
| carpet-metric-bedroom | Total cost error (absolute) | 90.7% | 0.0% | better |
| bedroom-10-ft-ceiling | Total cost error (absolute) | 8.3% | 0.0% | better |
| ceiling-from-area | Total cost error (absolute) | 8.3% | 0.0% | better |
| countertop-in-inches | Total cost error (absolute) | 1100.0% | 0.0% | better |
| only-the-walls | Total cost error (absolute) | 12.5% | 0.0% | better |
| vinyl-floor-old-one-removed | Total cost error (absolute) | 28.6% | 0.0% | better |
| two-rooms-two-floors | Total cost error (absolute) | 14.5% | 0.0% | better |

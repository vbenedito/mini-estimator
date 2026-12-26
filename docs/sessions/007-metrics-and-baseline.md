# Session 007 - Metrics and baseline

Date: 2026-12-26

## Done
- `evals/scoring.py`: `score_run()` (ADR 0010).
- `AgentResult` now has `latency_s`, `input_tokens` and `output_tokens`.
- `evals/report.py` and `evals/run_evals.py`: run the cases and save a report.
- Baseline with `qwen3:8b`, prompt unchanged: `evals/reports/2026-12-26-baseline.md`.
- Tests: 196 passing, 43 new.

| Metric | Baseline | Cases |
|---|---|---|
| Valid output | 60.0% | 10 |
| Item recall | 60.0% | 10 |
| Item precision | 94.4% | 6 |
| Quantity accuracy | 77.8% | 6 |
| Markup accuracy | 16.7% | 6 |
| Missing work reported | 100.0% | 1 |
| Total cost error (absolute) | 26.8% | 6 |
| Latency p50 / p95 | 21.1 s / 29.8 s | 10 |

## Failures seen
- **Empty last answer (4 cases):** sink, kitchen, outlets, two bedrooms. The run ends as `no_tool_call`, but the model
  had generated 64 to 113 tokens. The sink case was sent to Ollama again in raw mode, with a prompt rebuilt by hand:
  the model called `build_estimate` with invalid JSON (`"assumptions": {"text"}` instead of `["text"]`). Ollama seems to
  drop such a call without an error. Confirmed only for the sink; likely for the other three.
- **Invented markup (5 of 6):** 15% or 25%. The only right one is the case where the user gave the markup.
- **Miscopied quantity:** 6.458 instead of 64.58 sq ft, next to an assumption that says 64.58.
- **Mixed units:** height 9 sent with unit "m", so a 9 ft ceiling became 9 m and the total doubled.
- **Invented facts:** a 9 ft ceiling and a door to paint in the living room, a 2.5 m ceiling in the bathroom.

## Learned
- A metric says where to look, the trace says why. Low recall looked like a search problem; it was a format problem.
- An average means little without its number of cases: 100% missing work comes from one case.
- A total close to the right one can hide a wrong decision (4% off with an invented markup).
- Test the ruler too: a real answer showed that the first filter for the doors and windows note was too weak.

## Open
- `no_tool_call` hides two different failures: a text answer and a tool call lost on the way.
- Missing work was measured in one case only. S08 needs more cases for it.
- Nothing in the agent was fixed. Candidates by impact: the lost tool call, then the invented markup.

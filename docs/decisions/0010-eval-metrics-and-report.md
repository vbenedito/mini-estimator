# ADR 0010 - Eval metrics and report

Status: accepted (2026-12-26)

## Decisions
1. **Scoring is pure code** (`evals/scoring.py`): `EvalCase` + `AgentResult` -> `CaseScore`. No LLM, database or network.
2. **Several scores, not one.** Recall, precision, quantity, markup, total error, valid output and missing work
   each point to a different mistake.
3. **A run without an estimate scores recall 0 and invalid output.** The other quality metrics are empty and stay
   out of the averages. The report shows how many cases are behind each average.
4. **Each case has the same weight** in the averages. The total error is signed per case and absolute in the average.
5. **Tokens and latency are measured in our code** and stored in `AgentResult`. If one LLM call has no token count,
   the total is `None`, because a partial sum would look real.
6. **Each report is a Markdown file and a JSON file** in `evals/reports/`. The JSON keeps the full answers, the commit
   and the model settings. An existing report is never overwritten.
7. **Cases run once, one at a time, after a warm-up call.** Repeated runs belong to S09.

## Why
- The agent can vary between runs, but the ruler cannot.
- With the full answers saved, a new metric can be computed without calling the LLM again.
- In parallel, the cases would share one local model and the latency would be wrong.

## Alternatives considered
- Tokens and latency from the Langfuse API: no change in the agent, but it needs the network and a wait for the data.
- Leaving failed runs out of every metric: the averages would look better than the agent is.
- One combined score: easy to compare, but it hides which ability got worse.

## Consequences
- Precision, quantity, markup and total error describe only the runs that finished. Read them with the case counts.
- Assumptions that mention "door" are ignored when checking missing work, because the agent copies or rewrites the
  room tool's note about doors and windows. A true report in the same sentence would be missed.
- With 10 runs, p95 is the slowest run.
- Reports contain Langfuse trace links, which only project members can open unless a trace is made public.

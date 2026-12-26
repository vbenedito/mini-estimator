# Session 004 - LangGraph agent v0

Date: 2026-12-22

## Done
- `src/mini_estimator/llm.py`: `LLMSettings` (read from `.env`) and `get_chat_model()`.
- `src/mini_estimator/agent.py`: the graph, the system prompt and `run_agent(scope) -> AgentResult`
  (`estimate`, `stop_reason`, `llm_calls`, `trace_id`). Decisions in ADR 0007.
- `scripts/run_agent.py`: run one scope from the terminal and get the trace link.
- Tests: 102 passing, 19 new. `tests/test_agent.py` uses a scripted fake LLM; tests never send traces.
- Two real scopes with `qwen3:8b`, traced in Langfuse.

## What the real runs showed
| Scope | Result | Time |
|---|---|---|
| "Replace the floor of a 6 m2 bathroom with ceramic tile, paint the walls, new sink", Denver (run twice, same result) | 1,826.92 USD, wrong: about 34% low | 56 s and 40 s, 4 LLM calls |
| "Install luxury vinyl plank in a 12 x 10 ft bedroom and new baseboards", Austin, TX | 1,206.12 USD, right items and quantities, wrong markup | 27 s, 5 LLM calls |

1. **Wrong unit.** The tool returned 64.58 sq ft of floor; the LLM sent 6 and wrote that it had converted it.
   With 64.58 sq ft and the default markup, the total would be 2,767.51 USD (corrected in S06: 2,792.09 assumed a 2.5 m ceiling).
2. **Invented markup.** 15% every time, although no scope gave one. Untested hypothesis: copied from the
   `0.15 = 15%` example in the `build_estimate` docstring.
3. **False assumption.** It wrote that baseboard costs 1.50 USD. The estimate used the real 5.70, because
   prices come from the database (ADR 0006).
4. **Error recovery works.** It asked for category `FLR`, read the error and used `flooring`.

These are not fixed on purpose: without a measure we could not tell if a fix helped. They are the first
eval cases for S06.

## Learned
- An agent is an LLM choosing tools in a loop. A node reads the state and returns what changed; a conditional
  edge is our code choosing the next node; a reducer says how a new value joins the old one.
- Test the loop with a fake LLM ("does our code handle each situation?"). Measure the model with evals
  ("does it decide well?").
- All guardrails passed on a wrong estimate: valid is not correct.
- The final value says that something is wrong; the trace says at which step.

## Open
- Langfuse shows `Decimal` values as `<Decimal>` in tool artifacts. The readable values are in `content`.
- `add_messages` replaces a message that repeats an id, so a fake LLM must return a new message each time.
- The first call already spends about 950 input tokens on the prompt and the tool schemas.

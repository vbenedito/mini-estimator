# ADR 0007 - Agent loop, LLM access and tracing

Status: accepted (2026-12-22)

## Decisions
1. **LLM access through LangChain's `BaseChatModel`**, built only in `llm.py` (`ChatOllama` today).
   Changing the model is one line in `.env` (`LLM_MODEL`). Changing the provider is one `_build_*`
   function in `PROVIDERS` plus `LLM_PROVIDER`.
2. **Our own graph** (`agent` and `tools` nodes) instead of LangChain's `create_agent` and LangGraph's
   `ToolNode`. It is little code, every step is visible, and we control which errors reach the LLM.
3. **State has three fields**: `messages` (append-only), `estimate`, `llm_calls`.
4. **The run ends when `build_estimate` succeeds**, keeping the object the tool created. The LLM never
   rewrites the result.
5. **Limit of 10 LLM calls**, checked after the tools run, so an estimate built on the last call counts.
   LangGraph's own default is about 10,000 steps, which would not protect us.
6. **A text-only answer is a recorded failure** (`no_tool_call`), not retried. Measure it first.
7. **`ValueError` goes back to the LLM** as an error message, including missing arguments and unknown
   tools. Any other error stops the run.
8. **Tools return JSON and the original object** (`content_and_artifact`): JSON for the LLM and the trace,
   the object for our code.
9. **Temperature 0 and a fixed context of 8,192 tokens.** The five tool schemas take about 800 tokens and
   the whole catalog about 1,000.
10. **One trace per run**, opened in `run_agent`. Langfuse's callback handler records nodes, LLM calls with
    tokens, and tool calls. `AgentResult.trace_id` links a result to its trace (needed for feedback in S10b).

## Why
- The LLM chooses the next tool; code decides when to stop. Rules that must always hold are in code,
  because a prompt is only a request.
- `stop_reason` makes failures countable, which the evals need.

## Consequences
- Two new dependencies: `langchain-core` and `langchain-ollama`.
- Temperature 0 reduces variation between runs; it does not make the model correct.
- `completed` means a *valid* estimate, not a *correct* one.

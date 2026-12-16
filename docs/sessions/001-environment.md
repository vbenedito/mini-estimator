# Session 001 - Environment

Date: 2026-12-16

## Done
- `git init` (branch `main`), `.gitignore` (secrets, venv, caches), `.env.example` (names only).
- uv project, Python pinned to 3.12 (`.python-version`), lockfile `uv.lock`.
  Deps: langgraph, pydantic, langfuse (v5), python-dotenv, ollama. Dev: pytest.
- Folder layout from AGENTS.md: `src/mini_estimator/`, `data/`, `evals/`, `tests/`, `scripts/`, `web/`.
- Go/no-go gate `scripts/check_tool_calling.py`: **GO** for `qwen3:8b`.
  Thinking off: 10/10, ~3 s/call. Thinking on: 5/5, 11-31 s/call. Recorded in ADR 0002.
- `scripts/hello_trace.py`: one Ollama call traced in Langfuse cloud (root span `hello-trace` +
  generation `ollama-chat` with token usage). Confirmed via the Langfuse API.
- 4 unit tests for the tool-call validator (`uv run pytest`: 4 passed).

## Learned
- Tool calling: the model does not run anything. It returns a structured request
  ("call `get_unit_cost` with item=X, region=Y"); our code runs the function.
- A trace is a tree: a root span for the whole request, child observations for each step.
  A "generation" is the observation type for an LLM call (model, input, output, tokens).
- The Langfuse SDK buffers events and sends them in the background: short scripts must call `flush()`.

## Open
- The model sometimes fills in a state ("Denver" -> "Denver, CO"): normalize regions in tools (S03).
- Langfuse v5 uses `LANGFUSE_BASE_URL` (`LANGFUSE_HOST` is deprecated). Account is in the US region
  (`https://us.cloud.langfuse.com`).
- The `ollama` package is called directly in scripts; the provider-agnostic `llm.py` comes with the agent (S04).
- Thinking on vs off: candidate experiment for S10.

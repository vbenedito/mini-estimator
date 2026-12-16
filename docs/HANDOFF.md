# Handoff

## Current state
- S00 (conventions) and S01 (environment) done.
- uv project (Python 3.12), deps installed, layout in place. `uv run pytest` passes (4 tests).
- Model: `qwen3:8b` via Ollama, tool calling verified (ADR 0002). Use `think=False` by default.
- Langfuse cloud works: `uv run python scripts/hello_trace.py` sends a traced Ollama call.
  `.env` is filled by Vinicius (US region, `LANGFUSE_BASE_URL`).
- No domain code yet: `src/mini_estimator/` only has `__init__.py`.

## Notes for the next agent
- `scripts/` holds one-off checks; `tests/` can import them (pytest `pythonpath = ["scripts"]`).
- The model may add a state to region names ("Denver" -> "Denver, CO"). Keep this in mind when designing
  region keys in the pricing data (S02) and tool inputs (S03).

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S02 (Domain models + synthetic pricing data) from docs/ROADMAP.md.
- Pydantic models in src/mini_estimator/: Scope (the user's remodeling request), LineItem, Estimate.
  Propose the fields first and wait for my OK before writing code.
- Synthetic pricing data in SQLite under data/: unit costs per item and region, plus a small item catalog.
  A script that (re)builds the database from a readable source file (CSV or Python), so the data is reproducible.
  Think about region normalization (the model writes "Denver, CO" for "Denver").
- Unit tests for model validation and for the data build.
- Do not build tools or the agent yet (that is S03/S04).

Explain each step to me in Portuguese as we go. Finish with the end-of-session ritual from AGENTS.md.
```

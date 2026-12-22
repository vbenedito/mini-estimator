# Handoff

## Current state
- S00 (conventions), S01 (environment), S02 (domain models + pricing data) and S03 (tools) done.
- Model: `qwen3:8b` via Ollama, tool calling verified (ADR 0002). Use `think=False` by default.
- Langfuse cloud works (`scripts/hello_trace.py`). `.env` is filled by Vinicius (US region).
- Domain code in `src/mini_estimator/`:
  - `models.py`: `Scope`, `CatalogItem`, `LineItem`, `Estimate`, enums `Unit`, `Category`.
    Money is `Decimal`; totals are computed fields (the LLM never writes them).
  - `regions.py`: `normalize_region(text)` -> key like `denver_co`, raises `UnknownRegionError`.
  - `pricing_data.py`: `load_catalog()`, `build_database()`.
  - `tools.py`: the five functions the agent will call (ADR 0006):
    `list_catalog_items`, `get_unit_cost`, `room_quantities`, `room_quantities_from_area`, `build_estimate`.
- Data: `data/catalog.csv` (31 items), `data/regions.csv` (6 regions). Synthetic.
  `data/pricing.db` is git-ignored: build it with `uv run python scripts/build_pricing_db.py`.
- `uv run pytest`: 83 passing. Decisions in ADR 0005 and ADR 0006.

## Notes for the next agent
- Working mode (see AGENTS.md): small pieces, explain the "why" of each, wait for Vinicius's OK.
  He wants to learn AI engineering, not just receive code. Name the approaches as you use them.
- Tool errors: `ValueError` (including Pydantic's `ValidationError`) is wrong input, so send its message
  back to the LLM. `PricingDatabaseMissingError` is our setup, so stop the run.
- Tool docstrings and signatures are what the LLM sees. Changing them is a prompt change.
- `llm.py` does not exist yet; scripts call the `ollama` package directly.

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S04 (LangGraph agent v0) from docs/ROADMAP.md.
- Create src/mini_estimator/llm.py, the provider-agnostic module (ADR 0002). Default: Ollama, qwen3:8b.
- Build a LangGraph agent that takes a Scope, uses the five tools in tools.py and returns an Estimate.
- Send ValueError messages back to the LLM so it can correct itself; stop on setup errors; limit the steps.
- Trace every run in Langfuse: LLM calls with tokens, and each tool call.
- Propose the graph (nodes, edges, state) and the open decisions first, and explain them, before writing code.
- Check the current LangGraph and Langfuse docs, since their APIs change.
- No catalog search (S05) and no evals (S06) yet.

Go in small pieces, explain each one to me in Portuguese, and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

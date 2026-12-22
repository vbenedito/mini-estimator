# Handoff

## Current state
- S00 (conventions), S01 (environment) and S02 (domain models + pricing data) done.
- Model: `qwen3:8b` via Ollama, tool calling verified (ADR 0002). Use `think=False` by default.
- Langfuse cloud works (`scripts/hello_trace.py`). `.env` is filled by Vinicius (US region).
- Domain code in `src/mini_estimator/`:
  - `models.py`: `Scope`, `CatalogItem`, `LineItem`, `Estimate`, enums `Unit`, `Category`.
    Money is `Decimal`; totals are computed fields (the LLM never writes them).
  - `regions.py`: `load_regions()`, `normalize_region(text)` -> key like `denver_co`,
    raises `UnknownRegionError` (message lists known keys).
  - `pricing_data.py`: `load_catalog()`, `build_database()`.
- Data: `data/catalog.csv` (31 items), `data/regions.csv` (6 regions). Synthetic.
  `data/pricing.db` is git-ignored: build it with `uv run python scripts/build_pricing_db.py`.
  Tables: `regions`, `catalog_items`, `unit_costs(item_code, region_key, unit_cost_cents)`.
- `uv run pytest`: 39 passing. Decisions in ADR 0005.

## Notes for the next agent
- Working mode (see AGENTS.md): small pieces, explain the "why" of each, wait for Vinicius's OK.
  He wants to learn AI engineering, not just receive code.
- Prices are stored as integer cents; convert to `Decimal` (`Decimal(cents) / 100`) when reading.
- Tool inputs from the LLM may say "Denver, CO": always go through `normalize_region()`.

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S03 (Tools as plain Python functions + unit tests) from docs/ROADMAP.md.
- Plain Python functions the agent will call later, using the S02 models and data:
  get_unit_cost(item_code, region), search/list catalog items if needed, quantity helpers
  (e.g. wall area from room size), apply markup / build an Estimate.
- Regions go through normalize_region(); prices come from data/pricing.db.
- Errors must be clear enough for an LLM to self-correct.
- Propose the tool list and signatures first, and explain why each tool exists, before writing code.
- No LLM or agent yet (that is S04).

Go in small pieces, explain each one to me in Portuguese, and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

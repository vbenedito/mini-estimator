# Handoff

## Current state
- S00 (conventions), S01 (environment), S02 (domain models + pricing data), S03 (tools), S04 (agent v0) and S05 (catalog search) done.
- Model: `qwen3:8b` via Ollama, thinking off. Change it with `LLM_MODEL` in `.env` (ADR 0002, ADR 0007).
- Langfuse cloud works (US region). `.env` is filled by Vinicius.
- Domain code in `src/mini_estimator/`:
  - `models.py`: `Scope`, `CatalogItem`, `LineItem`, `Estimate`. Money is `Decimal`; totals are computed fields.
  - `regions.py`: `normalize_region(text)`. `pricing_data.py`: `load_catalog()`, `build_database()`.
  - `tools.py`: the five tools (ADR 0006, ADR 0008): `search_catalog`, `get_unit_cost`, `room_quantities`,
    `room_quantities_from_area`, `build_estimate`.
  - `search.py`: keyword search over item names, categories and aliases (ADR 0008).
  - `llm.py`: `LLMSettings`, `get_chat_model()`. The only module that knows the provider.
  - `agent.py`: the graph, `SYSTEM_PROMPT`, `run_agent(scope) -> AgentResult` (ADR 0007).
- Try it: `uv run python scripts/run_agent.py "Paint the walls of a 12 x 10 ft bedroom" "Denver"`.
- Data: `data/catalog.csv` (31 items, with search aliases), `data/regions.csv` (6 regions). Synthetic.
  `data/pricing.db` is git-ignored: build it with `uv run python scripts/build_pricing_db.py`.
- `uv run pytest`: 126 passing.
- Search recall@5: 100% on DEV, 83% on HELD_OUT queries (`tests/search_queries.py`).
- Input tokens per run on the two S04 scopes: 3,942 and 3,308 (S04: 5,969 and 6,048).

## Known agent failures (do not fix before measuring, see sessions 004 and 005)
- Miscopies a quantity the tool returned right: 6 (S04) or 6.458 (S05) instead of 64.58 sq ft.
- Sends a 15% markup that nobody asked for.
- Writes false assumptions (an invented price in S04; "64.58 sq ft" next to a quantity of 6.458 in S05).

## Notes for the next agent
- Working mode (see AGENTS.md): small pieces, explain the "why" of each, wait for Vinicius's OK.
  He wants to learn AI engineering, not just receive code. Name the approaches as you use them.
- Ask Vinicius before committing or pushing.
- Tool docstrings, signatures and errors, and `SYSTEM_PROMPT`, are what the LLM sees. Changing them is a
  prompt change.
- A new tool goes in `tools.py` and in `TOOL_FUNCTIONS` in `agent.py`. `ValueError` goes back to the LLM;
  any other error stops the run.
- Never add an alias to fix a HELD_OUT query without moving that query to DEV.
- Test the loop with `ScriptedModel` in `tests/test_agent.py`. A real run takes 30 to 60 s.

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S06 (eval case format + first 10 cases) from docs/ROADMAP.md.
- Explain what an eval is, how it differs from a unit test, and what makes a good eval case.
- Design the case format: the scope, the region and what we expect (items, quantities with a tolerance,
  markup, things that must not appear). Compare a few options and recommend the simplest one.
- Decide how to handle scopes with more than one acceptable answer ("new sink": bathroom or kitchen?).
- Write the first 10 cases with me. Include the known failures from the handoff (miscopied quantity,
  invented markup, false assumption) and a scope with an item the catalog does not have.
- Compute the expected quantities by hand or with our own code, never by copying the agent's answer.
- Validate every case with Pydantic and a test (codes exist, region is known, quantities are positive).
- No metrics script and no baseline run yet (S07), and do not fix the agent failures.

Propose the design and the open decisions first, before writing code. Go in small pieces, explain each one
to me in Portuguese, and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

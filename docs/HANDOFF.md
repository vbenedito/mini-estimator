# Handoff

## Current state
- S00 (conventions), S01 (environment), S02 (domain models + pricing data), S03 (tools) and S04 (agent v0) done.
- Model: `qwen3:8b` via Ollama, thinking off. Change it with `LLM_MODEL` in `.env` (ADR 0002, ADR 0007).
- Langfuse cloud works (US region). `.env` is filled by Vinicius.
- Domain code in `src/mini_estimator/`:
  - `models.py`: `Scope`, `CatalogItem`, `LineItem`, `Estimate`. Money is `Decimal`; totals are computed fields.
  - `regions.py`: `normalize_region(text)`. `pricing_data.py`: `load_catalog()`, `build_database()`.
  - `tools.py`: the five tools (ADR 0006): `list_catalog_items`, `get_unit_cost`, `room_quantities`,
    `room_quantities_from_area`, `build_estimate`.
  - `llm.py`: `LLMSettings`, `get_chat_model()`. The only module that knows the provider.
  - `agent.py`: the graph, `SYSTEM_PROMPT`, `run_agent(scope) -> AgentResult` (ADR 0007).
- Try it: `uv run python scripts/run_agent.py "Paint the walls of a 12 x 10 ft bedroom" "Denver"`.
- Data: `data/catalog.csv` (31 items), `data/regions.csv` (6 regions). Synthetic.
  `data/pricing.db` is git-ignored: build it with `uv run python scripts/build_pricing_db.py`.
- `uv run pytest`: 102 passing.

## Known agent failures (do not fix before measuring, see session 004)
- Sends the area in m2 as if it were sq ft, even after the tool returned the right value.
- Sends a 15% markup that nobody asked for.
- Writes false assumptions (an invented price).

## Notes for the next agent
- Working mode (see AGENTS.md): small pieces, explain the "why" of each, wait for Vinicius's OK.
  He wants to learn AI engineering, not just receive code. Name the approaches as you use them.
- Ask Vinicius before committing or pushing.
- Tool docstrings, signatures and errors, and `SYSTEM_PROMPT`, are what the LLM sees. Changing them is a
  prompt change.
- A new tool goes in `tools.py` and in `TOOL_FUNCTIONS` in `agent.py`. `ValueError` goes back to the LLM;
  any other error stops the run.
- Test the loop with `ScriptedModel` in `tests/test_agent.py`. A real run takes 30 to 60 s.

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S05 (item catalog search, simple retrieval) from docs/ROADMAP.md.
- Let the agent find catalog items by meaning or keywords ("new sink", "vinyl floor") instead of listing
  whole categories.
- Compare the options first (keyword search, SQLite FTS, embeddings) and recommend the simplest one that
  works for 31 items. Explain what retrieval is and when embeddings are worth it.
- Decide whether it replaces list_catalog_items or lives next to it, and what happens when nothing matches.
- Test the search alone, without an LLM, with a small set of queries and expected items.
- Wire it into the agent, run one or two real scopes and read the traces with me. Compare the input tokens
  with S04.
- Do not fix the known agent failures listed in the handoff, and no eval set yet (S06).

Propose the design and the open decisions first, before writing code. Go in small pieces, explain each one
to me in Portuguese, and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

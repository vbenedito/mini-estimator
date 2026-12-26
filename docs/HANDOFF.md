# Handoff

## Current state
- S00 (conventions), S01 (environment), S02 (domain models + pricing data), S03 (tools), S04 (agent v0), S05 (catalog search)
  and S06 (eval case format + first 10 cases) done.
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
- Evals in `evals/` (ADR 0009): `case_format.py` (`EvalCase`, `ExpectedItem`, `reference_problems`) and
  `cases.py` (`CASES`, 10 cases). There are no metrics and no baseline yet.
- `uv run pytest`: 153 passing.
- Search recall@5: 100% on DEV, 83% on HELD_OUT queries (`tests/search_queries.py`).
- Input tokens per run on the two S04 scopes: 3,942 and 3,308 (S04: 5,969 and 6,048).

## Known agent failures (do not fix before measuring, see sessions 004, 005 and 006)
- Miscopies a quantity the tool returned right: 6 (S04) or 6.458 (S05) instead of 64.58 sq ft.
- Sends a markup that nobody asked for (15% or 25%).
- Writes false assumptions (an invented price in S04; "64.58 sq ft" next to a quantity of 6.458 in S05).

## Notes for the next agent
- Working mode (see AGENTS.md): small pieces, explain the "why" of each, wait for Vinicius's OK.
  He wants to learn AI engineering, not just receive code. Name the approaches as you use them.
- Ask Vinicius before committing or pushing.
- Tool docstrings, signatures and errors, and `SYSTEM_PROMPT`, are what the LLM sees. Changing them is a
  prompt change.
- A new tool goes in `tools.py` and in `TOOL_FUNCTIONS` in `agent.py`. `ValueError` goes back to the LLM;
  any other error stops the run.
- Work out expected quantities from the request, never from an agent's answer. Never change a case only to
  make the agent pass.
- Scripts in `evals/` import each other directly (`from cases import CASES`), like the ones in `scripts/`.
- Never add an alias to fix a HELD_OUT query without moving that query to DEV.
- Test the loop with `ScriptedModel` in `tests/test_agent.py`. A real run takes 30 to 60 s.

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S07 (metrics script + baseline run report) from docs/ROADMAP.md.
- Explain each metric before writing it: line-item recall and precision, quantity accuracy, markup accuracy,
  total cost error, valid-output rate, missing work reported, latency p50/p95 and tokens per estimate.
- Write the scoring as pure functions (EvalCase + AgentResult -> scores) with unit tests that use no LLM.
- Follow the consequences in ADR 0009: add up lines with the same code, ignore optional items, and compare the
  total with the closest right one when a case accepts several codes.
- Decide with me how to score a run that ends without an estimate, and how to get tokens and latency.
- Write a script that runs the 10 cases, traces each run in Langfuse and saves a report in the repo.
- Run the baseline with qwen3:8b and read the results with me, case by case.
- Do not fix the agent failures and do not change a case to make the agent pass.

Propose the design and the open decisions first, before writing code. Go in small pieces, explain each one
to me in Portuguese (briefly, I ask when I want more), and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

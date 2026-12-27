# Handoff

## Current state
- S00 to S09 done: conventions, environment, domain models, tools, agent v0, catalog search, eval cases, metrics, a
  baseline on 30 cases, and an experiment runner with its first experiment.
- Model: `qwen3:8b` via Ollama, thinking off. Change it with `LLM_MODEL` in `.env` (ADR 0002, ADR 0007).
- Langfuse cloud works (US region). `.env` is filled by Vinicius.
- Domain code in `src/mini_estimator/`:
  - `models.py`: `Scope`, `CatalogItem`, `LineItem`, `Estimate`. Money is `Decimal`; totals are computed fields.
  - `regions.py`: `normalize_region(text)`. `pricing_data.py`: `load_catalog()`, `build_database()`.
  - `tools.py`: the five tools (ADR 0006, ADR 0008): `search_catalog`, `get_unit_cost`, `room_quantities`,
    `room_quantities_from_area`, `build_estimate`.
  - `search.py`: keyword search over item names, categories and aliases (ADR 0008).
  - `llm.py`: `LLMSettings`, `get_chat_model()`. The only module that knows the provider.
  - `agent.py`: the graph, `SYSTEM_PROMPT`, `run_agent(scope) -> AgentResult` with tokens, latency and the final
    text (ADR 0007). `empty_answer` means no text and no tool call (ADR 0011).
- Try it: `uv run python scripts/run_agent.py "Paint the walls of a 12 x 10 ft bedroom" "Denver"`.
- Data: `data/catalog.csv` (31 items, with search aliases), `data/regions.csv` (6 regions). Synthetic.
  `data/pricing.db` is git-ignored: build it with `uv run python scripts/build_pricing_db.py`.
- Evals in `evals/` (ADR 0009, ADR 0010, ADR 0011, ADR 0012):
  - `case_format.py` and `cases.py` (`CASES`, 30 cases, each with a tag).
  - `scoring.py`: `score_run(case, result) -> CaseScore`. `report.py`: averages, groups and Markdown.
  - `run_evals.py <label> [--case ID] [--temperature T --repeats N]`: runs the cases and saves
    `evals/reports/<date>-<label>.md` and `.json`. Repeating needs a temperature above 0.
  - `run_compare.py <report A> <report B>`: paired differences with a bootstrap interval, saved as `compare-A-vs-B.md`.
- **Current numbers:** `evals/reports/2026-12-27-assumptions-list-schema.md`. Valid output 93%, precision 87%, markup accuracy
  65%, declined 0 of 2, 10 of 30 cases right in every metric. This is the A of the next experiment.
- Before the fix: `evals/reports/2026-12-26-baseline-30-cases.md`. A full run takes about 15 minutes.
- The S07 report has only the 10 original cases. Never compare its averages with the 30-case ones.
- `uv run pytest`: 278 passing.

## Known agent failures (measured, not fixed; details in sessions 008 and 009)
- **Invented markup**, 9 of 26 finished runs. `markup_pct` reaches the LLM as `{}`, because Ollama's client drops the type
  `float | None`. Same defect as `assumptions` had. Not proven to be the cause.
- **A similar item in place of missing work**: dishwasher as vanity, water heater as toilet, backsplash as tile removal.
- **Loop on an error**: `swap-wall-cabinets` sends items with quantity 0 and repeats the same call until the step limit.
- **One lost tool call left**: `paint-two-bedrooms`.
- **No valid way to decline** a request with nothing in the catalog: the prompt forbids text and `build_estimate` refuses an
  empty list.
- Wrong measurements: inches as feet, feet as meters, 6.458 instead of 64.58, square meters as square feet.
- Items nobody asked for: baseboards, doors, GFCI outlets, or a similar item in place of missing work.
- False assumptions, not measured by code. "Missing work reported" is also too generous (session 009).

## Notes for the next agent
- Working mode (see AGENTS.md): small pieces, explain the "why" of each, wait for Vinicius's OK.
  He wants to learn AI engineering, not just receive code. Name the approaches as you use them.
- Ask Vinicius before committing or pushing.
- Tool docstrings, signatures and errors, and `SYSTEM_PROMPT`, are what the LLM sees. Changing them is a
  prompt change.
- `| None` in a tool parameter reaches the LLM without a type. `tests/test_tool_schemas.py` checks what is sent.
- A new tool goes in `tools.py` and in `TOOL_FUNCTIONS` in `agent.py`. `ValueError` goes back to the LLM;
  any other error stops the run.
- Work out expected quantities from the request, never from an agent's answer. Never change a case only to
  make the agent pass.
- Never edit or overwrite a saved report. Commit before a run that will be compared, so the report names exact code.
- A test loads every saved report and scores it again. If a metric changes on purpose, decide with Vinicius what to do
  with the old scores.
- Scripts in `evals/` import each other directly (`from cases import CASES`), like the ones in `scripts/`.
- Never add an alias to fix a HELD_OUT query without moving that query to DEV.
- Choose the main metric and write what you expect before a run. Close heavy apps if latency will be compared.
- Test the loop with `ScriptedModel` in `tests/test_agent.py`. A real run takes 10 to 60 s.

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S10 (model/provider comparison) from docs/ROADMAP.md.
- Decide with me first: do we fix `markup_pct` in the tool schema before comparing models (one small experiment, same defect as
  `assumptions` in session 009), or compare the models with the agent as it is? Explain what each order would teach us.
- Propose which models to compare: local vs local, or local vs a cheap API. Check that a local one fits in 16 GB, and look up
  current prices and tool calling support. A paid API needs my OK and a cost estimate before any call.
- Decide with me: one run at temperature 0, or repeated runs with seeds. Say what each one measures.
- Choose the main metric and write what we expect before the run. Compare in pairs with evals/run_compare.py.
- Check what each provider really sends to the model about our tools. The schema is prompt.
- Do not change a case to make a model pass. Never overwrite a saved report.

Propose the design and the open decisions first, before writing code. Go in small pieces, explain each one
to me in Portuguese (briefly, I ask when I want more), and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

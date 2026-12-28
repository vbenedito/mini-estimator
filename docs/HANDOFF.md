# Handoff

## Current state
- S00 to S10 done: conventions, environment, domain models, tools, agent v0, catalog search, eval cases, metrics, a
  baseline on 30 cases, an experiment runner, and a comparison of two local models.
- Model: `qwen3.5:9b` via Ollama, thinking off. Change it with `LLM_MODEL` in `.env` (ADR 0002, ADR 0007, ADR 0013). It takes
  about 8 GB of the 16 GB. `qwen3:8b` is still installed.
- Only free local models: Vinicius does not want a paid API for now.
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
- Evals in `evals/` (ADR 0009, ADR 0010, ADR 0011, ADR 0012, ADR 0013):
  - `case_format.py` and `cases.py` (`CASES`, 30 cases, each with a tag).
  - `scoring.py`: `score_run(case, result) -> CaseScore`, `fully_right`, `invented_markup`. `report.py`: averages, groups and Markdown.
  - `run_evals.py <label> [--case ID] [--temperature T --repeats N]`: runs the cases and saves
    `evals/reports/<date>-<label>.md` and `.json`. Repeating needs a temperature above 0.
  - `run_compare.py <report A> <report B>`: paired differences with a bootstrap interval, saved as `compare-A-vs-B.md`.
- **Current numbers:** `evals/reports/2026-12-28-model-qwen3.5-9b.md`. Fully right 23 of 30, valid output 89%, precision 100%,
  quantity 94%, markup accuracy 100%, declined 0 of 2. This is the A of the next experiment.
- Same code with `qwen3:8b`: `evals/reports/2026-12-28-markup-without-example.md`. A full run takes about 15 minutes.
- "Fully right" and "Invented markup" are only in the Markdown of the last report. For the older ones, `run_compare.py` computes them.
- The S07 report has only the 10 original cases. Never compare its averages with the 30-case ones.
- `uv run pytest`: 304 passing.

## Known agent failures with `qwen3.5:9b` (measured, not fixed; details in session 010)
- **Search loop**, 4 of 30 cases, all with work that the catalog does not have. `search_catalog` returns a similar but wrong item
  ("water heater" gives a toilet), the model rejects it and repeats the search until the step limit. The note "leave this work
  out and say so in the assumptions" is only sent when nothing at all is found, and the prompt does not say when to stop.
- **No valid way to decline** a request with nothing in the catalog: the prompt forbids text and `build_estimate` refuses an
  empty list. `roof-and-gutters` loops and `wooden-deck` is priced as oak floor.
- `bathroom-mixed-units`: the 9 ft ceiling was used as 9 m, because the floor area is in m2.
- `paint-two-bedrooms`: 752 sq ft for both rooms, plus 400 for one of them again.
- "Missing work reported" is too generous (session 009).
- The failures of `qwen3:8b` (invented markup, similar items, lost tool calls) are in sessions 008 to 010.

## Notes for the next agent
- Working mode (see AGENTS.md): small pieces, explain the "why" of each, wait for Vinicius's OK.
  He wants to learn AI engineering, not just receive code. Name the approaches as you use them.
- Ask Vinicius before committing or pushing.
- Tool docstrings, signatures and errors, and `SYSTEM_PROMPT`, are what the LLM sees. Changing them is a
  prompt change.
- `| None` in a tool parameter reaches the LLM without a type. Use `OptionalNumber`. `tests/test_tool_schemas.py` checks it.
- An example value in a tool description can be copied as an answer (session 010).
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

Task: session S10a (the search loop) from docs/ROADMAP.md.
- With qwen3.5:9b, 4 of 30 cases with work that the catalog does not have reach the step limit (docs/sessions/010-model-comparison.md).
  Look at the 4 runs first and confirm that they have the same cause: only one was replayed.
- Propose ways to fix it and what each one would teach us. For example: a rule in the prompt about when to stop, a note in the result
  of search_catalog, or a guardrail in code for repeated calls. Decide with me, and change one thing at a time.
- Decide with me if a valid way to decline (nothing in the catalog) belongs to this session or to another one.
- Choose the main metric and write what we expect before the run. A = evals/reports/2026-12-28-model-qwen3.5-9b.json.
- Check that the cases without missing work do not get worse.
- Only free local models. Do not change a case to make the agent pass. Never overwrite a saved report.

Propose the design and the open decisions first, before writing code. Go in small pieces, explain each one
to me in Portuguese (briefly, I ask when I want more), and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

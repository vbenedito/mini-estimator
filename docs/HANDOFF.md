# Handoff

## Current state
- S00 to S08 done: conventions, environment, domain models, tools, agent v0, catalog search, eval cases, metrics, and a
  baseline on 30 cases.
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
- Evals in `evals/` (ADR 0009, ADR 0010, ADR 0011):
  - `case_format.py` and `cases.py` (`CASES`, 30 cases, each with a tag).
  - `scoring.py`: `score_run(case, result) -> CaseScore`. `report.py`: averages, groups and Markdown.
  - `run_evals.py <label> [--case ID]`: runs the cases and saves `evals/reports/<date>-<label>.md` and `.json`.
- Baseline: `evals/reports/2026-12-26-baseline-30-cases.md`. Valid output 61%, recall 61%, precision 93%, markup accuracy 35%,
  declined 0 of 2, total error 74% (median 4%), p50 18 s. The full run takes about 10 minutes.
- The S07 report has only the 10 original cases. Never compare its averages with the 30-case ones.
- `uv run pytest`: 251 passing.

## Known agent failures (measured, not fixed; details in session 008)
- **Lost tool call, 11 of 28:** invalid JSON in `build_estimate`, dropped by Ollama without an error. In 10 of them the model
  wrote `"assumptions": {"text"}`. It happens in runs that did not use a room tool.
- **Invented markup, 11 of 14** finished runs where the user gave none: mostly 25% for painting, 15% for flooring.
- **No valid way to decline** a request with nothing in the catalog: the prompt forbids text and `build_estimate` refuses an
  empty list.
- Wrong measurements: inches as feet, feet as meters, 6.458 instead of 64.58.
- Items nobody asked for: baseboards, doors, GFCI outlets, or a similar item in place of missing work.
- False assumptions, not measured by code.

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
- Never edit or overwrite a saved report. Commit before a run that will be compared, so the report names exact code.
- A test loads every saved report and scores it again. If a metric changes on purpose, decide with Vinicius what to do
  with the old scores.
- Scripts in `evals/` import each other directly (`from cases import CASES`), like the ones in `scripts/`.
- Never add an alias to fix a HELD_OUT query without moving that query to DEV.
- Test the loop with `ScriptedModel` in `tests/test_agent.py`. A real run takes 10 to 60 s.

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S09 (experiment runner: repeated runs, bootstrap CI, A vs B report) from docs/ROADMAP.md.
- Start by checking the variation: at temperature 0, two runs of the 10 original cases gave identical estimates. Decide
  with me what repeated runs should vary, and what the confidence interval should resample (cases, runs or both).
- Compare A and B on the same cases, in pairs. Explain to me why, and how to read an interval with only 30 cases.
- First experiment: the lost tool call (session 008), because it hides the other failures. Propose the possible fixes and
  choose one with me. Change one thing at a time.
- Say before the run what we expect to go up and what may go down (for example, precision).
- Do not change a case to make the agent pass. Never overwrite a saved report.

Propose the design and the open decisions first, before writing code. Go in small pieces, explain each one
to me in Portuguese (briefly, I ask when I want more), and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

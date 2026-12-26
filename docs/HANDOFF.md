# Handoff

## Current state
- S00 to S07 done: conventions, environment, domain models, tools, agent v0, catalog search, eval cases, metrics and baseline.
- Model: `qwen3:8b` via Ollama, thinking off. Change it with `LLM_MODEL` in `.env` (ADR 0002, ADR 0007).
- Langfuse cloud works (US region). `.env` is filled by Vinicius.
- Domain code in `src/mini_estimator/`:
  - `models.py`: `Scope`, `CatalogItem`, `LineItem`, `Estimate`. Money is `Decimal`; totals are computed fields.
  - `regions.py`: `normalize_region(text)`. `pricing_data.py`: `load_catalog()`, `build_database()`.
  - `tools.py`: the five tools (ADR 0006, ADR 0008): `search_catalog`, `get_unit_cost`, `room_quantities`,
    `room_quantities_from_area`, `build_estimate`.
  - `search.py`: keyword search over item names, categories and aliases (ADR 0008).
  - `llm.py`: `LLMSettings`, `get_chat_model()`. The only module that knows the provider.
  - `agent.py`: the graph, `SYSTEM_PROMPT`, `run_agent(scope) -> AgentResult` with tokens and latency (ADR 0007).
- Try it: `uv run python scripts/run_agent.py "Paint the walls of a 12 x 10 ft bedroom" "Denver"`.
- Data: `data/catalog.csv` (31 items, with search aliases), `data/regions.csv` (6 regions). Synthetic.
  `data/pricing.db` is git-ignored: build it with `uv run python scripts/build_pricing_db.py`.
- Evals in `evals/` (ADR 0009, ADR 0010):
  - `case_format.py` and `cases.py` (`CASES`, 10 cases).
  - `scoring.py`: `score_run(case, result) -> CaseScore`. `report.py`: averages and Markdown.
  - `run_evals.py <label> [--case ID]`: runs the cases and saves `evals/reports/<date>-<label>.md` and `.json`.
- Baseline: `evals/reports/2026-12-26-baseline.md`. Valid output 60%, recall 60%, markup accuracy 17%,
  total error 27%, p50 21 s. The full run takes about 4 minutes.
- `uv run pytest`: 196 passing.

## Known agent failures (measured, not fixed; see session 007)
- Ends with an empty answer in 4 of 10 cases. In the sink case the model wrote a `build_estimate` call with invalid
  JSON and Ollama seems to have dropped it. Not confirmed for the kitchen, outlets and two bedrooms cases.
- Sends a markup that nobody asked for (15% or 25%) in 5 of 6 finished runs.
- Miscopies a quantity the tool returned right (6.458 instead of 64.58 sq ft).
- Sends a height in feet with unit "m" (mixed units case).
- Invents facts and writes false assumptions (ceiling height, a door to paint).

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
- Scripts in `evals/` import each other directly (`from cases import CASES`), like the ones in `scripts/`.
- Never add an alias to fix a HELD_OUT query without moving that query to DEV.
- Test the loop with `ScriptedModel` in `tests/test_agent.py`. A real run takes 10 to 60 s.

## Prompt for the next window
```
We are working on ~/projects/mini-estimator. Read AGENTS.md and docs/HANDOFF.md first, and follow them.

Task: session S08 (grow the eval set to 25-40 cases and review failure modes in traces) from docs/ROADMAP.md.
- Start with error analysis: read the baseline report and its traces with me and group the failures into types.
- Check if the empty last answers of the kitchen, outlets and two bedrooms cases have the same cause as the sink
  case (a build_estimate call with invalid JSON). Decide with me if they need their own stop reason.
- Use the failure types to choose new cases, including more cases with missing work. Decide with me how to handle a
  request where nothing is in the catalog (see ADR 0009).
- Work out every expected quantity from the request, never from an agent's answer.
- Run the larger set as a new baseline with qwen3:8b and read the results with me. Keep the old report.
- Do not fix the agent failures and do not change a case to make the agent pass.

Propose the design and the open decisions first, before writing code. Go in small pieces, explain each one
to me in Portuguese (briefly, I ask when I want more), and wait for my OK between pieces.
Finish with the end-of-session ritual from AGENTS.md.
```

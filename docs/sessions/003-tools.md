# Session 003 - Tools as plain Python functions

Date: 2026-12-22

## Done
- `src/mini_estimator/tools.py`: five tools (ADR 0006).
  - `list_catalog_items(category=None)`: codes, names and units; no prices.
  - `get_unit_cost(item_code, region)`: price and unit, read-only database access.
  - `room_quantities(length, width, unit, height=None)` and
    `room_quantities_from_area(floor_area, unit, height=None)`: areas, perimeter and assumptions.
  - `build_estimate(region, items, markup_pct=None, assumptions=None)`: the final `Estimate`.
- `tests/test_tools.py`: 44 new tests, 83 passing in total. One runs the whole flow without an LLM.

## Learned
- Tool calling is not MCP. The model asks for a function and our code runs it. MCP is a protocol for
  sharing tools between applications; we do not need it here.
- A valid estimate is not a correct one: guardrails check the first, evals measure the second.
- Markup is applied to cost, margin is a share of the final price (20% markup is about 16.7% margin).

## Recap: AI-engineering approaches so far
| Approach | Meaning | Where |
|---|---|---|
| Structured output | The answer follows a fixed schema | `Estimate`, `LineItem` (S02) |
| Guardrails (deterministic) | Code rejects invalid values | Models and tools (S02, S03) |
| Tool design | Functions designed for an LLM to read | `tools.py` (S03) |
| Grounding | Real data instead of model memory | Catalog and prices from the database (S03) |
| Deterministic offloading | Code does what it does better than an LLM | Arithmetic, units, regions (S02, S03) |
| Error recovery | Errors teach the model how to retry | `Did you mean: ...` (S03) |
| Context management | Control what enters the context | Category filter (S03) |
| Model selection | Choose a model by testing it | `qwen3:8b` tool-calling gate (S01) |
| Observability | Record each step to investigate later | Langfuse, test trace only so far (S01) |

Not there yet: agent (S04), retrieval (S05), evals (S06-S08), experiments (S09-S10), and safety
guardrails such as prompt-injection checks (not planned).

## Open
- Repeated items are accepted. Two rooms can share a code, but it can also be double counting. Check in evals.
- Mixed units in one scope ("6 m2, 8 ft ceiling") are a good eval case for S06.
- S04 must decide how tool errors reach the LLM and set a limit on steps.

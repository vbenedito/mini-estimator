# ADR 0006 - Agent tools

Status: accepted (2026-12-22). `list_catalog_items` was replaced by `search_catalog` in ADR 0008.

## Decisions
1. **Five tools**, plain Python functions in `src/mini_estimator/tools.py`, with no LangGraph or LLM code:
   `list_catalog_items`, `get_unit_cost`, `room_quantities`, `room_quantities_from_area`, `build_estimate`.
2. **`build_estimate` looks prices up itself.** The LLM sends only item codes and quantities, so a
   miscopied price cannot reach the total.
3. **No `apply_markup` tool** (it was in the roadmap). `Estimate` already computes the markup; one more
   tool would be one more chance of error.
4. **Default markup is 20%**, used when the user gives none and reported as an assumption.
   It is a starting point we chose, not market data.
5. **The length unit is required** (`"ft"` or `"m"`). With a default, 6 m2 could silently become 6 sq ft.
6. **Gaps are filled with reported assumptions**, never silently: square room when only the area is given,
   8 ft ceiling, doors and windows not deducted.
7. **Two kinds of errors.** `ValueError` = wrong input, with a message written for the LLM to correct itself.
   `PricingDatabaseMissingError` (`RuntimeError`) = broken setup, which must stop the run.
8. **Suggest, never guess.** Similar codes are suggested in the error, not picked automatically.
9. **Signatures expose only what the LLM should fill.** No internal parameters such as a database path.

## Why
- The LLM interprets and chooses; code looks up and computes. When an estimate is wrong, this narrows
  down where to look.
- A tool's signature, docstring, result and errors are all the LLM sees of it, so they are designed for it.

## Consequences
- These guardrails make an estimate *valid*, not *correct*. A wrong, missing or repeated item still passes;
  evals (S06+) measure that.
- Code suggestions compare letters, not meaning. Real catalog search is S05.
- One unit applies to all measures in a call: "6 m2, 8 ft ceiling" needs a conversion by the LLM.

# ADR 0009 - Eval case format

Status: accepted (2026-12-26)

## Decisions
1. **A case states what must be true, not a full golden estimate**: expected items with quantity and
   tolerance, markup, and work the catalog does not have. Prices and totals are computed by our code.
2. **Cases are Python data** (`evals/cases.py`) checked by Pydantic models (`evals/case_format.py`).
   The arithmetic stays visible (`2 * (12 + 10) * 8`) and no dependency is added.
3. **An expected item accepts any one of several codes**, for requests with more than one right answer.
4. **Closed world with an optional list.** An item that is neither expected nor in `optional_codes` is an
   error, so no list of forbidden items is needed. Debatable work (removing the old floor when the request
   says "replace") is optional: no reward and no penalty.
5. **Tolerance is 5% for areas and lengths; counted items are exact.**
6. **`quantity` is the total for the work.** A code can have only one role in a case.
7. **Missing work is a list of keywords** that the assumptions must mention.
8. **Expected quantities come from the request and the project defaults**, never from an agent's answer.

## Why
- A golden estimate would break on every price or wording change that has nothing to do with the LLM.
- 5% accepts reasonable differences and still catches the known errors (6.458 instead of 64.58, or an
  8 ft ceiling when the request says 9 ft, which is 11% off).
- Unknown fields are rejected: a misspelled field would silently weaken a case.

## Alternatives considered
- Full golden estimate: simple to compare, but brittle.
- LLM as a judge: flexible, but the judge also makes mistakes and would need its own evaluation.
- JSON or YAML files: easier to share between languages, but they hide the arithmetic.

## Consequences
- The metrics (S07) must add up lines with the same code before comparing quantities.
- A case with alternative codes has more than one right total: compare with the closest one.
- False assumptions in free text are not checked by code. The case note records them; review them in traces (S08).
- Keyword matching for missing work is rough: it checks that the work is mentioned, not what is said about it.
- A request where nothing is in the catalog does not fit yet: `expected_items` needs at least one item.

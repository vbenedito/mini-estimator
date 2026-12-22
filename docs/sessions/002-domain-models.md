# Session 002 - Domain models and synthetic pricing data

Dates: 2026-12-16 to 2026-12-22

## Done
- `src/mini_estimator/models.py`: `Scope`, `CatalogItem`, `LineItem`, `Estimate` (+ `Unit`, `Category` enums).
  Money as `Decimal`, totals as computed fields, `assumptions` list on the estimate.
- `src/mini_estimator/regions.py` + `data/regions.csv`: 6 US regions with synthetic cost index and aliases;
  `normalize_region()` with `UnknownRegionError`.
- `data/catalog.csv`: 31 items in 7 categories with a synthetic national base cost.
- `src/mini_estimator/pricing_data.py` + `scripts/build_pricing_db.py`: build `data/pricing.db`
  (tables `regions`, `catalog_items`, `unit_costs`; 186 prices).
- Tests: 39 passing (`test_models.py`, `test_regions.py`, `test_pricing_data.py` + S01 tests).
- Decisions recorded in ADR 0005.

## Learned
- Pydantic models are types *and* runtime validation: the guardrail between "LLM text that may be wrong"
  and "data the code trusts". They are used at every boundary, not in one place.
- Let the LLM choose, let code compute: totals are never written by the model.
- Reference data for evals must be versioned and deterministic.
- Tool errors are read by the LLM, so write them so the model can correct itself.

## Working mode change
- Vinicius asked to go slower: small deliveries inside a session, each with the "why",
  pausing for his OK. Recorded in AGENTS.md.

## Open
- S03 tools should call `normalize_region()` and read prices from `pricing.db` (cents -> `Decimal`).
- Catalog search (S05) will need item names/synonyms; current names are short.

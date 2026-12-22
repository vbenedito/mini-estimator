# ADR 0005 - Domain models and pricing data

Status: accepted (2026-12-22)

## Decisions
1. **US units** (`sq_ft`, `linear_ft`, `each`, `hour`) and USD. Regions are US cities, like Handoff's market.
2. **Money is `Decimal`** in Python and **integer cents** in SQLite. Floats lose cents; SQLite has no decimal type.
3. **One unit cost per item and region** (no material/labor split). Split later only if evals need it.
4. **Totals are computed fields** (`LineItem.total`, `Estimate.subtotal/markup_amount/grand_total`).
   The LLM decides items and quantities; code does the arithmetic. Totals are not in the input schema
   the LLM will see, and totals sent in input are ignored.
5. **Pricing data: CSV is the source, SQLite is derived.** `data/catalog.csv` + `data/regions.csv` are
   edited by hand and versioned; `data/pricing.db` is git-ignored and rebuilt by
   `scripts/build_pricing_db.py`. Price = base cost x region cost index, deterministic, no randomness.
6. **Region normalization by rules, never guessing.** `normalize_region()` maps known spellings
   ("Denver", "Denver, CO", "denver co", "Denver, Colorado", aliases like "NYC") to one key (`denver_co`).
   Unknown regions raise `UnknownRegionError` listing the known keys, so an agent can self-correct.

## Why
- Eval reference data must be versioned and reproducible, or a metric change cannot be attributed
  to the model vs the data.
- Validation at every boundary (user input, CSV rows, LLM output) turns silent wrong answers into
  explicit, countable errors (later: the valid-output rate metric).
- Use an LLM only where plain code cannot do the job: region matching is cheap, fast and testable as rules.

## Consequences
- All prices and cost indexes are synthetic. Never present them as market data.
- Adding a region with an ambiguous name (e.g. Portland OR/ME) needs a distinct alias; a test fails on collisions.

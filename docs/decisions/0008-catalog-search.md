# ADR 0008 - Catalog search

Status: accepted (2026-12-22)

## Decisions
1. **Keyword search in plain Python** (`src/mini_estimator/search.py`). The score is the number of query
   words found in the item's name, category and aliases. No index and no embeddings.
2. **Synonyms are data**: the `aliases` column of `data/catalog.csv`, separated by ";". The LLM never sees them.
3. **`search_catalog(query)` replaces `list_catalog_items`** (changes ADR 0006). It returns up to 5 candidates.
   Two tools for the same job would be one more choice to get wrong.
4. **No match is an answer, not an error**: an empty list plus a note that says to try other words, or to
   leave the work out and report it.
5. **Recall before precision.** The LLM can reject an extra candidate, but cannot choose one it never saw.
6. **Two query sets** in `tests/search_queries.py`: DEV to tune on, HELD_OUT to measure on.

## Why
- In a throwaway comparison before the aliases existed, keywords found everything expected in 14 of 17
  queries and SQLite FTS5 in 12 of 17. Synonyms were the main failure of both.
- With 31 items, writing the synonyms down is cheap, reviewable and deterministic.

## Alternatives considered
- SQLite FTS5 with BM25 ranking: worth it with many items or longer texts.
- Embeddings (not tested): worth it when the vocabulary is too varied to list. They need another model, and
  a nearest neighbor always exists, so "we do not have this item" needs a similarity threshold.

## Consequences
- An unlisted synonym finds nothing ("parquet", "washbasin").
- Every alias can add wrong candidates: "water closet" makes "water heater" return the toilet.
- Some missing items still return candidates ("tile backsplash" returns floor tiles). Rejecting them is up
  to the LLM; evals will measure it.
- The database has a new column: rebuild it with `uv run python scripts/build_pricing_db.py`.

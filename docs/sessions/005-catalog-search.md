# Session 005 - Catalog search

Date: 2026-12-22

## Done
- `src/mini_estimator/search.py` and the `search_catalog` tool, with aliases in `data/catalog.csv` (ADR 0008).
- The agent uses `search_catalog`; `list_catalog_items` was removed.
- Tests: 126 passing. The search is tested alone, without an LLM.

## Search quality
| Query set | Recall@5 | Empty result when the item does not exist |
|---|---|---|
| DEV (used to choose the aliases) | 100% (17 queries) | 3 of 5 |
| HELD_OUT (written before the aliases) | 83% (18 queries) | 3 of 4 |

Both sets are small and have the same author as the aliases, so 83% is probably optimistic.

## Real runs with `qwen3:8b`, same scopes as S04
| | Bathroom S04 | Bathroom S05 | Bedroom S04 | Bedroom S05 |
|---|---|---|---|---|
| Input tokens | 5,969 | 3,942 (-34%) | 6,048 | 3,308 (-45%) |
| Output tokens | 314 | 270 | 233 | 209 |
| LLM calls | 4 | 3 | 5 | 3 |
| Time | 56 s and 40 s | 44 s | 27 s | 24 s |
| Total (USD) | 1,826.92 | 1,833.56 | 1,206.12 | 1,206.12 |

- The right items were found and chosen in both runs.
- Most of the saving is fewer calls: S04 lost its first call guessing invalid categories ("FLR", "SINK").
  In the bedroom run the agent also skipped a separate price lookup.
- The fixed cost went up: the first call grew by 37 tokens (946 to 983 in the bathroom scope).
- One new run per scope: a good sign, not a proof.

## Failures still there (not fixed on purpose)
1. **Miscopied quantity.** The tool returned 64.58 sq ft; the LLM sent 6.458 and wrote "64.58" in the
   assumptions. In S04 it sent 6. The right total, with the default markup, is 2,767.51 USD (corrected in S06: 2,792.09 assumed a 2.5 m ceiling).
2. **Invented markup.** 15% in both runs, although no scope gave one.

## Learned
- Retrieval puts only the relevant information in the context. It proposes candidates; the LLM chooses.
- Recall@k: the share of the expected items that appear in the first k results.
- A held-out set stays honest only if it is never used to tune.
- A tool's name, docstring and errors are prompt: changing them can change the agent.
- Each call resends the whole conversation, so removing a call saves more than shortening a text.

## Open
- HELD_OUT misses: "washbasin", "parquet", "ceiling lamp". Adding an alias for one means moving it to DEV.
- The Langfuse SDK 5.3 has no `api.trace.list`; read traces with `api.observations.get_many`.

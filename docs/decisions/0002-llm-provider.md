# ADR 0002 - LLM provider

Status: accepted (2026-12-16)

## Decision
Use **Ollama (local)** by default, behind one provider-agnostic module, so switching to OpenAI or
Anthropic is a config change.

## Why
- Evals need many runs; local is free.
- The role asks for evaluating and migrating models/providers, so a swappable provider is a feature.

## Consequences
- Use a model with good tool calling (e.g. Qwen 3 or Llama 3.1, 7-8B+; bigger if the Mac allows). Chosen in S01.
- No $ cost locally: track **tokens per estimate** as the cost proxy.

## Update 2026-12-16 (S01): model chosen
- Default model: **`qwen3:8b`** via Ollama (~5.2 GB, fits the 16 GB Mac).
- Go/no-go gate (`scripts/check_tool_calling.py`, one `get_unit_cost(item, region)` tool, 5 different questions):
  - thinking off: 10/10 well-formed tool calls with correct args, ~3 s per call (first call ~10 s, model load).
  - thinking on: 5/5, 11-31 s per call.
- Default to **thinking off** for latency; thinking on is a candidate experiment for S10.
- Seen: the model sometimes adds a state to the region ("Denver" -> "Denver, CO"). Tools must normalize regions.
- `gemma3:270m` is too small for tool calling; not used.

## Update 2026-12-28 (S10): new default model
- `qwen3.5:9b` replaces `qwen3:8b`. See ADR 0013.

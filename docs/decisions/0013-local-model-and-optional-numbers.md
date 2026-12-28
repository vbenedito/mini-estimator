# ADR 0013 - Local model qwen3.5:9b, optional numbers in the tool schemas, two new metrics

Status: accepted (2026-12-28). Replaces the default model of ADR 0002. Extends ADR 0010 and ADR 0012.

## Decisions
1. **The default model is `qwen3.5:9b`** via Ollama, temperature 0, thinking off.
2. **Only free local models for now.** No paid API: this is a test project (Vinicius, 2026-12-27).
3. **An optional number is `OptionalNumber` in `tools.py`**: Python accepts `None`, the schema sent to the LLM says `number`.
   A test checks that every parameter of every tool reaches the LLM with a type.
4. **No example value in the description of `markup_pct`.** It says "a fraction from 0 to 1".
5. **"Fully right" is the main metric to compare models**: every score that applies to the case is perfect.
6. **"Invented markup" counts every markup that the LLM sent and the user did not give**, even one equal to the default.
7. **A metric reads the whole run** (`CaseRun`), not only its saved scores, so old reports get new metrics without a new run.

## Why
- `qwen3.5:9b` got 23 of 30 cases fully right and `qwen3:8b` got 12 (+36.7 points, interval +16.7 to +56.7).
- The other averages skip the runs without an estimate. "Fully right" has a value for every case, so a model that fails on the
  hard cases cannot look better because of it.
- 9 of 9 wrong markups were 15% before the change, the value of the example. Without the example, none was.
- Markup accuracy counted an invented 20% as right, because it equals the default.

## Alternatives considered
- Claude Haiku 5.5: about 3 cents per run of 30 cases, but it needs API credits. Not run.
- Plain `float` with a `None` default: the schema is right, but a `null` from the LLM would be an error.
- Keeping `qwen3:8b`: faster and lighter, but wrong more often, and its mistakes look like good estimates.

## Consequences
- The new model needs more memory: about 8 GB loaded, and the 16 GB Mac used 4 to 5 GB of swap. Close heavy apps before a run.
- It is slower (p50 26.0 s, was 20.3 s) and uses more input tokens (7,363 per run, was 3,876).
- It can search for missing work until the step limit: 4 of 30 cases. See session 010.
- The two models differ in more than their weights: quantization (`nvfp4` and `Q4_K_M`), engine (MLX and llama.cpp) and default
  parameters, such as a presence penalty of 1.5. The comparison is between the packages that Ollama ships.
- "Invented markup" skips a case whose expected markup is not 20%. A case where the user asks for exactly 20% would be misread.

# ADR 0012 - Experiments: repeated runs, A vs B, and the assumptions schema

Status: accepted (2026-12-27). Extends ADR 0010. Changes one parameter of ADR 0006.

## Decisions
1. **A and B are compared in pairs**: the unit is the difference B - A of one case. Both reports must have the same cases,
   unchanged, or the comparison stops with an error.
2. **The interval resamples cases** (bootstrap, 10,000 resamples, fixed seed, middle 95%). Repeated runs of a case are
   averaged first, because ten runs of a case are still one case.
3. **The default is one run per case at temperature 0.** Repeating needs a temperature above 0, and each repetition has its
   own seed. Repeating at temperature 0 is an error.
4. **The main metric is chosen before the run.** The others help to explain it.
5. **No interval below 10 cases**, or when no case changed. The 10 is a practical choice, not a statistical rule.
6. **Estimates that exist on one side only are listed apart**, because they have no pair.
7. **`assumptions` of `build_estimate` is `list[str] = []`**, not `list[str] | None = None`. Kept after the experiment.

## Why
- A hard case is hard for A and B, so pairing removes its difficulty from the noise.
- `| None` becomes `anyOf` in the JSON schema. Ollama's Python client drops it, so the LLM received `"assumptions": {}`.
- The fix removed 10 of the 11 lost calls, and the 11th was expected to stay. Before, those requests had no answer.

## Alternatives considered
- Retrying after an empty answer: covers other causes, but hides the problem and costs one more call. Still possible later.
- Removing `assumptions`: simple, but the user would not see what was assumed.
- Repeated runs at temperature 0.7 for this experiment: they measure an agent that we do not use.

## Consequences
- The interval covers other cases like these. It does not cover new kinds of case, nor the luck of one wording of the prompt.
- With 28 cases only large effects are clear.
- The total cost error got worse (+11.4 points, interval +1.2 to +24.3). Accepted, because a visible error can be measured.
- A tool parameter with `| None` reaches the LLM without a type. `markup_pct` and the `height` of the room tools still do.

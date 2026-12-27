# Roadmap

One session = one chat window. Check items as they are done.

## Week 1 - Foundation and agent
- [x] S00 Project conventions for AI-maintained repo (AGENTS.md, docs, ADRs, handoff)
- [x] S01 Environment: git init, uv project, Python version, deps, folder layout, .env, Ollama model check, Langfuse "hello trace"
- [x] S02 Domain models (Pydantic: Scope, LineItem, Estimate) + synthetic pricing data in SQLite
- [x] S03 Tools as plain Python functions + unit tests (catalog list, unit cost, room quantities, build estimate; see ADR 0006)
- [x] S04 `llm.py` (provider-agnostic) + LangGraph agent v0 using the five tools, traced in Langfuse (see ADR 0007)
- [x] S05 Item catalog search (keywords + aliases) wired into the agent (see ADR 0008)

## Week 2 - Evals and baseline
- [x] S06 Eval case format + first 10 cases (see ADR 0009)
- [x] S07 Metrics script + baseline run report on the 10 cases (see ADR 0010)
- [x] S08 Eval set grown to 30 cases, failure modes reviewed in traces, new baseline (see ADR 0011)

## Week 3 - Experiments and story
- [x] S09 Experiment runner: repeated runs, bootstrap CI, A vs B report. First experiment: the lost tool call, fixed (see ADR 0012)
- [ ] S10 Model/provider comparison (local vs local, or local vs cheap API). Decide first: fix `markup_pct` before it, or not (session 009)
- [ ] S10b API + user screen: FastAPI (`POST /estimate`, `POST /feedback` -> Langfuse score) serving one static page (form, estimate table, trace link, thumbs up/down + comment). Agent builds the UI; see ADR 0004
- [ ] S11 "Customer bug" drill (start from a thumbs-down coming from the UI): diagnose, fix, measure
- [ ] S12 Final README write-up + interview talking points

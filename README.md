# Mini Estimator

AI agent that turns a home remodeling scope into a structured cost estimate,
with evals, tracing and experiments around it.

Study project for the Handoff AI Engineer role.

AI agents: start with `AGENTS.md`, then `docs/HANDOFF.md`.

## Stack
- Python, LangGraph, Pydantic
- SQLite (synthetic unit-cost data by region)
- Langfuse (tracing)

## Plan
- Week 1: Python setup, Pydantic models, basic LangGraph agent with tools, Langfuse on from day one
- Week 2: Eval set (25-40 scopes), metrics script, first baseline
- Week 3: Experiment (prompt/model A vs B with bootstrap CI), "customer bug" simulation, final write-up

## Metrics
- Line-item recall / precision
- Total cost error (%)
- Valid-output rate
- Latency p50 / p95
- Tokens per estimate (cost proxy while running locally, see ADR 0002)

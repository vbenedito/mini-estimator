# Project context

## Why this exists
Study and portfolio project for an **AI Engineer** role at Handoff (YC W20), an AI startup for
residential construction. Handoff generates remodeling cost estimates with AI, using localized
construction cost data.

The role is about **AI quality in production**: owning AI metrics and dashboards, building evals and
observability, running experiments on prompts/tools/context/models, separating real improvement
from noise, shaping agent architecture, migrating models/providers, and turning customer-reported AI
problems into measurable fixes. Required: strong Python, agent experience (tool calling, context,
retrieval, structured outputs), evals, tracing (LangSmith/Langfuse), LangGraph.

## Goal of the project
Build a small version of Handoff's core flow and, more importantly, the quality layer around it.
Final deliverable: a README with a real result like
"line-item recall went from X% to Y% (95% CI ...), tokens per estimate down Z%".

## Product scope (keep it small)
- Input: free-text remodeling scope (e.g. "replace floor of a 6 m2 bathroom, paint walls, new sink"), plus a region.
- Output: structured estimate (line items with item code, quantity, unit, unit cost, total; markup; grand total).
- Tools: look up unit cost by item and region, compute quantities, apply markup, search item catalog.
- Data: **synthetic** pricing and catalog. Never claim it is real market data.

## Quality layer
- Eval set: 25-40 hand-written scopes with expected estimates.
- Metrics: line-item recall/precision, total cost error %, valid-output rate, latency p50/p95, tokens per estimate.
- Experiments: A vs B (prompt or model) with repeated runs and bootstrap confidence intervals.
- "Customer bug" drill: a reported bad estimate -> diagnose with traces -> fix -> show the metric move.

## Constraints
- Owner has ~2h/day. Sessions must be small and finish with a working state.

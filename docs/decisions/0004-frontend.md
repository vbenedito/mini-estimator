# ADR 0004 - User screen

Status: accepted (2026-12-16)

## Decision
One simple, clean web page so a "user" can interact with the agent.
- **FastAPI** backend: `POST /estimate`, `POST /feedback`.
- FastAPI also serves **one static page** (`web/index.html`): plain HTML + a small JS file, styled with Tailwind via CDN.
- No Node toolchain, no build step, no framework.

## Scope
- Form: scope text + region, with validation.
- Result: estimate table (line items, markup, total) and a link to the Langfuse trace.
- Feedback: thumbs up/down + optional comment, sent to Langfuse as a score.
- Proper loading, error and empty states. Looks clean, nothing fancy.

## Why
- The owner will not work on the frontend; the agent builds it. Fewest moving parts wins.
- One server (`uv run ...`) runs everything, so the demo is easy to start.
- The feedback button feeds the quality loop: user feedback -> Langfuse score -> "customer bug" drill (S11).

## Alternatives considered
- Streamlit: limited look and feel.
- Vite + React + shadcn: nicer, but a second toolchain to maintain for little gain here.

## Guardrail
Built in S10b only, after evals exist. It must not take time from the AI quality work.

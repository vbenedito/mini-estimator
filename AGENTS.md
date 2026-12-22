# AGENTS.md

Instructions for any AI agent working on this repo. Read this file first, then `docs/HANDOFF.md`.

## What this project is
Mini Estimator: an AI agent that turns a home remodeling scope into a structured cost estimate,
plus the quality layer around it (evals, tracing, metrics, experiments).
Full context: `docs/PROJECT.md`. Plan: `docs/ROADMAP.md`. Decisions: `docs/decisions/`.

## Working mode (important)
- This is a **learning project**. The owner (Vinicius) is a software engineer moving into AI engineering.
  He does not write everything by hand, but he must **understand everything** that gets built.
- Before each change: say in 1-2 sentences what you will do and why.
- After each change: explain the key concept (e.g. "what is a LangGraph node"), in simple terms.
- Talk to Vinicius in **Portuguese**. Write code, comments, docs and commits in **English** (this is a portfolio repo).
- Work in **small sessions**: one roadmap session per chat window. Do not start the next session's work.
- Inside a session, deliver in **small pieces** (e.g. models only, then stop). For each piece explain
  **why** it exists and why this design, with extra depth on AI-engineering topics (evals, guardrails,
  tracing, structured outputs). Wait for Vinicius's OK before the next piece.
- Exception: the web screen (`web/`) is built entirely by the agent. Keep frontend explanations short; the learning focus is Python, agents, evals and tracing.
- If something is unclear or a decision is not in `docs/decisions/`, ask before choosing.

## Stack and conventions
- Python, managed with `uv` (`uv add`, `uv run`). Never use pip directly.
- LangGraph for the agent, Pydantic for all structured data, SQLite for synthetic pricing data.
- LLM access goes through one provider-agnostic module (`src/mini_estimator/llm.py`). Default: Ollama (local).
- Langfuse cloud for tracing. Every agent run must be traced.
- Tests with `pytest`. Run `uv run pytest` before ending a session that changed code.
- Layout:
  - `src/mini_estimator/` app code (agent, tools, API)
  - `web/` one static page served by FastAPI, see ADR 0004
  - `data/` synthetic pricing data and catalog
  - `evals/` eval cases, metrics, experiment runner
  - `tests/` unit tests
  - `docs/` project docs for humans and agents
- Keep functions small and typed. Prefer clarity over cleverness.

## Secrets
- Secrets live only in `.env` (git-ignored). `.env.example` lists the variable names.
- Never print, log, or ask the user to paste API keys in chat. The user fills `.env` himself.

## End-of-session ritual (required)
1. Run tests (if code changed).
2. Update `docs/ROADMAP.md` (check finished items, adjust next ones).
3. Add a short log in `docs/sessions/NNN-short-name.md` (what was done, what was learned, open issues).
4. Record any new decision as an ADR in `docs/decisions/`.
5. Rewrite `docs/HANDOFF.md`: current state + the **exact prompt for the next window**.
6. Give Vinicius that prompt in the chat, ready to copy.

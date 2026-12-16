# Session 000 - Project conventions

Date: 2026-12-16

## Done
- Created repo folder and the AI-maintained project structure: AGENTS.md, CLAUDE.md, docs/ (PROJECT, ROADMAP, HANDOFF, decisions, sessions).
- Decisions: stack (ADR 0001), Ollama + provider-agnostic (ADR 0002), Langfuse cloud (ADR 0003),
  user screen with FastAPI + one static page in S10b (ADR 0004).

## Learned
- An AI-maintained repo needs written context: agents start each session with no memory, so
  AGENTS.md + HANDOFF.md replace "what we talked about last time".

## Open
- Ollama model not chosen yet (needs `ollama list` and Mac RAM).
- Langfuse account and keys: Vinicius creates them; keys go only in `.env`.
- git not initialized yet.

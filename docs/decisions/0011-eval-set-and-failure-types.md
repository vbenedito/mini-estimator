# ADR 0011 - Larger eval set, declined requests and empty answers

Status: accepted (2026-12-26). Extends ADR 0009 and ADR 0010.

## Decisions
1. **An answer with no text and no tool call has its own stop reason, `empty_answer`.** The name says what we observe,
   not the cause: another model could end like this for another reason.
2. **A request where nothing is in the catalog is a case without expected items.** It must list the missing work. The right
   answer is a text that names all of it, without an estimate.
3. **Such a case has one score, `declined_correctly`**, and stays out of every other average. An empty answer, the step limit
   or a "$" in the text is a failure.
4. **`AgentResult` keeps the final text** of a run that ended without a tool call.
5. **Each case has one tag**, the main thing it tests, and the report shows the averages of each group.
6. **The set has 30 cases**, chosen from the failure types seen in the traces.
7. **Cases come in pairs when they can**: an item that is wrong in one case is right in another (GFCI outlets, doors to paint).
8. **Saved reports must still load and keep their scores.** A test checks every report.

## Why
- "No estimate" alone is a bad test for declining: a lost tool call would count as a right answer.
- No tool can price work outside the catalog, so a price in the text was made up.
- An average over 30 different cases does not say what got worse. A group does.
- Without pairs, an agent that never uses an item would look better than one that reads the request.

## Alternatives considered
- Calling the stop reason `invalid_tool_call`: more precise today, but our code cannot see the cause.
- Leaving these requests out until the agent can decline: the gap would stay invisible.
- Several tags per case: more flexible, but the groups would overlap and be harder to read.

## Consequences
- The system prompt says to always finish with `build_estimate`, and `build_estimate` refuses an empty list. So the agent has
  no valid way to decline, and these cases are expected to fail until that changes.
- Groups have 2 to 6 cases: a hint of where to look, not proof.
- Declining is checked by keywords. It does not check that the explanation is right.
- Averages over 30 cases cannot be compared with the 10-case baseline. Compare only the 10 original cases.

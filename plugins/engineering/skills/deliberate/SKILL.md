---
name: deliberate
description: Reconsider an engineering decision and recommend one approach. Use when the user explicitly invokes $deliberate to weigh alternatives.
---

# Deliberate

Use the supplied question or the open decision in this conversation. Ask
only if unclear. Stay read-only. For a lookup, answer directly with the
source and relevant caveat. Skip delegation.

Use `$judge-it` to separate the user's goal and project guarantees from
assumptions. Trace what happens today, including repeat calls. Compare the
smallest change with removing the need for the proposed mechanism. Find
an input where the options behave differently. Check what each actually
writes, preserves or refuses, including if state changes mid-operation.

Use `$web-research` for public comparisons. If a separate design risk could
reverse the choice, ask one read-only agent in a fresh context (in Codex,
`fork_turns="none"`) for a counterexample and a test. Give it the goal,
constraints and sources without your verdict. Work solo when requested
or necessary. Cover unavailable skills directly.

Give one recommendation. Show the current and proposed workflow, the cost
and what would reverse the choice. Keep the decisive test input and expected
outcome from your analysis or the delegate. Verify it in isolation when
allowed and distinguish observations from predictions.

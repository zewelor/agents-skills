---
name: handoff
description: Turn the current conversation into a concise message the user can paste into a fresh chat. Use when the user explicitly invokes $handoff. Optional arguments specify the next session's focus.
---

# Handoff

Use the current conversation to write a self-contained message for the next
agent. If the user supplies a focus, prioritize details relevant to it.

- State the goal, the current verified state, and any remaining uncertainty.
- Carry over decisions, rejected options and their reasons, and constraints
  that affect what the next agent can do. Preserve open approvals.
- Point to relevant files, issues, commits, or results by path or URL. Refer
  to existing details in place. Omit secrets and unnecessary personal data.
- Give the first actionable next step. Suggest skills only when they help
  with that step.

Return only the paste-ready text as the chat response. Keep it short and omit
sections that have no relevant content. Leave files, clipboard, and external
systems untouched.

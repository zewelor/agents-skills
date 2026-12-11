---
name: judge-it
description: Triage software issues and judge proposed changes. Use to assess real user impact, edge cases, priority, the simplest adequate fix, or whether a feature, review suggestion, optimization, or migration is worth doing. Skip routine review, diagnosis, and implementation.
---

# Judge It

## Frame the decision

- Identify the decision and what would justify a change. Read the report and
  relevant prior decisions. Check current behavior and support promises. Treat
  claims independently when their evidence, impact, or next action differs.
- Distinguish requirements from preferences. Keep project-specific trade-offs
  local and mark assumptions that affect the decision.
- Ground the verdict in the project's documented goals, constraints, and prior
  decisions. Apply its North Star when it resolves the trade-off. If a missing
  project-wide principle would change the verdict and guide future decisions,
  suggest using `$north-star` to clarify it. For a one-off uncertainty, ask one
  focused question. Give a conditional recommendation when possible.

## Verify the report and its impact

- Trace the trigger through the actual entry points, such as the usual workflow,
  a direct API call, or an operator action. Identify who can hit it, what fails
  for them, and how they can recover.
- Run the cheapest safe check that could change the verdict. Try the reported
  path with realistic inputs and a working comparison. Check adjacent steps
  when they could change the fix. Say where it reproduced and which conclusions
  come from code or still need evidence.
- Assess reachability, frequency, and consequence separately. Treat missing
  telemetry as unknown frequency. Weigh credible data loss, broken guarantees,
  or difficult recovery even for rare failures.

## Check what changes the answer

- Compare leaving things as they are, the smallest adequate mitigation or fix,
  and the full proposal where distinct. Credit only added benefit. Include the
  costs of waiting, implementation, verification, maintenance, and rollback
  when material. Quantify only where supported by evidence.
- Trace the smallest fix through the affected workflow so the failure cannot
  move downstream. Name the check that would prove it. Assess urgency and fix
  effort independently.
- For changed defaults, inspect the whole output and relevant regressions.
  Test the strongest alternative on inputs where the options may differ.
  Bound experiments by cost and the outcomes that would change the decision.
  Stop when the remaining uncertainty cannot reasonably change the verdict.

## Help the user choose

- Lead with the recommended action and urgency. Give the evidence and its
  limits, the smallest next step, and what would change the recommendation.
  Break out independently actionable claims. Keep routine cases short.
- Ask one concrete question if a fact or preference only the user can supply
  still determines the decision. Give a recommendation for each answer.
- Propose wording and a destination if a confirmed premise belongs in project
  records. Keep triage read-only by default. Apply decisions with authorization.

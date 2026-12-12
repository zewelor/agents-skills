---
name: pick-linear-issue
description: Find and compare open Linear issues and start selected work when authorized. Use only on explicit invocation with $pick-linear-issue.
---

# Pick a Linear Issue

## Find candidates

- Honor the user's search scope, order, and priorities. Default to the current
  repository when identifiable and no scope was supplied. Resolve a repository
  or area against Linear project names, labels, and linked repositories. Include
  issues filed under the area's label without a project assignment. Open a
  supplied issue ID or link directly.
- Use the available Linear integration. For an open-ended search, consider
  In Progress, Todo, and Backlog. Check related issues, blockers, and comments
  for plausible candidates. Check linked PRs, relevant repositories, and
  available sessions or worktrees for evidence of active or completed work. A
  stale status or assignment alone does not establish who is working on it.
  State any limit on the visibility of active work.
- For a list request, return matching issues and statuses. When asked to choose,
  verify the contenders against the current code, history, tests, or delivery
  evidence where it could change the order. Prefer a short path to closure or
  a task an agent can largely deliver independently. For a quick win, identify
  the remaining fix or acceptance check. For independent work, identify the
  substantial result the agent can deliver and any decision that still needs
  the user.
- If no suitable unblocked issue fits, check Blocked within the same project,
  priority, and other filters. Honor explicit limits on statuses. Verify whether
  each blocker still applies. Recommend a concrete way to unblock the issue or
  a deliverable the agent can complete despite the blocker. If no such work fits,
  explain what prevents progress.

## Discuss the choice

- Recommend one issue with its link, why it fits, and the first useful step.
  When asked to compare quick wins and larger independent work, give one of each
  if available. Revise the recommendation as the user narrows the scope or
  changes priorities.
- Keep discovery and comparison read-only. Start only work the user authorizes.
  A request to find the next candidate does not authorize starting it.

## Start and follow the chosen work

- Re-read the selected issues. Verify each target repo, branch, worktree, and
  active ownership. Reuse suitable worktrees or workers. Respect serial order
  and cross-repo dependencies.
- Read and apply [Force Delegate](../force-delegate/SKILL.md) with visible Herdr
  Spaces as the execution venue. Follow its batch choices and handoff rules.
  Give each independent issue its own Space and checkout, or honor the user's
  grouping by repository. Keep one writer per checkout. If Herdr is unavailable,
  state the blocker and ask before using another venue.
- Include the Linear issue link, exact checkout, outcome, acceptance checks, and
  delivery limits in each worker's brief. Use `$own-it` for workers when requested.
  Verify that the worker received the brief in the intended Space and working
  directory. Report its handle so the user can follow the work.
- Stop supervising only the Spaces the user takes over. Follow each remaining
  issue to a verified result or a specific blocker and next action. Apply the
  repository's rules for Linear reconciliation and delivery approvals.
  Report the verified Linear status separately from the work outcome.
  Say when the status could not be verified.

---
name: guided-review
description: Guide review of Git changes with one independent reviewer per staged package and explicit human commit approval. Use when explicitly requested or invoked as $guided-review.
---

# Guided Review

## Operating contract

Track the mode internally. Name it only if asked. If it changes what
the user can do next, explain how.

Keep `full_scope` read-only. Only a
`prepared_package` can pass the [commit gate](#gate-commits-and-the-next-package).
Call each independently reviewable package a **chunk**.

- Limit review to the selected diff and necessary context. Preserve unrelated
  staged, unstaged and untracked work. Never silently unstage, discard, reset,
  overwrite or reformat it.
- Treat answers to questions as discussion. Apply fixes only on explicit
  request or in authorized rounds. Honor read-only and no-edit instructions.
- Require explicit approval for each commit and separate authorization for
  publication. Never push unless separately requested.

## Command meanings

Accept natural-language equivalents such as “review this change”, “prepare the
next chunk” and “yes, commit it and start the next chunk”. Before acting on
rounds, a second opinion or an explanation, read the matching procedure below.

| Command | Action |
| --- | --- |
| `$guided-review` | Select and validate one package, run [one independent review](#review-a-prepared-package) and explain the consequences. Review a supplied full scope read-only. |
| `$guided-review next` | Approve the current package. If the gate passes, commit it and review the next chunk in the same turn. |
| `$guided-review $adversarial-review` | Use the same independent review without adding a pass. |
| `$guided-review rounds [N] [scope]` | Run [up to N rounds](references/rounds.md), also for “review it more deeply” or “run 3 review rounds”. Focus on the named concern. Fix only clear blockers in a prepared package and recheck final fixes. |
| `$guided-review second-opinion` | Follow [second opinion](references/second-opinion.md) for one additional independent assessment of the current target. |
| `$guided-review explain` | Follow [explain](references/explain.md) for “why?” and similar follow-ups. Explain without editing. |

## Gate commits and the next package

Apply this gate only in `prepared_package` mode. Keep `full_scope` read-only.
For post-review edits, any commit or `next`, follow the [complete commit gate](references/commit.md).
Require a validated, independently reviewed package, a matching base and
full index tree, and fresh explicit approval after presenting the review,
validation, fingerprint and `READY`. If approval came early, ask again.
Recheck immediately before committing and verify the resulting parents and
tree before advancing. On mismatch report `HOLD` and stop without rewriting history.

## Select a review scope

Read the nearest repository instructions before editing or validating.
Follow local staging, test, check-mode, deployment and documentation rules.
Prefer the user's scope. If it is ambiguous, report the ambiguity and wait.

- Use `full_scope` for ranges, branches, PRs and explicit full or read-only
  reviews. Use it for named files unless the user requests package preparation
  or rounds on current worktree changes. Never stage, edit, split or commit
  in this mode. Pin the revisions or snapshot, review, validate and
  [summarize](#summarize-the-review). Run an independent
  review only when requested. A later `next` requires the user to request
  package preparation first.
- For package preparation, treat the requested paths, staged diff or named
  package as the boundary. Inspect `git status --short`,
  `git diff --cached --name-status`, `git diff --name-status` and relevant
  untracked paths first.
- If the index is nonempty, inspect it before staging anything. Use the staged
  diff as the candidate when no scope was given. Adopt the index as-is only
  for one complete package in scope. Otherwise leave it intact, propose one
  package and ask before rebuilding it.
- With an empty index, automatically prepare a package from related worktree
  changes. If the request covers only staged changes or there is no eligible
  work, report that and stop.
- Keep unrelated changes outside the selected scope and report them.

## Prepare the selected package

Before staging or adopting a package, follow [package preparation](references/prepare.md).
Set `prepared_package` only after verifying the index contains one coherent
package in scope. On staging failure report `HOLD` and stop before dispatch.

## Review focus and findings

In either mode, follow [review focus and findings](references/findings.md)
before review or reviewer briefing. Pin the target, including staged
dependencies for a prepared package. Leave disputed contracts to the user.

## Validate proportionally

Before validation in either mode, follow [checks, hooks and staged fingerprint](references/validation.md).
Never bypass hooks. If excluded changes affect inputs, validate an isolated
staged snapshot. A passing worktree cannot cover missing staged prerequisites.
After final validation of a prepared package, record the
base (including unborn state and pending merge parents) and full index tree.
Recheck both before dispatch, verdict and commit.

### Require passing local checks before dispatch

Before any reviewer dispatch for a prepared package, require passing results for
the applicable local checks on its staged fingerprint. Reuse matching results and
start with the cheapest remaining checks that could block readiness. If a check
fails or cannot run, resolve it locally within the authorized scope or report
`HOLD` and stop before dispatch.

## Review a prepared package

Do not run a separate self-review or write a second findings report.
If preparation suggests a violation of an explicit acceptance criterion,
confirm it from the pinned diff or one focused check. Resolve a confirmed
blocker within authority or report `HOLD` before dispatch. Leave further
investigation to the independent reviewer.

[Select one reviewer](#select-an-independent-reviewer) and use
`$adversarial-review` for the first pass, including the default command.
Count it as round one when running rounds. Report `HOLD` if a required
review cannot run. Before dispatch, read the [reviewer brief](references/reviewer-brief.md)
and supply the recorded base, full index tree, pinned diff command, validation
evidence and acceptance criteria without prescribing findings.

Recheck both fingerprint components before dispatch and before reporting a
verdict. Renew the affected review and checks before reporting on a changed package.
Verify material findings against the diff, contract, or a focused run.
Resolve disagreements with evidence. Treat a reproduced defect introduced or
worsened by the change, or a reproduced violation of its contract, as a blocker.

Report `READY` when the required checks pass, the independent reviewer confirmed
the current fingerprint and covered the material acceptance criteria, and no
blocker remains.
Otherwise report `HOLD` with the objection or missing evidence and what would
resolve it. Issue one verdict after any requested rounds and recheck. Present the
[review summary](#summarize-the-review) and leave the package staged for approval.

## Select an independent reviewer

Before dispatch, follow [reviewer selection and isolation](references/reviewer-selection.md).
Use the selected reviewer or the host's default subagent in a fresh session.
Redact secrets and unrelated content. Require authorization for the exact
scope of any external transfer.

## Summarize the review

Read the [guide](references/review-summary.md) before reporting or drafting a commit.
For substantive changes, include **Why this change** even with blockers.
Say “Before, … Now, …” about the original problem and practical benefit.
Keep usage and operational questions optional.

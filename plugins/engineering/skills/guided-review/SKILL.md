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
Allow a local commit only when all of these conditions hold:

- the review mode is explicitly `prepared_package`;
- the index contains exactly one coherent selected package and no known unrelated changes;
- the current staged diff is the one that was reviewed and validated;
- the current base (including unborn state) and full index tree match the staged
  fingerprint recorded after final validation in this review session;
- the current conversation contains a review for that exact staged diff and
  the latest verdict reported to the user for that fingerprint is `READY`;
- after receiving the review, validation, fingerprint and verdict,
  the user explicitly approves committing that package (for example, with `next`);
- `git diff --cached --check` passes.

If approval arrives early, present the review, validation, staged fingerprint,
and verdict. Wait for fresh approval after reporting `READY`.

Before committing, finalize the displayed draft using the [commit-message
rules](references/review-summary.md#draft-the-commit-message). Check it against
the staged diff and apply any user-requested wording changes. Recheck
[active commit hooks](#validate-proportionally) before committing.

Recompute the base and full index tree immediately before committing. If
either differs from the approved fingerprint, report `HOLD` and leave Git state unchanged.
Review and validate the changed package and obtain fresh approval before any
commit. Commit only the approved index contents using the finalized message.
Before reporting success or advancing, compare the new commit's parents and
tree (`git --no-pager show -s --format='%P %T' HEAD`) with the approved base
(no parents for an initial commit) and index tree. Show the resulting commit
and worktree status. On mismatch, report `HOLD` with the actual commit and
the discrepancy. Stop without rewriting history. On success with `next`,
prepare and review the next package in the same turn.

If the user asks to change the implementation after the review, update the package
explicitly, restage only its intended scope, and rerun the affected review and validation.

## Select a review scope

Read the nearest repository instructions before editing or validating.
Follow local staging, test, check-mode, deployment and documentation rules.
Prefer the user's scope. If it is ambiguous, report the ambiguity and wait.

- Use `full_scope` for ranges, branches, PRs and explicit full or read-only
  reviews. Use it for named files unless the user requests package preparation
  or rounds on current worktree changes. Never stage, edit, split or commit
  in this mode. Pin the revisions or snapshot, apply the review and validation
  rules below, and [summarize](#summarize-the-review). Run an independent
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

1. Map files and hunks to intent, dependencies, tests, fixtures and contracts.
   Check completeness even for a user-proposed boundary. Keep each change
   with the tests and documentation needed to make it work.
2. Split only for distinct purposes, effects or risks warranting separate
   decisions. Each intermediate state must work and be reviewable on its own.
   Choose the next package whose prerequisites are in the base or the package.
   If no split is safe, take the whole relevant scope.
3. For a new package, stage only selected paths or hunks using explicit paths,
   interactive staging or a narrow index patch. Never use `git add .` or an
   equivalent broad add. Leave other candidates unstaged. If staging fails,
   report `HOLD` and stop before dispatch.
4. Recheck `git status --short`, staged names and `git diff --cached`.
   Set `prepared_package` only after confirming the index contains exactly
   one coherent selected package and no known unrelated changes.

## Review focus and findings

For a prepared package, use the staged diff and read relevant dependencies
from the same index tree. For either mode, give any reviewer the exact
target and a way to read it. Ask them to identify what they reviewed.

- Check value against operational and maintenance costs. Look for simpler
  alternatives, redundant helpers, fallbacks, duplicate conditions or mixed
  refactors.
- Trace applicable normal, empty, stale, first-run, retry and failure cases.
  Check defaults, interfaces, ordering, idempotence, upgrades and callers
  or inventory. Check whether tests and probes exercise the changed behavior.
- Assess operational and security risks where changes can reboot, lock out,
  expose data, alter network access, send content externally or affect production.

```text
**[BLOCKER|SHOULD-FIX|NIT]** path:line — short description

Issue: concrete behavior or risk, including the triggering condition.
Evidence: code, command output, test, or documented contract supporting it.
Suggestion: smallest reasonable correction or follow-up.
Confidence: high|medium|low.
```

Use `BLOCKER` only for correctness, safety, data-loss, security, or deployment issues
that should stop the package. Use `SHOULD-FIX` for material bugs or design problems.
Use `NIT` for optional clarity or style improvements. Report “no findings in the
reviewed scope” rather than declaring the package universally approved.

Separate observations from decisions. Report unresolved decisions in the
findings and leave product, architecture, and risk acceptance decisions to the
user. If a disputed contract determines whether the package is correct, flag it
as a `BLOCKER` and ask which contract to implement.

## Validate proportionally

- Run `git --no-pager diff --cached --check` or the full-scope equivalent.
  Honor required checks and hooks. Never bypass hooks.
- For prepared packages, inspect active commit hooks for index writes,
  starting with `pre-commit`. Check commands and scripts listed by
  [`git hook list <event>`](https://git-scm.com/docs/git-hook) or, on older
  Git, executable hooks at `git rev-parse --git-path hooks/<event>`.
  Apply required formatting within edit authority before final validation
  and review. Report `HOLD` if a hook would still change staged content or
  its effect remains unclear at commit time.
- Use repository runners and local tools. Select the smallest checks covering
  changed behavior, plausible failures, affected callers and shared contracts.
  Include relevant unchanged tests. An unchanged import alone does not justify
  testing a dependency or sibling. For docs, check syntax and links. Avoid
  tests of source wording or staging alone.
- Run a full suite only when required or when narrower checks cannot resolve
  a concrete risk. Before testing, reuse passing results when code, tests,
  fixtures, dependencies and environment match. Staging, `next`, another package
  or a new reviewer alone never require a rerun. Rerun only affected checks
  and explain broader runs.
- A matching worktree result suffices. If excluded changes affect inputs,
  validate an isolated staged snapshot. Missing staged prerequisites are a
  gap even if the worktree passes. For suspected interference with a failed
  check or hook, follow [Git exceptions](references/git-exceptions.md#checks-affected-by-unrelated-work).
- Never apply production or remote configuration merely to validate. Record
  commands, outcomes, checked state, reuse rationale and gaps. Distinguish
  local, synthetic, check-mode, unavailable and deployment evidence.

For a prepared package, record the staged fingerprint after final validation.
Use `git --no-pager rev-parse --verify HEAD` (or record the unborn branch
ref with `git --no-pager symbolic-ref HEAD` for an initial commit) and
`git --no-pager write-tree` for the full index tree. A diff hash is insufficient.
Check for `MERGE_HEAD` on every base check. Include pending merge parents
in approval and rechecks as described in [pending merge](references/git-exceptions.md#pending-merge).
If Git metadata is read-only or `index.lock` is blocked, follow the
[read-only Git procedure](references/git-exceptions.md#read-only-git-directory)
before fingerprinting. If the base or tree changes, review the delta and
renew affected validation before allowing `next`.

### Require passing local checks before dispatch

Before any reviewer dispatch for a prepared package, require passing results for
the applicable local checks on its staged fingerprint. Reuse matching results and
start with the cheapest remaining checks that could block readiness. If a check
fails or cannot run, resolve it locally within the authorized scope or report
`HOLD` and stop before dispatch.

## Review a prepared package

Require passing local checks for the exact staged scope before dispatch.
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

Use the reviewer the user selected or the host's default subagent.
Start a new session with only the review brief. For example,
set `fork_turns` to `"none"` when spawning a reviewer in Codex. Instruct a local
agent to leave the repository and live systems unchanged, run probes only in an
isolated temporary workspace, and return findings only to you.
For an external service, redact secrets and unrelated content. Show the exact
data scope and obtain confirmation before sending it, unless the user already
authorized that transfer, for example, “send this diff to MCP X”. Treat a
service name alone as a reviewer selection.

If the selected reviewer has a dedicated skill, follow its dispatch and
collection instructions within the approved scope.

## Summarize the review

Read [review summary and commit message](references/review-summary.md) before
writing the summary or drafting a commit message. Keep questions about
material usage or operational changes optional.

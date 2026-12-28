# Validate proportionally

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
- For fixes and behavior changes, [verify the regression cases](#verify-regression-cases)
  before dispatch or a full-scope report. Include the results in the brief.
- Run a full suite only when required or when narrower checks cannot resolve
  a concrete risk. Before testing, reuse passing results when code, tests,
  fixtures, dependencies and environment match. Staging, `next`, another package
  or a new reviewer alone never require a rerun. Rerun only affected checks
  and explain broader runs.
- A matching worktree result suffices. If excluded changes affect inputs,
  validate an isolated staged snapshot. Missing staged prerequisites are a
  gap even if the worktree passes. For suspected interference with a failed
  check or hook, follow [Git exceptions](git-exceptions.md#checks-affected-by-unrelated-work).
- Never apply production or remote configuration merely to validate. Record
  commands, outcomes, checked state, reuse rationale and gaps. Distinguish
  local, synthetic, check-mode, unavailable and deployment evidence.

For a prepared package, record the staged fingerprint after final validation.
Use `git --no-pager rev-parse --verify HEAD` (or record the unborn branch
ref with `git --no-pager symbolic-ref HEAD` for an initial commit) and
`git --no-pager write-tree` for the full index tree. A diff hash is insufficient.
Check for `MERGE_HEAD` on every base check. Include pending merge parents
in approval and rechecks as described in [pending merge](git-exceptions.md#pending-merge).
If Git metadata is read-only or `index.lock` is blocked, follow the
[read-only Git procedure](git-exceptions.md#read-only-git-directory)
before fingerprinting. If the base or tree changes, review the delta and
renew affected validation before allowing `next`.

## Verify regression cases

Identify which new or modified cases should distinguish the candidate from
the base. Exclude unchanged behavior, pure refactors and preventive tests.
Require each regression case to pass on the candidate and fail for the
intended reason without the fix. Reuse matching before/after evidence.

For missing evidence, run only those cases in an isolated copy of the pinned
candidate with the relevant production changes restored to the base version.
Keep the candidate tests and fixtures. Never revert in the user's checkout.
Bound waits when testing hangs. Check individual failures even when the
suite exits nonzero. A build or setup failure proves nothing about the
regression. For a new API unavailable on the base, verify its contract on
the candidate and explain the exception.

If a regression case still passes or fails for an unrelated reason, identify
the missing protection. Report blocked comparisons as unverified. For a
prepared package, apply the existing local check gate to unresolved failures
or missing required evidence. In full-scope review, report the gap read-only.

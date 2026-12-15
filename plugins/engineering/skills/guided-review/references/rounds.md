# Run adversarial rounds

Treat the `rounds` command as authorization to fix confirmed blockers with a
clear correction inside a prepared package. Honor read-only and no-edits scope.
Use the supplied positive integer limit. Default to 5 rounds when omitted.
Ask for a positive integer if the supplied limit is invalid.

For a follow-up on a package already shown to the user, use its recorded base
commit (or unborn state) and full index tree as the target. Recheck both
immediately before dispatching the first round.
If either differs, leave Git unchanged and ask which revision to review.
For a fresh invocation, use [the shared scope selection](../SKILL.md#select-a-review-scope).

For `full_scope`, use `$adversarial-review` against the pinned revisions or
snapshot. Recheck that target before each round and tie findings to it. Report
findings and rounds completed without a package verdict.
For either scope, keep the same read-only reviewer for follow-up rounds. Focus
each round on an affected fix, a distinct plausible failure, or a specific
evidence gap. Reuse evidence for unaffected checks. Stop adding rounds when
no material review question remains, the limit is reached, or a blocker needs
input.

For a prepared package, apply the [package review and verdict
rules](../SKILL.md#review-a-prepared-package):

- When edits are authorized, fix confirmed blockers with a clear correction
  inside the selected package yourself between rounds. Preserve unrelated work,
  including unstaged hunks in the same files. Hold if a fix requires a decision,
  wider scope, or additional authorization.
- Recheck the current fingerprint before editing or dispatching a round or
  recheck. If either component changed unexpectedly, stop and ask which
  revision to review.
- After fixing a blocker, stage only the intended changes. Verify that the base
  is unchanged and the staged delta contains only the fix. Apply the
  [local check gate](../SKILL.md#require-passing-local-checks-before-dispatch) to the updated
  fingerprint before dispatching the next round or recheck. Use the next round,
  if available, to review the fixes and investigate remaining material risks.
- If a fix from the final allowed round passes the gate, automatically run one
  focused independent recheck with the same reviewer before reporting a verdict.
  Ask the reviewer to check the fixes and their affected behavior on the updated
  fingerprint.
  Allow this recheck in addition to the requested rounds. Honor an explicit cap
  on total reviewer calls.
- If the required final recheck is blocked, unavailable, or finds a blocker,
  report `HOLD` with the concrete reason. Report the rounds completed, any final
  recheck, and the final verdict.

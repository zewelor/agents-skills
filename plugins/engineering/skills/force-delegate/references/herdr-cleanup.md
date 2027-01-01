# Finish temporary Herdr 2 Spaces

For Herdr 2, record the host, Space ID and path at launch. When work moves
to another clone or temporary directory, ask the worker to return each
task-created path, the exact result to integrate and any remaining changes.
Keep cleanup with the coordinator.

For local pickup, revisit pending cleanup on resumption, after integration
or delivery, before advancing the queue and before the final report.
Treat “scalone” as a prompt to verify the merge. Start the procedure below
for each eligible task without a reminder. Skip Spaces the user took over.
Keep independent pickups moving when safe. Report what would unblock each
retained checkout. Distinguish pending confirmation from verified removal.
Do not promise background monitoring.

After verifying integration and required delivery, account for each copy.
Keep all affected resources for review, an open PR, unmerged or pending
changes, user takeover, active work, or uncertain ownership or safety.
Preserve both branches and any shared or pre-existing resources.

Verify each copy against the accepted revision. Distinguish delivered changes
from remaining edits. For a staged patch, compare the index with the accepted
files and check separately for unstaged and untracked changes. In the handoff
or final report outside the temporary directories, record the host, paths,
accepted commit and the actual matching tree or patch hash. For an index
comparison, include the matching tree ID or the staged files’ blob IDs.
Keep dirty copies intact except for the verified local pickup below.

Before either switch and again before opening a linked worktree's deletion
dialog, check `git ls-files -v -z` in the source. Stop on failure or any
`S` or lowercase tag. Skip-worktree and assume-unchanged entries can hide
edits from Git status.

## Reconcile a delivered local pickup

Only for the coordinator's temporary linked source, reconcile an unchanged
staged duplicate after verified delivery. First apply the
[target checks](../../cleanup-worktree/SKILL.md#verify-the-target) with
only that duplicate exempted. Require exclusive, idle use, the original
branch and HEAD, and confirmed unprotected status from
`sheprd worktree protection` in that Space. Stop on uncertainty, takeover,
other edits, untracked files, submodule changes or unresolved resources.

Verify the source base and full index tree still match the recorded handoff.
Compare the entire staged delta with the accepted single-parent commit's
delta against its parent. Require identical paths, modes and before/after
blob IDs, including additions and deletions. Compare the raw output of
`git diff --cached --raw --no-abbrev --no-renames -z HEAD` and
`git diff --raw --no-abbrev --no-renames -z <accepted>^ <accepted>`
byte for byte. Stop on any error or mismatch.

In that source only, run `git switch --detach --no-overwrite-ignore <accepted>`.
Verify detached HEAD at the accepted commit, a clean checkout and the
unchanged original branch tip. Switch back with
`git switch --no-guess --no-overwrite-ignore -- <original-branch>`.
Recheck the original branch, HEAD, cleanliness and linked Space identity.
On any failure stop, report the actual state and preserve the Space.
Never force, reset or discard edits. Continue with normal removal checks.

## Remove verified resources

Remove only authorized, disposable task directories and verify removal.
Preserve standalone clones for separate authorization. Keep a Space open if
its checkout is dirty or contains another checkout. Report retained paths
and blockers. Limit Space and worktree cleanup to those created for this task.

For a linked worktree, follow [$cleanup-worktree](../../cleanup-worktree/SKILL.md)
for that checkout only. Keep its Space open for removal. In Herdr 2, leave
the Sheprd deletion dialog for the user to confirm. If the procedure is
unavailable or blocked, preserve the Space and report what remains.

For a Space without a task worktree, run all steps from another Space on
the same verified host. Match the launch record with `sheprd space list --json`
and check that all terminals are idle. Proceed only if
`sheprd space close <id> --dry-run` identifies that Space alone. Run
`sheprd space close <id>` without force and verify closure in the same list.
Leave the checkout intact.

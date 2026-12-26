# Finish temporary Herdr 2 Spaces

For Herdr 2, record the host, Space ID and path at launch. When work moves
to another clone or temporary directory, ask the worker to return each
task-created path, the exact result to integrate and any remaining changes.
Keep cleanup with the coordinator.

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

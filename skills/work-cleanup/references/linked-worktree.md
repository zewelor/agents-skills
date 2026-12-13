# Linked worktree cleanup

Use the [inspection rules](../SKILL.md#work-cleanup) for Git commands on the
checkout and its admin directory.

During checkout checks, reject locked or prunable worktrees and targets
containing another checkout. Inspect ignored contents by path without exposing
file contents. Inspect inside ignored directories. Require evidence that
ignored contents are disposable before removal.

Identify active editors, agents, jobs, services and the managing tool.
For Herdr, match the live host, backend, workspace ID and checkout path
and inspect its panes and agents. For Herdr 2, require `linked: true` in
`sheprd worktree list --json`. Preserve standalone clones.
Stop on ongoing work, unclear ownership, or
any chance another actor can switch or mutate the checkout.

Before teardown or removal, confirm write access to the checkout, its parent,
its Git admin directory (`git --no-optional-locks -C <path> rev-parse --absolute-git-dir`)
and that directory's parent. Use the repository's scoped teardown for
checkout-owned services and verify they stopped. Preserve persistent data,
including volumes and bind mounts. Stop on teardown failure or risk of data loss.

Path- or workspace-based worktree removal cannot atomically guard on `HEAD`
SHA. Immediately before removal, recheck the exact `HEAD` OID, attached branch
or detached state, clean status, and absence of active actors. Coordinate
from outside the checkout. Preserve the branch during worktree removal.

- For Herdr 2, keep the Space open. Run `sheprd worktree delete` from a
  terminal in the verified target Space. Wait for the user to confirm the
  exact worktree in Sheprd with branches preserved. If ownership or checkout
  state changes while waiting, ask the user to cancel and repeat the checks
  before reopening. Report removal as pending until verified.
- For Herdr 1, run `herdr worktree remove --workspace <id>` from another
  workspace. For plain Git, run `git worktree remove -- <absolute-path>`
  from outside the checkout. Use the supported mechanism for other managers.

Stop on refusal without forcing removal or bypassing the manager.
Remove the linked worktree before deleting the local branch by SHA so
any concurrent commit on that branch survives and blocks branch deletion.
Verify that the path, Git registration and any manager workspace are gone.

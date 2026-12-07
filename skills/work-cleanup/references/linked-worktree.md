# Linked worktree cleanup

Use the [inspection rules](../SKILL.md#work-cleanup) for Git commands on the
checkout and its admin directory.

During checkout checks, reject locked or prunable worktrees and targets
containing another checkout. Inspect ignored contents by path without exposing
file contents. Inspect inside ignored directories. Require evidence that
ignored contents are disposable before removal.

Identify active editors, agents, jobs, services and the managing tool.
For Herdr, use its live CLI to match the workspace ID to the checkout path
and inspect its panes and agents. Stop on ongoing work, unclear ownership, or
any chance another actor can switch or mutate the checkout.

Before teardown or removal, confirm write access to the checkout, its parent,
its Git admin directory (`git --no-optional-locks -C <path> rev-parse --absolute-git-dir`)
and that directory's parent. Use the repository's scoped teardown for
checkout-owned services and verify they stopped. Preserve persistent data,
including volumes and bind mounts. Stop on teardown failure or risk of data loss.

Path- or workspace-based worktree removal cannot atomically guard on `HEAD`
SHA. Immediately before removal, recheck the exact `HEAD` OID, attached branch
or detached state, clean status, and absence of active actors. From outside the
checkout and its workspace, run `herdr worktree remove --workspace <id>` for
Herdr or `git worktree remove -- <absolute-path>` for plain Git without
`--force`. Use the supported mechanism for other managers. Honor removal
refusals. Remove the linked worktree before deleting the local branch by SHA so
any concurrent commit on that branch survives and blocks branch deletion.
Verify that the path, Git registration and any manager workspace are gone.

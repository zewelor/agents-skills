---
name: cleanup-worktree
description: Verify and clean up one Git worktree, including Herdr workspaces and worktree-specific dev services. Use when explicitly invoked as $cleanup-worktree or directed by $force-delegate for a temporary task worktree.
---

# Clean Up Worktree

For a direct invocation without an action, use the user-input
tool to offer **Check whether it can be removed** and **Remove it if safe**. Ask
which worktree to use in the same interaction if the target is unclear. If the
tool is unavailable, ask in chat. If the target is unambiguous, start read-only
checks while waiting. Require explicit removal authorization before changes. For `$force-delegate`,
initiate only the verified temporary Herdr 2 worktree’s deletion dialog
after checks pass. Respect any user restrictions and require separate
authorization for service teardown.

Treat a question about removability as read-only. Treat an explicit request to
remove a specific worktree as authorization for ordinary cleanup once the checks
below pass. Report the first unresolved blocker and preserve the checkout.

## Verify the target

1. Resolve the exact checkout with `git worktree list --porcelain`. Record its
   absolute path, branch or detached state, and HEAD. Rule out the primary,
   locked, or prunable worktree, a target containing another checkout, and
   ambiguous targets.
   Identify the manager and backend. For Herdr, match the live host, workspace
   ID and exact checkout path and inspect its panes and agents. For Herdr 2,
   verify `linked: true` in `sheprd worktree list --json`. Preserve standalone
   clones even when they have their own Space.
2. Verify integration into the project's actual destination branch. For a
   remote branch, resolve its current tip from the correct upstream. For
   cleanup, fetch the branch if needed to inspect that tip. For a read-only
   request, use `git ls-remote`, disable lazy fetch with `GIT_NO_LAZY_FETCH=1`
   for local Git inspection, and report missing objects as unverified.
   Use `git merge-base --is-ancestor <worktree-head> <target-tip>` as proof of
   ancestry. For a squash or rebase merge without ancestry, verify from the
   forge that the PR was merged into the correct repository and branch, its
   final source SHA matches the worktree HEAD, and its merge commit is reachable
   from the target tip. For GitHub, inspect
   `gh pr view <pr> --repo <owner/repo> --json state,headRefOid,baseRefName,mergeCommit,url`.
   Require positive proof and any delivery checks required for cleanup by the
   repository or user.
3. Check for in-progress Git operations and staged, unstaged, untracked, or
   submodule changes. Inspect ignored paths too. For example, use
   `git --no-optional-locks -C <path> status --porcelain=v1 --untracked-files=all --ignored=matching --ignore-submodules=none`.
   Plain worktree removal can delete ignored files. Block on any local changes
   or on ignored contents unless the user or repository identifies those
   contents as disposable. Treat an ignored directory listing as incomplete
   evidence about its contents. Inspect paths without exposing file contents.
4. Identify any active editors, agents, jobs, or services using the checkout.
   Check the repository's lifecycle instructions and the resources used by the
   task. For running worktree-owned services, require a scoped teardown that
   preserves data. Stop if the ownership is unclear, work is still in progress,
   or teardown would lose data such as a bind mount inside the checkout.

## Remove and confirm

- For a read-only request, report whether removal is safe and any prerequisites
  still needed. Before making changes, confirm the execution context can remove
  both the checkout and its Git registration. For plain Git, check write access
  to the checkout and its parent, and to the linked worktree's admin directory
  (`git -C <path> rev-parse --absolute-git-dir`) and its parent. A read-only
  admin directory can leave a stale registration after the checkout is gone.
- Use the repository's scoped teardown before removing the checkout. Confirm
  services are stopped and preserve volumes and other persistent data. Stop
  if teardown fails.
- Coordinate from outside the checkout and repeat the safety checks immediately
  before removal. Preserve the branch. Stop on refusal without forcing removal
  or bypassing the manager.
  - For Herdr 2, keep the Space open. Run `sheprd worktree delete` from a
    terminal in the verified target Space. Wait for the user to confirm the
    exact worktree in Sheprd with branches preserved. If ownership or checkout
    state changes while waiting, ask the user to cancel and repeat the checks
    before reopening. Report removal as pending until verified.
  - For Herdr 1, run `herdr worktree remove --workspace <id>` from a different
    workspace. For plain Git, run `git worktree remove -- <absolute-path>` from
    outside the checkout. Use the supported removal path for other managers.
- Verify that the path and Git worktree entry are gone and that the manager's
  workspace has closed when applicable. Report the integration evidence, the
  cleanup that ran, and any remaining state or partial failure.

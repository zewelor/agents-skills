---
name: cleanup-worktree
description: Verify and clean up one Git worktree, including Herdr workspaces and worktree-specific dev services. Use when the user explicitly invokes $cleanup-worktree.
---

# Clean Up Worktree

If the user invokes the skill without specifying an action, use the user-input
tool to offer **Check whether it can be removed** and **Remove it if safe**. Ask
which worktree to use in the same interaction if the target is unclear. If the
tool is unavailable, ask in chat. If the target is unambiguous, start read-only
checks while waiting. Require explicit removal authorization before any changes.

Treat a question about removability as read-only. Treat an explicit request to
remove a specific worktree as authorization for ordinary cleanup once the checks
below pass. Report the first unresolved blocker and preserve the checkout.

## Verify the target

1. Resolve the exact checkout with `git worktree list --porcelain`. Record its
   absolute path, branch or detached state, and HEAD. Rule out the primary,
   locked, or prunable worktree, a target containing another checkout, and
   ambiguous targets.
   Identify any managing tool. For Herdr, use its live CLI to match the
   workspace ID to the same checkout path and inspect its panes and agents.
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
- Run removal from outside the target checkout and its workspace. Repeat
  the target and safety checks immediately before removal. For a
  Herdr-managed checkout, use `herdr worktree remove --workspace <id>` from a
  different workspace. For an unmanaged Git checkout, use
  `git worktree remove -- <absolute-path>`.
  For another manager, use its supported removal path. Preserve the branch,
  and stop on rejection without forcing removal or switching to raw deletion.
- Verify that the path and Git worktree entry are gone and that the manager's
  workspace has closed when applicable. Report the integration evidence, the
  cleanup that ran, and any remaining state or partial failure.

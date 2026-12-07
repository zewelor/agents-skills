---
name: work-cleanup
description: Verify that one Git task landed and clean up its local branch, remote branch, or linked worktree after any required deployment. Use when explicitly invoking $work-cleanup to check readiness, clean up a finished task, or merge its PR and then clean up.
---

# Work Cleanup

Treat a bare invocation as full cleanup of one finished task. Honor an explicit
restriction to worktree removal, local branch deletion, or remote branch
deletion. Apply only the cleanup actions in scope. Ask if the task, destination,
or requested scope is ambiguous. For an unqualified check-only request, assess
readiness for full cleanup. Keep check-only requests read-only by running Git
inspection commands with `git --no-optional-locks` (or
`GIT_OPTIONAL_LOCKS=0`) and `GIT_NO_LAZY_FETCH=1`. Before reading an index,
use `git rev-parse --path-format=absolute --absolute-git-dir --git-common-dir`
to locate its Git directories without reading the index. If either contains a
`sharedindex.*` file, skip the index inspection and block readiness unless a
verified read-only mount protects both Git directories and their contents.
Apply this to worktrees and initialized submodules whose indexes would be read.
An index read can refresh split-index timestamps. Run index inspections such
as status with `-c core.fsmonitor=false` to avoid starting FSMonitor or running
its hook.
Preserve both branches for worktree-only requests.

## Verify the task

1. Resolve the checkout, branch or detached state, and exact task SHA from
   the request, session and `git --no-optional-locks worktree list --porcelain`.
   Identify the destination and any required post-merge deployment or delivery
   checks from the PR base, user or project instructions, or remote default
   branch. Protect the destination, default and long-lived branches. For branch
   cleanup, identify the source remote and branch from the PR head or tracking
   configuration. Verify that its single push URL belongs to the source
   repository, including for forks. Resolve filesystem URLs to absolute paths.
   Establish whether the branch was published before treating it as local-only.
2. Check the target checkout before merging or mutating anything: inspect for
   in-progress Git operations and staged, unstaged, untracked or submodule
   changes using the inspection rules above (such as
   `git --no-optional-locks -c core.fsmonitor=false status` and
   `git --no-optional-locks -c core.fsmonitor=false submodule status`). For a linked checkout, read
   [linked worktree cleanup](references/linked-worktree.md) now and apply its
   verification rules (including active editors, agents, jobs, services, and
   ignored contents). Treat a primary checkout as a blocker for worktree-only
   requests. If local branch deletion is requested, treat a linked checkout
   using that branch as a blocker unless its removal is also in scope.
   Apply [Check local cleanup prerequisites](#check-local-cleanup-prerequisites)
   before an optional merge or a readiness verdict.
   For check-only, record any checkout blockers and continue
   gathering read-only readiness evidence; otherwise stop on local changes,
   in-progress operations, or active work using the checkout before merging or
   cleaning up. Stop on a scope blocker before any merge or cleanup mutation.
3. Check for an associated PR on the forge when applicable. On GitHub, query
   `gh pr view <pr> --repo <host>/<base-owner>/<repo> --json id,state,isDraft,headRefOid,headRefName,headRepository,headRepositoryOwner,baseRefName,autoMergeRequest,mergeCommit,url`.
   Confirm the PR's source and destination. Stop on an open PR unless the user
   requested merge. Verify its exact head SHA and required reviews and checks,
   then use the repo's merge method and protections. On GitHub, apply [Check
   open pull requests](#check-open-pull-requests) before merging. Target the
   verified PR URL or specify its number and `--repo <host>/<base-owner>/<repo>`.
   Pass `--match-head-commit <task-sha>` and `--delete-branch=false`. Note that
   `--delete-branch=false` only disables `gh`'s deletion; the source
   repository's `deleteBranchOnMerge` (or another forge's auto-delete setting)
   can still delete the branch on merge. Whenever the remote branch must survive
   the merge (worktree-only or preserved-branch requests, required or
   unconfirmed post-merge deployment/delivery checks, or non-immediate merges),
   confirm that forge auto-deletion is disabled before merging; otherwise stop
   without merging. Pass the repository's explicit merge strategy for an
   immediate merge. If queued, wait for the merge and read back its state.
4. Prove that the task landed. For a remote destination, use its live tip.
   When objects are missing and fetch is in scope, run
   `git fetch --refmap= --no-tags --no-prune --no-write-fetch-head --no-recurse-submodules -- <verified-remote> <destination-full-ref>`.
   Check that the verified tip is now available. For check-only, use `git --no-optional-locks ls-remote`
   and `GIT_NO_LAZY_FETCH=1` without fetching. Report missing objects as
   unverified. Use `git --no-optional-locks merge-base --is-ancestor <task-sha> <destination-tip>`.
   For a squash or rebase without ancestry, require a merged PR into that
   destination whose final head SHA equals the task SHA and whose merge
   commit is reachable from the destination tip. Verify that any required
   deployment and delivery checks succeeded for the landed change.
   If cleanup would update the local destination, check against the verified
   tip that the update can fast-forward.
5. Before deleting a published remote branch or checking readiness for its
   deletion, run the bundled
   [remote-branch](scripts/remote-branch) from the repo as
   `remote-branch check <verified-push-url> refs/heads/<source-branch> <task-sha>`.
   Stop on a changed tip or query failure. Exit status `2` means the ref is not
   advertised by `ls-remote` (it may be absent or hidden via server `hideRefs`),
   leaving absence unverified on its own. On GitHub, apply [Check open pull
   requests](#check-open-pull-requests) for either a present (`0`) or
   unadvertised (`2`) branch before reporting readiness or changing the local
   checkout, worktree, or branch; treat the remote branch as absent only if
   GitHub confirms `ref` is `null` without errors on the verified source
   repository and `remote-branch check` exits `2` at the verified push URL (if
   GitHub reports `ref` present while `ls-remote` does not advertise it, stop).
   On non-GitHub remotes without authoritative forge confirmation of absence,
   treat exit `2` as unverified and stop rather than reporting the branch
   absent.

For check-only, report readiness and blockers here. Recheck relevant evidence
before each mutation. Stop on failure and report completed and pending steps.
On retry, reuse the verified task identity, SHA and push URL. Verify completed
steps in place and continue past a worktree or branch confirmed removed.

## Check open pull requests

Query the verified repository that owns the source branch, including a fork.
Use `gh api --hostname "$host" graphql` with `-f` string parameters for the query
and variables below. Pass the short branch name and the full `refs/heads/…` ref.

```graphql
query($owner: String!, $repo: String!, $branch: String!, $fullRef: String!) {
  repository(owner: $owner, name: $repo) {
    nameWithOwner
    deleteBranchOnMerge
    asBase: pullRequests(baseRefName: $branch, states: [OPEN], first: 1) {
      totalCount
      nodes { url }
    }
    ref(qualifiedName: $fullRef) {
      prefix
      name
      target { oid }
      asHead: associatedPullRequests(states: [OPEN], first: 2) {
        totalCount
        pageInfo { hasNextPage }
        nodes { id url }
      }
    }
  }
}
```

Capture the response and check the exit status before parsing. Stop on a
failed command, GraphQL `errors`, or a mismatch in source repository, ref
prefix, name, or task SHA. Stop if the ref is null before merge. For cleanup,
if the ref is null on the verified source repository with no errors, confirm
`remote-branch check` at the verified push URL exits `2` (not advertised)
before treating the remote branch as absent and skipping remote deletion;
otherwise stop.

For readiness to remove a branch or an operation that can delete it, verify
that the token has pull-request read access in the source repository and any
fork-network repositories that may have PRs from the branch. Empty results
cover only visible PRs. Stop on uncertain access or incomplete or inconsistent
PR results.

- For cleanup readiness and immediately before remote deletion, require zero
  open PRs in both connections, with empty lists and no next `asHead` page.
- Require `deleteBranchOnMerge` on the source repository to be confirmed
  `false` before merging whenever the request preserves the remote branch
  (including worktree-only requests), whenever any required post-merge
  deployment or delivery check must pass before branch deletion (or whether one
  is required is unconfirmed), or whenever the merge is not confirmed
  immediate.
- Before treating a merge as immediate, confirm the verified base branch exists
  and `Repository.mergeQueue(branch: <short-base-name>) { id }` returns null
  without errors in the base repository. Also require no active
  `autoMergeRequest` and no `--auto` flag.
- Only when full remote-branch cleanup is requested, no post-merge deployment
  or delivery check is required before branch deletion, and the merge is
  confirmed immediate may a merge proceed when `deleteBranchOnMerge` is not
  confirmed `false`—and only if `asBase` is empty and `asHead` has `totalCount`
  1, no next page, and one non-null node whose global `id` matches the
  authorized PR.

On a blocked check, leave the branch and pending merge in place. Report the PR
URL or the missing evidence.

## Check local cleanup prerequisites

When local branch deletion is in scope, verify that each checkout using the
branch will release it through a switch or worktree removal already in scope.
If the primary checkout needs to switch, verify that the local destination
branch exists and is not checked out in another worktree. Check
`git --no-optional-locks worktree list --porcelain` and any bare main
repository's symbolic `HEAD` with
`git --no-optional-locks --git-dir <bare-dir> symbolic-ref --quiet HEAD`.
Check every worktree's Git dir
(`git --no-optional-locks -C <wt> rev-parse --absolute-git-dir`) for
`refs/heads/<local-branch>` in `rebase-merge/head-name`,
`rebase-apply/head-name`, `rebase-merge/update-refs`, or
`rebase-merge/git-rebase-todo`, and for the short branch name in
`BISECT_START`. Treat use by an in-progress operation as a blocker.

## Clean up and verify

- When deleting the local branch checked out in the primary worktree, switch to
  the existing local destination with `git switch --no-guess --no-overwrite-ignore -- <branch>`.
  Bring it up to the verified tip if needed with
  `git merge --ff-only --no-overwrite-ignore <destination-tip>`. Recheck
  destination availability and fast-forward eligibility first.
  If already on the destination, verify it in place.
- When linked worktree removal is in scope, follow the linked worktree removal
  rules before deleting any local branch. Stop after verifying removal for
  worktree-only requests or a detached worktree without a verified branch.
- Before deleting a local branch in scope, repeat the local cleanup
  prerequisites. Verify that no checkout or in-progress Git operation still
  uses the branch and that the landing proof for `<task-sha>` still holds.
  Delete the local branch atomically by verified SHA with
  `git update-ref -d --no-deref refs/heads/<local-branch> <task-sha>`. Do not
  use `git branch -d` or `git branch -D` because they do not bind deletion to
  `<task-sha>`. Remove any leftover local `branch.<local-branch>` config
  section if present, and verify `refs/heads/<local-branch>` is absent.
- Proceed to remote cleanup only when remote branch deletion is in scope.
  Skip deletion for a confirmed never-published branch or if absence was
  authoritatively confirmed (for example, GitHub `ref` is `null` without errors
  and `remote-branch check` exits `2` at the verified push URL).
  For a verified present GitHub branch,
  repeat [Check open pull requests](#check-open-pull-requests). To delete a
  verified present remote branch, pass the same verified URL to
  `remote-branch delete <verified-push-url> refs/heads/<source-branch> <task-sha>`.
  It guards the deletion by SHA and checks that the ref is no longer advertised
  at the push endpoint. On error, recheck the remote before reporting its
  state; report any unadvertised result without authoritative forge
  confirmation as unverified.

Report the merge and delivery evidence, the removals you verified, and which
checkout, worktree, or branches you preserved according to the requested scope.

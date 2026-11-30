# GHCR Cleanup and Retention

## Scope, Prerequisites, and Retirement

- Configure GHCR cleanup only when cleanup is in scope and the repository pushes
  images that need registry retention management. Skip cleanup when no such
  images are pushed (including when GHCR is used only for Buildx cache).
- Separate **new cleanup** from **orphaned cleanup after publisher removal**:
  - When a live publisher already has an established cleanup schedule and
    policy, preserve them unless changes are in scope.
  - When a repository's GHCR publisher was retired or removed while a recurring
    cleanup workflow remains, do **not** blindly preserve it — confirm legacy
    consumer needs and retire/disable the recurring deletion workflow once
    confirmed.
- Deleting GHCR package versions with `GITHUB_TOKEN` requires job-level
  `packages: write` (no `contents: read` unless checking out files) **and**
  verified **Admin** access for the repository under the package's
  [Manage Actions access](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility)
  settings.
- Always select the
  [latest stable release](https://github.com/dataaxiom/ghcr-cleanup-action/releases/latest)
  of `dataaxiom/ghcr-cleanup-action`, pin its full 40-character commit SHA with
  an inline version comment, and verify its option names and semantics against
  that release's documentation.
- Default schedule when adding cleanup: monthly on the first day at a non-zero
  minute (for example `27 3 1 * *`) plus `workflow_dispatch` restricted to the
  default branch. Share the package's exact job-level concurrency lock per
  [GHCR Publishing](publishing.md#package-write-locks-and-freshness).

## Retention Semantics and Rollback Safety

- Understand evaluation order in `dataaxiom/ghcr-cleanup-action` (verified
  against `v1.3.0`; re-verify on newer releases):
  1. `exclude-tags` protects matching tags **and** explicit `sha256:...` digest
     entries first.
  2. `older-than` filters out versions newer than the age window.
  3. `keep-n-tagged` retains the newest `N` among remaining eligible tagged
     versions **after** exclusions and `older-than` (older eligible tagged
     versions beyond `N` are targeted for deletion).
  4. `delete-untagged: true` removes eligible untagged versions. It is mutually
     exclusive with `keep-n-untagged` (which instead retains `N` newest untagged
     versions) — **omit `delete-untagged` completely** when using
     `keep-n-untagged` (passing even `delete-untagged: false` fails validation).
- **Active GitOps pins and rollback digest safety**: moving a mutable channel
  (`latest`) leaves the prior digest untagged or holding only a short-SHA alias.
  Finite windows (`older-than`, `keep-n-tagged`) control deletion eligibility
  only — age alone does **not** technically protect an aged-out active GitOps
  pin or rollback digest.
  - Before enabling or tightening cleanup, inspect dry-run output against active
    GitOps pins and agreed rollback expectations.
  - For technical long-term protection, attach an immutable excluded release tag
    (such as `v1.4.2` matched by `exclude-tags: latest,v*`) or an explicit
    `sha256:...` entry in `exclude-tags` (confirmed supported in the pinned
    action release).
  - Accepting expiry of aged untagged digests (for example on paused GitOps
    apps) is an explicit operational policy decision, never a technical
    guarantee.
- Protect persistent channels (`latest`, etc.), immutable release patterns, and
  `buildcache` (when registry Buildx cache is used) via `exclude-tags`.
- Multi-arch vs single-platform flags:
  - Keep `delete-partial-images: false` so multi-arch manifests are not pruned
    inadvertently.
  - For multi-arch images, keep `validate: true` (re-reads package state after
    cleanup and emits warnings — never fails the job — if a child platform
    manifest is missing). For single-platform images, default `validate: false`
    suffices.

## Two-Stage Dry-Run Rollout

1. **Stage 1 (starter workflow):** Start from Pattern 4 in
   [Canonical Patterns](patterns.md) with literal `dry-run: true` so copying it
   cannot delete versions.
2. **Stage 2 (live deletion, only after dry-run review and explicit
   authorization):** Add a boolean `dry_run` input defaulting to `true` and
   fail closed to dry-run (`true`) on missing/empty values, non-default
   branches, or unexpected events. Avoid loose
   [expression](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions)
   checks (`== false` / `!= false`) because `"" == false` and `null == false`
   evaluate `true`:

   ```yaml
   on:
     schedule:
       - cron: '27 3 1 * *'
     workflow_dispatch:
       inputs:
         dry_run:
           description: Preview deletions without removing versions
           type: boolean
           default: true
   # ... inside the cleanup step `with:` block:
   dry-run: ${{ !(github.event_name == 'schedule' || (github.event_name == 'workflow_dispatch' && github.ref == format('refs/heads/{0}', github.event.repository.default_branch) && toJSON(inputs.dry_run) == 'false')) }}
   ```

## Cleanup Verification

- Review dry-run logs for the actual target package confirming preserved active
  and rollback digests, protected release tags, `:buildcache` (if used), and
  expected retention counts before enabling live deletion. Never execute live
  cleanup without explicit authorization.

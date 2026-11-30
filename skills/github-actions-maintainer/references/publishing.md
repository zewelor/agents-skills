# GHCR Publishing and Releases

## Contents

- [Publication Need and Gates](#publication-need-and-gates)
- [Image Retention](#image-retention)
- [GHCR Package Addressing](#ghcr-package-addressing)
- [Publication Models](#publication-models)
- [Tag and Channel Contracts](#tag-and-channel-contracts)
- [Package Write Locks and Freshness](#package-write-locks-and-freshness)
- [Releases and Supply Chain](#releases-and-supply-chain)
- [Publication Checks](#publication-checks)

## Publication Need and Gates

- Trace every existing or proposed push by job, trigger, and tag to confirm a
  release or consumer (other CI jobs, deployment manifests, GitOps trackers, or
  external repositories) needs the image in GHCR. For test-only images (such as
  unused `:ci` pushes), build and use them locally without pushing, and propose
  removing unnecessary pushes. If consumer need remains unclear after
  inspection, report findings, ask who pulls the image, and defer publication
  changes until clarified.
- Publish only from trusted events per artifact, gated on same-revision
  verification via job-level `uses:` and `needs:` per [Events](events.md), with
  least-privilege `GITHUB_TOKEN` scopes per [Trust Boundaries](trust.md).
- Deploy and roll back by immutable digest even when a mutable tag is used
  during builds.

## Image Retention

- Preserve tagged and untagged GHCR image versions. Do not add or keep
  automated deletion of GHCR image versions in scheduled or manually
  dispatched workflows, publisher jobs, or scripts.
- Retire existing automated cleanup, remove its workflow references, and
  preserve publishing jobs and shared publish/promotion locks.
- [GHCR storage and bandwidth are currently free](https://docs.github.com/en/billing/concepts/product-billing/github-packages).
  Keep older digests pullable for pinned deployments and rollbacks.
  Remove a retired package manually only with explicit authorization and
  after identifying its remaining consumers.

## GHCR Package Addressing

- Reuse the repository's existing package address when modifying established
  workflows. If the workflow address disagrees with `README.md`, `justfile`, or
  consumer manifests, reconcile with actual consumers before changing the
  publication target.
- Inline the image reference when it appears once; extract a shared `IMAGE`
  variable when referenced multiple times.
- Derive new addresses consistently (`docker/metadata-action` normalizes
  uppercase owner/repo names automatically; lowercase explicitly when not using
  it):
  - Same name as repository: `ghcr.io/${{ github.repository }}` (adding a
    `-<component>` suffix for additional packages).
  - Independent package name:
    `ghcr.io/${{ github.repository_owner }}/<explicit-name-or-input>`.

## Publication Models

Choose one explicit model per package (existing consumer contracts take
precedence) and record the chosen policy concisely in the repository (for
example in `.github/workflows/README.md` or workflow header comments):

- **Current-main `latest` (default for GitOps digest tracking)**: every push to
  the default branch verifies and is eligible to publish the verified current
  default branch, so a green CI-only or docs follow-up push publishes previously
  unpublished app changes without custom diff logic. Pair with
  [conditional build reproducibility](docker-build.md#conditional-build-reproducibility)
  to avoid digest churn on non-runtime pushes.
- **Filtered publication**: skip image build/publish on non-runtime pushes only
  when measured worthwhile. Explicitly preserve backlog recovery (Pattern 3 in
  [Canonical Patterns](patterns.md)), multi-image shared-component fan-out
  (changing a shared component must trigger all dependent consumer images), and
  deliberate release/manual/refresh triggers.
- **Latest-release**: publish immutable version tags on release and update
  `latest` only when the released tag is still the current Latest GitHub
  Release.

## Tag and Channel Contracts

- Document in one sentence what `latest` (or any other mutable channel) means
  for consumers of the package. Existing `latest`-only, `latest` + short-SHA
  alias, or version-only contracts take precedence.
- For GitOps `latest`-tracking packages, publish `latest` plus a short-SHA
  lookup alias (`sha-<7>`, the default of `docker/metadata-action` `type=sha`,
  or the repository's documented alias) in one build. Treat a short-SHA tag as a
  lookup alias. Pin the immutable digest for deployment and rollback.
- In `docker/metadata-action`, set `flavor: latest=false` by default and add
  `latest` explicitly for the intended event. Default `flavor: latest=auto`
  silently adds `latest` on `type=ref,event=tag` and `type=semver` pushes even
  when a separate explicit `latest` rule targets `main`.
- Keep version-release tags (`vX.Y.Z`, `plugin-vX.Y.Z`) immutable. Publishing an
  older maintenance release must not move `latest` when `latest` tracks `main`
  or a newer release.
- Isolate manual diagnostic publishes on a trusted ref to `manual-<7>` and never
  let them move production channels.
- Distinguish mutable upstream-component version channels in rebuild-only image
  repositories (for example `4.0.10-slim` updated by digest) from immutable
  releases of this repository. Allow trusted scheduled or manual refresh of the
  current default branch only when established as explicit policy.

## Package Write Locks and Freshness

- Share one job-level `concurrency` group per GHCR package across publish
  and promotion jobs (`queue: max`, `cancel-in-progress: false`; see
  [Events](events.md#concurrency-queues-and-reruns) for queue limits). Preserve
  the repository's existing concurrency key when modifying or pairing workflows;
  for new setups default to `ghcr-${{ github.repository }}` (or
  `ghcr-${{ github.repository }}-<package>` / `ghcr-${{ inputs.package }}` for
  multi-package repositories).
- Immediately before **any** mutable write — **under** the shared lock — recheck
  channel eligibility so an out-of-order queued run or a late
  `Re-run failed jobs` execution cannot regress state. Apply this guard to
  `latest`, other mutable channels (`:stable`, `:test`, `:local`, floating
  version aliases, movable GitHub Releases), and post-publish deployment
  webhooks:
  - **Current-main model**: confirm `GITHUB_SHA` still equals default-branch
    `HEAD`. On mismatch, skip cleanly with `::notice::` because the newer `main`
    push runs the same workflow and will publish both changes:

    ```yaml
    - name: Check default-branch HEAD under package lock
      id: current
      env:
        GH_TOKEN: ${{ github.token }}
        DEFAULT_BRANCH: ${{ github.event.repository.default_branch }}
      run: |
        set -euo pipefail
        tip="$(gh api "repos/${GITHUB_REPOSITORY}/git/ref/heads/${DEFAULT_BRANCH}" --jq .object.sha)"
        if [[ "${GITHUB_SHA}" == "${tip}" ]]; then
          echo "publish=true" >> "${GITHUB_OUTPUT}"
        else
          echo "::notice::Skipping superseded commit ${GITHUB_SHA} (current tip: ${tip})."
        fi
    ```

  - **Filtered mutable-channel model**: a silent `HEAD == sha` skip drops
    healthy `A (runtime) -> B (docs)` publishes because `B` is skipped by path
    filters. Instead, **fail visibly** (`::error::...; exit 1`) on `HEAD != sha`
    and recover via an authorized `workflow_dispatch` run on the current default
    branch (`mode: recover_latest` in Pattern 3 of
    [Canonical Patterns](patterns.md)) — kept distinct from `manual-<7>`
    diagnostics. Only design a custom runtime-eligible/last-published baseline
    after passing the simplicity gate in `SKILL.md`, rejecting ambiguous
    candidates and failing visibly when baseline data is unavailable.
  - **Latest-release model**: confirm the tag still matches the current Latest
    GitHub Release before moving `latest`.
- Remember the historical rerun boundary in
  [Events](events.md#concurrency-queues-and-reruns): `Re-run failed jobs` on a
  run created **before** a freshness guard was added executes that older
  commit's unguarded YAML. Test guards on post-guard runs and recover pre-guard
  failures via a new default-branch run.
- Trace both failure sequences before shipping any mutable channel or deploy
  webhook:
  - **Failed or delayed `A (runtime)` then `B (docs/tests)`**: confirm `A`'s
    changes publish cleanly once `B` is default-branch `HEAD` (automatically via
    `B` in current-main, or via visible failure + authorized `recover_latest` in
    filtered mode).
  - **Late rerun of `A` after newer `C (runtime)`**: confirm `A` is rejected
    under the lock and neither regresses the channel nor fires a stale deploy
    webhook.

## Releases and Supply Chain

- Prefer OIDC over long-lived cloud credentials.
- Generate provenance once through a deliberate mechanism; add SBOM generation
  when consumers or policy require it, avoiding duplicate attestations by
  default.
- Use protected environments for production publication or deployment when manual
  approval or environment-scoped secrets add necessary separation.

## Publication Checks

- Verify qualifying push, tag, and manual runs publish the verified revision,
  obey the tag contract (`latest`, short-SHA alias, immutable version,
  `manual-<7>`), and record run URL, full commit SHA, pushed digest, and smoke
  scope (`local native` vs `published multi-arch`) in `$GITHUB_STEP_SUMMARY`.

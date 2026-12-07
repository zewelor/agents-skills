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
- For each artifact, publish only from trusted events and after verifying the
  same revision. Use job-level `uses:` for reusable verification workflows and
  `needs:` to gate publishing on separate verification jobs per [Events](events.md).
  Apply least-privilege `GITHUB_TOKEN` scopes per [Trust Boundaries](trust.md).
- Deploy and roll back by immutable digest even when a mutable tag is used
  during builds.

## Image Retention

- Keep tagged and untagged GHCR image versions pullable for pinned deployments
  and rollbacks. Do not automate deletion of GHCR image versions. Retire deletion
  automation and its references in workflows, standalone scripts, and external
  scheduled jobs. Preserve publishers and shared publish/promotion locks.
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

Choose one model per package and preserve existing consumer contracts. Record
what advances the channel in `.github/workflows/README.md` or workflow header
comments. Estimate build cost from measured runner time, repository visibility,
and runner class.

- **Publish from releases or version tags.** Publish immutable version tags.
  Update `latest` according to the channel's
  [release or tag eligibility rule](#package-write-locks-and-freshness).
- **[Publish after each verified default-branch push](patterns.md#2-current-main-app-ci-and-ghcr-publish-ciyaml).**
  Prefer this when a green push should automatically publish pending changes
  and build cost is acceptable. A CI-only or docs follow-up can then publish
  an earlier application change.
- **[Publish when production inputs change](patterns.md#3-filtered-image-publish-recovery-and-manual-diagnostic-imageyaml).**
  Use when skipping builds is worthwhile, the filter covers effective image
  inputs, and recovery is verified. Include shared inputs for every dependent
  image, preserve explicit release, manual, and refresh triggers, and apply
  the channel's [freshness policy](#package-write-locks-and-freshness).

When consumers track the image digest, apply
[conditional build reproducibility](docker-build.md#conditional-build-reproducibility)
in either branch model. Keep image labels and annotations stable for unchanged
production inputs. Record the revision in a SHA tag or separate attestation
unless the consumer contract requires it inside the image. Verify that a
docs-only change outside the image inputs preserves the full published digest
and that a change to packaged content produces a new digest.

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

- Share one job-level `concurrency` group per GHCR package across jobs that
  can update the same mutable channel (`queue: max`,
  `cancel-in-progress: false`; see
  [Events](events.md#concurrency-queues-and-reruns) for queue limits). Preserve
  the repository's existing concurrency key when modifying or pairing workflows;
  for new setups default to `ghcr-${{ github.repository }}` (or
  `ghcr-${{ github.repository }}-<package>` / `ghcr-${{ inputs.package }}` for
  multi-package repositories). Include diagnostic jobs if the repository
  requires package-wide serialization. Pattern 3 keeps them on isolated tags.
- Confirm every writer shares the same repository's concurrency domain as
  well as the same key. Writers in other repositories require coordination
  outside the native lock.
- Under the shared lock, recheck channel eligibility as close as possible to
  each mutable write. Reject superseded runs even if they acquire the lock out
  of commit order, including late reruns. Apply this guard to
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
        if [[ ! "$tip" =~ ^[0-9a-f]{40}$ ]]; then
          echo '::error::Could not resolve a valid default-branch HEAD SHA.'
          exit 1
        fi
        if [[ "${GITHUB_SHA}" == "${tip}" ]]; then
          echo "publish=true" >> "${GITHUB_OUTPUT}"
        else
          echo "::notice::Skipping superseded commit ${GITHUB_SHA} (current tip: ${tip})."
        fi
    ```

  - **Filtered mutable-channel model**: preserve an existing release-input
    policy if it allows verified `A` to publish after a docs-only `B`.
    Check eligibility against the current branch tip under the writer lock.
    When the channel requires exact HEAD, a silent mismatch skip drops
    healthy `A (runtime) -> B (docs)` publishes because `B` is skipped by path
    filters. Instead, **fail visibly** (`::error::...; exit 1`) on `HEAD != sha`
    and recover via an authorized `workflow_dispatch` run on the current default
    branch (`mode: recover_latest` in Pattern 3 of
    [Canonical Patterns](patterns.md)) — kept distinct from `manual-<7>`
    diagnostics. Only design a custom runtime-eligible/last-published baseline
    after passing the simplicity gate in `SKILL.md`, rejecting ambiguous
    candidates and failing visibly when baseline data is unavailable.
  - **Release or version-tag model**: before moving `latest`, confirm the tag
    still matches the current Latest GitHub Release for a release-backed
    channel. For a Git-tag-only channel, apply its explicit tag eligibility rule.
- For a direct multi-platform `push: true`, finish setup and registry login,
  then check HEAD immediately before the combined build-and-push step. The
  branch can advance during the build or upload while the package lock is held.
  If that window is unacceptable, build to a candidate reference or exporter
  that preserves the OCI index and attestations, verify its digest, and check
  HEAD again immediately before promoting that digest to the mutable tag.
  For a candidate index already in the destination registry, use
  `docker buildx imagetools create --tag "$IMAGE:latest" "$IMAGE@$DIGEST"`
  with that index as the single source, and verify the resulting tag resolves
  to the tested index digest.
  [Buildx imagetools create](https://docs.docker.com/reference/cli/docker/buildx/imagetools/create/)
- For a single-platform `load: true`, build and smoke-test before checking
  HEAD. Authenticate before the build if a private base image needs it, or
  after smoke when login is only for push. Complete login before the final
  check so its latency stays outside the interval between check and push.
- Add an early check under the same lock only when skipping superseded builds
  saves meaningful time. Preserve the channel's mismatch behavior and still
  check at the last available point. Both forms have a race between check and
  write. The package lock serializes participating writers and leaves Git
  branch updates independent. A check after push cannot undo the write.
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

- Use the workflow run's commit SHA and push output to verify which tags and
  digest reached the registry and check them against the tag contract. Read
  the smoke job's logs for the tested artifact and platforms. Add a summary
  only when required evidence is otherwise missing or a consumer needs
  structured output.

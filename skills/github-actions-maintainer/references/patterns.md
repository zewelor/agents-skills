# Canonical Workflow Patterns

## Contents

- [1. Read-Only PR Verification (`verify.yaml`)](#1-read-only-pr-verification-verifyyaml)
- [2. Current-Main App CI and GHCR Publish (`ci.yaml`)](#2-current-main-app-ci-and-ghcr-publish-ciyaml)
- [3. Filtered Image Publish, Recovery, and Manual Diagnostic (`image.yaml`)](#3-filtered-image-publish-recovery-and-manual-diagnostic-imageyaml)
- [4. Monthly GHCR Cleanup — Stage-1 Dry-Run (`ghcr-cleanup.yaml`)](#4-monthly-ghcr-cleanup--stage-1-dry-run-ghcr-cleanupyaml)
- [5. Compose Test Fixture Modifier](#5-compose-test-fixture-modifier)

Use these copy-and-fill workflows as starting structures. Before committing,
substitute repository-specific toolchain/test commands, verify current upstream
releases, and replace every `<40-char-sha> # vX.Y.Z` placeholder with a
reviewed 40-character commit SHA per [Trust Boundaries](trust.md). Keep custom
helper scripts out of starter workflows.

## 1. Read-Only PR Verification (`verify.yaml`)

Use for standalone read-only PR checks or as the reusable callee for Pattern 3.
Keep independent checks in separate jobs so one failure does not hide another.
For optional narrow checks (such as Markdown formatting), use the YAML-anchor
`paths` fragment in [Events](events.md#event-and-path-selection).

```yaml
name: Verify

on:
  pull_request:
  # Uncomment when a GitHub merge queue is enabled on the target branch:
  # merge_group:
  workflow_call:

permissions: {}

# Cancel superseded runs on the same PR only; keep merge_group and workflow_call isolated.
concurrency:
  group: verify-${{ github.event_name == 'pull_request' && github.event.pull_request.number || github.run_id }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  lint:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<40-char-sha> # vX.Y.Z
        with:
          persist-credentials: false
      # Set up repository toolchain (for example mise or a pinned setup-* action).
      - name: Run linter
        run: just lint

  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<40-char-sha> # vX.Y.Z
        with:
          persist-credentials: false
      # Set up repository toolchain; insert Pattern 5 if tests need Compose services.
      - name: Run tests
        run: just test
```

## 2. Current-Main App CI and GHCR Publish (`ci.yaml`)

Default for single-app repositories whose GitOps tracks `latest@sha256:...` on
the default branch. Every push to `main` verifies and is eligible to publish,
so a green follow-up push publishes previously unpublished app changes. For
stable OCI index digests across non-runtime pushes, add the reproducibility
options in [Docker Builds](docker-build.md#conditional-build-reproducibility).

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
  # Uncomment when a GitHub merge queue is enabled on the target branch:
  # merge_group:

permissions: {}

concurrency:
  group: ci-${{ github.event_name == 'pull_request' && github.event.pull_request.number || github.run_id }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  verify:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<40-char-sha> # vX.Y.Z
        with:
          persist-credentials: false
      # Set up repository toolchain (insert Pattern 5 if tests need Compose services).
      - name: Run verification
        run: just ci-checks

  publish:
    if: github.event_name == 'push' && !github.event.deleted && github.ref == format('refs/heads/{0}', github.event.repository.default_branch)
    needs: verify
    runs-on: ubuntu-latest
    timeout-minutes: 20
    permissions:
      contents: read
      packages: write
    concurrency:
      # Preserve an existing repo key if present; share across publish, promotion, and cleanup.
      group: ghcr-${{ github.repository }}
      queue: max
      cancel-in-progress: false
    env:
      IMAGE: ghcr.io/${{ github.repository }}
    steps:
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

      - name: Check out repository
        if: &publish_current steps.current.outputs.publish == 'true'
        uses: actions/checkout@<40-char-sha> # vX.Y.Z
        with:
          persist-credentials: false

      - name: Set up Docker Buildx
        if: *publish_current
        uses: docker/setup-buildx-action@<40-char-sha> # vX.Y.Z
        # Pin BuildKit via driver-opts only in publish when reproducible index digests are required.

      - name: Generate image metadata
        if: *publish_current
        id: meta
        uses: docker/metadata-action@<40-char-sha> # vX.Y.Z
        with:
          images: ${{ env.IMAGE }}
          flavor: latest=false
          tags: |
            type=raw,value=latest
            type=sha

      - name: Log in to GHCR
        if: *publish_current
        uses: docker/login-action@<40-char-sha> # vX.Y.Z
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      # Run a lightweight native smoke test before pushing; add platforms and reproducibility
      # options per docker-build.md.
      - name: Build and push image
        if: *publish_current
        id: build
        uses: docker/build-push-action@<40-char-sha> # vX.Y.Z
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha,scope=${{ github.event.repository.name }}
          cache-to: type=gha,scope=${{ github.event.repository.name }},mode=max

      - name: Record publication evidence
        if: *publish_current
        env:
          DIGEST: ${{ steps.build.outputs.digest }}
        run: |
          printf 'Published `%s@%s` from `%s` ([run](%s/%s/actions/runs/%s)).\n' \
            "${IMAGE,,}" "${DIGEST}" "${GITHUB_SHA}" "${GITHUB_SERVER_URL}" "${GITHUB_REPOSITORY}" "${GITHUB_RUN_ID}" \
            >> "${GITHUB_STEP_SUMMARY}"
```

## 3. Filtered Image Publish, Recovery, and Manual Diagnostic (`image.yaml`)

Use only when skipping non-runtime image builds is measured worthwhile and
paired with Pattern 1 (`verify.yaml`). Under filtered triggers, `publish`
**fails loudly** when behind default-branch `HEAD` so a skipped non-runtime
commit `B` cannot silently drop an unpublished runtime commit `A`; recover `A`
via an authorized `workflow_dispatch` run with `mode: recover_latest` on the
default branch, and keep `mode: diagnostic` isolated to `manual-<7>`.

```yaml
name: Image

on:
  push:
    branches: [main]
    paths: &image_paths
      - "**"
      - "!docs/**"
      - "!**/*.md"
      - "!tests/**"
      - "!compose.dev.yaml"
      - "!.github/**"
      - ".github/workflows/image.yaml"
      - ".github/workflows/verify.yaml"
      - ".github/actions/**"
  pull_request:
    paths: *image_paths
  workflow_dispatch:
    inputs:
      mode:
        description: Manual publish mode (diagnostic writes manual-<7>; recover_latest requires default branch)
        type: choice
        default: diagnostic
        options:
          - diagnostic
          - recover_latest

permissions: {}

jobs:
  # Standalone verify.yaml already runs on pull_request; invoke it here only for push and dispatch.
  verify:
    if: (github.event_name == 'push' && !github.event.deleted && github.ref == format('refs/heads/{0}', github.event.repository.default_branch)) || github.event_name == 'workflow_dispatch'
    permissions:
      contents: read
    uses: ./.github/workflows/verify.yaml

  pr-smoke:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<40-char-sha> # vX.Y.Z
        with:
          persist-credentials: false
      - uses: docker/setup-buildx-action@<40-char-sha> # vX.Y.Z
      - name: Build local native smoke image
        uses: docker/build-push-action@<40-char-sha> # vX.Y.Z
        with:
          context: .
          load: true
          tags: app-smoke:local
          cache-from: type=gha,scope=${{ github.event.repository.name }}
      - name: Run native smoke check
        run: docker run --rm app-smoke:local --help

  publish:
    if: >-
      (github.event_name == 'push' && !github.event.deleted && github.ref == format('refs/heads/{0}', github.event.repository.default_branch)) ||
      (github.event_name == 'workflow_dispatch' && inputs.mode == 'recover_latest' && github.ref == format('refs/heads/{0}', github.event.repository.default_branch))
    needs: verify
    runs-on: ubuntu-latest
    timeout-minutes: 20
    permissions:
      contents: read
      packages: write
    concurrency:
      group: ghcr-${{ github.repository }}
      queue: max
      cancel-in-progress: false
    env:
      IMAGE: ghcr.io/${{ github.repository }}
    steps:
      - name: Verify commit is still default-branch HEAD under package lock
        env:
          GH_TOKEN: ${{ github.token }}
          DEFAULT_BRANCH: ${{ github.event.repository.default_branch }}
        run: |
          set -euo pipefail
          tip="$(gh api "repos/${GITHUB_REPOSITORY}/git/ref/heads/${DEFAULT_BRANCH}" --jq .object.sha)"
          if [[ "${GITHUB_SHA}" != "${tip}" ]]; then
            echo "::error::Commit ${GITHUB_SHA} is behind default-branch tip ${tip}; run workflow_dispatch (mode=recover_latest) on ${DEFAULT_BRANCH} instead of publishing a stale revision."
            exit 1
          fi

      - uses: actions/checkout@<40-char-sha> # vX.Y.Z
        with:
          persist-credentials: false
      - uses: docker/setup-buildx-action@<40-char-sha> # vX.Y.Z
      - id: meta
        uses: docker/metadata-action@<40-char-sha> # vX.Y.Z
        with:
          images: ${{ env.IMAGE }}
          flavor: latest=false
          tags: |
            type=raw,value=latest
            type=sha
      - uses: docker/login-action@<40-char-sha> # vX.Y.Z
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - id: build
        uses: docker/build-push-action@<40-char-sha> # vX.Y.Z
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha,scope=${{ github.event.repository.name }}
          cache-to: type=gha,scope=${{ github.event.repository.name }},mode=max
      - name: Record publication evidence
        env:
          DIGEST: ${{ steps.build.outputs.digest }}
        run: |
          printf 'Published `%s@%s` from `%s` ([run](%s/%s/actions/runs/%s)).\n' \
            "${IMAGE,,}" "${DIGEST}" "${GITHUB_SHA}" "${GITHUB_SERVER_URL}" "${GITHUB_REPOSITORY}" "${GITHUB_RUN_ID}" \
            >> "${GITHUB_STEP_SUMMARY}"

  publish-diagnostic:
    if: github.event_name == 'workflow_dispatch' && inputs.mode == 'diagnostic'
    needs: verify
    runs-on: ubuntu-latest
    timeout-minutes: 20
    permissions:
      contents: read
      packages: write
    env:
      IMAGE: ghcr.io/${{ github.repository }}
    steps:
      - uses: actions/checkout@<40-char-sha> # vX.Y.Z
        with:
          persist-credentials: false
      - uses: docker/setup-buildx-action@<40-char-sha> # vX.Y.Z
      - id: meta
        uses: docker/metadata-action@<40-char-sha> # vX.Y.Z
        with:
          images: ${{ env.IMAGE }}
          flavor: latest=false
          tags: |
            type=sha,prefix=manual-
      - uses: docker/login-action@<40-char-sha> # vX.Y.Z
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - id: build
        uses: docker/build-push-action@<40-char-sha> # vX.Y.Z
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha,scope=${{ github.event.repository.name }}
      - name: Record diagnostic evidence
        env:
          DIGEST: ${{ steps.build.outputs.digest }}
          TAGS: ${{ steps.meta.outputs.tags }}
        run: |
          printf 'Published diagnostic `%s@%s` (`%s`) from `%s` ([run](%s/%s/actions/runs/%s)).\n' \
            "${IMAGE,,}" "${DIGEST}" "${TAGS}" "${GITHUB_SHA}" "${GITHUB_SERVER_URL}" "${GITHUB_REPOSITORY}" "${GITHUB_RUN_ID}" \
            >> "${GITHUB_STEP_SUMMARY}"
```

## 4. Monthly GHCR Cleanup — Stage-1 Dry-Run (`ghcr-cleanup.yaml`)

Keep starter cleanup literally `dry-run: true` so copying it cannot delete
packages. Confirm package **Admin** access, review dry-run logs, and obtain
explicit authorization before moving to Stage-2 live deletion per
[GHCR Cleanup](cleanup.md#two-stage-dry-run-rollout).

```yaml
name: Monthly GHCR cleanup

on:
  schedule:
    - cron: '27 3 1 * *'
  workflow_dispatch:

permissions: {}

jobs:
  cleanup:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      packages: write
    concurrency:
      # Must match the exact group used by publish and promotion jobs for this package.
      group: ghcr-${{ github.repository }}
      queue: max
      cancel-in-progress: false
    steps:
      - name: Require default branch for manual cleanup
        if: github.event_name == 'workflow_dispatch'
        env:
          DEFAULT_BRANCH: ${{ github.event.repository.default_branch }}
        run: |
          if [[ "${GITHUB_REF}" != "refs/heads/${DEFAULT_BRANCH}" ]]; then
            echo "::error::Run GHCR cleanup from the default branch (${DEFAULT_BRANCH})."
            exit 1
          fi

      - name: Preview old GHCR versions (Stage 1 dry-run)
        uses: dataaxiom/ghcr-cleanup-action@<40-char-sha> # vX.Y.Z (latest stable)
        with:
          package: ${{ github.event.repository.name }} # package name only, no ghcr.io/<owner>/ prefix
          older-than: 60 days
          keep-n-tagged: 10
          delete-untagged: true # omit completely if using keep-n-untagged
          exclude-tags: latest,v* # add buildcache if registry Buildx cache is used
          validate: true # multi-arch safety (warns only); default false suffices for single-platform
          delete-partial-images: false
          dry-run: true
```

## 5. Compose Test Fixture Modifier

When local integration tests already define a Compose fixture, reuse the same
file in CI rather than duplicating `services:` blocks or env vars (record why
if CI and local must differ). On ephemeral GitHub-hosted runners, omit teardown
unless a later step needs the resources; on persistent runners, add
`if: always()` teardown.

```yaml
- name: Start test services
  run: docker compose --env-file /dev/null -f compose.dev.yaml up --wait
- name: Run integration tests
  run: just verify
# On persistent runners (or when a later step needs resources), add:
# - name: Tear down test services
#   if: always()
#   run: docker compose --env-file /dev/null -f compose.dev.yaml down --volumes
```

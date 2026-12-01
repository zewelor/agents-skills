# Canonical Workflow Patterns

## Contents

- [1. Read-Only PR Verification (`verify.yaml`)](#1-read-only-pr-verification-verifyyaml)
- [2. Current-Main App CI and GHCR Publish (`ci.yaml`)](#2-current-main-app-ci-and-ghcr-publish-ciyaml)
- [3. Filtered Image Publish, Recovery, and Manual Diagnostic (`image.yaml`)](#3-filtered-image-publish-recovery-and-manual-diagnostic-imageyaml)
- [4. Compose Test Fixture Modifier](#4-compose-test-fixture-modifier)
- [5. Conditional Composite for a Direct Multi-Arch Push](#5-conditional-composite-for-a-direct-multi-arch-push)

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

# Cancel work for the same PR. Other events get a separate group per run.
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
      # Set up repository toolchain; insert Pattern 4 if tests need Compose services.
      - name: Run tests
        run: just test
```

## 2. Current-Main App CI and GHCR Publish (`ci.yaml`)

Default for single-app repositories whose GitOps tracks `latest@sha256:...` on
the default branch. Every push to `main` verifies and is eligible to publish,
so a green follow-up push publishes previously unpublished app changes. The
example smoke-tests a single-platform image inside the trusted publish job.
For separate image-smoke permissions, stable OCI index digests, or required
attestations, adapt image transfer or export per [Docker Builds](docker-build.md).
The example assumes public base images. If a private `FROM` needs the login,
move login before build and keep the final HEAD check next to push per
[Package Write Locks and Freshness](publishing.md#package-write-locks-and-freshness).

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
      # Set up repository toolchain (insert Pattern 4 if tests need Compose services).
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
      # Preserve an existing repo key if present; share across publish and promotion.
      group: ghcr-${{ github.repository }}
      queue: max
      cancel-in-progress: false
    env:
      IMAGE: ghcr.io/${{ github.repository }}
    steps:
      - name: Check out repository
        uses: actions/checkout@<40-char-sha> # vX.Y.Z
        with:
          persist-credentials: false

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@<40-char-sha> # vX.Y.Z

      - name: Generate image metadata
        id: meta
        uses: docker/metadata-action@<40-char-sha> # vX.Y.Z
        with:
          images: ${{ env.IMAGE }}
          flavor: latest=false
          tags: |
            type=raw,value=latest
            type=sha

      - name: Build and load image
        uses: docker/build-push-action@<40-char-sha> # vX.Y.Z
        with:
          context: .
          load: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha,scope=${{ github.event.repository.name }}
          cache-to: type=gha,scope=${{ github.event.repository.name }},mode=max

      - name: Smoke-test the loaded image
        run: |
          set -euo pipefail
          # Substitute the repository's native image smoke command.
          docker run --rm --pull=never "${IMAGE,,}:latest" --help

      - name: Log in to GHCR
        uses: docker/login-action@<40-char-sha> # vX.Y.Z
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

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

      - name: Publish the tested image
        if: steps.current.outputs.publish == 'true'
        run: |
          set -euo pipefail
          # Use --all-tags only if this local repository contains solely the tested build's tags.
          # Otherwise push each tag from steps.meta.outputs.tags individually.
          docker image push --all-tags "${IMAGE,,}"
```

## 3. Filtered Image Publish, Recovery, and Manual Diagnostic (`image.yaml`)

Use only when skipping non-runtime image builds is measured worthwhile and
paired with Pattern 1 (`verify.yaml`). Under filtered triggers, `publish`
**fails loudly** when behind default-branch `HEAD` so a skipped non-runtime
commit `B` cannot silently drop an unpublished runtime commit `A`; recover `A`
via an authorized `workflow_dispatch` on the default branch. If recovery is
the only manual use case, use a bare `workflow_dispatch` and restrict both
the reusable verification call and publish job to default-branch runs.
Remove the diagnostic job and references to
`mode` from conditions and recovery messages. When diagnostic publishing is
needed, keep it isolated to `manual-<7>` on a trusted ref. The example uses
the default branch for diagnostics. Configure an explicit trusted-ref policy
or protected environment before allowing other refs. Admit each additional trusted ref
in both `verify` and `publish-diagnostic` for diagnostic runs only, keeping
`recover_latest` restricted to the default branch.
Treat the diagnostic job as a build-and-push probe. If it needs runtime
coverage, reuse the tested-image flow while keeping the diagnostic tag.

The `publish` job tests its single-platform image before updating the
channel, using the same login and late check order as Pattern 2. Cancel stale
PR smoke runs when a newer run for the same PR passes the path filter. Keep
pushes and manual runs in unique workflow groups and serialize channel writes
with the separate job-level package lock. The reusable Verify call inherits
the caller event and only runs here on push and dispatch.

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

concurrency:
  # Distinct from verify.yaml and the package write lock.
  group: image-${{ github.event_name }}-${{ github.event_name == 'pull_request' && github.event.pull_request.number || github.run_id }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  # Standalone verify.yaml already runs on pull_request; invoke it here only for push and dispatch.
  verify:
    if: >-
      github.ref == format('refs/heads/{0}', github.event.repository.default_branch) &&
      ((github.event_name == 'push' && !github.event.deleted) || github.event_name == 'workflow_dispatch')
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
        run: docker run --rm --pull=never app-smoke:local --help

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
      - name: Build and load image
        uses: docker/build-push-action@<40-char-sha> # vX.Y.Z
        with:
          context: .
          load: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha,scope=${{ github.event.repository.name }}
          cache-to: type=gha,scope=${{ github.event.repository.name }},mode=max

      - name: Smoke-test the loaded image
        run: |
          set -euo pipefail
          # Substitute the repository's native image smoke command.
          docker run --rm --pull=never "${IMAGE,,}:latest" --help

      - uses: docker/login-action@<40-char-sha> # vX.Y.Z
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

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

      - name: Publish the tested image
        run: |
          set -euo pipefail
          # Use --all-tags only if this local repository contains solely the tested build's tags.
          # Otherwise push each tag from steps.meta.outputs.tags individually.
          docker image push --all-tags "${IMAGE,,}"

  publish-diagnostic:
    if: >-
      github.event_name == 'workflow_dispatch' && inputs.mode == 'diagnostic' &&
      github.ref == format('refs/heads/{0}', github.event.repository.default_branch)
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
      - uses: docker/build-push-action@<40-char-sha> # vX.Y.Z
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha,scope=${{ github.event.repository.name }}
```

## 4. Compose Test Fixture Modifier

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

## 5. Conditional Composite for a Direct Multi-Arch Push

Use this modifier when a trusted current-main job already needs to skip
several expensive steps together on superseded commits. Keep permissions,
`needs`, and the GHCR package lock on the job that calls the composite. In a
reusable workflow, keep the lock on the actual publish job and grant the
permission ceiling at the `workflow_call` invocation. Apply the compatibility
and trust rules in [Trust Boundaries](trust.md#action-workflow-and-image-references).
Use Pattern 2 for single-platform build and local smoke. Use direct
multi-arch push only when the release policy accepts the build-time freshness
window and allows verification of the revision without pre-push smoke of the
published digest. For tested-digest promotion, follow
[Package Write Locks and Freshness](publishing.md#package-write-locks-and-freshness).

In the Pattern 2 publish job, run its HEAD check first as `id: preflight` and
replace the remaining steps with one conditional call:

```yaml
- name: Build and publish the current revision
  if: steps.preflight.outputs.publish == 'true'
  uses: $/.github/actions/publish-multiarch
  with:
    registry-token: ${{ github.token }}
```

Create `.github/actions/publish-multiarch/action.yml`. Keep checkout for the
Docker build context. Pass credentials as named inputs and use Bash explicitly
in composite shell steps. This example assumes the Dockerfile can build both
targets without emulation. Retain the package's existing cache and provenance
requirements when adapting it.

```yaml
name: Publish multi-arch image
description: Build and push the verified current-main revision
inputs:
  registry-token:
    description: Job token with contents read and packages write
    required: true
runs:
  using: composite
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
          type=raw,value=latest
          type=sha
    - uses: docker/login-action@<40-char-sha> # vX.Y.Z
      with:
        registry: ghcr.io
        username: ${{ github.actor }}
        password: ${{ inputs.registry-token }}
    - name: Recheck default-branch HEAD under package lock
      id: current
      shell: bash
      env:
        GH_TOKEN: ${{ inputs.registry-token }}
        DEFAULT_BRANCH: ${{ github.event.repository.default_branch }}
      run: |
        set -euo pipefail
        tip="$(gh api "repos/${GITHUB_REPOSITORY}/git/ref/heads/${DEFAULT_BRANCH}" --jq .object.sha)"
        if [[ "${GITHUB_SHA}" == "${tip}" ]]; then
          echo "publish=true" >> "${GITHUB_OUTPUT}"
        else
          echo "::notice::Skipping superseded commit ${GITHUB_SHA} (current tip: ${tip})."
        fi
    - name: Build and push multi-arch image
      if: steps.current.outputs.publish == 'true'
      uses: docker/build-push-action@<40-char-sha> # vX.Y.Z
      with:
        context: .
        platforms: linux/amd64,linux/arm64
        push: true
        tags: ${{ steps.meta.outputs.tags }}
        labels: ${{ steps.meta.outputs.labels }}
```

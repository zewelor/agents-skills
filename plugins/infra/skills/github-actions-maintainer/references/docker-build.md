# Docker Builds, Multi-Arch, and Buildx Cache

## Contents

- [Registry Pulls, Smoke Tests, and Multi-Platform Builds](#registry-pulls-smoke-tests-and-multi-platform-builds)
- [Buildx Cache](#buildx-cache)
- [Conditional Build Reproducibility](#conditional-build-reproducibility)

Use the `docker` skill for Dockerfile stages, build context, image contents,
runtime users, and BuildKit cache mounts. Keep GitHub Actions workflow
orchestration here.

## Registry Pulls, Smoke Tests, and Multi-Platform Builds

- Authenticate to a private registry before any build step whose `FROM` may pull
  a private base image.
- Identify the artifact and platforms covered by smoke. For a tested-artifact
  contract, trace that output to the published tags. For a direct multi-arch
  push after native smoke, report the tested platform and the separately
  published index.
- For multi-platform images, derive the required pre-merge build coverage from
  the repository's policy. Trace each verification caller (such as a PR,
  Renovate branch push, or manual branch run) through its inputs and step
  conditions. List the platforms built, the platforms smoke-tested, and any
  registry writes. Compare the same cases against the base revision to
  distinguish existing gaps from regressions.
- When verification must build each target and already shares a Buildx step
  with direct publishing, keep the same `platforms` list. Run the
  [freshness check](publishing.md#package-write-locks-and-freshness) only on the
  publishing path. Use the boolean `publish` input in one place. Set
  `push: ${{ inputs.publish }}` for the default exporter. For an explicit image
  exporter, set its `push` attribute in `outputs` with that input.

  ```yaml
  if: ${{ !inputs.publish || steps.current.outputs.publish == 'true' }}
  with:
    platforms: linux/amd64,linux/arm64
    outputs: type=image,push=${{ inputs.publish }},oci-mediatypes=true,rewrite-timestamp=true
  ```

  Follow [trust boundaries](trust.md#trust-and-event-boundaries) for caller
  permissions and credentials. Check that verification builds every required
  target without registry writes, fresh publication builds and pushes, and
  stale publication skips image and attestation writes. Require a visible
  failure before publication if the freshness lookup fails or returns an
  invalid SHA. Gate registry cache exports and attestation uploads separately.
  Record build success and runtime smoke results separately.
- For single-platform publication, prefer one build with `load: true`, a smoke
  test with `docker run --pull=never`, and `docker push` of the loaded image.
  Use `--all-tags` only when the local repository holds solely the intended
  release tags. If permissions require separate jobs, transfer the tested
  image within the trusted run. If the release requires an OCI index or
  BuildKit attestations, preserve them with a compatible exporter and publish
  by tested image digest.
  Record which platforms were actually smoke-tested.
- Inspect which Dockerfile stages execute target-architecture binaries. Choose
  cross-compilation (`$BUILDPLATFORM` targeting `TARGETOS`/`TARGETARCH`),
  QEMU/binfmt, or native runners based on toolchain support, compatibility, and
  comparable build times and cache behavior.
- Add QEMU/binfmt only when a build actually executes target-architecture
  binaries; omit it when a toolchain cross-compiles on `$BUILDPLATFORM`.
- When publishing separate per-platform images, merge the multi-platform
  manifest only after all required platform builds succeed, identifying inputs
  by per-platform digests.
- Add a native ARM smoke test when ARM runtime risk warrants ongoing coverage;
  do not add a runner matrix solely because cross-compilation works.

## Buildx Cache

- Choose restore/export behavior and cache backend from actual producers and
  consumers; preserve deliberate restore-only jobs:
  - **`type=gha,scope=<image_name>`**: default for branch and PR workflows
    without extra registry tags or `packages: write`. GitHub cache restores from
    the current branch, PR base branch (for PRs), and default branch; sibling
    branches and separate tags cannot restore each other's caches, tag runs can
    restore default-branch cache, and low-trust triggers (such as fork PRs) get
    read-only access to default-branch caches by default.
  - **`type=registry,ref=ghcr.io/<owner>/<image>:buildcache`**: use only when
    cross-ref reuse beyond GitHub cache visibility is genuinely required (a
    manual event alone does not justify registry cache). Specify the full OCI
    reference, grant `packages: write` only to exporting jobs per
    [Trust Boundaries](trust.md), and place an inline YAML comment directly next
    to the cache config explaining why that backend was chosen:

    ```yaml
    # Registry cache required to share layers across independent release branches.
    cache-from: type=registry,ref=ghcr.io/${{ github.repository }}:buildcache
    cache-to: type=registry,ref=ghcr.io/${{ github.repository }}:buildcache,mode=max
    ```

- Use `mode=max` when intermediate build stages (dependency downloads, compiler
  caches) should be exported.
- Keep normal caching for a recovery-only rerun. Add a cache toggle only for
  an established use case. Make it control both restore and export, or name
  a one-direction toggle `restore_cache` or `export_cache`.
- Treat `pull: true` and layer caching independently so base images refresh
  without implying `no-cache`.
- Never store credentials in cacheable layers or `build-args`; use BuildKit
  secret or SSH mounts for build-time credentials.
- When changing cache behavior or claiming reuse or speedup, prove restore,
  export, and reuse with comparable hosted runs (configuration alone proves
  wiring). Do not require cache experiments for unrelated workflow edits.

## Conditional Build Reproducibility

Apply reproducibility provisions when a consumer or policy requires stable
output digests for unchanged runtime inputs (for example, GitOps tracking
`latest@sha256:...` under the current-main publish model):

- Pin real build inputs as required by the repository's build policy.
- Use the default BuildKit image for new smoke and publish jobs. Add an
  `image=` override in `driver-opts` only for an explicit builder requirement
  or a reproduced default-builder failure it fixes with the same inputs
  and exporter settings. Document the reason and limit it to affected jobs.
- Before removing a pin from a publisher with a stable-digest contract,
  compare uncached builds on both builders with the same inputs, platforms
  and exporter settings. Remove it only if the default builder reproduces the
  expected published digest and the project permits an unpinned builder.
- Use a fixed `SOURCE_DATE_EPOCH` from the Dockerfile or caller. When CI
  supplies the epoch, pass it via `build-args`, for example
  `SOURCE_DATE_EPOCH=0`. Set `rewrite-timestamp=true` on the image exporter.
  Follow **Reproducible Image Digests** in the `docker` skill for Dockerfile
  defaults and layer normalization.
  For a shared build and publish step, use the
  [conditional exporter above](#registry-pulls-smoke-tests-and-multi-platform-builds).
  Keep OCI labels deterministic and pass the same runtime-affecting build
  arguments to smoke and publish builds.
- Inline attestations (such as BuildKit inline
  [SLSA provenance](https://docs.docker.com/build/metadata/attestations/slsa-provenance/))
  can change the full OCI index digest across builds. Handle provenance per the
  repository's contract:
  - **Stable full index and provenance both required (separate attestations
    permitted)**: set `provenance: false` on BuildKit and attest the pushed
    digest separately (for example via
    [GitHub artifact attestations](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)),
    preserving index stability without duplicate provenance.
  - **Inline attestation required**: keep inline attestation and state
    explicitly that comparing per-platform image digests verifies platform bytes
    only — it does **not** prove a stable full OCI index digest for GitOps
    index-digest tracking.
  - **No attestation required and stable full index is contracted**: set
    `provenance: false` conditionally for that contract; never disable required
    attestations by default.
- On a clean builder, compare the full digest of the published manifest or
  index. Expect the same digest after a change outside the image inputs and
  a new digest after a change to packaged content.

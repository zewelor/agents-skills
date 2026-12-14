# Image workflow

- [Multi-stage builds](#multi-stage-dockerfile-architecture)
- [Build context](#build-context-hygiene-dockerignore)
- [Build cache mounts](#build-cache-mounts-buildkit)
- [Cross-platform builds](#cross-platform-builds)
- [Reproducible image digests](#reproducible-image-digests)

When choosing a registry for the selected base, prefer a publisher-maintained
GHCR image over its Docker Hub counterpart if it supports the required version
and platforms. Verify the registry in official publisher documentation and
avoid unofficial mirrors. When migrating registries, preserve the version
and update matching Renovate or Dependabot package rules.

For projects that use uv, consult the [official Docker guide](https://docs.astral.sh/uv/guides/integration/docker/).

1. Identify the project's package manager and existing dependency-install command.
2. Follow [base selection](image-runtime.md#base-selection) and [version alignment](image-runtime.md#base-image-parity-and-version-alignment) to choose the base, tag, and digest.
3. Choose variable lifetime: use `ARG` for build-only versions, source revisions, toolchain paths, and compiler flags (including across later `RUN` instructions in the same stage); use `ENV` for values intentionally kept in the image or the build-stage environment, such as `PATH`. Re-declare global `ARG` after `FROM` when needed. Pass credentials through BuildKit secret or SSH mounts, never `ARG` or `ENV`. For automatic platform arguments, follow [Cross-Platform Builds](#cross-platform-builds).
4. Separate dependency installation from frequently changing source when the installer can run independently. Add cache mounts when repeated downloads or compilation justify them.
   For a costly `RUN`, trace which earlier inputs invalidate its cache, including
   copied files and build arguments. Move a frequently changing input after that
   step only if the affected instructions still receive every input they need.
   Populate the cache with the revised Dockerfile, then change only that input
   and rebuild with the same builder, target, and platform. Check that BuildKit
   reports `CACHED` for the costly step. If you cannot run the check, report cache
   reuse as unverified.
5. If Compose is in scope, apply compatible runtime hardening from [Orchestration Security Hardening](runtime.md#orchestration-security-hardening) and select `build.target` when needed.
6. Clean non-mounted package caches in the install RUN and remove unneeded docs/man pages before the runtime stage. Preserve cache-mounted directories; follow [Build Cache Mounts](#build-cache-mounts-buildkit) for cached installs.

Check checksum and shell-utility flags in the actual build stage: Alpine's
BusyBox tools do not necessarily accept GNU long options (for example, use
`sha256sum -c` for a pinned checksum file rather than assuming `--check --strict`).
When inspecting optional Compose tools, include their profile in the resolved
configuration; absence from the default profile is not proof the service is missing.

## Reproducible Image Digests

- When identical runtime inputs need to produce an identical digest, define a
  fixed epoch for local builds and CI with
  [`ARG SOURCE_DATE_EPOCH=0` before the first `FROM`](https://github.com/moby/buildkit/blob/master/docs/build-repro.md#source_date_epoch).
  Redeclare `ARG SOURCE_DATE_EPOCH` inside a stage before a `RUN` command
  needs it, such as Debian's `useradd`. Pass an explicit build argument when
  the caller owns the epoch instead.
- Set [`rewrite-timestamp=true`](https://docs.docker.com/build/exporters/image-registry/)
  on the BuildKit image exporter to normalize file timestamps inside layers.
  Remove varying install logs and disposable caches in the same `RUN` that
  creates them. Keep runtime files and labels deterministic.
- Compare the full manifest or index digest that consumers pin. Use independent
  builds without cache and the intended exporter. Confirm that identical
  runtime inputs keep the digest and that changed packaged content produces a
  new one. Use the GitHub Actions skill for CI publishing settings.

## Multi-Stage Dockerfile Architecture

Use multi-stage builds when separating build/test tools from the production
runtime reduces its contents. Keep a single stage when no such separation is
needed; create only stages the project uses.

Select relevant stages from this lifecycle:

- `base` - runtime/SDK environment with host platform variables.
- `deps` - copy the manifests, lockfiles and other inputs the project's install
  command reads, including workspace manifests or local packages when required.
  Run that command before copying the remaining source.
- `validate` - run tests, linters, and type checks from the checkout when the
  project toolchain supports them. Use a validation stage when checks need its
  environment or the project uses it to keep local and CI checks reproducible.
  If required checks run in a separate stage, verify that the project’s test
  command builds that target.
  Verify image-specific behavior in the final image.
- `build` - compile, bundle, or minify (`go build`, `npm run build`, `cargo build`).
- `runtime` - clean stage with only production artifacts copied from `build`.

## Build Context Hygiene (.dockerignore)

Inspect the context used by each Dockerfile. Keep the inputs its stages read
through `COPY`, `ADD`, or build-time bind mounts, including files read by
packaging tools (for example, a README used for package metadata).

Exclude test sources and test-only data from the production build context.
Trace production and CI test commands to their context paths, Dockerfiles,
targets, and effective ignore files. Check the last matching rule for colocated
tests and fixtures. A broad `!internal/**` can re-include files matched by
earlier `**/*_test.go` or `**/testdata` exclusions.

Check whether a test target copies those files from the same context before
excluding them. Run the same checks from the checkout when sufficient. If the
Docker test environment is required, preserve its inputs outside the production
context. Use BuildKit with the same context and ignore rules to verify `COPY`
visibility separately from final image contents and test execution.

Exclude local credentials and private keys. Supply required build credentials
through secret or SSH mounts. Exclude unrelated host artifacts, caches and logs
to limit context transfers and avoid invalidating layers that copy directories.
Check exclusions against the build inputs before applying broad patterns.

Before previewing the context, check the effective Docker endpoint and builder,
including environment overrides. Unless both are trusted with the context,
inspect files and ignore rules locally, report Docker filtering as unverified,
and do not send the context.

Use the project's context preview when available. Otherwise, list the files and
symlinks visible to `COPY .` with the skill's
[preview script](../scripts/check-dockerignore.sh) (Bash and Python 3). It uses the
root `.dockerignore` or a regular `Dockerfile.dockerignore` for the default
`Dockerfile`. It rejects a symlink at `Dockerfile.dockerignore`.
The script prints one path per line using JSON escaping for special characters.
Pass the absolute path to the build context directory:

```sh
/path/to/skill/scripts/check-dockerignore.sh /path/to/project
```

Propose a shared exporter when local tooling and CI both inspect the same
Docker context, or when CI would otherwise duplicate `.dockerignore` rules in
a path filter. Reuse an existing project exporter if it applies the effective
ignore rules.

To add the [exporter](../scripts/export_docker_context.sh) to a project, set
`skills_checkout` to the source repository and `skills_commit` to the full
commit SHA to copy. Run from the consumer repository in Bash.

```bash
set -o pipefail
mkdir -p .github/scripts
git -C "$skills_checkout" archive "$skills_commit" \
  plugins/infra/skills/docker/scripts/export_docker_context.sh |
  tar -x --strip-components=5 -C .github/scripts
```

For source revisions that still store the exporter under `skills/docker`,
use `skills/docker/scripts/export_docker_context.sh` and `--strip-components=3`.

Call the copy with Bash, a context directory, and a Buildx output specification.
Keep `TMPDIR` outside the build context so the probe stays outside the export.
Use `type=local,dest=...` with a fresh, empty directory outside the build context
for each export, or `type=tar,dest=-` for a tar stream.
Record the source SHA when committing the copy. Keep CI selection rules and
assertions about required or forbidden paths in the consumer repository.
For a differently named Dockerfile, validate with the matching Dockerfile.
To verify the published filesystem, export the actual release target and check
its required and forbidden paths.

## Build Cache Mounts (BuildKit)

Use cache mounts for expensive repeated downloads or compilation. Ordinary layer
cache skips a `RUN`; mounts reuse work when that instruction executes again.
Skip mount setup for fast steps where rebuild savings do not justify it.

- Keep builds correct with empty or evicted caches; write required artifacts
  outside cache mounts.
- For APT, keep update and install in one `RUN`; use `sharing=locked` on
  `/var/cache/apt` and `/var/lib/apt/lists`. For cached installs, remove hooks
  such as `docker-clean` that would clear the cache; do not clean the mounted
  directories.
- Inspect inherited `DEBIAN_FRONTEND` before adding it. When needed, scope
  `noninteractive` to the install command; `apt-get -y` handles APT confirmation,
  not debconf questions.
- Compare actual cold/warm executions before claiming speedups. Invalidate the
  target `RUN` with a changed input or `ARG`; `--no-cache` also resets cache
  mounts. Check CI persistence separately: `type=gha` does not preserve them.

For package-manager options and cache lifetime, consult [Docker cache guidance](https://docs.docker.com/build/cache/optimize/#use-cache-mounts).
For GitHub Actions cache behavior, consult [cache mount persistence](https://docs.docker.com/build/ci/github-actions/cache/#cache-mounts).

```dockerfile
# Go: $GOMODCACHE and $GOCACHE
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    go build -o /out/app ./cmd/app

# Rust: $CARGO_HOME/registry and Cargo target dir
# Note: Since the cache mount is unmounted after this RUN step, you must copy the compiled binary out of the target folder to another path (e.g., /app/app-binary) within the same RUN step so it is accessible to subsequent stages.
RUN --mount=type=cache,target=/usr/local/cargo/registry \
    --mount=type=cache,target=/app/target \
    cargo build --release && \
    cp target/release/app-binary /app/app-binary
```

Requires BuildKit (Docker 23+).

## Cross-Platform Builds

Keep compilation on the build platform when the toolchain supports native
cross-compilation. Use `FROM --platform=$BUILDPLATFORM` and declare only the
automatic platform arguments the Dockerfile consumes, such as `TARGETOS`,
`TARGETARCH`, or `TARGETPLATFORM`, inside the build stage **without defaults**.
Do not assign values such as `ARG TARGETARCH=amd64` or `ARG TARGETOS=linux`:
these override BuildKit's target values and can put a binary for the wrong
architecture inside an otherwise correctly labeled image.

For a static Go build, inherit the requested platform explicitly:

```dockerfile
ARG TARGETOS
ARG TARGETARCH
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -o /out/app ./cmd/app
```

Follow [Docker's cross-compilation example](https://docs.docker.com/build/building/multi-platform/#cross-compilation)
for the complete build-stage pattern. When adding or changing cross-compilation,
verify an affected non-native artifact's architecture with `file`, `readelf`, or
an equivalent tool where available. A successful build or image platform label
alone does not prove the binary's architecture; report unavailable verification.
Keep this a one-off check unless an existing release contract or the user calls
for ongoing coverage. Do not add persistent ARM64 checks, multi-platform CI
matrices, or emulation solely because the Dockerfile supports cross-compilation.

Require QEMU/binfmt only when a build stage executes target-architecture
binaries. Do not add emulation for a Go build that runs on `$BUILDPLATFORM` and
cross-compiles with `GOOS` and `GOARCH`. Buildx can use an existing binfmt
installation, but setting up a builder does not itself install QEMU.

Treat base-image freshness and layer caching as separate controls: pulling
referenced images does not imply a no-cache build.

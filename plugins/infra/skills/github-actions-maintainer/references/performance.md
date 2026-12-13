# CI Performance and Runner Tuning

Apply this guidance only when CI speed, runner cost, caching efficiency, or
dependency-update churn is explicitly in scope.

## Prune Redundant Work and Group Jobs

- Remove redundant steps, duplicate verification runs, and unnecessary builds
  before tuning runners or caches.
- Compare grouping short jobs that share the same permissions and runner to cut
  VM startup overhead, while preserving distinct status visibility and
  independent failure diagnostics per [Events](events.md#event-and-path-selection).
- Measure any optimization on the **same commit** across cold and warm runs,
  comparing wall-clock critical path and rounded billable private minutes rather
  than relying on configuration assumptions.
- For a slow image build, check the BuildKit timings. If Dockerfile steps
  dominate, use `$docker` to trace which inputs made those steps rerun,
  replaying a representative dependency update when it triggered the rebuild.

## Repeated CI for a dependency update

- Compare the run head SHAs, commit parents, and patches before optimizing
  individual jobs. For an unchanged Renovate patch on advancing base commits,
  use `$renovate-maintainer` to check whether branch updates fall outside the
  effective schedule.

- For costly independent tests, compare native event selection with reusing
  a completed success (e.g. `fkirc/skip-duplicate-actions`). Count runner time
  saved after lookup costs. Check the actual checkout and test inputs. A PR
  head tree can differ from its merge checkout.
- Verify that the matched run executed and passed the same tests. A green
  workflow can skip jobs or tolerate failures. Inspect the returned match
  across events and refs, including a newer PR match hiding a push. Keep tests
  on missing proof, concurrent runs and manual requests. Never infer
  publication from verification history.

## Lightweight Runners (`ubuntu-slim`)

- Use `ubuntu-slim` only for lightweight jobs where:
  - all required tools are verified present (or fast to install) on the image,
  - runtime has comfortable headroom well under the 15-minute hard limit, and
  - the job uses **no** Docker daemon, job `container:`, `services:`, or
    container-based actions.
- Benchmark `ubuntu-slim` against `ubuntu-latest` on the same commit (cold/warm,
  critical path, rounded private minutes) before switching.

## Go Test and Lint Caching

- Reuse one compiled Go E2E/test binary across identical test variants: pass the
  built binary path within a single job when possible, or transfer via existing
  artifact upload/download only when splitting across jobs is actually
  warranted.
- Keep the `golangci-lint` analysis cache separate from Go module and build
  caches (`GOMODCACHE`/`GOCACHE`). Measure end-to-end cache restore + lint run +
  cache save time before keeping a cache layer.

## Renovate Digest-Pinned Docker Tags

When tuning CI churn from Renovate updates to digest-pinned Docker tags:

- Keep application and patch tag updates on the repository's normal cadence.
- Default same-tag digest refreshes to a weekly schedule with
  `updateNotScheduled: false`, relying on explicit exceptions gated by required
  checks for urgent security rebuilds.
- Group digest or tag updates only when their schedule, test coverage, and
  deployment blast radius are compatible.
- Route actual Renovate configuration changes to `$renovate-maintainer`.

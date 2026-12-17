---
name: github-actions-maintainer
description: Maintain GitHub Actions workflows, permissions, and publishing boundaries. Use for designing, writing, reviewing, debugging, or retiring workflows, auditing private Actions usage and costs, changing CI test services, and evaluating how build, test, or deployment inputs affect job selection even when workflow files are unchanged.
---

# GitHub Actions Maintainer

Design and maintain workflows that are explicit, least-privileged, and easy to
verify. Prefer the smallest native pipeline over reusable abstractions or custom
scripts that obscure triggers, permissions, credentials, or publication state.

## Core Guardrails

- Keep workflow files as the single source of truth for triggers, path filters,
  and concurrency queues; do not mirror those mechanics in root `README.md`.
  Keep root `README.md` focused on fresh checkout, prerequisites, and the first
  local test command, listing optional Git hooks separately when CI enforces the
  same checks. (Consumer-facing publication policy and `latest` semantics belong
  in `.github/workflows/README.md` or workflow header comments per
  [GHCR Publishing](references/publishing.md).)
- Keep one authority per version or rule (dependency lockfile, Dockerfile base,
  host tool manager, formatter config). Share formatter rules across editor,
  local commands, and CI, and separate format-write from format-check. When a
  repository uses `mise`, invoke pinned tools via `mise exec --` in hooks or
  scripts so shell activation is unnecessary.
- Use repository-declared versions for project tools. For CI-only setup tools
  and helper dependencies, use the installer's documented default. If a version
  selector is required, choose the latest stable release compatible with the job.
  Pin an exact version for these helpers only when compatibility,
  reproducibility, or a release requirement calls for it. Document the reason
  next to the pin.
- Before adding a custom CI script (such as `.github/scripts/*`), custom
  `git diff` or registry-state inspection, extra workflow files, or custom
  staleness guards (except the freshness checks for mutable channels and deploy
  webhooks in [GHCR Publishing](references/publishing.md)),
  propose the simplest native alternative (`paths`, `needs`,
  `workflow_call`, job-level `concurrency`, or an authorized default-branch
  recovery run) with its trade-off. Wait for the user's decision and run an
  independent simplicity check before making that change. Continue independent
  authorized work while waiting.
- Before reviewing, diagnosing, or editing, inspect affected callers and called
  workflows far enough to map which jobs execute code, receive credentials, or
  mutate external state. Never trigger CI runs, publish packages, run live
  cleanup, deploy, or change repository/package settings without explicit
  authorization.
- Preserve existing runner labels (architecture and Ubuntu version) unless
  changing them is in scope. Default new jobs to `ubuntu-latest` (x64); use a
  native ARM runner when needed, verify labels in current GitHub documentation,
  and document any fixed Ubuntu version in an adjacent YAML comment.
- Set `timeout-minutes` on jobs that run steps. For a reusable workflow,
  set the limit inside the called workflow. A [caller job using `uses:`](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations#supported-keywords-for-jobs-that-call-a-reusable-workflow)
  cannot set it. Report any required limit you cannot verify or change.
- Keep shell commands fail-fast
  (`set -euo pipefail`), quote variables, and never expose secrets in command
  lines or logs.
- Retry only idempotent operations with bounded attempts and elapsed time,
  propagate failure after exhaustion, test recovery and permanent failure on
  harmless fixtures, and account for action pre/post hooks before assuming
  invocation count.
- Consider step-level `parallel` (`background: true`, `wait`, `wait-all`,
  `cancel`) for independent steps within a job; check the
  [workflow syntax documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idstepsparallel)
  before using it.

## Decision Path

Follow these steps in order and read only the references that apply to the task:

1. **Choose a baseline workflow structure.** Identify the repository's release
   unit and the checks it needs. For GHCR publishing, choose the
   [publication model](references/publishing.md#publication-models) before
   selecting a [canonical pattern](references/patterns.md).
   Before consolidating workflows, map existing events and refs to their required
   checks. Preserve coverage for standalone branch pushes (including Renovate
   branch automerge) and tags wherever the repository requires it. Trace those
   events through job conditions as well as triggers.
   For [filtered branch publication](references/patterns.md#3-filtered-image-publish-recovery-and-manual-diagnostic-imageyaml),
   trigger one workflow on every PR and default-branch push without workflow-level
   path filters. Keep the shared check unconditional on changed files. Put the
   image-input condition on the downstream job with `needs: verify` and `if:`.
   Before delivery, trace the generated YAML for a fork PR, test-only push and
   runtime push. Each must reach the shared check exactly once. Of these three
   cases, only the runtime push may publish, after successful verification.
   Correct missing or duplicate checks before reporting success. Apply explicit
   tag-release policies separately.
2. **Define triggers, selection, and concurrency.** Before changing triggers,
   path filters, `merge_group`, required status checks, concurrency queues, or
   rerun behavior, read
   [execution selection and concurrency](references/events.md).
3. **Lock down trust boundaries, permissions, and pins.** Before changing PR,
   fork, or `workflow_dispatch` handling, job permissions, secrets, artifacts,
   or `uses:` references, read
   [trust boundaries and pinning](references/trust.md).
4. **Configure container builds and GHCR publishing** (when container
   images or releases are in scope):
   - Verify whether each built or tested image actually needs registry
     publication.
   - Before reviewing or changing Docker builds, native smoke tests,
     multi-platform targets, Buildx cache, or build reproducibility, read
     [Docker builds and Buildx cache](references/docker-build.md).
   - Before changing GHCR addressing, publish models, tags, shared write locks,
     freshness checks, retention, deploy webhooks, or releases, read
     [GHCR publishing and releases](references/publishing.md).
5. **Audit costs or tune CI runtime and dependency churn** (only when explicitly in scope).
   Before auditing private Actions costs, changing runner labels (`ubuntu-slim`),
   grouping jobs, caching Go tests/linters, diagnosing slow image builds, or
   investigating repeated CI or digest-refresh cadence on dependency branches, read
   [CI performance and runner tuning](references/performance.md).

## Verification and Handoff

Apply the checks relevant to the edit together with any domain-specific checks
in the references read above; do not invent unrelated suites or run live CI
without authorization.

- **Local syntax and static checks:** Run repository-native validation first.
  Run `actionlint` and `zizmor` when already installed; do not install missing
  tools without approval. Parse every changed workflow as YAML and trace the
  complete caller/callee permission, `uses:`, and `needs:` chain.
- **Scoped build and selection checks:** For Dockerfile or build/smoke edits,
  run the repository's Dockerfile lint and local native smoke build (keep local
  native smoke distinct from published multi-arch runtime proof). For
  selection-only edits, validate YAML syntax and the event/path matrix without
  running full application or image suites unless required.
- **Hosted evidence and handoff:** When acceptance requires hosted CI,
  publication or deployment proof, inspect an available run matching
  the target revision and event (including affected steps and outcomes). Report
  missing hosted proof explicitly instead of assuming it passed. When waiting
  with GitHub CLI, use `gh run watch <run-id> --compact --exit-status` and
  inspect the relevant jobs and steps after completion.
- Finish with `git diff --check` and a focused diff review. Separate
  revision-linked evidence across local validation, hosted CI, publication, and
  deployment, and list any remaining repository or package settings required.

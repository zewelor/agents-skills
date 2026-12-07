# Execution Selection and Concurrency

## Contents

- [Event and Path Selection](#event-and-path-selection)
- [Required Status Checks](#required-status-checks)
- [Concurrency, Queues, and Reruns](#concurrency-queues-and-reruns)
- [Stricter Recovery and Multi-Component Contracts](#stricter-recovery-and-multi-component-contracts)
- [Selection Matrix Check](#selection-matrix-check)

## Event and Path Selection

- Start from [Canonical Patterns](patterns.md) and the repository's release
  unit. Prefer native `paths`, job-level `uses:` (`workflow_call`), and `needs:`
  over custom diff scripts, registry-state inspection, or extra `fetch-depth`.
- Match triggers to check scope and cost:
  - Filter narrow optional checks (such as Markdown formatting) on their target
    files, config files, tool-pin file, and workflow file. Prefer YAML anchors
    and aliases when `push` and `pull_request` share identical filters inside
    one workflow:

    ```yaml
    on:
      push:
        branches: [main]
        paths: &doc_paths ["**/*.md", "docs/**", "dprint.json", "mise.toml", ".github/workflows/markdown.yaml"]
      pull_request:
        paths: *doc_paths
    ```

  - Run cheap broad check suites on every PR when maintaining path filters costs
    more than extra runs.
  - Run independent checks in separate jobs or workflows when one failure should
    not hide another's results.
- Separate eligibility to verify, build an artifact, publish it, and deploy it.
  Invoke reusable verification workflows via job-level `uses:` and gate
  downstream publish/deploy jobs via `needs:` (never treat `needs:` as workflow
  invocation). Trace invoked commands (such as `just ci-checks`) to confirm
  which failures block merge versus publication.
  When an ancestor intentionally skips, check whether implicit `success()`
  also skips the publisher. If it must run, retain the trusted-event guard,
  require `!cancelled()`, and check each mandatory direct dependency for success.
- Prefer one verification per intended event and share compilers or test runs
  where requirements agree. Before removing a duplicate check, confirm failures
  still block publication where required. Count local Git hooks separately from
  CI. For filtered branch publication, run verification once in the same workflow
  and gate the image job with `needs` and an image-input output (Pattern 3).
  Count both direct event triggers and reusable calls for a runtime push.
- Derive inputs for costly tests and builds from the actual consumer: source
  code, dependency lockfiles, `Dockerfile`, `.dockerignore`, migrations,
  embedded assets, generated inputs, helper scripts, local actions/callees, and
  the workflow files themselves.
  - Documentation, Renovate **config** files, and agent skills may skip
    application builds only when actually independent of the built artifact;
    Renovate PRs that update `Dockerfile` or dependency lockfiles still run
    normal CI. Build documentation if it produces its own artifact or executes
    code examples.
  - Keep changes to test sources, test-only fixtures, and CI tools eligible for
    the checks that use them. Exclude test sources and test-only fixtures from
    the production context per the Docker skill. Use the effective context and
    other image inputs to select production build and push steps. Verify a
    test-only PR or push runs the affected checks and skips production build and
    push. Trace image builds invoked by verification commands and publish jobs.
  - When build selection depends on Docker's ignore rules, follow **Build Context
    Hygiene** in the `docker` skill to assess the shared context exporter.
  - Never combine `paths` and `paths-ignore` on the same event (see
    [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)).
    Because `paths-ignore` cannot selectively re-include workflow or local
    action files inside an ignored `.github/**` subtree, use ordered `paths`
    where later matches override earlier `!` exclusions. When translating to
    paths-filter with `some-with-excludes`, list positive inputs explicitly:
    a later inclusion cannot override an exclusion in that mode.

    ```yaml
    paths:
      - "**"
      - "!docs/**"
      - "!tests/**"
      - "!.github/**"
      - ".github/workflows/image.yaml"
      - ".github/workflows/verify.yaml"
      - ".github/actions/**"
    ```

- Keep native exclusions for inputs outside the release unit. A skipped workflow
  does not replace a pending run; do not drop path filters solely because
  pending replacement is possible.
- Evaluate a PR's three-dot diff from the merge base and a push to an existing
  branch's two-dot diff between its before and after commits. A docs-only
  follow-up can still trigger PR smoke while the PR retains runtime changes.
  Account for the documented diff limits and new-branch behavior when relevant.
  [GitHub path comparisons](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#git-diff-comparisons)

## Required Status Checks

- Check the repository's actual branch protection rules or rulesets before
  treating a narrow path-filtered optional check as a broken required check.
- Run required-check workflows on every `pull_request` — and add `merge_group`
  when a merge queue is configured. Never skip an entire required-check workflow
  via top-level `paths`/`paths-ignore`, or the required check stays `Pending`
  (see
  [troubleshooting required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)).
- When a single required check runs directly, keep it running on every PR and
  condition expensive steps internally if needed.
- When one required check must summarize **multiple** conditional jobs, expose
  an aggregate gate job with `if: always()` and every gated job in `needs:`.
  For Pattern 3's PR and merge queue checks, scope the gate itself to
  `always() && (github.event_name == 'pull_request' || github.event_name == 'merge_group')`.
  `always()` alone never fails on upstream errors, and a job `skipped` because
  a prerequisite failed must **fail** the gate — accept `skipped` only for
  conditional jobs explicitly marked inapplicable to the changed paths:

  ```yaml
  required-gate:
    if: always()
    needs: [changes, lint, test, image-smoke]
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions: {}
    env:
      CHANGES_RESULT: ${{ needs.changes.result }}
      LINT_RESULT: ${{ needs.lint.result }}
      TEST_RESULT: ${{ needs.test.result }}
      SMOKE_RESULT: ${{ needs.image-smoke.result }}
      RUN_SMOKE: ${{ github.event_name == 'merge_group' && 'true' || needs.changes.outputs.image }}
    steps:
      - name: Evaluate required checks
        run: |
          set -euo pipefail
          for result in "$CHANGES_RESULT" "$LINT_RESULT" "$TEST_RESULT"; do
            [[ "$result" == "success" ]] || exit 1
          done
          if [[ "$RUN_SMOKE" == "true" ]]; then
            [[ "$SMOKE_RESULT" == "success" ]] || exit 1
          elif [[ "$RUN_SMOKE" == "false" ]]; then
            [[ "$SMOKE_RESULT" == "skipped" || "$SMOKE_RESULT" == "success" ]] || exit 1
          else
            exit 1
          fi
  ```

## Concurrency, Queues, and Reruns

- Scope concurrency to the release unit or shared mutable destination (see
  [GHCR Publishing](publishing.md#package-write-locks-and-freshness) for
  package locks). Keep PR verification cancellation independent of publish,
  cleanup, and `merge_group` queues, and prevent reusable workflows from
  cancelling callers or unrelated runs.
- Account for native
  [concurrency limits](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency):
  - Group names are case-insensitive and repository-scoped.
  - Default `queue: single` keeps at most 1 pending item and cancels/replaces
    it when a newer run arrives.
  - `queue: max` with `cancel-in-progress: false` queues up to 100 pending
    items (additional arrivals are cancelled once full) and cannot be combined
    with `cancel-in-progress: true`.
  - Queues dispatch FIFO by lock-wait arrival, **not** commit order.
- Keep the required queue policy when a linter lags GitHub syntax. Verify a
  supported linter version or use a repository-approved exception for the
  specific `queue` diagnostic. Switch to `queue: single` only if the release
  policy accepts replacement of pending runs.
- Cancel superseded verification only on `pull_request` when the replacing run
  covers the full release unit. Cancellation never rolls back an
  already-started external publish. Preserve unique tag/manual run groups when
  every request must be retained; switching them to a shared replacing group
  requires an explicit policy decision.
- Distinguish
  [Re-run failed jobs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs)
  from `workflow_dispatch`:
  - `Re-run failed jobs` re-executes failed and dependent jobs using the
    **original commit SHA, ref, actor privileges, and workflow YAML** from that
    historical commit, reusing previously successful predecessor jobs. A rerun
    of a historical run created **before** a freshness guard was committed does
    **not** execute the new guard — always test guards on a post-guard run and
    recover pre-guard failures with a new default-branch run.
  - `workflow_dispatch` starts a **new workflow run** on the selected ref using
    current workflow YAML and fresh inputs. Keep diagnostic tags separate from
    channel publication and authorized default-branch recovery runs.

## Stricter Recovery and Multi-Component Contracts

Apply these rules only when the repository requires independent multi-component
releases or custom change comparison beyond native triggers (after passing the
simplicity gate in `SKILL.md`):

- Split workflows for independently released components when triggers and
  concurrency can be independent; moving conditions to another file alone is not
  simplification.
- Verify push, PR, initial-branch, manual/tag, multi-commit push, deletion, and
  rename semantics, and fail visibly when comparison data is unavailable. Do not
  add application-language tests solely for CI glue.
- Evaluate selection together with concurrency and release state: a diff against
  the previous push misses unpublished changes after cancelled, failed, or
  replaced runs. Preserve deliberate tag, manual, scheduled, and recovery
  contracts.

## Selection Matrix Check

- For any change affecting execution selection, produce a short event/path
  matrix showing which verify, build, publish, and deploy jobs run or skip for:
  docs/tooling-only, test/fixture-only, runtime/build-config/workflow changes,
  mixed changes, a failed required gate, fork PRs, and qualifying push/tag/manual
  runs on the same revision.
- For push selectors that compare Git revisions, test with the workflow's
  checkout depth and equivalent access to `origin`. Use the pinned selector on
  a multi-commit push where `event.before` would be outside a shallow checkout.
  Verify that a supported push selects the changed input. Test an unavailable
  base separately and check the documented failure or recovery behavior.
- When concurrency, filtered publishing, or mutable channels are in scope, also
  trace the publication sequences in
  [GHCR Publishing](publishing.md#package-write-locks-and-freshness).

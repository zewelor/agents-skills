# Trust Boundaries and Pinning

## Contents

- [Trust and Event Boundaries](#trust-and-event-boundaries)
- [Permission Contract](#permission-contract)
- [Action, Workflow, and Image References](#action-workflow-and-image-references)

## Trust and Event Boundaries

- Treat pull-request code, titles, branch names, matrix values, issue content,
  workflow inputs, and artifacts produced by untrusted runs as untrusted data.
- Prefer `pull_request` for verification and keep **all** pull requests
  (including same-repository, forked, and Dependabot PRs) and their artifacts
  isolated from write tokens, publication/deployment credentials, and secrets
  unless a dedicated preview target with isolated credentials is explicitly
  approved. Never execute untrusted code, scripts, or artifacts inside a
  privileged workflow.
- Step-level flags such as `push: false` or a conditional final step do **not**
  strip job-level `permissions:` or secrets during checkout, build, or smoke.
  Keep read-only verification in its own job. If proposing to build and
  smoke-test inside a trusted publish job, state that `packages: write`
  applies to the entire job, including those steps.
- Keep PR diff/preview renderers read-only with `persist-credentials: false`,
  writing output to `$GITHUB_STEP_SUMMARY` or an artifact. Add a separate
  comment-writer job with `pull-requests: write` only when PR comments are
  necessary, verifying PR head/base and treating the rendered report strictly as
  data.
- Avoid `pull_request_target` with checkout or execution of pull-request code.
  If unavoidable, keep the job metadata-only and never execute content from the
  untrusted ref.
- Gate live `workflow_dispatch` publish, deployment, cleanup, or sync mutations
  to the trusted default branch (or a protected environment). Reserve arbitrary
  selected refs for read-only verification. Publish diagnostic tags
  (`manual-<7>`) only from explicitly trusted refs.
- Pass GitHub expressions into shell steps through quoted environment variables
  instead of interpolating untrusted values directly into `run:`:

  ```yaml
  - name: Inspect pull request title safely
    env:
      PR_TITLE: ${{ github.event.pull_request.title }}
    run: |
      printf 'Title: %s\n' "$PR_TITLE"
  ```

- Set `permissions: {}` at the workflow top level and declare minimal
  permissions per job. Unspecified scopes become `none` once any scope is set.
- Use `secrets: inherit` only when the called workflow genuinely needs every
  available secret; otherwise pass named secrets explicitly.

## Permission Contract

Start from this baseline and add scopes only when a step proves the need:

| Job purpose | Permissions |
| --- | --- |
| Lint, test, checkout, or PR smoke | `contents: read` |
| Pull private GHCR image | `contents: read`, `packages: read` |
| Publish GHCR package | `contents: read`, `packages: write` |
| Publish build attestation | add `attestations: write`, `id-token: write` |
| Create GitHub Release | `contents: write` |
| Cloud authentication through OIDC | `id-token: write` plus provider minimums |

- Prefer the repository-scoped `GITHUB_TOKEN` over a PAT for GitHub APIs and
  same-repository GitHub Packages.
- Grant cross-repository private GHCR consumers **Read** access under the
  package's **Manage Actions access** settings; `packages: read` alone does not
  grant cross-repository access.
- Keep `packages: read` for pulls and grant `packages: write` only on actual
  mutation jobs (push, registry cache export).
- Grant `id-token: write` only to jobs that request OIDC tokens or generate
  attestations requiring them.
- Treat caller permissions as the ceiling for reusable workflows: nested
  workflows may preserve or reduce permissions, never elevate them. When top-level
  `permissions: {}` is set, explicitly declare the needed `permissions:` on the
  caller job invoking the reusable workflow.

## Action, Workflow, and Image References

- Check current official documentation or release pages before choosing an
  action or version; do not infer current versions from memory.
- Pin external actions **and** reused external workflows in `uses:` to a
  reviewed full 40-character commit SHA with an inline version comment (for
  example, `uses: actions/checkout@<40-char-sha> # vX.Y.Z`).
- Pin `docker://` action references by immutable image digest
  (`docker://registry/image@sha256:...`).
- Resolve same-repository `$/` references at the commit of the workflow or
  action file that contains them. Use a literal path without `@ref`. In a
  cross-repository `workflow_call`, `$/` inside the callee resolves against
  the callee's pinned commit even though the `github` context and default
  checkout describe the caller. At job level, both
  `$/.github/workflows/verify.yaml` and `./.github/workflows/verify.yaml`
  call the same-revision workflow without a checkout.
  [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_iduses)
- Treat the local action in an open, mergeable fork `pull_request` as code
  from the PR merge revision. Keep verification read-only and preserve the
  repository's fork-approval policy.
  [Pull request events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request)
- Check compatibility before adopting `$/`: GitHub.com requires runner
  2.336.0+, and use 2.338.0+ for `$/` inside an action manifest. GHES lacks
  `$/`. Zizmor parses it from 1.29.0 (the `self-repository` audit starts at
  1.30.0). Upstream actionlint 1.7.12 rejects it and also lacks
  `concurrency.queue` support. Verify the configured linters. When required
  checks cannot validate `$/`, keep same-repo `./.github/workflows/...`
  calls and use `./.github/actions/...` after checkout of the intended
  revision at the workspace root. In a cross-repo callee, pin the action
  explicitly if the workspace checkout belongs to the caller.
  [GitHub changelog](https://github.blog/changelog/2026-07-30-reference-same-repository-actions-with-self-repository-syntax/),
  [runner 2.338.0](https://github.com/actions/runner/releases/tag/v2.338.0),
  [zizmor releases](https://docs.zizmor.sh/release-notes/#1290),
  [actionlint tracking](https://github.com/rhysd/actionlint/pull/732),
  [queue tracking](https://github.com/rhysd/actionlint/issues/657)
- Never use moving branch references (`@main`, `@master`), and do not offer
  moving major tags (`@v6`) as the default.
- Preserve explicit existing repository exceptions (such as a documented
  trusted-creator allowlist permitting major tags) unless changing them is
  deliberately approved.
- Inspect nested action references in composite or wrapper manifests before
  passing secrets or write-scoped tokens: pinning an outer wrapper leaves nested
  tags or branches mutable. Pin the privileged chain to reviewed SHAs, or use a
  small native step when the wrapper adds unnecessary credential exposure.
- Use a composite's caller-step `if:` to gate its main steps. Account for
  job-start action preparation and pre hooks before the condition is evaluated.
  Reserve `runs.post` for JavaScript actions. Composites can inherit lifecycle
  hooks from nested actions.
  `docker/login-action` registers its logout hook when invoked and defaults to
  logout at job teardown, including after a later step fails. On persistent
  runners, verify login and logout on both success and failure.
  [Action metadata](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax),
  [runner job setup](https://github.com/actions/runner/blob/v2.338.0/src/Runner.Worker/JobExtension.cs),
  [runner composite handler](https://github.com/actions/runner/blob/v2.338.0/src/Runner.Worker/Handlers/CompositeActionHandler.cs),
  [Docker login action](https://github.com/docker/login-action/blob/master/action.yml)
- Update pinned external references through pull requests. When dependency
  automation is in scope, use the repository's Renovate or Dependabot setup and
  route Renovate configuration or automerge edits to `$renovate-maintainer`.
  Renovate's `github-actions` manager scans `action.yml` and `action.yaml`
  for pinned external actions, including inside composites. A `$/` call
  has no independent version to update. Rules for `depType: action` still
  cover nested external action pins. External reusable workflows use
  `depType: workflow`. Check the repository's effective rules before assuming
  automerge applies to either.
  [Renovate manager](https://docs.renovatebot.com/modules/manager/github-actions/),
  [reference parser](https://github.com/renovatebot/renovate/blob/main/lib/modules/manager/github-actions/parse.ts)
- Set `persist-credentials: false` on checkout unless later steps intentionally
  perform authenticated Git operations.

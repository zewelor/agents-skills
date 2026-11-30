# Trust Boundaries and Pinning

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
  Separate read-only verification/smoke into its own job.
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
  selected refs for read-only verification or isolated diagnostic tags
  (`manual-<7>`).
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
| Prune GHCR package (no checkout) | `packages: write` (+ package **Admin** access) |
| Publish build attestation | add `attestations: write`, `id-token: write` |
| Create GitHub Release | `contents: write` |
| Cloud authentication through OIDC | `id-token: write` plus provider minimums |

- Prefer the repository-scoped `GITHUB_TOKEN` over a PAT for GitHub APIs and
  same-repository GitHub Packages.
- Grant cross-repository private GHCR consumers **Read** access under the
  package's **Manage Actions access** settings; `packages: read` alone does not
  grant cross-repository access.
- Keep `packages: read` for pulls and grant `packages: write` only on actual
  mutation jobs (push, registry cache export, cleanup).
- Grant `id-token: write` only to jobs that request OIDC tokens or generate
  attestations requiring them.
- Treat caller permissions as the ceiling for reusable workflows: nested
  workflows may preserve or reduce permissions, never elevate them. When top-level
  `permissions: {}` is set, explicitly declare the needed `permissions:` on the
  caller job invoking `uses: ./.github/workflows/...`.

## Action, Workflow, and Image References

- Check current official documentation or release pages before choosing an
  action or version; do not infer current versions from memory.
- Pin external actions **and** reused external workflows in `uses:` to a
  reviewed full 40-character commit SHA with an inline version comment (for
  example, `uses: actions/checkout@<40-char-sha> # vX.Y.Z`).
- Pin `docker://` action references by immutable image digest
  (`docker://registry/image@sha256:...`).
- Call same-repository reusable workflows and local actions via local relative
  paths (`./.github/workflows/...`, `./.github/actions/...`).
- Never use moving branch references (`@main`, `@master`), and do not offer
  moving major tags (`@v6`) as the default.
- Preserve explicit existing repository exceptions (such as a documented
  trusted-creator allowlist permitting major tags) unless changing them is
  deliberately approved.
- Inspect nested action references in composite or wrapper manifests before
  passing secrets or write-scoped tokens: pinning an outer wrapper leaves nested
  tags or branches mutable. Pin the privileged chain to reviewed SHAs, or use a
  small native step when the wrapper adds unnecessary credential exposure.
- Update pinned external references through pull requests. When dependency
  automation is in scope, use the repository's Renovate or Dependabot setup and
  route Renovate configuration or automerge edits to `$renovate-maintainer`.
- Set `persist-credentials: false` on checkout unless later steps intentionally
  perform authenticated Git operations.

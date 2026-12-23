# Select project tooling

Inspect existing tooling and reuse earlier user choices. Keep the default CI
checks proportional to the project and use its actual verification commands.
Bundle material unresolved choices into a compact question; reuse stated
exclusions and prior authorization instead of asking again.

Resolve other optional surfaces only where relevant: Docker/Compose, persistence
and migrations, releases, image platforms, SBOM/scanning/signing, local hooks,
and changelog automation. Keep rejected machinery out of the scaffold. Preserve
tools already required by the project contract.

## Configure new GitHub repositories

After authorized GitHub repository creation, apply these defaults:

```sh
gh repo edit OWNER/REPO --enable-merge-commit=false --enable-wiki=false \
  --delete-branch-on-merge=true
```

Read back `allow_merge_commit=false`, `has_wiki=false`, and
`delete_branch_on_merge=true`; report configuration or verification failures.
For planning-only or local-only work, record the defaults without GitHub writes.
Change existing repositories only when their settings are in scope.

## Configure selected automation

- Verify supported stable tool versions and APIs against official documentation.
  Use prereleases only when explicitly selected; keep runtime declarations aligned.
- Pin Actions by full commit SHA with a version comment and container images by
  digest. Configure only required dependency managers and update classes.
- Default GitHub Actions workflows to `ubuntu-latest`. Use another runner only
  for a concrete project requirement; explain a fixed Ubuntu version in an
  adjacent YAML comment.
- For Renovate, use existing shared presets when adopted by the project, retain
  local exceptions, and establish automerge scope. Verify effective rules and CI
  protections. If `$renovate-maintainer` is available,
  read it before choosing the configuration location or creating the file; follow
  its guidance for managers and package rules. For CI, establish blocking checks.
  Publish only selected image platforms; justify release machinery and dependencies.
- Keep credentials in the project's established secret mechanism. Keep required
  configuration explicit and failures visible.
- Use an existing task runner. Add a justfile only for useful shared commands
  or the selected Docker context inspection target; avoid parallel command layers.

## Verify repository access and activity

For each selected external app or bot, check that its installation and deployed
configuration cover the exact `OWNER/REPO`. For self-hosted Renovate, check the
repository allowlist or discovery filters, including settings managed by Ansible.
If the repository is excluded, limit the fix to that repository. Change the
source configuration and deploy it only as authorized. Report any remaining
configuration or deployment step.

Confirm activity with a run or log for that repository, such as a completed
Renovate scan. Report missing evidence as unverified, even if local validation
passes. For planning or local-only work, list the outstanding external checks.

## Configure selected local hooks

Preserve an existing hook manager. For a new setup, prefer tracked `.githooks/`
and local `core.hooksPath` when native hooks cover the requirement; justify an
extra manager by a real portability or orchestration need.

Provide an explicit installation command, such as `git config --local core.hooksPath
.githooks`, through the chosen project task interface. Put the slow complete
quality gate in pre-push and keep pre-commit fast. Keep hosted CI authoritative
when selected; exclude hook files from images that do not need them.

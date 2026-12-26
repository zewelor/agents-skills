# Verification and Handoff

Apply the checks relevant to the edit together with any domain-specific checks
in the applicable workflow references; do not invent unrelated suites or run live CI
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

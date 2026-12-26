# Keep dependency metadata beside the version

- Prefer built-in managers and suitable maintained presets. Avoid duplicate custom
  extraction for dependencies already detected, including supported Docker image references.
- For missed versions, prefer a shared comment-driven regex manager over separate
  managers tied to individual variable names. Share a manager across declarations
  with compatible syntax; keep distinct formats separate when that is clearer.
- Place `# renovate:` metadata immediately above its version declaration. Capture
  `datasource`, `depName` or `packageName`, and `currentValue`; support optional
  `versioning` and `extractVersion` where the dependency requires them. Preserve
  custom datasource configuration and nonstandard version handling.
- Configure matching file paths and the annotation grammar together. Treat comments
  as inputs to that manager, not as automatic Renovate support. Document supported
  field order and quoting; match the adjacent declaration without consuming unrelated values.
- Use RE2-compatible expressions and account for whole-file matching. Verify exact
  capture and template behavior in the [regex manager documentation](https://docs.renovatebot.com/modules/manager/regex/)
  before extending the grammar.

Use an annotation like this for an otherwise undetected Dockerfile argument;
adapt the manager to the actual file format:

```dockerfile
# renovate: datasource=pypi depName=ansible-core
ARG ANSIBLE_VERSION=2.20.0
```

# Go project decisions

Inspect the selected Go version, module, commands, packages, and verification
workflow. Prefer standard-library facilities and shallow packages until actual
responsibilities justify more structure. Prefer direct SQL when persistence
needs no framework; keep abstractions tied to present consumers and behavior.

For new Go executables, keep code and colocated tests in `cmd/<binary>/`, even
for small single-package CLIs. Preserve established layouts and public library
import paths.

Follow idiomatic names, explicit error wrapping, context propagation for I/O,
graceful cancellation, and ownership of concurrent state. Justify interfaces
through a real boundary or implementation need rather than future possibilities.
Record selected tools with `go get -tool` when supported by the project's Go
version; verify version-sensitive syntax before modifying the toolchain.

When Renovate is selected, use the project's shared Go preset if available;
preserve local exceptions and verify its effective settings. When Go versions
are declared in multiple places, group the Go module, build image, and CI version updates using their actual
Renovate dependency names. Keep CI reading `go.mod` where practical. Configure
the `go` directive to bump alongside the toolchain and record that this raises
the minimum supported Go version. Validate extraction, grouping, and version
replacements for the project's declarations; preserve its automerge policy.

For each Go module, keep `go.mod` and `go.sum` tidy and configure CI to run
`go mod tidy -diff` with the project Go version. When Renovate is selected,
ensure the shared preset or local configuration enables `postUpdateOptions: ["gomodTidy"]` so dependency PRs include tidy changes.
Review the resulting module changes; retain sums that Go still requires.

Require `golangci-lint` from the first implementation slice. Pin a version
compatible with the project's Go toolchain and commit a configuration with the
agreed rules. Reuse an existing baseline where available and agree with the user
on rules that introduce new requirements or risk frequent false positives. Run
the same lint check locally and in CI when CI is in scope. Keep failures blocking.

Use the official release binary for `golangci-lint` as an exception to
`go get -tool`. If CI already uses mise, provision the binary through Aqua.
Otherwise, use the [official lint action](https://github.com/golangci/golangci-lint-action)
after `actions/setup-go` on GitHub Actions. If that job runs a shared lint
recipe, set `install-only: true` and run the recipe once in the same job.

Choose validation for the contracts that exist: command/API behavior, persistence,
failure recovery, and cancellation. Use the race detector for shared-state
concurrency and built-in fuzzing for meaningful input properties when warranted.

## Go skills

Inspect existing project skills and the current catalog:

```text
npx skills add samber/cc-skills-golang --list
```

Start with `golang-code-style`, `golang-error-handling`, and `golang-testing`.
Reuse equivalent project guidance and explain omitted baseline capabilities.
Add candidates for actual project needs, for example `golang-cli` for CLIs,
`golang-context` for cancellation/deadlines, `golang-security` for secrets or
networking, `golang-database` for SQL, and `golang-concurrency` for concurrent work.
Discover other candidates from the catalog rather than treating these examples
as an exhaustive list.

Read shortlisted descriptions and relevant instructions; keep the smallest set
that fits the contract without overlapping guidance or conflicting requirements.
Follow the [shared workflow](automation.md#select-repository-local-skills) for
installation, verification, and recording the selection and its reasons.

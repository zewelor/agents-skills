# Reviewer brief

Give the reviewer the fingerprint, scope, intended behavior, acceptance criteria,
relevant paths and line ranges, and concise commands and results for checks on
that fingerprint. Provide a command to read the pinned diff once. Include the
diff and needed excerpts only if the reviewer cannot access the snapshot and
disclosure is approved. Ask the reviewer to batch initial reads, reuse check
results, and read further or rerun a check only to meet a repository requirement,
test a concrete hypothesis, or close a specific evidence gap.
If the user emphasized a trade-off, turn it into a concrete question for the first
reviewer. For a minimal change, ask which parts of the diff can be removed while
preserving the agreed behavior and guarantees.
Withhold your own findings on its first pass. For packages that change executable
code, operational scripts, CI, or runtime behavior, ask the reviewer which
existing assertion or other evidence would reject a plausible violation of each
changed material outcome. Ask for the smallest relevant probe when coverage is
unclear. Instruct the reviewer to try to break the change against the real entry
point and prove each locally reproducible behavioral finding with a non-interactive
run outside the repository (exact command,
observed output, and output the intent requires), focusing on realistic inputs,
operational states, and documented contracts rather than contrived extreme inputs
outside the tool's domain, omitting unverified speculation
and keeping style-only notes out of blocking findings. When a runtime, CI, or
deployment surface cannot be executed locally (such as GitHub Actions trigger or
permission semantics or remote APIs), instruct the reviewer to rely on static and
documented-contract evidence, record the coverage limit, and avoid synthetic
reproductions that do not exercise the real trust or runtime boundary. For
documentation-only or formatting packages, ask for syntax, link, and contract checks
instead of runtime reproductions. Ask which material acceptance criteria they
assessed and what limited their coverage.

# Review focus and findings

For a prepared package, use the staged diff and read relevant dependencies
from the same index tree. For either mode, give any reviewer the exact
target and a way to read it. Ask them to identify what they reviewed.

Focus the existing review on the most consequential plausible failure.
When a change crosses a boundary, trace the affected caller through failure
and recovery. Give the reviewer the specific invariant at risk. Keep a
local change scoped to its direct effects.

- Check value against operational and maintenance costs. Look for simpler
  alternatives, redundant helpers, fallbacks, duplicate conditions or mixed
  refactors.
- Trace applicable normal, empty, stale, first-run, retry and failure cases.
  Check defaults, interfaces, ordering, idempotence, upgrades and callers
  or inventory. Check whether tests and probes exercise the changed behavior.
- Assess operational and security risks where changes can reboot, lock out,
  expose data, alter network access, send content externally or affect production.
- For changes to Go behavior, apply the [Go checks](#go-checks) that match
  the affected paths. Include them in any independent review brief.

## Go checks

- Follow errors through callers, including cleanup and partial success.
  Check resource ownership and release on early return, retry and cancellation.
- For concurrent work, trace who cancels and joins each goroutine, who closes
  each channel and how blocked operations exit. Check lock order across
  deferred calls, callbacks and blocking I/O.
- For shared state, exercise the affected path with a focused `go test -race`
  where supported. Report coverage limits. Check shutdown and deadlocks
  separately. Prefer explicit synchronization to sleeps in tests.

## Report findings

Anchor each finding to a changed line or a direct consequence of the diff.
Check conventions against nearby code and callers before objecting. Preserve
necessary boundary checks and test doubles that isolate external systems.
Omit mechanical lint, duplicate feedback and purely cosmetic preferences.

```text
**[BLOCKER|SHOULD-FIX|NIT]** path:line — short description

Issue: concrete behavior or risk, including the triggering condition.
Evidence: code, command output, test, or documented contract supporting it.
Suggestion: smallest reasonable correction or follow-up.
Confidence: high|medium|low.
```

Use `BLOCKER` only for correctness, safety, data-loss, security, or deployment issues
that should stop the package. Use `SHOULD-FIX` for material bugs or design problems.
Use `NIT` for optional clarifications that prevent a concrete misunderstanding.
Report “no findings in the reviewed scope” rather than declaring the package
universally approved.

Separate observations from decisions. Report unresolved decisions in the
findings and leave product, architecture, and risk acceptance decisions to the
user. If a disputed contract determines whether the package is correct, flag it
as a `BLOCKER` and ask which contract to implement.

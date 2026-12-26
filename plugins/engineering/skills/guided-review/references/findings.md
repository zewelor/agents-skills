# Review focus and findings

For a prepared package, use the staged diff and read relevant dependencies
from the same index tree. For either mode, give any reviewer the exact
target and a way to read it. Ask them to identify what they reviewed.

- Check value against operational and maintenance costs. Look for simpler
  alternatives, redundant helpers, fallbacks, duplicate conditions or mixed
  refactors.
- Trace applicable normal, empty, stale, first-run, retry and failure cases.
  Check defaults, interfaces, ordering, idempotence, upgrades and callers
  or inventory. Check whether tests and probes exercise the changed behavior.
- Assess operational and security risks where changes can reboot, lock out,
  expose data, alter network access, send content externally or affect production.

```text
**[BLOCKER|SHOULD-FIX|NIT]** path:line — short description

Issue: concrete behavior or risk, including the triggering condition.
Evidence: code, command output, test, or documented contract supporting it.
Suggestion: smallest reasonable correction or follow-up.
Confidence: high|medium|low.
```

Use `BLOCKER` only for correctness, safety, data-loss, security, or deployment issues
that should stop the package. Use `SHOULD-FIX` for material bugs or design problems.
Use `NIT` for optional clarity or style improvements. Report “no findings in the
reviewed scope” rather than declaring the package universally approved.

Separate observations from decisions. Report unresolved decisions in the
findings and leave product, architecture, and risk acceptance decisions to the
user. If a disputed contract determines whether the package is correct, flag it
as a `BLOCKER` and ask which contract to implement.

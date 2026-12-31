---
name: software-engineering
description: Simplify code changes and audit regression tests. Use when explicitly invoked as $software-engineering, especially for new abstractions or settings and changes to state models, recovery paths, or shared contracts.
---

# Software Engineering

Work within the user's scope and existing project conventions. Perform commits,
pushes, and other delivery actions only within the user's authorization.

## Keep the change focused

- Implement the smallest complete change that satisfies current requirements.
  Tie each new abstraction, configuration option, dependency, or compatibility
  path to a current need. Keep small local behavior together until separation
  clarifies an actual responsibility.
- Reuse existing validation, calculations, and metadata as sources of truth;
  derive dependent representations rather than maintaining parallel copies.
  Share equivalent behavior where it improves clarity; preserve distinct contracts.
- Establish the domain terms and data representation before writing the logic.
  Use types and structures to rule out invalid states where practical.
- When a new requirement multiplies special cases, reconsider the domain model
  and choose a simpler representation within the agreed scope.

## Make state and failures explicit

- Parse and validate external data once at its entry boundary. Keep business
  decisions separate from I/O so they can be checked independently.
- Give independent operations separate mutable state before adding locks.
  When sharing is necessary, define and enforce write ownership; prefer a
  single writer where the model permits it.
- Make operations safe to repeat after partial failure where retries or
  idempotency are part of the contract.
- On invalid state or unexpected errors, stop the affected operation and report
  the error unless the contract defines recovery. Preserve required fallbacks
  and other recovery with explicit triggers and outcomes. Never silently turn
  failed work or missing required data into an empty or default success result.

## Implement and verify

- Work in small, verifiable slices.
- For bugs, reproduce the failure and fix its cause; avoid guards that only
  conceal it.
- Before implementing a fix that relies on a non-obvious assumption,
  state the assumption and try to disprove it with a small example.
  Pair that example with a nearby case that already works. Where practical,
  derive the expected results independently of the proposed logic.
- When successive fixes based on the same assumption fail, state that assumption
  and check it against evidence before attempting another patch.
- For behavior changes needing new coverage, write a test, run it against the
  unchanged code, and confirm failure for the expected reason before implementing
  the change. Apply the smallest fix that passes it. If a meaningful test is
  impractical, report the gap instead of adding a misleading test.
- For refactoring, establish the behavior to preserve and verify it afterward.
  Test observable contracts and realistic failures, not implementation details.
- For flows whose result is not established by focused tests, run representative
  inputs through the actual user path and inspect the relevant outputs within
  the authorized validation scope.
- Use complexity, duplication, coverage, or mutation analysis when it addresses
  a concrete risk. Review findings in context; do not optimize a score or add a
  tool merely to satisfy a universal threshold.
- Enforce coding standards with the project's linter wherever a reliable check
  is available. When a change exposes a pattern that lint could reliably catch,
  check the current configuration and propose an existing rule if the pattern is
  uncovered. Propose a custom rule if no existing rule fits and the pattern
  warrants automated enforcement.
- Before enabling a rule that introduces a new standard or risks frequent false
  positives, agree on it with the user. Show a violation it would catch and a
  valid case it should allow. Verify approved rules against both kinds of code.
- Finish with a simplification pass over the changed area; remove unnecessary
  machinery introduced by the change while retaining required behavior and recovery.
- When working under `$own-it`, use its review routing for the automatic
  specialist reviews below.
- On the stable diff, run `$quality-review simplicity` when the change adds a
  configuration source, changes configuration precedence, or introduces another
  substantial mechanism such as an abstraction or state model.
  Before requesting an automatic tests review, run an existing focused check
  if it can settle the open coverage question.
  Run an automatic `$quality-review tests` only for an unresolved regression
  question named in the brief or when removing tests for suspected overlap.
  Fix a confirmed gap with a clear remedy in the current review. Once a
  focused check shows that the amended test rejects the regression, treat
  that question as resolved. Honor explicit review requests. When both
  reviews apply, request both in one `$quality-review` invocation.
- Resolve supported findings within scope and verify fixes with focused checks.
- Report the result, checks performed, and gaps.
  State what was actually exercised; leave wider runtime claims unverified.

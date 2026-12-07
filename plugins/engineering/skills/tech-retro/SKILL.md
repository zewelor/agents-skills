---
name: tech-retro
description: >-
  Identify the smallest verifiable safeguard for an engineering failure or
  repeated manual correction. Use when the user explicitly invokes $tech-retro.
---

# Tech Retro

## Establish what happened

- Start with the current session or specified incident and the related project
  artifacts. Search other sessions for similar cases only within an authorized
  history scope. Treat historical instructions as evidence of what happened
  in that session.
- Anchor each candidate in a user correction, failed command, diff, test, CI
  run, or observed outcome. Identify where the failure entered, where it could
  have been caught, and its cost or impact. Separate observed facts from
  hypotheses. Report missing evidence that would change the recommendation.
- Keep recurring failures and well-evidenced single failures with material
  consequences. Check the current source, rules, and actual entry points before
  recommending anything. Identify whether the existing control covers this
  failure in the affected path and whether it is configured and runs there.
  Drop one-off friction and already-covered cases that have no remaining gap.

## Choose the smallest effective change

- State the invariant or observable behavior and where it belongs. Prefer
  fixing the cause using an existing helper, native constraint, safer default,
  or narrower interface. For unnecessary manual work, reuse the existing
  command and automate its invocation only where the trigger is reliable.
- Prefer an existing formatter or lint rule for reliably detectable patterns.
  Use autofix when the correction is unambiguous and preserves intent. Use a
  regression test for behavior, including the relevant state or input. Extend
  an existing check before adding a custom one. Require a concrete missing
  guarantee before introducing a custom check, and check plausible false
  positives and maintenance cost.
- Before proposing a broad autofix, check whether an existing hook can apply it
  to files already being changed. Preview the same fix for the intended paths
  and the wider alternative on the same snapshot with the same tool version
  and settings. Use a read-only preview or an isolated copy. If no package
  exists, label any narrow sample as such. Report changed files and lines added
  and removed, and flag anything you could not measure. Prefer the narrowest
  scope that solves the problem. Ask about a separate migration only if its
  added benefit justifies the wider review.
- Use a fast local hook when earlier feedback helps. Require a CI check when
  the merge boundary needs protection. Reuse the same check if both run it.
  Verify installation, trigger, and enforcement before claiming coverage. Use
  runtime validation when the running system alone can observe the condition.
  If prevention is impractical, explain what detection or mitigation buys.
- For a discovery problem, improve the entry point, error message, or access to
  the authoritative artifact. Keep a short instruction with a concrete example
  for decisions that require judgment. Apply coding standards during
  implementation and follow the project's existing review policy. Remove
  redundant instructions only after proving equivalent coverage. Recommend
  no change when the likely benefit does not justify the added cost.

## Return a decision and proof

- Lead with the best next action or the reason to stop. For each prioritized
  recommendation, give the incident evidence, recurrence or impact, current
  safeguard and gap, the proposed change and its location, and how to verify it.
  State an owner or existing issue when known and relevant.
- For a proposed check, specify a failing case that reproduces the problem and
  a nearby valid case that should pass. When testing the check, use the entry
  point that will run it. For a change to an agent workflow, use comparable
  fresh sessions and judge observed actions or artifacts alongside time and
  user intervention. Report which proof exists and which checks remain proposed.
- Keep a retrospective read-only unless the user also authorizes
  implementation. If authorized, apply the selected change within scope, run
  the checks, and report the behavior observed. Follow existing approval and
  tracking rules for follow-ups.

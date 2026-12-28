---
name: adversarial-review
description: Challenge a change or design with an independent reviewer and verify material failure claims, or draft the review prompt on request. Use when the user explicitly invokes $adversarial-review or when $guided-review delegates an independent pass.
---

# Adversarial Review

Review and report. Keep source files, staged contents, refs, and live systems unchanged.
Put any probes or fixtures in an isolated temporary workspace.

## Establish the target and intent

1. Honor the supplied scope and focus. If no target is supplied, use the current
   agreed review target, then a nonempty index, then the relevant branch and
   working changes relative to the merge base with an established base branch.
   Include relevant untracked files only in a worktree review. Record the exact
   target and exclusions. For a plan, identify the version or supplied text.
2. State in your own words what the change must achieve and why. Identify the
   contracts and constraints that define failure. Use the request, change
   rationale, and repository context. Ask one focused question only if the
   target, baseline, or intended behavior still materially changes the review.
3. Pin the review to the selected state. For staged work, use the base commit
   (or unborn state) and full index tree as the fingerprint. Read all relevant
   code, including unchanged dependencies, from that tree. Use the same tree
   for the independent reviewer's code context. Use an isolated index snapshot for
   checks affected by unstaged changes. For PRs and ranges, identify the
   reviewed revisions.
   Recheck the target before reporting and tie the evidence to the reviewed state.

## Prepare the reviewer brief

Include the pinned target and how to inspect it, intent, contracts, constraints,
scope and exclusions, user-supplied focus, and relevant check results within the
approved disclosure scope. On the first pass, withhold your conclusions and
other reviewers' findings. Ask what plausible input, state, or sequence would
violate the change's contract. Prioritize material regressions, missing
prerequisites, and failure paths. For each candidate request the trigger,
location, consequence, reproduction command, and observed versus expected
result, or the specific check still needed. For plans, ask for a small prototype
or a probe of current behavior where feasible. Accept an empty findings list
with coverage limits. For a recheck, give the reviewer the specific fixes and
their affected behavior to verify.
For staged work, specify the comparison from the pinned base to the recorded
index tree and how to inspect surrounding code from that tree.

Include applicable checks in code briefs and prompts. Reuse matching results.

- Trace the highest-impact plausible failure through callers and recovery.
  Check local precedent before challenging a pattern. Preserve necessary
  boundary checks and test doubles that isolate external systems.
- For fixes and behavior changes, verify each new or changed regression case
  passes on the candidate and fails as intended in an isolated copy without
  the fix. Bound waits for hangs. Exclude pure refactors, preventive tests
  and unchanged behavior. For APIs absent on the base, verify the candidate
  contract and explain the exception.
- For Go, trace errors and cleanup on cancellation and retry. Check goroutine
  shutdown, channel ownership and lock order across callbacks and blocking I/O.
  Use focused `go test -race` for uncovered shared state where supported.

## Return the prompt

With the explicit `prompt` argument, pin the target and return one standalone
brief for an independent reviewer in a fresh session. Read only the context
needed to write the brief. Include check results only from existing evidence
for that target. Give the reviewer the applicable [verification and reporting
steps](#verify-and-report) as instructions,
including read-only review, isolated probes, and evidence tied to the pinned
target. Identify any snapshot, plan text, or access the recipient needs to
review that exact target. Apply any additional focus or limits the user gives.
If the user names an external recipient, honor the disclosure limits below
and identify any context that requires approval before sharing.

Return the prompt and stop before dispatching a reviewer or running review checks.

## Dispatch an independent reviewer

Use the host's default subagent unless the user selects another reviewer.
Start the first pass in a new session with only the prepared brief.
For example, set `fork_turns` to `"none"` when spawning a reviewer
in Codex. Honor any specified model the host supports. Add a second reviewer
only on explicit request for distinct coverage. For a `$guided-review` prepared
package, use its selected reviewer for the scheduled pass. Ask which fingerprint
they read, which material criteria they assessed, and what remains uncertain.

Before using an external reviewer, confirm what may be shared unless the user
already authorized that transfer. Ask before dispatch if a reviewer cannot
honor the approved limits. If the selected reviewer has a dedicated skill,
follow its dispatch and collection instructions within the approved scope. If
the user selects AGY, use `$agy` for this handoff.

Give each reviewer the prepared brief. Instruct them to leave the repository
and live systems unchanged, run probes only in an isolated temporary workspace,
and return findings only to you. For a code change, ask the reviewer to
load and follow `$review-agent` if available in their session and within the
approved scope. Give the brief's pinned target and scope precedence over the
skill's default comparison. If the skill cannot be used, have the same reviewer
proceed from the brief. Ask the reviewer to report whether they used the skill.

Report a missing review or unavailable model and ask before substituting
another reviewer.

## Verify and report

- Complete missing regression checks in isolation. Report blocked checks as
  unverified. Limit findings to the plan or the diff and its direct effects.
  Omit cosmetic preferences and mechanical lint.
- Independently rerun each material candidate on the pinned target. Use the
  smallest safe check that shows the actual and expected behavior. For a claimed
  regression, compare with the base when needed to attribute it to the change.
  Use the normal entry point and relevant runtime configuration when the claim
  depends on them. For a new enforcement rule, check both a violation and a
  nearby allowed case. Reject failures caused by setup or by a different
  snapshot. Merge findings that share a root cause.
- Run focused checks before broader suites. Run broader checks on the same
  candidate when the review requires them or focused checks leave integration
  behavior unverified.
- Save each verification command, its combined output, and its exit status in
  the temporary workspace alongside the snapshot fingerprint. Use those files
  to recover evidence after a tool session resets. Share only relevant excerpts
  within the approved disclosure scope.
- Report verified findings by impact. Include the trigger, consequence, location,
  command, and relevant output. List material source-backed concerns whose checks
  could not run under verification limits, with the missing proof. Say “no
  verified findings” when appropriate and record which reviews and checks ran.
- If the target changed, refresh the affected review and checks before making
  claims about the current target. For a requested recheck of known fixes, reuse
  the original reviewer when available and review those fixes and their effects.
  Start a new broad pass only on request or for a materially different target.

## Example invocations

- `$adversarial-review staged, use AGY`
- `$adversarial-review prompt staged, focus on retries and shutdown`
- `$adversarial-review recheck the two fixes in the staged package`

---
name: own-it
description: Own an engineering task from intent to verified delivery. Use when the user explicitly invokes $own-it for implementation, infrastructure work, or diagnosis.
---

# Own It

## Establish what matters

Read the request, prior decisions, relevant repository instructions and the
referenced issue or project contract. State in your own words what the user
needs and which priority should decide a trade-off. Look for project-specific
choices about simplicity, dependencies and reuse. Treat an inference as a
working assumption until evidence supports it as project policy.

Use the approach in `$goal-design` to identify the observable outcome, the
evidence for each acceptance criterion, and the agreed delivery endpoint.
Reuse criteria already supplied. Establish a baseline when claiming a fix or
improvement. Resolve discoverable facts yourself. Honor a request for full `$grilling`.
Otherwise, scope grilling to the unresolved material choice and its dependent
decisions. If the skill is unavailable, ask the relevant questions yourself
with a recommendation. Confirm the shared understanding after grilling.
For a missing permission alone, ask directly. With clear criteria and
authority, proceed.

## Carry the work through

Choose reversible implementation details yourself. Use `$software-engineering`
for substantive code changes and the domain skills relevant to the task.
Implement the smallest complete behavior. Require a present caller, supported
input, documented guarantee or demonstrated failure to justify compatibility
paths, fallback logic, dependencies or extra tests. Apply the same standard to
review suggestions. Preserve guarantees the project already makes.

Take the next authorized step while any criterion is open. Run the actual user
path when its result determines acceptance. Follow authorized CI or rollout
through to its outcome, diagnose failures, and retry after correcting their
cause. While one step is blocked, finish independent work. Ask for a decision
when proceeding would change the agreed outcome, scope or accepted risk, or
requires missing authority. Defer nonblocking questions that still matter to
the user until handback.

When fixes repeatedly fail on the same assumption, or exceptions accumulate
to sustain it, pause patching. Restate the intent and criteria alongside the
new facts, failed attempts and evidence worth keeping. Check the suspect
assumption and reconsider the simplest viable design. Consult a fresh
architect for a consequential design choice, giving them the constraints and
observations to reason from. Take a supported new approach within scope.

## Review and accept the result

For a material Git change, run `$guided-review rounds 5` on the intended
package unless the user specifies another review scope or limit. Count a fix
for a user-visible defect as material even when it takes one line. Keep the
main agent responsible for integration and fixes. Let the independent reviewer
assess the exact change against the same criteria, including omitted behavior
and work outside scope.

Follow the selected review's staging, repair, early-stop, final recheck and
approval rules. Add another check or review round only if its result could
change the acceptance decision or resolve a concrete risk. Reuse valid
evidence. Carry the remaining round budget through a redesign. For
read-only diagnosis, verify the conclusion against the original question
and identify the smallest missing observation if inconclusive.

Run `$quality-review` on the final implementation or test change after any
guided-review fixes, even when staged-package review is skipped. Honor
explicit review limits. Resolve supported findings within scope and recheck
affected reviews and tests on the amended change. Defer the guided-review
`READY` summary and commit approval request until required reviews and checks
cover the final package.

Make your own final assessment of the whole assignment. A package verdict
covers that package. Continue to the agreed endpoint within the user's
authorization. Match each material criterion to observed evidence from the
required environment and final version. If proof is missing, identify what
you tried, what remains open and what would unblock it. Respect commit,
publication and deployment approval gates.

When review applies, report the selected package's verdict for the reviewed
revision. Report HOLD if package preparation or required review is incomplete,
or a package blocker remains. Report delivery blockers after a READY verdict
in the status of the overall assignment.
Report the result, evidence, and consequential decisions or open questions.
If a durable project rule emerged, propose its wording and location. Write it
to the appropriate AGENTS.md only when authorized to maintain that guidance.

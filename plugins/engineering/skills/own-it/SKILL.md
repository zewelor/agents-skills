---
name: own-it
description: Own an engineering task from intent to verified delivery. Use when the user explicitly invokes $own-it for implementation, infrastructure work, or diagnosis.
---

# Own It

For a delegated part of a combined change, apply this workflow within the
assigned scope. When the coordinator owns review, verify your part, report
checks and open questions, and address assigned findings. Leave staging,
specialist and package reviews, integration and final acceptance to the
coordinator.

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

Apply the specialist triggers in `$software-engineering` to the stable diff.
When an automatic specialist question can be answered by the planned
`$guided-review` reviewer on the validated staged package, include the concrete
simplicity or regression-coverage question in the existing reviewer brief
alongside the package acceptance criteria. Require an answer on that snapshot
before reporting `READY`.

Run a separate specialist review for explicit requests, distinct consequential
questions, and applicable triggers without a package review. Request only the
applicable `$quality-review` scope, or both scopes in one invocation when both
apply. Reuse evidence for the same question and diff. Finish any required
separate review and verify its fixes before starting or resuming `$guided-review`.

For a material Git change (behavior, logic, contracts, infrastructure rules, or
a user-visible defect fix), run `$guided-review rounds 2` on the intended
package unless the user specifies another review scope or limit. Skip
independent package review only for mechanical edits whose local checks show
that behavior and operational contracts are unchanged, unless the user requests
review. Keep the main agent responsible for integration and fixes. Let the
single independent reviewer assess the exact change against the same criteria,
including omitted behavior, work outside scope, and unnecessary complexity.

Follow the selected review's staging, repair, early-stop, final recheck and
approval rules. Add another check or review round only if its result could
change the acceptance decision or resolve a concrete risk under realistic
inputs. Reuse valid evidence. Carry the remaining round budget through a
redesign. For read-only diagnosis, verify the conclusion against the original
question and identify the smallest missing observation if inconclusive.

Resolve supported guided-review findings within scope and verify the fixes
with focused checks. After each round, carry forward unanswered specialist
questions and apply the triggers to affected changes. Include each open or
invalidated question the package reviewer can answer in the next round or
focused recheck with that same reviewer on the validated staged package.
Apply the separate-review rules above for other required questions. Report
`HOLD` if a required answer is missing and a permitted review cannot run.
Defer `READY` and commit approval until required reviews and checks cover the
final package.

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

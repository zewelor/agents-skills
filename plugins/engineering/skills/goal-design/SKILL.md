---
name: goal-design
description: Define success for a project and its subsystems, or draft and review a verifiable task goal, acceptance criteria or Definition of Done. Use for project metrics, competing team goals or unclear completion criteria. Keep small, straightforward tasks as ordinary requests.
---

# Goal Design

Turn the user's intent into a concise, verifiable outcome. Preserve the task's
scope and leave room to choose the approach as evidence develops.

## Ground the goal

- Read the relevant instructions and available artifacts before defining success.
  Reuse established requirements, decisions, and authorization.
- Identify the result the user needs and the decision it enables. Separate
  competing outcomes into distinct goals; keep correctness and preservation
  requirements as constraints on the main outcome.
- Ask only for missing information that materially changes the goal. Label
  unresolved assumptions instead of inventing requirements or numerical targets.
- Keep a small, straightforward task as an ordinary request.

## Connect project and subsystem goals

For a project or subsystem goal, start with the user's end-to-end outcome.
Use the project's documented decision principle (North Star) to resolve
trade-offs. If a missing principle would change recurring decisions,
propose clarifying it with `$north-star`.

- Define success for a concrete population and period or a repeatable
  sample. Name the source, baseline, comparison and what must stay true.
  For rates, define the numerator, denominator and treatment of missing data.
  If evidence is missing, give the first feasible measurement.
- For each relevant subsystem, link its signal to the outcome it supports.
  Show one way that signal could improve while users fare worse. State
  which evidence decides whether to proceed, investigate or stop.
- Give a reusable decision rule. Keep supporting measures distinct from
  release requirements. Apply only the agreed criteria to the task.
- When authorized to save a goal, reuse the project record and point to
  the check. If no record exists, propose a location in project guidance.
  For a separate record, check that project guidance links to it. Add a
  missing link if authorized to edit that guidance. Otherwise suggest the
  link in the reply. Keep current verdicts and unapproved proposals in the
  reply unless asked to record them. A goal alone does not authorize implementation.

## Define the goal and Definition of Done

Specify only the details needed to make the outcome auditable:

- **Outcome:** State what must be true when the work is complete.
- **Definition of Done.** State the acceptance criteria and applicable delivery
  requirements. For each, name the evidence and what counts as a pass. Use a
  numerical threshold when the task or available evidence justifies one.
  Otherwise specify the observable result. Establish a baseline when claiming
  improvement.
- **Constraints and scope:** Define allowed inputs and changes, required
  guarantees, and the limits of existing authorization.
- **Continuation:** Describe how new evidence should guide the next useful step;
  avoid prescribing a fixed sequence, tool, or technique unless required.
- **Stopping:** Distinguish verified completion from unavailable evidence,
  exhausted permitted approaches, and a resource limit. Preserve any user-set
  budget; propose a limit only when its absence creates a material problem.

For research or diagnosis, allow a supported negative or unresolved conclusion
when appropriate. Require the evidence, its limits, and the smallest missing
observation. Do not require a positive finding or claim certainty from absence.

## Challenge the draft

- Challenge requirements you inferred. Consider what the simplest existing
  workflow would cost the user. Keep additional guarantees only when justified
  by a stated need, an existing contract, or an observed failure. When exploring
  alternatives, revisit the assumptions they share.
- Identify plausible ways an agent could satisfy the wording while missing the
  user's need: weaken a check, optimize a proxy, ignore relevant inputs, replace
  observation with inference, or produce an artifact without verifying it.
- Tighten the relevant criteria without adding a universal checklist. Distinguish
  available evidence from assumed results and prevent silent weakening of the
  agreed success condition.
- Keep discovery and verification separable. Use independent review when the
  uncertainty or consequences justify it and delegation is available; do not
  require a fixed agent count or orchestration system.
- For analysis of variants of a known failure, describe the failure class and
  relevant conditions without prescribing the exact location or expected answer.

## Deliver the goal

Return the requested goal, acceptance criteria, or Definition of Done in the
user's language. Include any material assumptions or unresolved choices. Reuse
existing project documents for plans or status records.

Use this compact shape when helpful.

> Achieve <outcome>, verified by <evidence>, while preserving <constraints>.
> Work within <scope>. Choose subsequent steps from the observed results.
> If verification is blocked or permitted approaches are exhausted, report
> <evidence gathered, limitations, and the next required input>.

Treat drafting or reviewing a goal as preparation. Create a tracked goal only
on explicit request. Check for an active goal in the intended scope before
creating one. Reuse it if it matches. If it conflicts with the request, ask how
to proceed before changing it or creating another. Continue within any execution
scope already authorized.

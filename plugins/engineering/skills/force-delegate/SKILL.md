---
name: force-delegate
description: Delegate a task to native subagents or named Herdr Spaces with a clear owner and stopping point. Use when invoked as $force-delegate or explicitly requested by name.
---

# Force Delegate

Use the supplied task or, if omitted, the active task. Ask what to accomplish
if neither is clear. Infer the outcome from the request and conversation.
Reuse agreed criteria and ask only about material gaps. Keep this mode for
the same task and follow-ups until completion or a user-requested mode change.

In both modes, require tests and a separate reviewer for implementation.
A request for one implementer still requires independent review. If the user
forbids another agent, report the review blocker. By default leave verified
changes uncommitted for user review. Do not ask the user to choose a stopping point.

Commit, push or open a PR only as requested in the task or a follow-up.
For a local commit, stop before pushing. For a green PR, commit, push,
open the PR and fix failing checks until CI passes. Do not merge or deploy
as part of that request. Include the stopping point and permissions in
each brief. When `$guided-review` applies, relay the review, validation,
staged fingerprint and verdict to the user. Wait for fresh commit approval
after `READY` and recheck the package before committing.

## Choose where agents run

For a Herdr diff view alone, open it and stop without questions or dispatch.

Honor the user's choice of native subagents or named Herdr spaces. If both are
available and the choice matters for this task, ask once before dispatching.
Use Codex's structured question tool (`request_user_input` or
`request_user_input_async`) when available, or ask in chat. Offer native
subagents and named Herdr spaces in the user's language. Recommend named
spaces first when the current session is inside Herdr (for example,
`HERDR_PANE_ID` or `HC_TERMINAL_ID` is set), and native subagents first
elsewhere. Wait for the answer and reuse the choice for follow-ups. For routine
delegation where the choice does not matter, use native subagents if
available. If only one mode is available and the user gave no preference, use
that mode. Ask before switching away from a requested mode that is unavailable.

## Assign ownership

In both modes, let each delegate lead a complete implementation, infrastructure
task or diagnosis by default. Honor explicit coordinator leadership or narrower
assignments. Do not ask who leads or whether to use `$own-it`.

Start each independent lead's brief with `$own-it`. Have the lead resolve
routine decisions, verify the outcome, delegate required independent review,
fix findings and continue to the authorized endpoint. Ask for evidence of
checks and review, and escalate only unresolved decisions, missing authority
or concrete blockers. Keep existing approval gates.

For parts of one integrated change, coordinator-led work, research, lookups
and reviewers, give focused briefs without `$own-it`. Keep one review owner
per change. Have the coordinator arrange review of the combined change for
split or coordinator-led work. Reuse a lead's completed review.

If a lead lacks the skill or cannot launch a required reviewer, have it
finish available work and report the gap. Supply the missing instructions
or arrange the outstanding review centrally before acceptance.

For Herdr, follow [Space setup and handoff](references/herdr.md) before
launch, follow-ups and reporting. For Herdr 2, also read [cleanup](references/herdr-cleanup.md)
before launch to record ownership and again before removal. Keep cleanup
with the coordinator. Stop monitoring or contacting a Space on user takeover.

## Delegate execution

Send substantive execution to at least one actual delegate in the chosen mode,
including the assignment's focused verification. Treat delegation as required.
Use one delegate for tightly coupled or sequential work. Do not fall back to
doing the assignment yourself because parallelism is unavailable or handoff is
less convenient. For native delegation and coordinator-led Spaces, keep overall scope,
communication, integration, final diff inspection, decisive
validation and acceptance with the main agent.

Orient only enough to define the first useful assignment; delegate discovery
when it is itself substantial. Work reserved to the main agent by applicable
permission or ownership rules stays with the main agent. If delegation fails
or is not permitted, report the obstacle and ask whether to proceed directly.
Await that answer before taking over the delegated assignment. If the user
chooses direct execution, end this mode for the task and report that switch;
do not claim delegation happened.

## Reuse the configured team

Choose the role from the assignment: `worker` for implementation and focused
tests, `explorer` for codebase discovery, `researcher` for external research,
and `default` for other work. Use the configured model and reasoning settings
and honor the user's overrides. State the chosen team, known settings,
assignment boundaries, and acceptance checks once. Reuse earlier choices;
do not ask the user to choose a role when the assignment already determines it.
Handle actual dispatch failures as described above; do not add a preliminary
availability inventory.

Use the host's default subagent unless the user selects another reviewer.
Preserve the lead's review requirements when the coordinator takes over.
Run extra reviews only when requested or required by the applicable workflow.
Before sending work to any external reviewer,
confirm the exact data scope unless the user already authorized that transfer.
If a selected reviewer has a dedicated skill, follow its dispatch and
collection instructions within the approved scope. If a reviewer is unavailable,
report it and ask before substituting unless a fallback is already authorized.
Do not start a review round for research-only or formatting-only work unless
the user requests it or a concrete risk warrants it.

## Dispatch, collect, and accept

Give each delegate a compact assignment: goal, owned files or read-only scope,
relevant context, user constraints and authorizations, acceptance criteria,
required evidence, and stop condition. Prefer a new session with only that
assignment. Keep one writer per ownership area and use only useful
parallelism within available capacity. Respect existing permissions. For native
delegation and coordinator-led Spaces, reserve commits, pushes, deployments and
final integration for the main agent.

Collect each result before making dependent claims. While waiting, do only
independent work; do not repeat the delegated investigation. Assess the actual
artifacts and consequential choices against the assignment, inspect relevant
diffs, and perform the decisive checks. Fix small integration defects directly;
send substantive gaps back as focused follow-ups. Do not rerun every worker
check without a new failure, change, or unresolved concern.

For implementation, follow [independent review and acceptance](references/review.md)
before reviewer dispatch, acceptance or commit. Only the review owner may
dispatch the reviewer. Require `$guided-review rounds 2` for material Git changes under
`$own-it`, including handoffs. Honor explicit limits and early stops.
Withhold acceptance if required review is incomplete.

Before reporting completion, confirm that at least one actual delegate returned
a relevant result, inspect the final diff or artifact, and check acceptance evidence.
Report delegate identities and outcomes, whether each lead applied `$own-it`,
reviews actually run, decisive checks and remaining gaps.
Never report dispatch alone as completion or count an unperformed review.

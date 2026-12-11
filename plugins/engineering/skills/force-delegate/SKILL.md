---
name: force-delegate
description: Coordinate an explicitly requested task through native subagents or named Herdr spaces while the main agent supervises, integrates, and validates the result. Use when invoked as $force-delegate or explicitly requested by name.
---

# Force Delegate

Apply this mode to the supplied task, or the active task when no argument is
given. If neither identifies a task, ask what to accomplish. Infer the expected
result and completion criteria from the request and conversation. Ask for a
definition of done only when material acceptance criteria remain unclear;
reuse criteria already agreed. Keep this mode active through follow-ups for
the same task until those criteria are met or the user changes the mode.
Do not extend it to unrelated tasks in the session.

## Choose where agents run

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

For named spaces, follow the installed Herdr skills. Give each agent its brief
in the named space. Verify the PR revision and base for read-only review, and
use an isolated checkout on the intended base for implementation. If the user
only requests a diff view in a named space, open that view without dispatching
an agent.

## Delegate execution

Send substantive execution to at least one actual delegate in the chosen mode,
including the assignment's focused verification. Treat delegation as required.
Use one delegate for tightly coupled or sequential work. Do not fall back to
doing the assignment yourself because parallelism is unavailable or handoff is
less convenient. The main agent owns framing, scope, decisions, communication,
integration, final diff inspection, decisive validation, and acceptance.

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

For implementation, plan the existing `reviewer` as the default independent
reviewer unless the user overrides that choice. Run an additional review only
when the user requests it. Before sending work to any external reviewer,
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
parallelism within available capacity. Delegation does not expand permissions;
commits, pushes, deployments, and final integration remain with the main agent.

Collect each result before making dependent claims. While waiting, do only
independent work; do not repeat the delegated investigation. Assess the actual
artifacts and consequential choices against the assignment, inspect relevant
diffs, and perform the decisive checks. Fix small integration defects directly;
send substantive gaps back as focused follow-ups. Do not rerun every worker
check without a new failure, change, or unresolved concern.

For implementation, start the selected independent reviewer in a new session
with only a brief containing the stable combined result and requirements. Keep
the implementer's conclusions out of the brief. For example, set `fork_turns` to
`"none"` when spawning a reviewer in Codex.
Run any user-selected extra review independently as well; that explicit choice
permits an additional reviewer beyond the usual one broad review. Resolve
actionable findings and verify their fixes with focused checks or a focused
follow-up to the same reviewer. Preserve any stronger required review evidence
from applicable repository instructions.

Before reporting completion, confirm that at least one actual delegate returned
a relevant result, inspect the final diff or artifact, and check acceptance evidence.
Report delegate identities and outcomes, which reviews actually ran, decisive
validation, and remaining blockers or unperformed checks. Dispatch alone is not
completion; a missing selected review remains unperformed.

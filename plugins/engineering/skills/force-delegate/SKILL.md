---
name: force-delegate
description: Delegate a task to native subagents or named Herdr Spaces with a clear owner and stopping point. Use when invoked as $force-delegate or explicitly requested by name.
---

# Force Delegate

Apply this mode to the supplied task, or the active task when no argument is
given. If neither identifies a task, ask what to accomplish. Infer the expected
result and completion criteria from the request and conversation. Ask for a
definition of done only when material acceptance criteria remain unclear;
reuse criteria already agreed. Keep this mode active through follow-ups for
the same task until those criteria are met or the user changes the mode.
Do not extend it to unrelated tasks in the session.

In both modes, require tests and a separate reviewer for implementation.
A request for one implementer still requires independent review. If the user
forbids another agent, report the review blocker. Leave verified changes uncommitted for the user to review
by default. Do not ask the user to choose a stopping point.

Commit, push or open a PR only as requested in the task or a follow-up.
For a local commit, stop before pushing. For a green PR, commit, push,
open the PR and fix failing checks until CI passes. Do not merge or deploy
as part of that request. Include the stopping point and permissions in
each brief. When `$guided-review` applies, relay the review, validation,
staged fingerprint and verdict to the user. Wait for fresh commit approval
after `READY` and recheck the package before committing.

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

## Set up Herdr Spaces

Skip this section for native subagents. Follow the installed Herdr skills.
For a diff view alone, open the view and stop without questions or dispatch.

Keep related workers in separate Spaces, including read-only and follow-up
work across repositories. Group them under a common task Space when possible.
When choosing labels, use short names within a group (`Alpha`, `Beta`)
and a shared task prefix otherwise (`Docs · Alpha`, `Docs · Beta`).

In Sheprd, open or reuse the shared task folder as a Space. Preserve
checkout paths and sidebar settings. Count only open direct children,
once per checkout. Keep linked worktrees under their source projects
and exclude them from the count. Configured groups take precedence.
With automatic grouping, two or more directories prefixed with the parent
name and an underscore (`Docs/Docs_alpha`, `Docs/Docs_beta`) form the group.
Otherwise at least two Git projects group together.

Check the visible hierarchy after opening the Spaces. Report any mismatch.
When grouping is required, check support before opening Spaces and verify
the whole batch while idle, before sending the first brief. If either
check fails or is inconclusive, stop and agree on a fallback with the user
before proceeding.

If the user takes over at launch, pass the task, review requirements and
agreed limits. Verify launch only.
Once the user takes over a Space, stop contacting or monitoring it.

Launch each Space with Codex's configured defaults for model and reasoning
effort. Leave unspecified settings unset at launch, even if the coordinator
uses temporary overrides. Do not ask for a selection. Apply explicit user
overrides only to the requested sessions and reuse them for follow-ups.
Use `gpt-6.3-astra` for Astra and `gpt-6.2-sol` for Sol. Keep native subagent
settings and the user's Codex configuration unchanged.
Disclose steps reserved for the coordinator before launch.

Verify the PR revision and base for read-only review. For implementation,
use an isolated checkout on the intended base. In Herdr 2, run
`sheprd worktree create BRANCH --base BASE --yes --json` from the project's Space.
Keep its generated name and report the branch and Space ID. This command
does not accept `--label`.
Before dispatch, match the new Space and path to a `linked: true` entry in
`sheprd worktree list --json` and confirm the path appears in the project's
`git worktree list --porcelain`. If creation or verification fails, stop
and ask before falling back to a standalone clone.

Follow the dispatch rules below. Verify receipt, working directory, model
and effort. Report handles and any failed launches or mismatches.
Ask before substituting a model.

Ask each Space for a plain-language outcome, key checks, a direct link
to the changes, PR or report, and any pending decision. For a batch,
use one short row per Space with the project, status, linked result,
evidence and any decision left to the user. Describe the outcome
(e.g. ready for review, needs a decision, audit complete) and actual
publication state. Verify Markdown links and use absolute local paths.
If no artifact exists, link the relevant source or say what is missing.

Limit each follow-up to the Spaces it concerns.
Before further edits or publication, check current
ownership, revision and any existing PR to avoid duplicating work.
Change models in place and verify the new settings. For a closed session,
use its history and disclose any unavailable change. Never launch a
replacement just to switch models or rewrite a summary. For a request
about remaining work, show only unresolved items.

## Finish temporary Herdr 2 Spaces

For Herdr 2, record the host, Space ID and path at launch. When work moves
to another clone or temporary directory, ask the worker to return each
task-created path, the exact result to integrate and any remaining changes.
Keep cleanup with the coordinator.

After verifying integration and required delivery, account for each copy.
Keep all affected resources for review, an open PR, unmerged or pending
changes, user takeover, active work, or uncertain ownership or safety.
Preserve both branches and any shared or pre-existing resources.

Verify each copy against the accepted revision. Distinguish delivered changes
from remaining edits. For a staged patch, compare the index with the accepted
files and check separately for unstaged and untracked changes. In the handoff
or final report outside the temporary directories, record the host, paths,
accepted commit and the actual matching tree or patch hash. For an index
comparison, include the matching tree ID or the staged files’ blob IDs.

Remove only authorized, disposable task directories and verify removal.
Preserve standalone clones for separate authorization. Keep a Space open if
its checkout is dirty or contains another checkout. Report retained paths
and blockers. Limit Space and worktree cleanup to those created for this task.

For a linked worktree, follow [$cleanup-worktree](../cleanup-worktree/SKILL.md)
for that checkout only. Keep its Space open for removal. In Herdr 2, leave
the Sheprd deletion dialog for the user to confirm. If the procedure is
unavailable or blocked, preserve the Space and report what remains.

For a Space without a task worktree, run all steps from another Space on
the same verified host. Match the launch record with `sheprd space list --json`
and check that all terminals are idle. Proceed only if
`sheprd space close <id> --dry-run` identifies that Space alone. Run
`sheprd space close <id>` without force and verify closure in the same list.
Leave the checkout intact.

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

For implementation, have only the review owner start the selected independent
reviewer in a fresh session with the stable combined result and requirements.
Instruct the reviewer to leave the repository and live systems unchanged, run
probes only in an isolated temporary workspace, and return findings only to the
review owner.
Keep the implementer's conclusions out of the brief. For example, set `fork_turns` to
`"none"` when spawning a reviewer in Codex.
Run any user-selected extra review independently as well; that explicit choice
permits an additional reviewer beyond the usual one broad review. Resolve
actionable findings and verify their fixes with focused checks or a focused
follow-up to the same reviewer. Preserve any stronger required review evidence
from applicable repository instructions.

Before accepting implementation, verify the independent reviewer's verdict
against the final change. For material Git changes under `$own-it`, require
`$guided-review rounds 2` even when review passes to the coordinator.
Honor explicit user review limits and the workflow's early-stop rules.
An opinion on an unstaged diff cannot replace a required package review.
Follow the [guided-review commit checks](../guided-review/SKILL.md#gate-commits-and-the-next-package).
Before commit, verify validation and `READY` against the current base and
full index tree. After commit, compare the delivered commit's parents and
tree with the approved base and index tree. On mismatch, report `HOLD`
and stop without rewriting history.
Reuse matching evidence. If review is incomplete, continue the required
workflow yourself, including package preparation, fixes and rechecks.
If blocked, report the gap and withhold acceptance.

Before reporting completion, confirm that at least one actual delegate returned
a relevant result, inspect the final diff or artifact, and check acceptance evidence.
Report delegate identities and outcomes, whether each lead applied `$own-it`,
reviews actually run, decisive checks and remaining gaps.
Never report dispatch alone as completion or count an unperformed review.

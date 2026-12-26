# Set up Herdr Spaces

Follow the installed Herdr skills.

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

Follow the [dispatch rules](../SKILL.md#dispatch-collect-and-accept). Verify receipt, working directory, model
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

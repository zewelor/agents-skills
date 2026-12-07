---
name: guided-review
description: Guide review of Git changes with one independent reviewer per staged package and explicit human commit approval. Use when explicitly requested or invoked as $guided-review.
---

# Guided Review

Use this skill to guide a human through an evidence-backed review of a repository change.
Support both review of an existing scope and automatic package selection/staging for
worktree changes. Keep the user in control of the review and publication decisions.

## Operating contract

- Treat the user-selected scope as the review boundary. Use the staged diff as the
  boundary for a prepared package.
- Stage only selected paths or hunks when preparing packages; never use `git add .` or an
  equivalent broad add. Stage the whole relevant scope when no safe split exists.
- Preserve unrelated staged, unstaged, and untracked work.
- Review only the selected diff plus the minimum relevant repository context.
- Run focused, repository-approved validation before reporting the selected scope as ready.
- Ask optional questions about material changes to how people use or operate the system.
- Treat answers as discussion. Require implementation authorization as defined in
  [Run adversarial rounds](#run-adversarial-rounds) or in a separate user request.
- Apply the commit gate to each package. Require separate authorization to publish.
- Never push as part of this workflow unless the user separately requests it.

Call each independently reviewable change package a **chunk**.

Do not silently unstage, discard, reset, overwrite, or reformat unrelated work. Treat an
existing staged diff as a candidate user boundary, not as automatically commit-ready.
Follow the scope-selection rules below before adopting or changing that boundary.

Track the review mode explicitly: `full_scope` is read-only, while `prepared_package` is
the only mode that can pass the commit gate. Do not infer one mode from the other.

## Command meanings

Interpret these commands and their natural-language equivalents as follows:

| Command | Meaning |
| --- | --- |
| `$guided-review` | Select or stage one coherent package, validate it, run [one independent review](#review-a-prepared-package), and explain practical consequences. Review an explicitly supplied full scope without changing Git state. |
| `$guided-review next` | Approve the current package. If the [commit gate](#gate-commits-and-the-next-package) passes, commit it and prepare the next chunk in the same turn. |
| `$guided-review $adversarial-review` | Use the explicitly invoked adversarial review for the package's independent review. |
| `$guided-review rounds [N] [scope]` | Run [up to N adversarial review rounds](#run-adversarial-rounds), fix clear blockers within the package, and recheck fixes made after the last round. |
| `$guided-review second-opinion` | Run [one additional independent review](#run-a-second-opinion) of the current target. |
| `$guided-review explain` | Explain a selected part of the current scope or produce a concrete scenario/counterexample without changing code. |

Accept clear natural-language equivalents, including “review this change”,
“prepare the next chunk” and “yes, commit it and start
the next chunk”. Do not interpret an answer alone as commit approval.

At the first prepared-package summary in a session, make the deeper review
option discoverable if adversarial review has not already run. For example,
“For a closer look at this chunk, say ‘review it more deeply’.”
Offer it alongside the available next action, without pausing for a mode choice.
Treat “review it more deeply” and “run 3 review rounds” as requests for
[adversarial rounds](#run-adversarial-rounds). Focus on the concern the user names.
Apply fixes only when the user invokes the `rounds` command or explicitly asks
for fixes.

## Select a review scope

1. Prefer an explicit scope from the user: a staged diff, commit range, branch/PR,
   file set, or named package.
2. Before staging anything, inspect the existing index. If it already contains
   changes, use it as a prepared package only when it matches one complete package
   in the requested scope (or as the candidate scope when none was given).
   Otherwise leave it intact, propose one package and ask before rebuilding it.
3. If the user explicitly requests a full or read-only review, leave Git state unchanged.
4. If no staged diff exists and the user asks to review or prepare current worktree
   changes without requesting read-only review, treat all related changes as the
   candidate scope and decide automatically whether to stage one package or the whole
   scope. If there are no eligible changes, or the user requests only the staged
   diff and the index is empty, report that and stop.
5. Keep unrelated worktree changes outside the candidate scope and report them.
6. If the requested scope cannot be identified safely, report the ambiguity and wait.

Review a commit range, branch/PR, or explicitly read-only scope in `full_scope`.
Review an explicit file set in `full_scope` unless the user requests package
preparation or invokes `rounds` on current worktree changes. Use any scope supplied
for package preparation as a staging boundary. Set `prepared_package` only after
[preparing the selected package](#prepare-the-selected-package).

## Automatically select a package

Choose package boundaries automatically.

1. Map changed files and hunks to their intent, dependency, ordering, tests, fixtures,
   and contract documentation.
2. Group changes that serve one purpose and can be reviewed and validated as one
   decision. Keep code with the tests and documentation required to make its
   behavior complete.
3. Build a dependency order between candidates. Treat a candidate as ready only when
   its prerequisites are already in the base revision or included in that same package.
4. Split when a concrete difference in purpose, effect, or risk warrants a
   separate review decision. Reject splits that leave an invalid intermediate
   state, omit a required test or contract, or require another package to explain
   the change.
5. Stage the next ready package and leave the remaining candidates unstaged.
   If no safe split is clear, stage the complete relevant change as one package.

Validate the selected package before reporting it as ready. Keep unrelated
changes outside the package.

## Prepare the selected package

1. Read the nearest repository instructions before editing or validating. Follow any
   repository-specific staging, test, check-mode, deployment, and documentation rules.
2. Inspect the worktree without changing it:
   - `git status --short`
   - `git diff --cached --name-status`
   - `git diff --name-status`
   - relevant untracked paths
3. Follow “Select a review scope” for an existing staged diff. If no staged diff exists,
   apply the automatic package-selection procedure above.
4. If the user proposes a package boundary, evaluate it as a constraint, but keep
   responsibility for checking completeness and dependencies.
5. Use an adopted index as-is. For a new package, stage only the selected files or
   hunks. Use explicit paths, interactive staging, or a
   narrowly generated index patch. Recheck `git status --short`, the staged name list,
   and the staged diff. Set the review mode to `prepared_package` only after confirming
   that the index contains exactly one coherent selected package and no known unrelated
   changes. If staging fails, report `HOLD` and stop before dispatching a reviewer.

## Summarize the review

Give one summary after review and validation. Write for a project maintainer
returning to the change with only this summary at hand. Name the workflow or
component and lead with the practical effect that matters most to the decision.
For an unfamiliar workflow, briefly state what it does today and what prompted
the change, where known. Describe a local label by its behavior before naming it,
as in “publish whenever CI passes on main (Pattern 2).”
Lead with a regression if it outweighs the intended benefit. Say when the
benefit is uncertain or no practical gain is evident. Follow with the rule or
mechanism that explains your assessment.
Give your assessment of a trade-off that affects approval. When a regression
blocks approval, explain what problem the proposed design solves and whether
fixing the regression preserves that benefit. Explain why changes
belong together if the connection is unclear. Ground the account in the
reviewed diff and established context. Identify inferred motivation.

Load and use `$explain` when a material consequence is non-obvious or hard to
follow (such as multi-step interactions, hidden default changes, or rollout
dependencies). If `$explain` is unavailable, explain in plain technical language
in the user's language. For a straightforward single-path change, give
a one- or two-sentence before/after summary instead of loading `$explain` or
adding tables or diagrams.

Show a material consequence before and after on the same concrete command, input,
event, or failure. Name who encounters it, what condition or default determines
the outcome, and what they will see or need to do. Say when the effect takes
hold if it depends on a rollout or another step. Include an exception or failure
case if it changes the approval decision. For a test-only package, describe
the effect on coverage, reliability of the test result, or maintenance effort.
If coverage is preserved, say what the reworked tests still catch when that
matters to approval. For other internal changes, describe the practical impact
on maintenance, including any added work.

Distinguish observed results from expectations based on the diff or documentation.
When an important effect is still unverified, name the check and the observable
result that would confirm it. State each concrete example or reproducer once and
reference it from findings rather than repeating the same table or output across
sections.

Then give the exact scope, findings, validation results, and any gaps or
assumptions that affect approval. Keep routine summaries brief. Put internal
identifiers, hashes, and file references after the point they support.
For a prepared package, include the staged files or hunks, the staged fingerprint,
and the draft commit message before asking for approval (while `HOLD` applies,
omit the draft commit message or mark it provisional until blockers are resolved). For an automatically
selected package, mention remaining packages or why the scope was kept together.
Call out important related changes left unstaged. Put any optional question last.

Give substantive changes a concise commit subject and a short
body documenting the problem or trigger, why this approach was chosen, and any established
tradeoffs, so a future reader can reconstruct the decision. Start with the established
reason, then explain how the package addresses it; do not substitute a diff summary
or generic benefit for the motivation.

Use a subject alone for an obvious typo or mechanical formatting correction with no
change in behavior, meaning, or contract and no non-obvious decision to explain.
Respect an explicit user request about the body. Judge significance by consequences,
not line count: a one-line policy or behavior change can still require the rationale.

Ground the change in the staged diff and its motivation in established user,
repository, or review context. Reuse that rationale without asking the user to
reconfirm it. When a required rationale remains unclear after inspecting available
context, ask a focused question before finalizing the draft; never invent the reason.
Follow repository commit conventions and refresh the draft when the package changes.
For example:

```text
refactor(nvim): use built-in EditorConfig

Neovim already applies EditorConfig rules by default, so the plugin
is redundant. Remove it to avoid maintaining the extra dependency.
```

## Review an existing scope

For a full-scope review, inspect the selected range, paths, or staged diff without
staging, editing, committing, or splitting it into packages. Use the focus and
validation guidance below. Run an independent review when explicitly requested
and tie it to the selected revisions or snapshot. Do not allow `next` to commit
a full-scope review unless the user explicitly asks to prepare a staged package
first. Finish by [summarizing the review](#summarize-the-review).

## Choose a review focus

Focus on the aspects relevant to the change:

- **Intent and value:** Confirm that the change addresses the stated problem and that
  its operational or maintenance cost is justified.
- **Correctness and failure paths:** Trace normal, empty, stale, first-run, retry, and
  failure cases that the change can encounter.
- **Simplicity and alternatives:** Look for a smaller, clearer, or more robust design;
  identify unnecessary helpers, fallback layers, duplicated conditions, or mixed
  refactors.
- **Contract and compatibility:** Check defaults, interfaces, ordering, idempotence,
  upgrade behavior, and interactions with existing callers or inventory.
- **Validation:** Check whether tests and probes exercise the changed behavior and
  whether the claimed evidence is synthetic, check-mode-only, or live.
- **Operational and security risk:** Apply this lens when the package can reboot,
  lock out, expose data, alter network access, send content to an external tool, or
  affect production state.

Evaluate whether the implementation is worthwhile. Apply security review where
the actual change warrants it.

## Review only the selected scope

Inspect only the selected diff and the minimum surrounding context needed to understand
it. For a staged review, use `git diff --cached` and read relevant code, including
unchanged dependencies, from the same index tree. Give the independent reviewer
the recorded base and full index tree and a way to read that exact tree.
For a full-scope review, pin the selected revisions or snapshot. Ask the reviewer
to identify the exact target they reviewed. Use evidence-backed findings with
this shape:

```text
**[BLOCKER|SHOULD-FIX|NIT]** path:line — short description

Issue: concrete behavior or risk, including the triggering condition.
Evidence: code, command output, test, or documented contract supporting it.
Suggestion: smallest reasonable correction or follow-up.
Confidence: high|medium|low.
```

Use `BLOCKER` only for correctness, safety, data-loss, security, or deployment issues
that should stop the package. Use `SHOULD-FIX` for material bugs or design problems.
Use `NIT` for optional clarity or style improvements. Report “no findings in the
reviewed scope” rather than declaring the package universally approved.

Separate observations from decisions. Report unresolved decisions in the
findings and leave product, architecture, and risk acceptance decisions to the
user. If a disputed contract determines whether the package is correct, flag it
as a `BLOCKER` and ask which contract to implement.

## Validate proportionally

- Run `git --no-pager diff --cached --check` for a prepared package, or the equivalent
  check for a full-scope review. Honor repository-required checks and hooks.
- Select the smallest checks covering the changed behavior, plausible failures, and
  affected callers or shared contracts. Select existing tests by relevance, including
  tests unchanged by the package; do not limit selection to staged test files. Prefer
  repository runners and local tools. Use syntax/reference checks for documentation;
  do not invent tests that assert source text or merely detect staging.
  Expand by impact from the changed behavior; an unchanged import alone does not
  justify testing a dependency or sibling feature.
- Run a full suite only when the repository requires it or a concrete unresolved risk
  cannot be checked more narrowly. Staging, another package, `next`, or a new reviewer
  alone does not justify a full-suite run.
- Before running tests, check prior passing results. If the relevant code, tests,
  fixtures, dependencies, and environment match the index, count those checks as
  validated; do not rerun them merely because files were staged. After a change, rerun
  only affected checks and explain any broader run. Pass evidence to a requested
  reviewer without prescribing their findings.
- Establish evidence for the package's index contents: a matching worktree result is
  sufficient. If excluded worktree changes affected the checked inputs, validate the
  affected behavior in an isolated staged snapshot instead. Treat missing staged
  prerequisites as a package gap, even when the complete worktree passes.
- If a required check or pre-commit hook fails and unrelated work may be involved,
  rerun the failed check in an isolated staged snapshot under repository policy.
  If it passes, report the likely isolation problem and suggest a separate hook/runner
  fix; otherwise diagnose the failure. Change hooks or runners only when requested.
- Never apply production or remote configuration merely to validate a package.
- Record commands, outcomes, checked state, reused results and why they apply, and
  remaining gaps. Distinguish local, synthetic, unavailable, and deployment evidence.

For a prepared package, record the base commit (or unborn branch for an
initial commit) and full index tree after final validation as the staged fingerprint.
Use `git --no-pager rev-parse --verify HEAD` for an existing base and
`git --no-pager write-tree` for the tree. A diff hash alone does not identify the
complete staged snapshot. If the base or tree changes, review the delta and renew
affected validation before allowing `next`. Retain evidence for unaffected checks.

### Require passing local checks before dispatch

Before any reviewer dispatch for a prepared package, require passing results for
the applicable local checks on its staged fingerprint. Reuse matching results and
start with the cheapest remaining checks that could block readiness. If a check
fails or cannot run, resolve it locally within the authorized scope or report
`HOLD` and stop before dispatch.

## Ask an optional question

Offer one optional question when a package materially changes how someone uses,
configures, or operates the system and their answer could reveal a preference or
misunderstanding that matters to that workflow. Reuse decisions already made in
the conversation. For tests, formatting, documentation cleanup, and internal
refactors with unchanged user-facing behavior, summarize the impact and omit the
question.

Close the question if the user declines to answer. If the user misunderstands
the consequence or asks for help, explain it once without another question.
An optional question never gates a commit.

## Review a prepared package

After preparing the package, [require passing local checks](#require-passing-local-checks-before-dispatch).
Review the package yourself and [select one independent reviewer](#select-an-independent-reviewer). Use
`$adversarial-review` for that review when explicitly invoked or when running
[adversarial rounds](#run-adversarial-rounds). Report `HOLD` if a required review
cannot run.

Give the reviewer the fingerprint, scope, intended behavior, acceptance criteria,
relevant paths and line ranges, and concise commands and results for checks on
that fingerprint. Provide a command to read the pinned diff once. Include the
diff and needed excerpts only if the reviewer cannot access the snapshot and
disclosure is approved. Ask the reviewer to batch initial reads, reuse check
results, and read further or rerun a check only to meet a repository requirement,
test a concrete hypothesis, or close a specific evidence gap.
If the user emphasized a trade-off, turn it into a concrete question for the first
reviewer. For a minimal change, ask which parts of the diff can be removed while
preserving the agreed behavior and guarantees.
Withhold your own findings on its first pass. For packages that change executable
code, operational scripts, CI, or runtime behavior, ask the reviewer which
existing assertion or other evidence would reject a plausible violation of each
changed material outcome. Ask for the smallest relevant probe when coverage is
unclear. Instruct the reviewer to try to break the change against the real entry
point and prove each locally reproducible behavioral finding with a non-interactive
run outside the repository (exact command,
observed output, and output the intent requires), focusing on realistic inputs,
operational states, and documented contracts rather than contrived extreme inputs
outside the tool's domain, omitting unverified speculation
and keeping style-only notes out of blocking findings. When a runtime, CI, or
deployment surface cannot be executed locally (such as GitHub Actions trigger or
permission semantics or remote APIs), instruct the reviewer to rely on static and
documented-contract evidence, record the coverage limit, and avoid synthetic
reproductions that do not exercise the real trust or runtime boundary. For
documentation-only or formatting packages, ask for syntax, link, and contract checks
instead of runtime reproductions. Ask which material acceptance criteria they
assessed and what limited their coverage.

Recheck both fingerprint components before dispatch and before reporting a
verdict. Renew the affected review and checks before reporting on a changed package.
Verify material findings against the diff, contract, or a focused run.
Resolve disagreements with evidence. Treat a reproduced defect introduced or
worsened by the change, or a reproduced violation of its contract, as a blocker.

Report `READY` when the required checks pass, the independent reviewer confirmed
the current fingerprint and covered the material acceptance criteria, and no
blocker remains.
Otherwise report `HOLD` with the objection or missing evidence and what would
resolve it. Issue one verdict after any requested rounds and recheck. Present the
[review summary](#summarize-the-review) and leave the package staged for approval.

## Run adversarial rounds

Treat the `rounds` command as authorization to fix confirmed blockers with a
clear correction inside a prepared package. Honor read-only and no-edits scope.
If the user has not specified a positive integer limit, ask once how many rounds to run.
Offer 5 (default), 3, or 1 and accept another positive integer. Wait for a
selection or an explicit request to use the default. Use a supplied limit directly.

For a follow-up on a package already shown to the user, use its recorded base
commit (or unborn state) and full index tree as the target. Recheck both
immediately before dispatching the first round, after any round-count selection.
If either differs, leave Git unchanged and ask which revision to review.
For a fresh invocation, use [the shared scope selection](#select-a-review-scope).

For `full_scope`, use `$adversarial-review` against the pinned revisions or
snapshot. Recheck that target before each round and tie findings to it. Report
findings and rounds completed without a package verdict.
For either scope, keep the same read-only reviewer for follow-up rounds. Focus
each round on an affected fix, a distinct plausible failure, or a specific
evidence gap. Reuse evidence for unaffected checks. Stop adding rounds when
no material review question remains, the limit is reached, or a blocker needs
input.

For a prepared package, apply the [package review and verdict
rules](#review-a-prepared-package):

- When edits are authorized, fix confirmed blockers with a clear correction
  inside the selected package yourself between rounds. Preserve unrelated work,
  including unstaged hunks in the same files. Hold if a fix requires a decision,
  wider scope, or additional authorization.
- Recheck the current fingerprint before editing or dispatching a round or
  recheck. If either component changed unexpectedly, stop and ask which
  revision to review.
- After fixing a blocker, stage only the intended changes. Verify that the base
  is unchanged and the staged delta contains only the fix. Apply the
  [local check gate](#require-passing-local-checks-before-dispatch) to the updated
  fingerprint before dispatching the next round or recheck. Use the next round,
  if available, to review the fixes and investigate remaining material risks.
- If a fix from the final allowed round passes the gate, automatically run one
  focused independent recheck with the same reviewer before reporting a verdict.
  Ask the reviewer to check the fixes and their affected behavior on the updated
  fingerprint.
  Allow this recheck in addition to the requested rounds. Honor an explicit cap
  on total reviewer calls.
- If the required final recheck is blocked, unavailable, or finds a blocker,
  report `HOLD` with the concrete reason. Report the rounds completed, any final
  recheck, and the final verdict.

## Gate commits and the next package

Apply this gate only in `prepared_package` mode. Keep `full_scope` read-only.
Allow a local commit only when all of these conditions hold:

- the review mode is explicitly `prepared_package`;
- the index contains exactly one coherent selected package and no known unrelated changes;
- the current staged diff is the one that was reviewed and validated;
- the base (including unborn state) and full index tree match the fingerprint recorded after final
  validation in this review session (recompute both immediately before committing);
- the current conversation contains a review for that exact staged diff and
  the latest verdict reported to the user for that fingerprint is `READY`;
- after receiving the review, validation, fingerprint and verdict,
  the user explicitly approves committing that package (for example, with `next`);
- `git diff --cached --check` passes.

If approval arrives early, present the review, validation, and fingerprint and
wait for fresh approval.

Before committing, finalize the displayed draft using the commit-message rules
above, check it against the staged diff, and apply any user-requested wording
changes. Commit only the index contents using that message.
Show the resulting commit and worktree status. When the user requests `next`,
prepare and review the next package in the same turn.

If the user asks to change the implementation after the review, update the package
explicitly, restage only its intended scope, and rerun the affected review and validation.

## Select an independent reviewer

Use the reviewer the user selected for this review, or the configured read-only
`reviewer` agent. Start a new session with only the review brief. For example,
set `fork_turns` to `"none"` when spawning a reviewer in Codex. Instruct a local
agent to leave files and Git state unchanged and return its findings only to you.
For an external service, redact secrets and unrelated content. Show the exact
data scope and obtain confirmation before sending it, unless the user already
authorized that transfer, for example, “send this diff to MCP X”. Treat a
service name alone as a reviewer selection.

If the selected reviewer has a dedicated skill, follow its dispatch and
collection instructions within the approved scope.

## Run a second opinion

Use a supplied review report or honor a cancellation when requested. Otherwise
[select one reviewer](#select-an-independent-reviewer). If the reviewer is
unavailable, report that fact and ask before substituting another source.

For a prepared package, use its recorded base and full index tree. Apply the
[local check gate](#require-passing-local-checks-before-dispatch) before dispatch.
Recheck both fingerprint components before dispatch and before using a supplied
or returned report to update readiness. If either differs, leave Git unchanged
and ask which revision to review. Use a report as package evidence only if it
identifies that fingerprint. Explain any mismatch or missing identifier.

Keep the second opinion independent. Share previous findings only when the user
asks to critique them. Present the returned result separately, then compare:

- agreements;
- new findings;
- disagreements or different assumptions;
- decisions required from the user.

Verify new findings. If they affect readiness, apply the [prepared package
verdict rules](#review-a-prepared-package) before refreshing the verdict. Apply
fixes only on explicit request.

## Explain without editing

For `$guided-review explain` and natural follow-ups such as “why?”, use
`$explain` or the [fallback in the summary](#summarize-the-review).
Answer the point the user asked about first. If the earlier explanation was
unclear, supply the missing context and walk through one concrete case.
When the user asks how the change works, connect that case to the actual line,
condition, or state that changes its outcome. When asked what to change, name
the proposed edit and the behavior it should produce in that case.
Stop after the explanation unless that message also contains an explicit commit
or `next` request. Apply the normal commit gates to that request. Keep the
explanation read-only.

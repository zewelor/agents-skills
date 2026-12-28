# Review summary and commit message

Give one summary after review and validation. Write for a project maintainer
returning to the change with only this summary at hand. Name the workflow or
component and lead with the practical effect that matters most to the decision.
For unfamiliar workflows, briefly describe current behavior. Explain local
labels before naming them. Lead with a regression if it outweighs the benefit.

Use the user's language throughout. Ground **Why this change** in the
request, tests and diff. For a commit range, read the relevant commit
messages. Describe the previous workflow and the work or risk the change
removes. For a refactor, show what a maintainer previously had to update
and what they can update now. For a bug fix, show the old failure and new
result on the same input. Keep the original purpose separate from any new regression.
If the motivation is unknown, stick to observable effects and label inferences.
Skip the heading for trivial edits.

Explain the mechanism, trade-offs affecting approval and whether the proposed
correction preserves the benefit. Say when no practical gain is evident or
the benefit is uncertain. Explain why changes belong together if unclear.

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

Give the exact scope, findings, validation results, and any gaps or
assumptions that affect approval. Keep routine summaries brief. Put internal
identifiers, hashes, and file references after the point they support.
For a prepared package, include the staged files or hunks, the staged fingerprint,
and the draft commit message before asking for approval (while `HOLD` applies,
omit the draft commit message or mark it provisional until blockers are resolved). For an automatically
selected package, mention remaining packages or why the scope was kept together.
Call out important related changes left unstaged. Put any [optional question](#ask-an-optional-question) last. An optional question never gates a commit.

## Draft the commit message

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

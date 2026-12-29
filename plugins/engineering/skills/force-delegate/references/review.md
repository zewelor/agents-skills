# Independent review and acceptance

Only the review owner may dispatch reviewers. Apply [Own It review routing](../../own-it/SKILL.md#review-and-accept-the-result)
to the combined change, including applicable specialist questions. Use the
Guided Review reviewer for the required independent review whenever that
workflow applies. Otherwise start the selected independent reviewer in a
fresh session with the stable combined result and requirements.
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
against the final change. Preserve the required package review
when review passes to the coordinator.
Honor explicit user review limits and the workflow's early-stop rules.
An opinion on an unstaged diff cannot replace a required package review.
Follow the [guided-review commit checks](../../guided-review/SKILL.md#gate-commits-and-the-next-package).
Before commit, verify validation and `READY` against the current base and
full index tree. After commit, compare the delivered commit's parents and
tree with the approved base and index tree. On mismatch, report `HOLD`
and stop without rewriting history.
Reuse matching evidence. If review is incomplete, continue the required
workflow yourself, including package preparation, fixes and rechecks.
If blocked, report the gap and withhold acceptance.

---
name: quality-review
description: >-
  Review a concrete change to code, tests, or infrastructure configuration for
  unnecessary complexity or weak, redundant, or missing regression coverage.
  Use when $quality-review is named, when $software-engineering requests a
  specialist review, or at the end of $own-it after implementation or test
  changes, even if its staged-package review was skipped. For other tasks, use
  only for a specific request to assess simplicity or regression coverage.
  Skip routine edits, general reviews, diagnosis, rollout checks, and
  documentation-only changes.
---

# Quality Review

Keep source files and Git state unchanged. Run any probes that need to write
files in an isolated temporary workspace.

## Select the change and reviewers

Honor an explicit target. Otherwise use the current task's reviewed change or
the relevant working changes. If the task's change is committed, use its known
base and tip. Exclude unrelated work. If the target is ambiguous, ask for it.
If the target contains no changes, report that and stop.

- Use `simplicity_reviewer` for implementation or infrastructure configuration
  changes. Ask what could be removed or simplified while preserving agreed
  behavior and guarantees.
- Use `test_value_auditor` for changed tests or a concrete regression risk
  without clear coverage. Ask what regression each relevant test catches,
  which coverage is redundant, and what protection is missing.

Run only the requested review when the user asks for simplicity or tests
alone, including `$quality-review simplicity` and `$quality-review tests`.
Run the two independently and in parallel when both apply. Reuse an existing
review of the same target and question.

## Review and report

Start each reviewer in a new session with only its review brief. For example,
set `fork_turns` to `"none"` when spawning a reviewer in Codex. Include the exact
diff, intended behavior, relevant context, and the reviewer's separate question.
Keep your conclusions out of the brief. Include the prepared package's base
commit and index tree if already recorded. For staged review, have reviewers
read code from the staged snapshot.

Use the runner's wait mechanism to collect each reviewer's final reply before
finishing. In Codex, use `wait_agent` and continue waiting after interim
messages. Require findings or an explicit no-findings result in each final
reply. Report unavailable, failed, or interrupted reviews as incomplete.

Check each material finding against the selected change and its contract. Report
supported findings in priority order, with the location, consequence, and
smallest justified action. If the target changes during review, recheck affected
findings before reporting them for the new version. State which reviews
completed, any missing reviews, and material verification limits.

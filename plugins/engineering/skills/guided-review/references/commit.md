# Gate commits and the next package

Apply only in `prepared_package` mode.
Allow a local commit only when all of these conditions hold:

- the review mode is explicitly `prepared_package`;
- the index contains exactly one coherent selected package and no known unrelated changes;
- the current staged diff is the one that was reviewed and validated;
- the current base (including unborn state) and full index tree match the staged
  fingerprint recorded after final validation in this review session;
- the current conversation contains a review for that exact staged diff and
  the latest verdict reported to the user for that fingerprint is `READY`;
- after receiving the review, validation, fingerprint and verdict,
  the user explicitly approves committing that package (for example, with `next`);
- `git diff --cached --check` passes.

If approval arrives early, present the review, validation, staged fingerprint,
and verdict. Wait for fresh approval after reporting `READY`.

Before committing, finalize the displayed draft using the [commit-message
rules](review-summary.md#draft-the-commit-message). Check it against
the staged diff and apply any user-requested wording changes. Recheck
[active commit hooks](validation.md) before committing.

Recompute the base and full index tree immediately before committing. If
either differs from the approved fingerprint, report `HOLD` and leave Git state unchanged.
Review and validate the changed package and obtain fresh approval before any
commit. Commit only the approved index contents using the finalized message.
Before reporting success or advancing, compare the new commit's parents and
tree (`git --no-pager show -s --format='%P %T' HEAD`) with the approved base
(no parents for an initial commit) and index tree. Show the resulting commit
and worktree status. On mismatch, report `HOLD` with the actual commit and
the discrepancy. Stop without rewriting history. On success with `next`,
prepare and review the next package in the same turn.

If the user asks to change the implementation after the review, update the package
explicitly, restage only its intended scope, and rerun the affected review and validation.

# Git exceptions

## Pending merge

For a pending merge, include the expected additional parents from `MERGE_HEAD`
in the base for approval and every recheck.
Compare the ordered parent list with HEAD followed by those parents.
Treat a merge started or aborted after approval as a changed base even
when HEAD and the index tree still match.

## Read-only Git directory

If the Git directory is read-only or permissions block `index.lock`, locate
real index and object paths with `git rev-parse --path-format=absolute --git-path`.
Run `write-tree` with `GIT_INDEX_FILE` set to a writable temporary index copy,
`GIT_OBJECT_DIRECTORY` to temporary objects, and `GIT_ALTERNATE_OBJECT_DIRECTORIES`
to the real object directory. Pass that lookup with the pinned review command.
Use a fresh index copy for each recheck. Limit this to fingerprinting and pinned reads.

## Checks affected by unrelated work

If a required check or pre-commit hook fails and unrelated work may be involved,
rerun the failed check in an isolated staged snapshot under repository policy.
If it passes, report the likely isolation problem and suggest a separate hook/runner
fix; otherwise diagnose the failure. Change hooks or runners only when requested.

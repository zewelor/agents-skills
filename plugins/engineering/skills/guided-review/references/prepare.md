# Prepare the selected package

1. Map files and hunks to intent, dependencies, tests, fixtures and contracts.
   Check completeness even for a user-proposed boundary. Keep each change
   with the tests and documentation needed to make it work.
2. Split only for distinct purposes, effects or risks warranting separate
   decisions. Each intermediate state must work and be reviewable on its own.
   Choose the next package whose prerequisites are in the base or the package.
   If no split is safe, take the whole relevant scope.
3. For a new package, stage only selected paths or hunks using explicit paths,
   interactive staging or a narrow index patch. Never use `git add .` or an
   equivalent broad add. Leave other candidates unstaged. If staging fails,
   report `HOLD` and stop before dispatch.
4. Recheck `git status --short`, staged names and `git diff --cached`.
   Set `prepared_package` only after confirming the index contains exactly
   one coherent selected package and no known unrelated changes.

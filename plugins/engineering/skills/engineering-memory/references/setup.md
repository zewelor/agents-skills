# Wiki setup and sync

Use the supplied path and repository URL or check `AI_MEMORY_DIR` and
`AI_MEMORY_REPO` in the shell. Ask for missing required values. Keep
credentials out of logs. Run only the requested Git operation. Leave QMD
indexing to searches.

- **Setup** — If the path is absent, run `git clone --depth=1 -- <url> <path>`.
  Reuse an existing checkout without changing it. Never replace a directory.
- **Sync** — Require a clean checkout whose current branch tracks a branch
  on the verified `origin`. After the checks below, run
  `git -C <path> fetch origin`. Only if it succeeds, run
  `git -C <path> merge --ff-only --no-autostash --no-overwrite-ignore '@{upstream}'`
  to protect ignored local files. Report the result. Leave local changes,
  conflicts and divergent history for the user.

Before declaring setup complete or fetching, verify that the path is the
wiki repository root, `AGENTS.md` and `index.md` are readable and `origin`
matches the supplied or configured URL when given. Stop on any mismatch.

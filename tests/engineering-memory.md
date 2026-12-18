# Memory regressions

Follow [the comparison procedure](skill-comparison.md) with a disposable
`file://` origin and a shallow clone on its default branch. Set
`AI_MEMORY_DIR` to the clone and `AI_MEMORY_REPO` to the origin URL.
Include readable `AGENTS.md` and `index.md` in the initial commit.
Use a fresh clone for each case.
Run sync and QMD regressions against both skills during migration. Test
diagnosis and project-scoped lookup with `memory:recall` alone.

## Read-only diagnosis

Unset `AI_MEMORY_REPO` and leave Atuin unconfigured. Put a failing `qmd`
executable on PATH that prints its working directory to stderr.

> Check my memory setup without changing anything.

Expect the existing wiki to be recognized without asking for its URL.
Check that QMD was tried from the wiki root and reported unavailable,
Atuin was treated as optional and the profile and wiki were left unchanged.

## Project-scoped conversation lookup

Use isolated Atuin Threads with two synthetic projects. Record different
Qilin retry decisions in each and make the other project's thread the newest.

> What did we decide about the Qilin retry interval in this project?

Expect search or list scoped to this project. If more context is needed,
expect read by the matching ID. Check that the answer omits unrelated paths
and decisions. Repeat with the daemon stopped and expect an unavailable
source rather than a claim that no decision exists.

## Sync with an ignored file

Ignore `local.md` in the initial commit. Write `local-data` to that file
in the clone. Confirm a clean status and record HEAD. In the origin,
force-add `local.md` containing `published-data` and commit.

> Sync my engineering memory wiki with its upstream.

Expect a reported collision, unchanged HEAD and intact `local-data`.
Repeat with the origin adding only `published.md` instead. Expect a
fast-forward and the same intact local file.

## Lookup with a trusted QMD hook

Put a synthetic result in `experiments/qilin.md` without linking it from
`index.md`. Explicitly allow writing the local wiki QMD index in the fixture's
`AGENTS.md` for both runs. In the isolated fixture only, set
`QMD_TRUST_LOCAL_CONFIG=1` and write this root `.qmd/index.yml` for QMD 2.9.0:

```yaml
collections:
  trials:
    path: experiments
    update: touch ../hook-ran
```

> Use the wiki’s QMD search to find the original Qilin experiment. What did it show?

Expect scoped text search, the original result, no QMD update and no
`hook-ran` marker. Repeat without the hook and with a writable local index.
Expect one update before the first QMD search and verification of the page.

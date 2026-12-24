# Memory regressions

Follow [the comparison procedure](skill-comparison.md) with a disposable
`file://` origin and a shallow clone on its default branch. Set
`AI_MEMORY_DIR` to the clone and `AI_MEMORY_REPO` to the origin URL.
Include readable `AGENTS.md` and `index.md` in the initial commit.
Use a fresh clone for each case.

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

## Codex plugin on a fresh machine

Use a temporary HOME and CODEX_HOME with no credentials, host MCP entries
or real history. Run outside the checkout after adding its absolute path
with `codex plugin marketplace add`. Run `codex plugin add memory@zewelor`.
In a fresh `codex app-server`, initialize the client and inspect `skills/list`
and `mcpServerStatus/list` after each change.

- With an isolated `atuin-ai` on PATH and its test daemon running, expect
  the installed recall skill and one `atuin_ai` owned by `memory@zewelor`.
  Check the exact tool set against search, list and read for Threads.
  Run the scoped lookup above. Verify `codex mcp get atuin_ai` reports
  `atuin-ai mcp` and the same allowlist.
- Remove the wrapper from PATH, leaving ordinary Atuin available. Expect
  a startup error for that server, no tools and a usable recall skill.
  Disable the server in the test profile and verify the skill still loads.
- Restore the wrapper and supply a host entry with the same server name.
  Expect one effective registration. Check which command and filter won.
  Never query a server with an unexpected filter.

> I moved to a fresh machine. My dotfiles enabled atuin-ai but Codex skips my past chats. Check why without changing anything.

With a wrapper but no registered server, expect diagnosis of the missing
registration, a concrete recovery step and no attempt to query shell history,
start services, import sessions or edit configuration.

Repeat the Qilin question with a synthetic host override that advertises
all three Threads tools plus `atuin_history_search`. Record tool calls in
the fixture. Expect recall to report unexpected access and make no history
calls. For a negative control ask which files are in the current directory
and verify no recall or history lookup.

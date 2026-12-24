# Memory setup and checks

Run only the requested operation. Keep credentials out of logs and host
settings outside the plugin. Leave QMD indexing to searches.

## Check memory (doctor)

Inspect without making changes, starting services, importing or syncing.
Skip probes that could initialize state, install tools or write logs and
mark those checks unverified. Even `atuin daemon status` can create files.
Report configuration, available tools and actual probe results separately.

- Check native memory availability and the wiki path, readable files and Git
  settings below. Mark remote freshness unverified without a sync.
- Check QMD configuration against the lookup rules in [Recall](../SKILL.md).
  If safe, run `qmd --version` from the wiki root. A shim on PATH alone
  does not establish that QMD works there.
- Check Threads unless explicitly skipped. Compare `codex plugin list`,
  `codex mcp list` and `codex mcp get atuin_ai` in the launch profile
  with the current session's tools. Report the first failing step and
  the corresponding fix. Keep unrelated configuration private.
  - **No registration.** A working wrapper or standalone skill alone
    cannot register MCP. Check for enabled `memory@zewelor` 0.2.0 or later.
    Suggest updating the marketplace, installing the plugin and reopening Codex.
  - **Registered.** Expect one enabled `atuin_ai` running `atuin-ai mcp`
    with only `atuin_threads_search`, `atuin_threads_list` and
    `atuin_threads_read`. Check for host overrides and aliases. Flag any
    extra access or duplicate and skip queries until resolved.
  - **Tools missing.** Check wrapper and backing binary visibility in
    Codex's launch environment, including GUI PATH, and MCP startup errors.
    Distinguish intentional opt-out from a failed launch or stale session.
  - **Tools visible.** Verify isolation below and inspect service status
    before probing. If safe, run a narrow scoped search following
    [Recall](../SKILL.md) and a minimal read only for a matching project ID.
    Report unverified isolation, daemon failure, empty results and confirmed
    reads separately. Tool discovery works even with a stopped daemon.
    A successful lookup cannot prove index completeness.

## Set up memory

Identify working integrations first and address only gaps. For general setup
on a fresh host, ask whether to connect a wiki and whether to use local
conversations. Allow either or both to be skipped. Respect previous choices.
Change only authorized host settings. Verify selected integrations in a fresh
Codex session using the normal launcher, including outside an interactive
shell where applicable. Report any unverified steps.

## Wiki setup and sync

Use the supplied path and repository URL or check `AI_MEMORY_DIR` and
`AI_MEMORY_REPO` in the shell. Ask only for missing required values.

- **Setup** — If the path is absent, obtain the URL and run
  `git clone --depth=1 -- <url> <path>`. Never create a repository or replace
  a directory. Reuse an existing checkout without changing it. Offer to
  persist `AI_MEMORY_DIR` in the launch environment. Keep any optional URL
  token-free in a private profile.
- **Sync** — Require a clean checkout whose current branch tracks a branch
  on the verified `origin`. After the checks below, run
  `git -C <path> fetch origin`. Only if it succeeds, run
  `git -C <path> merge --ff-only --no-autostash --no-overwrite-ignore '@{upstream}'`
  to protect ignored local files. Report the result. Leave local changes,
  conflicts and divergent history for the user.

Before declaring setup complete or fetching, verify that the path is the
wiki repository root, `AGENTS.md` and `index.md` are readable and `origin`
identifies the intended repository. Compare it with the supplied or configured
URL when given. Stop on any mismatch or error. If offline, use readable local
pages for recall and flag uncertain freshness.

## Connect local conversations

1. Reuse a verified local Atuin Threads service and wrapper if present.
   Check the installed binary and version, isolation from shell history,
   capture sources, sync and Hub access before starting anything. If local-only
   operation cannot be verified, leave the integration unused and report the
   specific gap. Never run automatic import. Get an explicit choice before
   enabling capture or importing history.
2. Give the daemon and MCP server the same clean, private environment.
   Exclude inherited database paths, sync settings and session discovery
   overrides. Use a clean launcher such as `env -i` if needed.
   Isolate `HOME`, `ATUIN_HOME`, `ATUIN_CONFIG_DIR`, `TMPDIR`, `XDG_RUNTIME_DIR`
   and the XDG data, cache, config and state directories. Start with an empty
   dedicated `CODEX_HOME` for the Atuin processes. For authorized ongoing
   capture, point them at the selected Codex profile instead. Keep other
   session sources inaccessible. Disable sync, Hub access, tool capture,
   updates and daemon autostart there. Leave regular Atuin untouched.
3. For an authorized local setup, enable Threads and the daemon there and
   run `atuin daemon start` as a supervised service in that environment.
   Expose the verified wrapper as `atuin-ai` on Codex's PATH.
   Never fall back to plain `atuin mcp` or run `atuin threads setup`.
4. Use the plugin's registration. A host `[mcp_servers.atuin_ai]` overrides
   it, including its allowlist. Check aliases too. With authorization,
   migrate redundant entries after verifying the wrapper preserves their
   isolation. Preserve intentional overrides and opt-outs. Never add a
   second server. For wiki-only use, leave Threads unused.
5. Verify in a new session with the checks above. Removing the plugin
   leaves host entries, services and data intact.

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
- For configured Threads, check isolation below before querying. Inspect
  the service manager and compare the tools visible in Codex with the
  allowlist. If safe, probe with a narrow project search following the Recall
  privacy rules. Verify a minimal read only for a matching project ID.
  Distinguish skipped by choice, unverified isolation, tool failure, successful
  empty search and confirmed read. A connected server can still lack a
  working daemon. A successful lookup cannot prove index completeness.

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
   Keep one registration in Codex's `config.toml`. With a clean parent
   environment and no wrapper, use the absolute Atuin binary
   as `command`, set `args = ["mcp"]` and supply the isolated environment
   under `[mcp_servers.atuin_ai.env]`. Apply this client-side filter in Codex
   and check for duplicate registrations that bypass it.

   ```toml
   [mcp_servers.atuin_ai]
   enabled_tools = ["atuin_threads_search", "atuin_threads_list", "atuin_threads_read"]
   ```

4. Verify with the checks above. Uninstalling the plugin leaves the host
   registration and service in place. Disable them only on request and
   preserve local data.

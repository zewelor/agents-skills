# Select an independent reviewer

Use the reviewer the user selected or the host's default subagent.
Start a new session with only the review brief. For example,
set `fork_turns` to `"none"` when spawning a reviewer in Codex. Instruct a local
agent to leave the repository and live systems unchanged, run probes only in an
isolated temporary workspace, and return findings only to you.
For an external service, redact secrets and unrelated content. Show the exact
data scope and obtain confirmation before sending it, unless the user already
authorized that transfer, for example, “send this diff to MCP X”. Treat a
service name alone as a reviewer selection.

If the selected reviewer has a dedicated skill, follow its dispatch and
collection instructions within the approved scope.

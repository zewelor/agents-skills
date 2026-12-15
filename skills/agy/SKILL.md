---
name: agy
description: Delegate a read-only audit or authorized workspace edits to Antigravity CLI (AGY) with Neon High. Use when AGY is requested directly or selected as the independent reviewer in guided or adversarial review.
---

# AGY

Use authenticated AGY inside a verified isolated runtime.
Confirm which brief, files and AGY customizations may be
shared. Build a fresh workspace from approved files only. Include only
approved rules from the workspace, its ancestors, the profile or plugins.
Keep instructions under review in a diff when loading them as rules would
change the review.

Verify the runtime on the same invocation path with a synthetic fixture. Confirm that AGY can read an approved marker, that excluded files are inaccessible, and that unapproved workspace, global, and plugin rules do not enter the effective context. Reuse that evidence only while the runtime, filesystem access, and customization settings match. Report `HOLD` before sending the brief if approval or verified isolation is missing.

Treat failed or incomplete runs as unfinished. Identify the gap and check for partial edits before retrying.

## Review

Default to read-only review. Give AGY the approved diff, review criteria and verdict format. Ask for findings with locations and consequences. For staged review, build the diff from the recorded base and index tree. Verify both before dispatch and before accepting the result. For a file from that tree, materialize its blob with `git cat-file blob "$tree:$path"` at the matching relative path in the isolated workspace.

On Ubuntu-style Linux hosts where Bubblewrap can create user namespaces,
prefer the [isolated reviewer](scripts/agy-isolated.sh) when authorized
to reuse the local AGY login. It mounts only the AGY OAuth file from the
host profile read-only into a temporary home. AGY can read the credential.
The workspace is read-only and the network is shared. Run from a trusted
directory with trusted tools on `PATH`. Set `skill_dir` to the directory containing
this skill. Use the same command for the synthetic check and review.

```bash
bash "${skill_dir:?}/scripts/agy-isolated.sh" "${workspace:?}" < "${brief:?}"
```

If unavailable or authentication fails, use a separately authenticated,
verified runtime with a read-only workspace or report `HOLD`. Never copy
credentials, mount the whole profile, grant write access to the token or
run directly on the host to recover.

Require a substantive response. Verify the findings against the selected revision and return them to the caller. Report `HOLD` and name the missing test if the caller requires the reviewer to run one.

## Edit

Use `edit` only with explicit authorization. Specify the allowed files, expected behavior and stopping condition, and instruct AGY to edit workspace files only without running commands, tools, or tests (the launcher denies shell, MCP, and URL access). Keep the workspace disposable (`--sandbox` is not filesystem containment) and bring back only the authorized diff.

## Separately authenticated runtime

For edits and fallback reviews, keep host files and configuration outside
the runtime. Use a writable disposable workspace only for edits. Set
`runner` to the absolute path of the [launcher](scripts/agy-delegate.sh)
inside the runtime and `mode` to `review` or `edit`.

```bash
cd -- "$workspace" || exit 1
bash "$runner" "${mode:?}" < "$brief"
```

After edits, inspect the diff and new files, then run the relevant checks.

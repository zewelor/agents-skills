---
name: agy
description: Delegate a read-only audit or authorized workspace edits to Antigravity CLI (AGY) with Neon High. Use when AGY is requested directly or selected as the independent reviewer in guided or adversarial review.
---

# AGY

Use authenticated `agy`, Bash, `jq`, and GNU `timeout` inside a verified isolated runtime. Set `runner` to the absolute path of the [launcher](scripts/agy-delegate.sh) inside that runtime. Run it from the isolated workspace with the brief on stdin.

Before dispatch, confirm which brief, files, and AGY customizations may be shared. Build the workspace from the approved files. Use a separately authenticated profile and keep host files and configuration outside the runtime. Include only approved customizations, including any rules loaded from the workspace, its ancestors, the profile, or plugins. Use a read-only workspace for review and a writable disposable copy for edits.

Verify the runtime on the same invocation path with a synthetic fixture. Confirm that AGY can read an approved marker, that excluded files are inaccessible, and that unapproved workspace, global, and plugin rules do not enter the effective context. Reuse that evidence only while the runtime, filesystem access, and customization settings match. Report `HOLD` before sending the brief if approval or verified isolation is missing.

Treat failed or incomplete runs as unfinished. Identify the gap and check for partial edits before retrying.

## Review

Default to `review`. Give AGY the approved diff, review criteria and verdict format. Ask for findings with locations and consequences. For staged review, build the diff from the recorded base and index tree. Verify both before dispatch and before accepting the result. For a file from that tree, materialize its blob with `git cat-file blob "$tree:$path"` at the matching relative path in the isolated workspace.

```bash
cd -- "$workspace" || exit 1
bash "$runner" review < "$brief"
```

Require a substantive response. Verify the findings against the selected revision and return them to the caller. Report `HOLD` and name the missing test if the caller requires the reviewer to run one.

## Edit

Use `edit` only with explicit authorization. Specify the allowed files, expected behavior and stopping condition. Bring back only the authorized diff from the disposable copy.

```bash
cd -- "$workspace" || exit 1
bash "$runner" edit < "$brief"
```

Inspect the diff and new files, then run the relevant checks.

Launcher adapted from [yuting0624/antigravity-for-claude-code](https://github.com/yuting0624/antigravity-for-claude-code).

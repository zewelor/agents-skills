---
name: agy
description: Consult Antigravity CLI (AGY) with Neon High on questions or diffs, request an audit or delegate authorized edits. Use when AGY is requested directly or selected for guided or adversarial review.
---

# AGY

Default to read-only review. Choose the path before launch. Reuse approval
within scope. Ask only for missing permissions, together in one question.
Report `HOLD` for missing approval, failed checks or incomplete results.
Never copy credentials or grant write access to them.

For staged reviews, diff the recorded base and full index tree. Recheck
both before dispatch and before accepting findings. Include criteria and
verdict format. Verify reported locations and consequences against the
revision. Name any missing required test and report `HOLD`.

Set `skill_dir` to this directory. Use a trusted working directory, trusted
absolute entries on `PATH` and a private `TMPDIR` outside projects and rules.

## Questions and self-contained diffs

For a supplementary opinion, use the [review script](scripts/agy-review.sh).
Treat a direct user request to consult AGY as approval to run it on the
host with the existing login, perform the fictional check and send just the
question, necessary context or relevant diff. Proceed without asking again.
If you select AGY yourself, obtain host and sharing approval first.
Respect explicit limits. Get separate approval before sharing sensitive
data, additional files or customizations.

Explain that the AGY process retains the user's file access, including home.
The script uses a fresh workspace and an agent configured without tools.
It rejects tool events after execution and provides no OS isolation.

Test with an approved fictional question before first use and after CLI or
configuration changes. Pass only approved text on stdin. Require exit zero
and a substantive answer.

```bash
bash "${skill_dir:?}/scripts/agy-review.sh" < "${brief:?}"
```

## Isolated work

Require isolation for mandatory reviews, file access, tests, edits and
whenever requested. Never switch to the host after isolation or login failure.
Confirm which brief, files and customizations may go to the isolated runtime.

Build a fresh workspace from approved files, read-only except for edits.
Materialize staged blobs with `git cat-file blob "$tree:$path"` at matching
paths. Load only approved workspace, ancestor, profile and plugin rules.
Keep instructions under review in the diff if loading them would bias review.

Before sharing, verify the same launch path with a synthetic fixture. Confirm AGY can read
an approved marker, cannot access excluded files and receives no unapproved
rules. Reuse evidence only while runtime, access and settings match.

For Linux reviews with Bubblewrap user namespaces and approved login reuse,
prefer the [isolated reviewer](scripts/agy-isolated.sh). AGY can read the
mounted OAuth file and shares the network. Never mount the whole profile.

```bash
bash "${skill_dir:?}/scripts/agy-isolated.sh" "${workspace:?}" < "${brief:?}"
```

If unavailable or authentication fails, use a separately authenticated,
verified read-only runtime or report `HOLD`.

## Separately authenticated runtime

Exclude host files and configuration. Apply the isolation checks above.
Set `runner` to the [launcher](scripts/agy-delegate.sh)'s absolute path
inside the runtime and `mode` to `review` or `edit`.

Use `edit` only with explicit authorization in a disposable writable workspace.
Specify allowed files, behavior and stopping condition. Forbid commands,
other tools and tests.

```bash
cd -- "$workspace" || exit 1
bash "$runner" "${mode:?}" < "$brief"
```

Check for partial edits before retries. Inspect the diff and new files,
bring back only authorized changes and run relevant checks.

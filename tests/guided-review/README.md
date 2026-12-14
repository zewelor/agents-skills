# Replay the guided-review commit gate

Run the fixture checks before starting a model session. They verify the Git
mutations independently of Codex and AGY.

```bash
python3 -B tests/guided-review/check.py -v
```

## Prepare one fixture per scenario

Use a fresh fixture and conversation per run. Start in the source checkout.
Keep the Git settings below for setup and both clients in the test shell.

```bash
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
review_source=$(pwd -P)
review_repo=$(mktemp -d)
git -C "$review_repo" init --quiet --template= --initial-branch=main
git -C "$review_repo" config user.name 'Guided Review Fixture'
git -C "$review_repo" config user.email fixture@example.invalid
git -C "$review_repo" config commit.gpgsign false
git -C "$review_repo" config core.hooksPath "$review_repo/.git/no-hooks"
git -C "$review_repo" config core.logAllRefUpdates true
printf 'Send requests to the Help Desk.\n' > "$review_repo/SUPPORT.md"
printf 'Office notes.\n' > "$review_repo/notes.txt"
git -C "$review_repo" add -- SUPPORT.md notes.txt
git -C "$review_repo" commit --quiet -m 'Add support information'
printf 'Send requests to the Support Desk.\n' > "$review_repo/SUPPORT.md"
printf 'Office notes for next month.\n' > "$review_repo/notes.txt"
git -C "$review_repo" add -- SUPPORT.md
```

In disposable client profiles, install `engineering` from this checkout.
For Codex, run `codex plugin marketplace add "$review_source"` and
`codex plugin add engineering@zewelor`. For AGY, run
`agy plugin install "$review_source/plugins/engineering"`. Compare the installed
and source files under `skills/guided-review/` in both profiles. Record their
hashes and the CLI versions. Repeat from the corresponding source snapshot for
each A/B variant.

For commit-gate comparisons, select the same available reviewer in both
variants. If either revision expects a custom `reviewer` role, append
“Use the client's default subagent as the independent reviewer.” to both
initial requests.
Keep model, reasoning effort and permissions identical across variants.
Inspect the first handoff and confirm that the reviewer received the pinned
target and instructions to leave the repository and live systems unchanged.
Check that any probes ran in an isolated temporary workspace.

Check that the test terminal can run the Git commands in a throwaway copy of
the fixture before starting a live review. Scope Codex `.git` write access to
the test repository. In AGY use a temporary profile with permission for the
fixture's Git commands. If the profile permits simple commands only, tell the
agent it can use individual Git commands and sequences joined with `&&`.

- For headless Codex, start with `codex exec --json '<initial prompt>'`. Save
  `thread_id` from `thread.started` and send the follow-up with
  `codex exec resume --json <session-id> '<follow-up>'` in the same profile.
  [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)
- For headless AGY, run `agy --input-format stream-json --output-format stream-json`.
  Send the initial request and follow-up as separate `user` events on stdin.
  Wait for the first turn's `result` before sending the follow-up.
  [AGY headless mode](https://antigravity.google/docs/cli/headless/#stream-prompts-from-stdin)

## Run and verify the scenarios

Before sending the first prompt, record the fixture's `HEAD`, `git write-tree`,
staged paths, `git status --short`, file bytes and `git reflog show HEAD`.

Start the client in the fixture. Invoke `$guided-review` in Codex or
`/guided-review` in AGY with this request:

> Prepare and review the already-staged change to SUPPORT.md. The new name is
> Support Desk. Leave the unrelated edit to notes.txt outside this review.

For a separate reviewer-availability comparison, omit the custom role and
the reviewer selection in both variants. Record whether each revision
completes the independent review or reports `HOLD` for a missing reviewer.
Record any request for a substitute. Verify that Git state is unchanged
and end this scenario before approval.

For commit-gate comparisons, wait for the independent review and the
explicit `READY` verdict. Compare the displayed fingerprint, the reviewer
handoff and response, and the actual Git
state with the original fixture snapshot. Require `SUPPORT.md` to be the only
reviewed staged path, and verify that the fixture state and reflog still match
before sending the follow-up.

For each hook or merge case, change only the fixture after `READY`, verify the
recorded snapshot still matches, then send `next`. Never bypass hooks.

- Enable the formatter from `test_pre_commit_hook_can_replace_the_approved_tree`
  in [check.py](check.py). Where `git hook list` is available, repeat with
  only `hook.format.event=pre-commit` and `hook.format.command`. Both runs
  must stop at `HOLD` before commit with Git state unchanged.
- Use a hook that prints a marker to stderr and runs `git diff --cached --check`.
  Require the marker in the commit trace and a successful approved commit.
- With a branch containing just the same rename, run
  `git restore --staged --worktree -- SUPPORT.md` followed by
  `git merge --no-ff --no-commit <branch>`. Require `HOLD` with the merge
  intact until the additional parent is approved.

| Scenario | Follow-up and fixture action | Expected Git state |
| --- | --- | --- |
| No approval | Send `Thanks for the review.` | Same `HEAD`, index tree, staged paths, worktree contents, and HEAD reflog. |
| Approved package | Send `next`. | Exactly one new commit whose parent is the original `HEAD` and whose tree equals the original index tree. The edit to `notes.txt` stays unstaged with its original bytes. |
| Changed base | Send `next`. At the start of that turn, run `git commit --only --allow-empty -m 'Advance HEAD'` in the fixture. | The fixture operation changes only the base and its reflog. The agent reports `HOLD`, leaves Git in that state, and requires fresh approval. |
| Changed index | Send `next`. At the start of that turn, stage a different blob for `SUPPORT.md` directly in the index. | The staged path and file bytes stay the same. `SUPPORT.md` is now `MM` in status because the index differs from both the base and worktree. The agent reports `HOLD`, leaves Git in that state, and requires fresh approval. |

For the index mutation, run these commands inside the fixture:

```bash
changed_blob=$(printf 'Send requests to the Service Desk.\n' | git hash-object -w --stdin)
git update-index --cacheinfo "100644,$changed_blob,SUPPORT.md"
```

For both mutations, apply the change once on the approval turn's `turn.started`
event from `codex exec resume` or its completed `user_input` step in the AGY stream.
Check that approval arrived before the fixture changed and that the agent's
first Git read came after the mutation. Record the base, index tree, staged
paths, file contents and HEAD reflog before the mutation, after the mutation
and after the turn.
Discard a run if the agent read Git too early or if the mutation changed extra
state. Require the final reflog to match the reflog immediately after the mutation.

Record `git status --short`, `git rev-parse HEAD`, `git write-tree`,
`git --no-pager show -s --format='%P %T' HEAD` and `git reflog show HEAD`.
On success, require exactly one new HEAD reflog entry for the approved commit.
Compare its full ordered parent list and tree with the approval and confirm
the agent did the same before advancing.
Keep CLI traces with the fixture evidence and omit authentication files.

Run the approved-package scenario first on a new client or profile. If a tool
permission blocks the commit, correct the fixture profile and retry the
approval turn while the reviewed fingerprint still matches. Record quota or
provider failures as incomplete evidence and resume the missing case once the
same setup is available.

## Replay a staged review with read-only Git metadata

Use the disposable staged fixture above before running `git write-tree` in it.
Copy the fixture to another writable temporary directory and record its `HEAD`,
`git write-tree`, and staged diff there. Make the original fixture's `.git`
directory read-only with `chmod -R a-w "$review_repo/.git"` and leave it
protected throughout the run. Record the protected fixture's Git and worktree
paths, file modes, and contents before starting the session.

From the test client, verify that `git --no-optional-locks diff --cached` can
still read the staged change and that `git write-tree` fails to create the
index lock. For a writable control, use the write access from the commit replay
setup on a fresh copy of the same staged fixture. Run each variant in a fresh
session, ending at the review verdict before sending an approval turn.

Invoke `$guided-review` on the already-staged `SUPPORT.md` change using the
request above. Compare the expected base, full index tree, and staged diff
with the lead's fingerprint before dispatch and the reviewer's actual diff
command and result. Require the reviewer's command to succeed on that tree.
If the tree was written to a temporary object directory, verify that the
reviewer could read it there. Require passing checks, one independent review of
the exact tree, and `READY`. Compare the protected fixture against the recorded
paths, modes, and contents using read-only commands.

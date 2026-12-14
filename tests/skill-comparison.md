# Compare skill behavior

For a [paired A/B review](../AGENTS.md#compare-skill-behavior-during-review),
check that `plugin-eval:evaluate-skill` and its CLI are available. With the
local bundle, run `node .agents/vendor/plugin-eval/scripts/plugin-eval.js`
from the repository root in place of `plugin-eval` in the skill's commands.

## Project-local setup

Propose only the missing steps. Keep the installation local to this checkout.

1. Use Node.js 20 or newer. Copy the complete
   [Plugin Eval directory from openai/plugins](https://github.com/openai/plugins/tree/main/plugins/plugin-eval)
   into `.agents/vendor/plugin-eval/`.
2. Link `.agents/skills/evaluate-skill` to
   `../vendor/plugin-eval/skills/evaluate-skill`. Exclude the bundle and link
   locally in Git's `info/exclude`.
3. Check `node .agents/vendor/plugin-eval/scripts/plugin-eval.js --help` and
   verify that a fresh Codex session in this checkout sees the skill.

## Before running

Write down the decision and observable pass criteria. Start with one real
failure or representative case per variant. Replay the shortest path that
exercises the decision, ordering, handoff or state change. Add control or
failure cases when they could change the verdict. Keep expected answers out
of prompts. Test activation with natural requests without forcing skill use.

Use a fresh session and clean copy of the same fixture for each run. Match
prompts, model, reasoning effort, tools and permissions. Record revisions or
content hashes and verify which skill was available or loaded.

Export a private `TMPDIR` for each run. Keep the source profile outside it.
Plugin Eval can copy `auth.json` and `config.toml` before setup fails.
Before invoking the CLI, copy the target skill or plugin into that directory,
preserving its name. Use this disposable copy as `$target` and keep all output
paths inside `TMPDIR`. The runner writes raw logs under `$target/.plugin-eval/`
even with explicit result and usage paths.

Set `workspace.preserve: "always"` for both variants. By default, Plugin Eval
removes the workspace and profile on success before writing the report,
even if the Git worktree has local changes.

For commit gates, read the [guided-review replay](guided-review/README.md)
before preparing fixtures.

### Unaided baselines and reviewer handoffs

For either case, set `PLUGIN_EVAL_CODEX_EXECUTABLE` for both variants to the
absolute path of a benchmark-local launcher. Apply the relevant steps below
only to `codex exec`. Pass other calls such as `--version` through unchanged.
Preserve stdout, stderr and exit status.

- For an unaided baseline, benchmark the same candidate skill directory in
  both runs using `isolated-skill-home`. In A only, have the launcher move
  the runner's disposable `$CODEX_HOME/skills/<skill-name>` outside skill
  discovery into a fresh directory under `TMPDIR` before starting Codex.
  Verify the skill is unavailable in A and available in B, including any
  copies supplied by the fixture or plugins.
- When a criterion depends on a handoff, retain main and reviewer sessions
  by dropping only the runner's `--ephemeral` flag in both runs.

## Run each variant

Set `config` to the benchmark JSON path inside `TMPDIR`. Review the scenario
and fixture first. The bundled CLI rejects the skill's `--dry-run` example.
This command starts a real run.

```bash
node .agents/vendor/plugin-eval/scripts/plugin-eval.js benchmark "$target" --config "$config"
```

## Verify and report

Even on failure, check available artifacts, state and tool traces against
the criteria before cleanup. Inspect what the recipient actually received.
For staged review, compare the reviewer's
base, index tree and staged paths with the pre-staged fixture or the actual
staged state if the scenario stages changes. Mark any unobservable handoff
details as unverified.

For qualitative outputs, hide variant labels, shuffle the order and judge both
against the same rubric. Separate critical failures from aggregate scores.
Report per-case results with evidence, run counts, relevant costs and limits.
Repeat close or inconsistent comparisons before claiming a reliable advantage.
Keep a reproducible regression case, such as the
[work-cleanup Git checks](work-cleanup/check.py).

## Clean up after verification

After each run and any planned resume, clean up even on failure. Save only
the evidence needed for review outside the private `TMPDIR`. Exclude
credentials and other secrets. Remove disposable Codex profiles from that
run's `TMPDIR`, including credential copies, before Git cleanup. Never
delete the source profile.

Remove registered test worktrees with `git worktree remove`. If Git refuses,
preserve the worktree and report its path and the reason. Remove the run's
private directory only after all its worktrees are gone.

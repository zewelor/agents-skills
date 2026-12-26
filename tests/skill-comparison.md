# Compare skill behavior

[Capture a decision](#capture-a-decision) · [Setup](#project-local-setup) ·
[Prepare](#before-running) · [Run](#run-each-variant) ·
[Score](#verify-and-report) · [Clean up](#clean-up-after-verification)

For a [paired A/B review](../AGENTS.md#compare-skill-behavior-during-review),
check that `plugin-eval:evaluate-skill` and its CLI are available. With the
local bundle, run `node .agents/vendor/plugin-eval/scripts/plugin-eval.js`
from the repository root in place of `plugin-eval` in the skill's commands.

## Capture a decision

When asked to save a lesson from a retrospective, add repeatable cases to
the affected skill's test suite. Keep the retrospective itself read-only.
Use the native Plugin Eval JSON format in
[Goal Design](goal-design.json) for self-contained requests or
[Retro](retro/benchmark.json) for a [shared fixture](retro/README.md).
Keep the suite outside the skill, fixture and installed profile.

- Give each scenario a stable `id`, a short `title` and a `purpose` explaining
  the decision under test. Link the originating change or sanitized evidence
  in the suite notes. Reuse an existing case if it tests the same decision.
- Put only the user's request in `userInput`. Put observable pass criteria
  and critical failures in `successChecklist`. Omit private transcripts,
  machine paths, credentials and hints that reveal the intended answer.
- Before running, trace each required outcome to the request, fixture or
  applicable instructions available to the agent. Accept other solutions
  that meet the same requirements. If a product constraint matters, expose
  it in a separate case. Preserve earlier scores under their original
  criteria when correcting a test.
- For a general lesson, replay the original failure, test the same decision
  in another task and vary one condition that should reverse the decision.
  Keep the transfer task out of the skill. After tuning on it, use a fresh
  task to assess further transfer.

The distinction between behavior, context, boundaries and evidence comes
from [Fang et al., section 3.2](https://arxiv.org/html/2612.33053v1#S3.SS2).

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

Set `config` to the benchmark JSON path inside `TMPDIR`. For the suites above,
prepare the source fixture in `$TMPDIR/fixture`. The runner resolves relative
paths from the working directory. Select one case per disposable target so
previous logs under the target cannot reach the next installed skill.
For example, from the repository root with `jq`:

```bash
suite=tests/goal-design.json
case_id=report-options
config="${TMPDIR:?}/benchmark.json"
jq -e --arg id "$case_id" --arg fixture "$TMPDIR/fixture" '
  .workspace.sourcePath = $fixture |
  .scenarios |= map(select(.id == $id)) |
  select(.scenarios | length == 1)
' "$suite" > "$config"
```

Review the scenario and fixture first. The bundled CLI rejects the skill's
`--dry-run` example. Use the same available model in both runs. Pass
`--model` to override the runner default if needed. This starts a real run.

```bash
node .agents/vendor/plugin-eval/scripts/plugin-eval.js benchmark "$target" --config "$config"
```

## Verify and report

Even on failure, check available artifacts, state and tool traces against
the criteria before cleanup. Score each `successChecklist` manually. A
`completed` status only confirms execution and configured verifiers.
Inspect what the recipient actually received.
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

When retaining a result, append a short entry to the suite notes with the
date, case IDs, revisions, model and effort, outcomes per variant, cost,
limitations and decision. Link earlier attempts when they change the verdict.
Keep raw logs and disposable profiles out of the repository.

## Clean up after verification

After each run and any planned resume, clean up even on failure. Save only
the evidence needed for review outside the private `TMPDIR`. Exclude
credentials and other secrets. Remove disposable Codex profiles from that
run's `TMPDIR`, including credential copies, before Git cleanup. Never
delete the source profile.

Remove registered test worktrees with `git worktree remove`. If Git refuses,
preserve the worktree and report its path and the reason. Remove the run's
private directory only after all its worktrees are gone.

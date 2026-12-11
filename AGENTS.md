# Instructions

You are an agent assisting with managing, creating, and optimizing skills in the `agents-skills` repository.

## Repository Purpose

Keep each skill in one self-contained source directory. Use
`plugins/<plugin>/skills/<skill-name>/` for marketplace skills and
`skills/<skill-name>/` for standalone skills. Follow the spec in
`.agents/skills/skill-creator`.

Before creating, editing, or reviewing agent-facing instructions, read
[`writing-for-agents`](plugins/planning-and-writing/skills/writing-for-agents/SKILL.md) for the writing review.
Keep the required skill-creator and pre-commit audit workflow below.

When drafting or assessing substantive instructions, prompt ideas, or existing
prompts, use OpenAI's guidance for the target model. If no model is specified,
use the [latest prompting best practices](https://developers.openai.com/api/docs/guides/latest-model#prompting-best-practices).
For Codex, also consult [Prompting Codex](https://learn.chatgpt.com/docs/prompting#prompting-codex).
Apply this guidance in review-only tasks too, including reviews of
`SKILL.md` and `AGENTS.md`.
Apply the relevant guidance to check the goal, scope, evidence of completion, and
whether each prescribed step serves a concrete need. Explain the basis for any
model-specific recommendation.

## Choose a home for a new skill

- Add a skill to an existing plugin when users would install it for the same
  workflow or need it alongside that plugin's other skills. Find the current
  plugin boundaries in the [skill catalog](README.md#skill-catalog).
- Use `skills/<skill-name>/` for a standalone skill that has no natural home in
  a plugin. Create a plugin when the workflow warrants its own install choice.
- For a new plugin, follow the [Agent Plugins manifest example](plugins/engineering/plugin.json)
  and register its directory in [the marketplace](.agents/plugins/marketplace.json).
  Keep bundled skills and resources inside the plugin directory. Verify the
  plugin's skill list in a temporary Codex profile after changing its packaging.

## Research Before Drafting a Skill

Before drafting a new skill or substantially changing an existing workflow,
check `skills/` and `plugins/*/skills/` for overlap. Run `scripts/skill-sources search <keywords>`
with English terms for the workflow. It searches names and descriptions in
Garry Tan's gstack, Matt Pocock's skills, and Lauren Tan's pstack. The first
search downloads missing collections into `.skill-sources/` as shallow Git
checkouts containing only the matching `SKILL.md` files. Run
`scripts/skill-sources sync` when you need current upstream revisions.

From the repository root, run the `scripts/skill-sources read` command in the
first field of the selected result. Pipe it to `rg -n` to locate the relevant sections, then
use `sed -n` to read those line ranges. If a design decision depends on a detail
missing from `SKILL.md`, open the specific script, reference, or template in
the upstream repository at the commit linked by the search result.
Extend an existing local skill if it already covers the workflow. Adapt only the patterns that fit this repository's tools and
rules. Cite the GitHub URL printed by the search for each pattern you borrow.

## Critical Workflow: Pre-Commit Skill Audit

Whenever you add a new skill or update an existing one, you **MUST** perform a full audit of the skill before committing or completing the task. 

Follow these audit steps:

### 1. Run Technical Validation
Run the repository lint from the source checkout after editing a skill and
before handing it off, committing, or publishing it. Run `mise install` to
install Just and Lychee from `mise.toml`. Use Python with PyYAML and resolve any
failures before delivery.
```bash
just lint
```
If the shell has not activated mise, run `mise exec -- just lint`.

The repository lint does not scan `.agents/skills/`. For a checkout-local
skill, run the existing skill validator on its exact directory and check
`agents/openai.yaml` against the requirements below. Record the path, command
and result in the audit.

### 2. Generate/Validate UI Metadata (`agents/openai.yaml`)
Ensure each skill contains the required UI metadata file:
- Set `skill_dir` to the source directory and substitute the skill name in
  the prompt. Run `generate_openai_yaml.py` to create or update `agents/openai.yaml`:
  ```bash
  python3 .agents/skills/skill-creator/scripts/generate_openai_yaml.py "$skill_dir" \
    --interface default_prompt="Use \$<skill-name> to ..."
  ```
- Verify the following constraints:
  - `display_name` is correctly formatted.
  - `short_description` is between **25 and 64 characters**.
  - `default_prompt` is defined and explicitly contains the skill name prefixed with `$` (e.g., `\$skill-name`).

### 3. Verify Description and Triggering
- Ensure all "When to Use" or "When to Apply" information is placed **ONLY** in the frontmatter `description` field of `SKILL.md`.
- **NEVER** include a `## When to Apply` or similar section in the body of `SKILL.md`. The body is not parsed for triggering and only consumes unnecessary context.

### 4. Check for Broken Links and Extraneous Files
- Check that all reference files, templates, or assets linked in `SKILL.md` exist and that the paths are correct.
- Ensure no extraneous files (such as `README.md`, `AGENTS.md` inside individual skill folders, or installation/changelog files) are present. They clutter the workspace and violate the spec.

### 5. Writing Style and Structure
- Ensure all instructions are written in the **imperative/infinitive** form (e.g., *Freeze*, *Use*, *Avoid*, *Extract*).
- Keep reference files under 100 lines where possible. If a reference file exceeds 100 lines, include a table of contents at the top.

## Compare skill behavior during review

Start with the technical audit above and compare the old and new requirements
in context. Finish with that audit for link removals, rewording, and other edits
that preserve the requirements.

Run a paired A/B benchmark with `plugin-eval:evaluate-skill` when the diff could
change a specific agent decision and the result could affect the review verdict.
Use the previous revision as A, or disable the skill to measure its value over
the unaided agent. Use the exact candidate as B.

When using the project-local Plugin Eval bundle, run
`node .agents/vendor/plugin-eval/scripts/plugin-eval.js` from the repository
root in place of `plugin-eval` in the skill's commands.

1. Before running either variant, write down the decision the comparison
   should inform and the observable pass criteria. Start with a real failure
   or representative task. For a single decision, run one case per variant
   first. Replay the shortest path that shows the relevant decision, ordering,
   handoff, or state change. Add control or failure cases when their results
   could affect the verdict. Keep expected answers out of the prompts.
   When testing activation, use natural requests without forcing the skill
   to load.
2. Run each variant and scenario in a fresh session with its own clean copy
   of the same fixture. Match prompts, model, reasoning effort, tools and
   permissions. Record the skill revisions or content hashes and verify which
   skill was available or loaded.
   If a pass criterion depends on a reviewer handoff, configure both variants
   before the first run to retain the main session and any reviewer sessions.
   Because the project-local Plugin Eval runner passes `--ephemeral` to
   `codex exec`, set `PLUGIN_EVAL_CODEX_EXECUTABLE` to a benchmark-local
   launcher that passes non-`exec` calls (such as `--version`) through
   untouched and drops `--ephemeral` from `codex exec` without altering stdout
   or exit status. Retain `$CODEX_HOME` session records by copying them
   outside the temporary workspace before cleanup or by setting
   `workspace.preserve: "always"` so `codexHomePath` is kept.
3. Check artifacts, state and tool traces against the criteria. For a workflow
   handoff, inspect what the recipient actually received. For staged review,
   compare the base, index tree, and staged paths reported by the reviewer
   with the expected staged state (the pre-staged fixture index, or the
   scenario workspace's staged state when the run stages changes). For
   qualitative outputs, hide variant labels, shuffle their order and judge
   both against the same rubric. Record critical failures separately from
   aggregate scores.
4. Report per-case results with evidence, run counts, relevant costs and
   limits. Repeat close or inconsistent comparisons before claiming a reliable
   advantage. Keep a reproducible regression case for future reviews, such as
   the [work-cleanup Git checks](tests/work-cleanup/check.py).

For commit-gate comparisons, read the [guided-review replay](tests/guided-review/README.md).

## Critical Workflow: Source-First Skill Updates

Treat this repository as the only authoring source for its skills. Never make a
durable skill change by editing an installed copy under a consumer repository's
`.agents/skills/` directory.

1. Edit the skill's source directory in this repository. Use its physical path
   for lockfiles and Git commands.
2. Run the complete pre-commit audit above, inspect the diff, then commit and
   push the source revision after receiving the required approvals.
3. In each consumer, verify that the installed skill has no independent local
   edits, then update only the project-scoped skill:

   ```bash
   npx skills update <skill-name> -p -y
   ```

4. Review the installed directory and `skills-lock.json` diff. Verify the
   source, `skillPath`, and updated hash; compare consumer copies when more than
   one repository must stay aligned.
5. Commit consumer updates separately only when explicitly approved. Stop and
   report instead of overwriting a consumer-local skill divergence.

When starting from a consumer repository, determine the authoring source from
that consumer's `skills-lock.json`. Match the skill entry's `source`,
`sourceType`, `skillPath`, and optional `ref`. If the source path moved, resolve
the skill by its unique frontmatter name in the matching source checkout
and verify the new `skillPath` after updating. Do not infer the source from the
current working directory or the installed `.agents/skills/` copy.

Update only consumer repositories explicitly placed in scope for the task. Do
not maintain a hard-coded consumer list in this source repository. Keep source
provenance in installation metadata rather than adding repository-specific
paths or URLs to a reusable skill's `SKILL.md` frontmatter or instructions.

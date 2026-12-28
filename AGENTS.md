# Working on agent skills

Keep each skill in one self-contained source directory. Use
`plugins/<plugin>/skills/<skill-name>/` for marketplace skills and
`skills/<skill-name>/` for standalone skills. Follow the spec in
`.agents/skills/skill-creator`.

Before drafting, editing or reviewing agent instructions, prompts or prompt
ideas, use the [source copy of `writing-for-agents`](plugins/planning-and-writing/skills/writing-for-agents/SKILL.md).
For skill changes, also follow the skill-creator and audit procedures below.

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

From the repository root, read the relevant sections with the
`scripts/skill-sources read` command in the selected result. For missing
details, inspect the specific upstream file at the linked commit. Extend a
local skill if it already covers the workflow. Borrow only patterns that fit
this repository's tools and rules.
Cite the GitHub URL printed by the search for each pattern you borrow.

## Critical Workflow: Pre-Commit Skill Audit

Complete this audit for every new or changed skill before handoff, commit or
publication. Set `skill_dir` to the exact directory of the skill under review
in each shell that runs the commands below.

### UI metadata (`agents/openai.yaml`)

- For new skills, pass a complete `default_prompt` to `init_skill.py` via `--interface`.
- In existing files, edit only requested fields in place. Check the diff for
  unintended changes to UI text, dependencies and `policy.allow_implicit_invocation`.
- Run the generator only for a missing file. It replaces the entire file.
  Fill in the skill name and task.
  ```bash
  python3 .agents/skills/skill-creator/scripts/generate_openai_yaml.py "${skill_dir:?}" \
    --interface default_prompt="Use \$<skill-name> to ..."
  ```
- Verify these fields before running lint.
  - `display_name` is a readable UI label with correct product capitalization.
  - `short_description` is between **25 and 64 characters**.
  - `default_prompt` mentions `$skill-name` or, for a plugin skill, `$plugin:skill-name`.

### Skill instructions and resources

- For Agent Plugins with a root `plugin.json`, keep the entire `SKILL.md`
  within 8,000 UTF-8 bytes including frontmatter. Codex truncates longer
  prompts. Keep decisions and safety gates visible and link detailed procedures
  at the step that requires them.
- Put all activation criteria in the frontmatter `description` of `SKILL.md`.
  Omit "When to Use" and similar sections from the body.
- Write instructions in the imperative or infinitive. Keep references under
  100 lines where possible. Add a table of contents at the top of longer ones.
- Verify that links to references, templates and assets resolve.
- For relative links outside the skill directory, also check an isolated copy
  of the skill. Report which resources require the full plugin or another skill.
- Keep extraneous files such as `README.md`, `AGENTS.md`, installation notes
  and changelogs out of skill directories.

### Run Technical Validation

Run `just lint` from the source checkout with Python and PyYAML. If needed,
install the versions in `mise.toml` with `mise install just lychee`. Use
`mise exec -- just lint` if mise is inactive. Resolve failures before delivery.

For plugin packaging or marketplace changes, run `just lint-agy` for strict
validation of root manifests and `just lint-codex` to check registration,
installation, bundled files and executable permissions in a temporary Codex
profile without signing in or running a model.

Lint skips `.agents/skills/`. For a checkout-local skill, run
`python3 .agents/skills/skill-creator/scripts/quick_validate.py "${skill_dir:?}"`
on its exact directory and check the UI metadata above. Record the path,
command and result. Report discrepancies in third-party tools without
overwriting installed copies.

## Compare skill behavior during review

Start with the technical audit above and compare the old and new requirements
in context. Finish with that audit for link removals, rewording, and other edits
that preserve the requirements.

Run a paired A/B benchmark with `plugin-eval:evaluate-skill` when the diff could
change a specific agent decision and the result could affect the review verdict.
Use the previous revision as A, or disable the skill to measure its value over
the unaided agent. Use the exact candidate as B.

Before either run, follow the [comparison procedure](tests/skill-comparison.md).
If Plugin Eval is missing, tell the user which comparison is blocked. In your
reply, link the upstream bundle, propose the missing [project-local setup
steps](tests/skill-comparison.md#project-local-setup) and show how to verify
the installation. Install only with authorization. Finish independent checks
and report the missing comparison as unverified.

## Critical Workflow: Source-First Skill Updates

Treat this repository as the only authoring source for its skills. Never make a
durable skill change by editing an installed copy under a consumer repository's
`.agents/skills/` directory.

1. Edit the skill's source directory in this repository. Use its physical path
   for lockfiles and Git commands.
2. Run the complete pre-commit audit above, inspect the diff, then commit and
   push the source revision after receiving the required approvals.
   After publishing plugin changes, run `scripts/update-local-plugins`.
3. Update only consumer repositories explicitly in scope. In each consumer,
   verify that the installed skill has no independent local edits, then update
   only the project-scoped skill.

   ```bash
   npx skills update <skill-name> -p -y
   ```

4. Review the installed directory and `skills-lock.json` diff. Verify the
   source, `skillPath`, and updated hash. Compare consumer copies when more than
   one repository must stay aligned.
5. Commit consumer updates separately only when explicitly approved. Stop and
   report instead of overwriting a consumer-local skill divergence.

When starting from a consumer repository, determine the authoring source from
that consumer's `skills-lock.json`. Match the skill entry's `source`,
`sourceType`, `skillPath`, and optional `ref`. If the source path moved, resolve
the skill by its unique frontmatter name in the matching source checkout
and verify the new `skillPath` after updating. Do not infer the source from the
current working directory or the installed `.agents/skills/` copy.

Do not maintain a hard-coded consumer list in this source repository. Keep source
provenance in installation metadata rather than adding repository-specific
paths or URLs to a reusable skill's `SKILL.md` frontmatter or instructions.

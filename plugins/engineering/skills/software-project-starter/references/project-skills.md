# Select project-local skills

Include justified project-local skills in an authorized bootstrap; for planning-only
work, recommend without installing. Allow an empty set when existing project guidance
suffices. Reuse delegated selection/install approval; ask once for the concrete set
only when installation is outside the granted scope. Respect user exclusions.
Do not change global skills or add unrelated tools, dependencies, or project scope.

Reuse skills already available to the target agent, including global copies. Keep flags for missing selected skills and their required companions.

## Consider candidates

Consider [software-engineering](https://github.com/zewelor/agents-skills/blob/main/plugins/engineering/skills/software-engineering/SKILL.md)
as an optional candidate when focused coding guidance would fill a real gap;
omit it when existing instructions are sufficient. Read its description and
instructions before selecting it. If selected, use this source with the shared
installation settings below:

```sh
npx skills add zewelor/agents-skills --skill software-engineering
```

For projects that will use Playwright, recommend the official
[`playwright-cli`](https://github.com/microsoft/playwright-cli/tree/main/skills/playwright-cli)
skill for browser checks and test debugging. When selected, use this source with
the shared installation settings below:

```sh
npx skills add microsoft/playwright-cli --skill playwright-cli
```

Confirm Playwright is installed in the project's dependency tree before checking
its CLI. Run `npx --no-install playwright cli --help` from that project in the
intended development environment. Reuse that CLI when available. If the project
needs a separate CLI and already uses mise, declare `"npm:@playwright/cli"` with
a tested version under `[tools]` in `mise.toml`. Ensure a supported Node.js
runtime is available and verify the setup with
`mise exec -- playwright-cli --help`.

Consider the following language-independent candidates from [mattpocock/skills](https://github.com/mattpocock/skills#engineering).

- `improve-codebase-architecture` for reviewing existing code for refactoring opportunities. Requires `codebase-design`, `domain-modeling`, and `grilling`.
- `codebase-design` for designing module interfaces and improving testability.
- `domain-modeling` for clarifying domain concepts and terminology.

```sh
npx skills@latest add mattpocock/skills --skill=improve-codebase-architecture --skill=codebase-design --skill=domain-modeling --skill=grilling
```

## Install and verify selected skills

Install selected skills with `npx skills add <source> --skill <name>` and the chosen
agent/copy settings. For an approved copy/all-agent setup, use repeated `--skill`
options with `--agent '*' --copy -y`. Verify `.agents/skills`, provenance in
`skills-lock.json`, and `npx skills list --json`. Report discovery/install failures
and unverified checks; continue independent work without claiming installation
succeeded. Keep the starter usable without companions.

Record the selection, brief reasons, and update policy in existing project docs.
Update individual skills with `npx skills update <skill-name> -p -y`; inspect local
divergence first and review installed files and lock metadata afterward. Keep
authoring changes in the source repository; do not overwrite divergent local edits.
Keep skill installation separately reviewable. Exclude agent-owned directories
from linting and formatting.

# Agent Skills

This repository contains the `zewelor` Codex marketplace and standalone Agent
Skills. Each linked `SKILL.md` defines its activation, prerequisites, and
workflow.

## Install

Add the marketplace once, then install the plugins you want. For example, to
install Engineering:

```bash
codex plugin marketplace add zewelor/agents-skills
codex plugin add engineering@zewelor
```

In Codex, select **zewelor** in the plugin directory to browse the same
catalog. Invoke a packaged skill with its plugin name, such as
`$engineering:guided-review`.

For an existing Git marketplace, run `codex plugin marketplace upgrade zewelor`.
Install the packages you use, then remove the former bundle with
`codex plugin remove agent-skills@zewelor`.

To install a single skill, run
`npx skills add zewelor/agents-skills --skill <name>`. Use
`npx skills add zewelor/agents-skills --list --full-depth` to see both packaged
and standalone skills.

## Common choices

- **A GitHub Actions workflow needs changing.** Use `github-actions-maintainer`
  for triggers, permissions, job selection, and publishing. For a specific failed
  check on an open PR, `gh-fix-ci` looks up the check and reads available job logs.
  [OpenAI `gh-fix-ci`](https://github.com/openai/skills/tree/main/skills/.curated/gh-fix-ci)
- **A Git change needs review or cleanup.** Use `guided-review` to decide whether
  a scoped Git package is ready to commit, `adversarial-review` for an independent
  challenge, or `quality-review` for complexity and regression coverage. Use
  `gh-address-comments` to work through comments already posted on an open PR.
  Once the work has landed, `cleanup-worktree` verifies integration and removes a
  linked worktree; `work-cleanup` (in development) is its intended successor for
  branch and worktree cleanup.
  [OpenAI `gh-address-comments`](https://github.com/openai/skills/tree/main/skills/.curated/gh-address-comments)
- **A task needs a clearer finish line or next step.** Use `goal-design` to define
  the outcome and evidence required for acceptance, `own-it` to carry out the
  authorized work through that endpoint, or `what-next` to check what remains in
  an ongoing task.
- **There are several Linear issues to choose from.** Invoke `$pick-linear-issue` to
  compare candidates, decide what to take on, and start the chosen work in the
  relevant repositories when asked.
- **An issue or failure needs a decision.** Use `judge-it` to triage a reported
  issue or weigh whether a proposed change deserves work. Use `tech-retro` after an
  engineering failure or repeated manual correction to pick the smallest verifiable
  safeguard.

## Use one project goal across decisions

Start where the decision is unclear. Use `north-star` for a recurring
trade-off and `goal-design` to define success for users and the subsystems
that contribute to it. When saving an agreed goal, keep it in the project's
existing guidance or link the authoritative record from there. Include the
check another agent can run. Keep proposals and current results separate.

For example, a ticket service wants more passengers to board on the first
scan without losing anyone who could already board. Compare the same paid
bookings before and after a change. Faster issuance helps diagnose problems.
It cannot justify a rollout if a previously successful passenger loses access.

- Ask `judge-it` to test a proposed change against that rule. When public
  implementations could inform the choice, use `web-research` to find
  alternatives and check the promising ones on the same local sample.
- Use `own-it` for authorized delivery and verification against the same rule.
- In this checkout, use [`$learn`](.agents/skills/learn/SKILL.md) to compare
  corrections across sessions. Check the user outcome separately when the
  agreed scope includes that evidence. Fewer interventions alone cannot
  establish a better boarding rate.

See the [project goal comparison](tests/project-goals.md) for a replay of
this handoff. The local retrospective is optional and requires explicit use.

## Skill catalog

### Engineering (`engineering`)

The plugin includes [GitHub Grep and DeepWiki MCP servers](plugins/engineering/mcp.json).
They are available across the plugin. Use only public information in queries.

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| [`goal-design`](plugins/engineering/skills/goal-design/SKILL.md) | Define project and subsystem success measures or review a task’s acceptance criteria. | Works across domains. Criteria need observable evidence, and creating a tracked goal requires an explicit request. |
| [`web-research`](plugins/engineering/skills/web-research/SKILL.md) | Find existing solutions and compare public implementations. | Uses the optional `researcher` role or a default subagent. Keeps the project decision with the main agent. |
| [`edit-justfile`](plugins/engineering/skills/edit-justfile/SKILL.md) | Write or review just recipes and parameter completion. | Uses the active shell integration for value hints. |
| [`judge-it`](plugins/engineering/skills/judge-it/SKILL.md) | Triage a reported issue or decide whether a proposed change deserves work. | Verifies user impact and compares the smallest adequate fix against doing nothing or the full proposal. Read-only by default. |
| [`north-star`](plugins/engineering/skills/north-star/SKILL.md) | Establish, apply, or revisit a project decision principle. | Grounds the principle in concrete trade-offs and uses conversation history on request. |
| [`own-it`](plugins/engineering/skills/own-it/SKILL.md) | Own implementation, infrastructure work, or diagnosis through verified delivery. | Starts on explicit invocation (`$own-it`). The agreed endpoint and existing approvals determine how far it goes. |
| [`force-delegate`](plugins/engineering/skills/force-delegate/SKILL.md) | Delegate to native subagents or visible Herdr Spaces when requested by name. | Leave verified changes uncommitted for review by default. All implementers and independent diagnosis leads confirm reading `$engineering:own-it`. The coordinator owns review of split changes. Herdr Spaces use Codex defaults unless overridden. |
| [`what-next`](plugins/engineering/skills/what-next/SKILL.md) | Check what remains in an existing task and identify the next worthwhile action. | Checks current evidence against the agreed outcome and carries out remaining work already authorized. |
| [`pick-linear-issue`](plugins/engineering/skills/pick-linear-issue/SKILL.md) | Find and choose open Linear work for a project, repo, or queue. | Explicit invocation (`$pick-linear-issue`). Uses `force-delegate` to start authorized work in visible Herdr Spaces. |
| [`software-project-starter`](plugins/engineering/skills/software-project-starter/SKILL.md) | Define and bootstrap a small new project or MVP. | Starts from current user needs and chooses the tooling and checks they justify. |
| [`software-engineering`](plugins/engineering/skills/software-engineering/SKILL.md) | Simplify substantive code changes and audit regression tests. | Explicitly invoked (`$software-engineering`) for new abstractions, state models, recovery paths, or shared contracts; delegates final checks to `quality-review`. |
| [`guided-review`](plugins/engineering/skills/guided-review/SKILL.md) | Review a selected Git scope or prepare a coherent package for approval. | Full-scope review is read-only. Prepared packages require one independent review and explicit approval before commit. |
| [`adversarial-review`](plugins/engineering/skills/adversarial-review/SKILL.md) | Challenge a change or design with an independent reviewer. | Explicitly invoked or used in `$guided-review` rounds; `prompt` mode returns a standalone brief for a separate session. |
| [`quality-review`](plugins/engineering/skills/quality-review/SKILL.md) | Audit a code, test, or config change for needless complexity or weak regression coverage. | Read-only specialist review of a selected diff, invoked directly or at the end of `$software-engineering` and `$own-it`. |
| [`structural-review`](plugins/engineering/skills/structural-review/SKILL.md) | Find implicit state machines, weak invariants, and unclear ownership. | Returns evidence-backed design priorities and actionable follow-ups. |
| [`retro`](plugins/engineering/skills/retro/SKILL.md) | Review a coding session for evidence-backed improvements to the agent's working environment. | In Codex, invoke explicitly with `$engineering:retro`. Read-only. |
| [`tech-retro`](plugins/engineering/skills/tech-retro/SKILL.md) | Choose the smallest verifiable safeguard for an engineering failure or repeated correction. | Explicitly invoked (`$tech-retro`). Read-only by default; measures autofix impact before proposing wider migrations. |
| [`cleanup-worktree`](plugins/engineering/skills/cleanup-worktree/SKILL.md) | Verify integration and safely remove one linked Git worktree. | Invoked directly or by `$force-delegate` after integration. Handles Herdr workspaces and worktree-specific dev services while preserving branches and data. |

### Memory (`memory`)

Memory is now a separate plugin. If you used `$engineering:engineering-memory`,
refresh the Git marketplace and install `memory` to use `$memory:recall`.
Existing wiki and Atuin settings stay on the host. Installing the standalone
recall skill does not register MCP.

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| [`recall`](plugins/memory/skills/recall/SKILL.md) | Recall and verify past decisions, experiments and commands. | Ask “Why did we choose this?” or “Check my memory setup.” Records lessons only on request. |

Use `$memory:recall setup` to connect a Git wiki, local Atuin Threads, or both.
`$memory:recall doctor` checks the setup without changing it.
`$memory:recall sync` updates the wiki. QMD is optional.

#### Atuin Threads on a new machine

Starting with 0.2.0, Memory registers one optional Codex MCP server,
`atuin_ai`. It runs `atuin-ai mcp` on startup, so make sure the wrapper on
Codex's PATH is trusted and isolates conversations from ordinary shell history.
The plugin does not install Atuin, start a daemon, enable capture or import
sessions. Follow [local setup](plugins/memory/skills/recall/references/setup.md#connect-local-conversations)
to check the host first. For wiki-only use, a missing wrapper can produce an
MCP startup warning. Recall still loads. To suppress the launch, use this
override in your Codex profile if you have no existing entry:

```toml
[mcp_servers.atuin_ai]
command = "atuin-ai"
args = ["mcp"]
enabled = false
```

Remove the whole override to use the plugin again. A host entry with the
same name replaces the plugin settings, including the tool filter. Check
`codex mcp list` for aliases and migrate redundant entries after checking
isolation. Avoid `codex mcp add` and `atuin threads setup` for this plugin.

After checking the wrapper and existing registrations, install or upgrade:

```bash
codex plugin marketplace upgrade zewelor
codex plugin add memory@zewelor
```

After installing, open a fresh session from your usual launcher. Check
`codex mcp get atuin_ai` for the wrapper and exactly `atuin_threads_search`,
`atuin_threads_list` and `atuin_threads_read`. Run `$memory:recall doctor`
to check actual tool visibility and daemon access. A working shell command
does not establish that the launcher sees the wrapper or that MCP is ready.

Codex filters tools on the client. Project filtering can still expose other
paths and match counts to the model. Use separate indexes for confidential
projects. Retrieved excerpts enter model context.

Memory uses the [Codex plugin format](https://developers.openai.com/codex/plugins/build)
because the [portable MCP schema](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json)
does not accept `enabled_tools`. Verified with Codex CLI 0.180.0.
Removing the plugin leaves the wiki and any host MCP server in place.

### Infrastructure (`infra`)

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| [`github-actions-maintainer`](plugins/infra/skills/github-actions-maintainer/SKILL.md) | Design, maintain, or diagnose GitHub Actions workflow behavior. | Focus on triggers, workflow configuration, permissions, required checks, runners, and publication. |
| [`renovate-maintainer`](plugins/infra/skills/renovate-maintainer/SKILL.md) | Diagnose or change dependency discovery and update policy. | Focus on Renovate managers, presets, or package rules. |
| [`docker`](plugins/infra/skills/docker/SKILL.md) | Build and troubleshoot images or configure container runtime behavior. | Focus on the image, container, or Compose runtime. Use workflow guidance when the question is how CI runs it. |

### Ruby and Rails (`ruby-rails`)

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| [`ruby-refactor`](plugins/ruby-rails/skills/ruby-refactor/SKILL.md) | Simplify Ruby code and improve its design. | Preserve observable behavior. |
| [`ruby-optimise`](plugins/ruby-rails/skills/ruby-optimise/SKILL.md) | Investigate and improve Ruby runtime performance. | Use profiling or workload evidence and verify that behavior is preserved. |
| [`ce-dhh-rails-style`](plugins/ruby-rails/skills/ce-dhh-rails-style/SKILL.md) | Apply DHH and 37signals Rails conventions. | Use when the project adopts that style or the user requests it. |

### Planning and Writing (`planning-and-writing`)

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| [`in-your-own-words`](plugins/planning-and-writing/skills/in-your-own-words/SKILL.md) | Confirm what the user wants and surface unresolved decisions. | A standalone invocation returns the shared understanding and waits. |
| [`yellow-duck`](plugins/planning-and-writing/skills/yellow-duck/SKILL.md) | Talk through one open technical decision. | Invoke `$planning-and-writing:yellow-duck` for one question at a time until you have a criterion or next step. |
| [`be-ambitious`](plugins/planning-and-writing/skills/be-ambitious/SKILL.md) | Rewrite an existing task or prompt to demand stronger evidence and verification. | Explicitly invoked (`$be-ambitious`). Preserves the original scope. |
| [`be-delusional`](plugins/planning-and-writing/skills/be-delusional/SKILL.md) | Set a substantially more ambitious target with objective verification. | Rewrites the prompt with an explicit stopping point and waits for approval before execution. |
| [`move-37`](plugins/planning-and-writing/skills/move-37/SKILL.md) | Look for a high-leverage alternative to the strongest conventional approach. | Searches five dimensions once, may recommend the conventional approach, and waits for choice before execution. |
| [`handoff`](plugins/planning-and-writing/skills/handoff/SKILL.md) | Produce a message to paste into a fresh session. | Explicitly invoked (`$handoff`). Carries verified state, constraints, and the next session's focus. |
| [`explain`](plugins/planning-and-writing/skills/explain/SKILL.md) | Explain a concept, code path, or system behavior with examples or visuals. | The deliverable is understanding. |
| [`writing-for-agents`](plugins/planning-and-writing/skills/writing-for-agents/SKILL.md) | Write or review instructions another agent will follow. | Covers reusable prompts, `AGENTS.md`, `SKILL.md`, and agent-facing specs. |
| [`deep-research`](plugins/planning-and-writing/skills/deep-research/SKILL.md) | Prepare a prompt to run in a separate Deep Research tool. | Explicitly invoked (`$deep-research`). Copies an anonymized, paste-ready prompt to the clipboard instead of running research. |

### Reverse engineering (`reverser`)

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| [`android-reversing`](plugins/reverser/skills/android-reversing/SKILL.md) | Inspect APKs, DEX, resources, JNI boundaries, or Flutter Dart AOT. | Uses the plugin's offline Android toolchain. Routes ordinary native implementations to `ghidra-reversing`. |
| [`ghidra-reversing`](plugins/reverser/skills/ghidra-reversing/SKILL.md) | Inspect native binaries and verify decompiler output against disassembly. | Uses the plugin's headless Ghidra MCP service. Annotations require authorization. |

### Media (`media`)

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| [`transcribe`](plugins/media/skills/transcribe/SKILL.md) | Transcribe local audio, video, or public media URLs. | Runs a read-only dependency preflight before using Groq as the current backend. Returns timestamped lines by default. |

### Standalone skills

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| [`agy`](skills/agy/SKILL.md) | Consult Antigravity CLI (AGY) with Neon High or delegate an authorized edit. | Text opinions can use the local login with host and sharing approval. Required reviews, file access and edits run in verified isolation. |
| [`home-assistant-config-ops`](skills/home-assistant-config-ops/SKILL.md) | Inspect Home Assistant drift, validate config, or verify an approved rollout. | Use the project's deployment details and the actual runtime. Deployment and restart require authorization. |
| [`linkding`](skills/linkding/SKILL.md) | Search or manage the user's Linkding bookmarks. | Requires an authenticated local Linkding CLI. |
| [`miniflux`](skills/miniflux/SKILL.md) | Read feeds, entries, categories, or counts from Miniflux. | Requires configured API access and operates read-only. |

### Skills in development

| Skill | Use it for | Scope and assumptions |
| --- | --- | --- |
| `work-cleanup` | Verify completed work and clean up its branches or worktree. | Requires evidence that the exact change landed and any required delivery checks passed. Merges only when requested. |

## Credits

`web-research` draws on [Matt Pocock's research skill](https://github.com/mattpocock/skills/blob/58af1d77d729302e277e034758973e42561a63f8/skills/engineering/research/SKILL.md) for fresh-context delegation and primary-source checks.

`retro` is an MIT-licensed adaptation of [Matt Pocock's session retrospective](https://github.com/mattpocock/skills/blob/58af1d77d729302e277e034758973e42561a63f8/skills/engineering/retro/SKILL.md).

`be-delusional` and `move-37` are MIT-licensed adaptations of
[DannyMac180/skills](https://github.com/DannyMac180/skills/tree/e66d46a476ecf4ea609a03916fc273511761273e).
The upstream `be-delusional` credits [Lauren Tan's post about ambitious prompts](https://x.com/poteto/status/2126754224843473374).
`move-37` takes its name from [AlphaGo's 37th move in its second game against Lee Sedol](https://deepmind.google/research/alphago/).
`be-ambitious` applies the Depth prompt from [Felix Rieseberg's essay](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/#depth).
`agy`'s launcher script is an MIT-licensed adaptation of
[yuting0624/antigravity-for-claude-code](https://github.com/yuting0624/antigravity-for-claude-code).

`ce-dhh-rails-style` draws inspiration from [Marc Köhlbrugge's unofficial 37signals/DHH Rails style guide](https://github.com/marckohlbrugge/skills#reference-guide).
The upstream guide is LLM-generated, may contain inaccuracies, and has no
37signals endorsement. It identifies Fizzy examples as O'Saasy-licensed.
The skill's instructions on user priorities, task follow-through, and
proportionate verification draw on the [GPT-6 Astra prompting guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6-astra).

## Maintaining the catalog

Check the closest entries and upstream alternatives when proposing a new skill
or expanding an existing one. Update this catalog when a skill's purpose,
boundary, or replacement changes. Keep workflow details and prerequisites in
the skill itself. See [AGENTS.md](AGENTS.md) for authoring and validation.

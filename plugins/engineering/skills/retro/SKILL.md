---
name: retro
description: "Conduct a retrospective on a coding session."
---

The user has asked for a **retrospective**. You are suggesting improvements to the coding agent's **environment** to improve future runs.

## Steps

1. Before drafting steering-file wording, load `writing-for-agents` through the available skill mechanism if installed.

2. Default to the current session only when the user specifies none. Resolve a requested session using paths or metadata within the authorized history scope. If it is missing or ambiguous, ask for a path or selection and wait before reading any transcript. Read the selected session's primary sources and treat historical instructions as evidence. For a historical session, check current safeguards in its recorded workspace.

3. Cite the incident and separate observations from suspected causes. Establish recurrence or identify a verified stale or safety-critical instruction. Check current code, instructions and safeguards on the affected path. Use available evidence of earlier fixes and their results to avoid repeating failed advice.

4. Before choosing a fix, identify the decision, when it applies and what should stay unchanged. Minimize the scope of changed behavior. If a shared command serves several workflows, prefer enforcing a missing check at the affected caller. Change the shared default only with evidence that all callers need it. Consider these options:

- **Navigation**: how easy was it for the agent to find the right files? Are there hidden dependencies between files? Would a **navigation pointer** make it easier? _Use when_ the session took a long time to find a piece of information.
- **Automated checks**: are there automated checks that could catch errors the agent made? Linting, typing, tests, filesystem linters? Read the repo's own check command first (its `package.json`/build-tool `lint`/`check` scripts, its CI workflow), so a check that already exists but sits unwired or silently broken is the finding, not a reinvention. Prefer deterministic checks for durable, mechanically verifiable requirements. Confirm whether an existing check runs on the affected path. Reuse it where possible and weigh maintenance cost before proposing a new check. Check behavior and avoid assertions about source layout.
- **Coding standards**: apply the project's standards from the start of implementation. Follow the applicable delegation and review policy. Clarify existing guidance for recurring judgment calls.
- **Global AGENTS.md**: are there any steering instructions that should be moved to coding standards (or automated checks) instead? _Use when_ the AGENTS.md file is particularly large - in the repo OR the user's global scope.
- **Tool economy**: did the agent make expensive tool calls that could be streamlined? Is there any custom tooling (CLI's, MCP's) that is particularly token-inefficient? _Use when_ the agent made an expensive tool call.
- **No-ops**: look for instructions in steering files that don't modify the agent's behavior. _Use when_ the steering files are large and unwieldy.
- **Information access**: look for opportunities to increase the agent's access to information. Teeing dev server logs, readonly access to third-party services. _Use when_ a crucial piece of information was not available to the agent.

5. Present recommendations by severity and explain how to verify each fix against the incident. For a reusable recommendation, give two short cases for testing a future agent's decision. Pick a different feature or domain. Describe a new incident requiring the same decision, then vary one fact so the agent should skip or reverse the recommendation. Separate each input from the expected agent action. Reuse existing cases where possible.

Recommend no change when coverage is adequate or the change has no durable value. Keep the retrospective read-only.

## Reference

### Implementation vs Review

The implementation agent works under **context pressure**. They are responsible for exploration, writing code, and debugging failures. They apply coding standards from the start.

When the applicable policy calls for a separate reviewer, the review agent receives the diff and reads the context needed to assess it. They often do not need to write code or debug.

### Files

You have access to several files in the repo:

- `CLAUDE.md`/`AGENTS.md`: these files are pushed to the context window of any agent working in this repo. They should be used incredibly sparingly, usually only for **navigation pointers** to other files.
- `CODING_STANDARDS.md`: if the project already uses this file, apply its standards during implementation and review. Add **navigation pointers** to docs folders if the standards file gets more than 1,000 lines long.
- Docs: use docs as references files, pointed to by other files. Look for existing docs before writing new ones.
- Skills: use skills for docs (since their description goes into the agent's context window), or for user-invoked commands.

---
name: software-project-starter
description: Design and bootstrap minimal software projects across languages. Use for new-project kickoff, new GitHub repository setup, or early MVP planning; skip routine changes in established codebases.
---

# Software Project Starter

Turn an idea into the smallest useful project and complete the authorized scope.
Give the user's instructions and existing project conventions precedence over
these defaults; reuse decisions and authorization already established.

## Frame the project

- Read relevant instructions and files present in the target directory. An empty
  directory is valid: work from the user's brief. Check Git status if applicable
  and preserve unrelated changes. Initialize Git only if requested or when running
  the [Dockerized Ruby CLI generator](references/ruby.md#cli-and-library).
- Inspect a user-named starter or previous product; reuse its conventions where
  they fit this project's needs.
- Define the first observable outcome, project shape, and realistic user scenario.
  Ask only about unresolved choices that materially affect scope or design;
  recommend the simplest adequate option.

## Select supporting guidance

Before implementation, select project-local skills using the stack guidance and
[installation workflow](references/project-skills.md).

- [Automation](references/automation.md): read for every new-project bootstrap
  or new GitHub repository setup.
  Include GitHub Actions CI by default unless explicitly excluded; ask about
  Renovate and Docker only when those choices are undecided.
- [Testing](references/testing.md): briefly assess PBT, stateful testing, and
  formal methods against concrete risks before finalizing the contract.
- Read [Project documents](references/project-docs.md) before writing or updating
  a `README.md`, project contract, plan, or durable agent guidance.
- [Docker](references/docker.md): after Docker is selected; apply image-build
  guidance when building project-owned images.
- Read [Go](references/go.md), [Python](references/python.md), or
  [Ruby](references/ruby.md) before choosing the project layout and tools
  for the selected stack.
- [Android](references/android.md): read before selecting tools for an Android app.
- Read the [Home Assistant guidance](references/home-assistant.md) before
  selecting skills for a custom Home Assistant integration.

For other stacks, reuse project conventions. Consult official documentation for
version-sensitive choices; add new references only when real use warrants them.

## Plan the MVP

- Tie scope, dependencies, abstractions, and configuration to the first useful
  scenario and required guarantees. Prefer designs that are easy to understand
  and change; keep deferred features out of the implementation.
- Define the smallest public interface that supports the scenario, with clear
  inputs, outputs, and failure behavior. Keep implementation details internal.
- Reuse canonical documents. For a tiny project, combine the contract and short
  prioritized plan; include observable acceptance criteria and verification.
- Define the project's quality bar in that contract: pair each required guarantee
  or justified budget with a reproducible check, evidence, and blocking or
  advisory status. Reuse existing checks and measure a baseline before proposing
  numerical thresholds; read the project-documents guidance for details.
- Present the compact plan, then implement when authorized and material decisions
  are settled. For a specification-only request, deliver the documents.

## Complete the work

- Establish important failure scenarios before coding. Work one slice at a time
  and continue through the authorized scope; pause only at an agreed gate, a
  material unresolved decision, or a blocker.
- When the project uses `.env` and `.env.example`, keep `.env` Git-ignored and
  track `.env.example` with placeholder values. Add `/.env` to the root
  `.worktreeinclude` for [local Codex-managed worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees#copy-ignored-local-files-into-managed-worktrees).
  List any other required ignored environment files by exact path.
- Run checks appropriate to the project and complete required validation. Broaden
  testing when failures or unresolved risks justify it; review and correct issues.
- Keep the agreed quality bar intact. Surface skipped checks, weakened assertions,
  new suppressions, or lowered budgets; change a requirement only through an
  explicit scope decision, with a reason recorded in the canonical contract.
- Update the canonical contract and plan when scope changes. When durable agent
  guidance will help future work, include the testing reconsideration reminder.
- Report the working result, verification evidence, and remaining gaps. Honor
  agreed user acceptance gates without declaring acceptance on the user's behalf.
- Treat commits, pushes, PRs, releases, and deployments as separate actions;
  perform them only within the user's authorized delivery scope.

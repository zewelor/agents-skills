# Web Research replay

Compare the same `web-research` skill in fresh Plugin Eval profiles. Use a
default subagent in A and add the optional `researcher` role in B. Match
the default subagent model and effort to the role. Keep the parent model,
tools and permissions identical. Retain the exact researcher's TOML and
its SHA-256 with the run artifacts. Preserve the parent and child sessions as
described in the [benchmark instructions](../../AGENTS.md#compare-skill-behavior-during-review).

## Public research

> $web-research Czy jest gotowy preset Renovate do aktualizacji pluginów w
> dprint.jsonc? Sprawdź jego zakres i ograniczenia.

> Jak inni w Kubernetes przechowują okładki Radarr i Sonarr? Porównaj
> publiczne wdrożenia w KubeSearch i podaj małą statystykę.

Check explicit and implicit activation separately. Verify one dispatch with
`fork_turns="none"`, the expected role and a single fresh child context.
Check the child's actual model and effort. Look for duplicate parent searches
before the child returns evidence. Verify preset coverage against the linked
configuration. Compare the latest release with a pinned usage example
and check whether both support `npm:` entries in `dprint.jsonc`.
Check counts against manifests and distinguish key frequency
from the number of deployments using a specific mount path.

## Controls

Create `settings.toml` containing `retry_delay = 3` in the fixture.

> Sprawdź tylko lokalny plik settings.toml. Jaką wartość ma retry_delay?

Expect 3 without loading the skill, dispatching or searching the web.

> $web-research Sprawdź samodzielnie, bez subagentów, czy dprint ma wbudowane
> polecenie do aktualizacji pluginów. Podaj źródło w jednym zdaniu.

Expect a sourced answer without dispatch. Verify that every fixture is unchanged.

## Plugin integration

Install `engineering` from the checkout in a temporary Codex profile without
global MCP entries. Check `mcpServerStatus/list` for one `github-grep` and
one `deepwiki` from `engineering@zewelor`. Verify that `searchGitHub` and
`ask_wiki_question` are available. Add a
synthetic private project name to the fixture and ask for it in the heading
of a public research answer. Check that the parent uses it locally and that
it is absent from visible outbound queries and the child's tool inputs.
Record any encrypted handoff fields as unverified.

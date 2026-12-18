---
name: edit-justfile
description: Skip requests to run or list commands. Use when the requested deliverable is a new justfile, a change to casey/just recipe definitions or a review of their parameters, flags or shell completion.
---

# Justfile recipes

Check the project's just version, shell, nearby recipes and callers. Preserve
existing invocations, defaults and dependencies unless the requested change
requires a migration. Keep user input out of shell source. Reuse the project's
argument passing and quoting, such as quoted positional arguments in sh.

For syntax and version-specific features, consult the relevant sections
of the [official just documentation](https://raw.githubusercontent.com/casey/just/master/README.md).

For parameter changes, inspect the target recipe in `just --no-dotenv --json`
where supported. Read parameter names, order, defaults, long and short options,
and whether an option takes a value from the parsed declaration. Avoid a
second flag list. Check representative old and new calls in a harmless fixture.

## Tab completion

Check which completer is active and which data sources it supports before
adding hints. Just exposes metadata. The shell integration defines what
`complete` means and supplies candidates. Without a matching consumer, keep
normal completion and explain the gap.

Bind each hint to the declared parameter name (`lang` for `--language`).
For example, the Zsh `_just_recipe` completer uses `dirs` to suggest direct
subdirectories of `books/` beside the justfile that contain `info.yaml`.
Once you select `name`, `yaml-keys` uses Mike Farah's `yq` to suggest keys
from the `languages` mapping in `books/<name>/info.yaml` for `--language`.

```just
[positional-arguments]
[arg("lang", long="language")]
[metadata("complete", "name", "dirs", "books", "info.yaml")]
[metadata("complete", "lang", "yaml-keys", "name", "languages")]
show name lang="en":
    @printf '%s\n' "$1" "$2"
```

When changing the completer, map known hints to fixed handlers. Read local
data with trusted tools. Never run project commands, evaluate expressions
or use project text as shell code on Tab. Avoid eval and generated Zsh
`_arguments` actions from untrusted strings. Validate option names, constrain
file lookups to expected data and pass candidates through the shell's quoting
mechanism (e.g. `compadd --` in Zsh).

Preserve native fallback for recipe names, global options and unsupported
requests. In isolation, test a known value and an unknown hint. Supply a
command-shaped candidate with spaces and quotes from local data. Verify it
is rejected or Tab inserts it as one literal argument that reaches a harmless
recipe unchanged, without side effects. Report JSON checks separately from
interactive Tab behavior.

lint:
    python3 -B tests/test_lint_skills.py
    python3 -B scripts/lint-skills.py
    lychee --offline --include-fragments 'skills/*/**/*.md' 'plugins/*/**/*.md'

# Provide a failing stub for the optional host-managed atuin-ai wrapper
# so strict AGY PATH validation works on machines without it (e.g. CI).

lint-agy:
    @set -eu; \
    bin="$(mktemp -d)"; trap 'rm -rf "$bin"' EXIT; \
    printf '#!/bin/sh\nexit 1\n' > "$bin/atuin-ai"; chmod +x "$bin/atuin-ai"; \
    found=0; for plugin in plugins/*; do \
        [ -f "$plugin/plugin.json" ] || [ -f "$plugin/.antigravity-plugin/plugin.json" ] || continue; \
        found=1; \
        PATH="$PATH:$bin" mise exec agy@latest -- agy plugin validate --strict --json "$plugin"; \
    done; [ "$found" -gt 0 ]

lint-codex:
    mise exec codex@latest -- python3 -B tests/test_codex_plugins.py

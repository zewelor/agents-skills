lint:
    python3 -B tests/test_lint_skills.py
    python3 -B scripts/lint-skills.py
    lychee --offline --include-fragments 'skills/*/**/*.md' 'plugins/*/**/*.md'

lint-agy:
    @found=0; for plugin in plugins/*; do \
        [ -f "$plugin/plugin.json" ] || [ -f "$plugin/.antigravity-plugin/plugin.json" ] || continue; \
        found=1; \
        mise exec agy@latest -- agy plugin validate --strict --json "$plugin" || exit 1; \
    done; [ "$found" -gt 0 ]

lint-codex:
    mise exec codex@latest -- python3 -B tests/test_codex_plugins.py

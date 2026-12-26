lint:
    python3 -B tests/test_lint_skills.py
    python3 -B scripts/lint-skills.py
    lychee --offline --include-fragments 'skills/*/**/*.md' 'plugins/*/**/*.md'

lint-agy:
    @for manifest in plugins/*/plugin.json; do \
        mise exec agy@latest -- agy plugin validate --strict --json "${manifest%/*}" || exit 1; \
    done

lint-codex:
    mise exec codex@latest -- python3 -B tests/test_codex_plugins.py

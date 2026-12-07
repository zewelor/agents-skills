lint:
    python3 -B scripts/lint-skills.py
    lychee --offline --include-fragments 'skills/*/**/*.md' 'plugins/*/**/*.md'

lint-agy:
    mise exec agy@latest -- agy plugin validate --strict --json ./plugins/engineering

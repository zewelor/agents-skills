lint:
    python3 -B scripts/lint-skills.py
    lychee --offline --include-fragments 'skills/*/**/*.md' 'plugins/*/**/*.md'

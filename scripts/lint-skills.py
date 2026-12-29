import json
import re
import runpy
import sys
from pathlib import Path

import yaml


# Codex 0.180.0 applies this limit in host_prompt.rs. See the definition in render.rs.
# https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/ext/skills/src/render.rs#L22
MAX_SKILL_PROMPT_BYTES = 8_000


validate_skill = runpy.run_path(
    '.agents/skills/skill-creator/scripts/quick_validate.py'
)['validate_skill']


class UniqueKeyLoader(yaml.SafeLoader):
    def compose_mapping_node(self, anchor):
        node = super().compose_mapping_node(anchor)
        keys = set()
        for key_node, _ in node.value:
            if not isinstance(key_node, yaml.ScalarNode):
                continue
            key = (key_node.tag, key_node.value)
            if key in keys:
                line = key_node.start_mark.line + 1
                raise yaml.YAMLError(f'duplicate key {key_node.value!r} on line {line}')
            keys.add(key)
        return node


def lint_skill(directory, qualified_names):
    skill = directory / 'SKILL.md'
    valid, detail = validate_skill(directory)
    if not valid:
        yield f'{skill}: {detail}'
        return

    parts = re.split(r'^---$', skill.read_text(), maxsplit=2, flags=re.MULTILINE)
    if len(parts) != 3:
        yield f'{skill}: frontmatter delimiters must be on their own lines'
        return
    try:
        frontmatter = yaml.load(parts[1], Loader=UniqueKeyLoader)
    except yaml.YAMLError as error:
        yield f'{skill}: invalid frontmatter ({error})'
        return
    if frontmatter['name'] != directory.name:
        yield f'{skill}: name must match the directory ({directory.name})'
    if not frontmatter['description'].strip():
        yield f'{skill}: description must be nonempty'

    metadata = directory / 'agents/openai.yaml'
    try:
        interface = yaml.load(metadata.read_text(), Loader=UniqueKeyLoader)['interface']
    except (OSError, yaml.YAMLError, KeyError, TypeError) as error:
        yield f'{metadata}: expected an interface mapping ({error})'
        return
    if not isinstance(interface, dict):
        yield f'{metadata}: interface must be a mapping'
        return

    name = interface.get('display_name')
    if not isinstance(name, str) or not name.strip():
        yield f'{metadata}: interface.display_name must be a nonempty string'

    description = interface.get('short_description')
    if (
        not isinstance(description, str)
        or not description.strip()
        or not 25 <= len(description) <= 64
    ):
        yield f'{metadata}: interface.short_description must have 25–64 characters'

    prompt = interface.get('default_prompt')
    references = [f'${directory.name}']
    if directory.parts[0] == 'plugins':
        if directory in qualified_names:
            references.append(qualified_names[directory])
        if (directory.parent.parent / 'plugin.json').is_file():
            size = skill.stat().st_size
            if size > MAX_SKILL_PROMPT_BYTES:
                yield (
                    f'{skill}: {size} bytes exceeds the Codex Agent Plugin limit '
                    f'of {MAX_SKILL_PROMPT_BYTES} bytes. Move details to linked references.'
                )
    names = list(map(re.escape, references))
    names[0] += r'(?!:[a-z0-9-])'  # A short name may be another plugin's prefix.
    mention = rf'(?:{"|".join(names)})(?![\w-])'
    if not isinstance(prompt, str) or not re.search(mention, prompt):
        yield f'{metadata}: interface.default_prompt must mention {" or ".join(references)}'

    # Reserve $plugin:skill even inside code examples. Shell authors can
    # disambiguate variables with braces, regardless of Markdown or quoting.
    for path in [*directory.rglob('*.md'), metadata]:
        for number, line in enumerate(path.read_text().splitlines(), 1):
            for match in re.finditer(r'\$([a-z0-9-]+):([a-z0-9-]+)(?![\w-])', line):
                if match[0] in qualified_names.values():
                    continue
                message = f'{path}:{number}: unknown plugin skill {match[0]}'
                if re.fullmatch(r'[a-z][a-z0-9]*', match[1]):
                    message += f' (for a shell variable, use ${{{match[1]}}}:{match[2]})'
                yield message


directories = sorted(
    path for path in [*Path('skills').glob('*'), *Path('plugins').glob('*/skills/*')]
    if path.is_dir() and not path.name.startswith('.')
)
errors = []
plugins = {}
for plugin in sorted({d.parent.parent for d in directories if d.parts[0] == 'plugins'}):
    manifest = plugin / 'plugin.json'
    if not manifest.is_file():
        manifest = plugin / '.codex-plugin/plugin.json'
    try:
        name = json.loads(manifest.read_text())['name']
        if not isinstance(name, str) or not name.strip():
            raise ValueError('expected a nonempty plugin name')
    except (OSError, ValueError, KeyError, TypeError) as error:
        errors.append(f'{manifest}: invalid plugin manifest ({error})')
        continue
    plugins[plugin] = name

qualified_names = {
    d: f'${plugins[d.parent.parent]}:{d.name}' for d in directories if d.parent.parent in plugins
}
for directory in directories:
    errors.extend(lint_skill(directory, qualified_names))
if errors:
    sys.exit('\n'.join(errors))

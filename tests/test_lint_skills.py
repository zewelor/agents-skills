"""Exercise the CLI against both plugin formats and standalone skills."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def lint(root):
    return subprocess.run(
        [sys.executable, '-B', ROOT / 'scripts/lint-skills.py'],
        cwd=root, capture_output=True, text=True,
    )


class SkillLint(unittest.TestCase):
    def test_incomplete_plugins(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.agents').symlink_to(ROOT / '.agents', target_is_directory=True)
            for name in ('missing', 'broken'):
                (root / 'plugins' / name / 'skills/draft').mkdir(parents=True)
            (root / 'plugins/broken/plugin.json').write_text('{')

            result = lint(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('Traceback', result.stderr)
            self.assertIn('plugins/broken/plugin.json', result.stderr)
            self.assertIn('plugins/missing/skills/draft/SKILL.md: SKILL.md not found', result.stderr)

    def test_qualified_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.agents').symlink_to(ROOT / '.agents', target_is_directory=True)
            for manifest, name in [('modern/plugin.json', 'engineering'),
                                   ('legacy/.codex-plugin/plugin.json', 'old-tools')]:
                path = root / 'plugins' / manifest
                path.parent.mkdir(parents=True)
                path.write_text('{"name": "' + name + '"}')
            for location, name in [('plugins/modern', 'own-it'),
                                   ('plugins/legacy', 'engineering'),
                                   ('plugins/legacy', 'check'), ('.', 'demo')]:
                skill = root / location / 'skills' / name
                (skill / 'agents').mkdir(parents=True)
                (skill / 'agents/openai.yaml').write_text(
                    'interface:\n  display_name: Demo\n'
                    '  short_description: Demonstrate a valid skill prompt\n'
                    f'  default_prompt: Use ${name} with $engineering:own-it.\n'
                )
                (skill / 'SKILL.md').write_text(
                    f'---\nname: {name}\ndescription: Demonstrate\n---\n'
                    'Run `$old-tools:check` with "$IMAGE:latest".\n'
                )
            reference = skill / 'references' / 'dispatch.md'
            reference.parent.mkdir()
            reference.write_text(
                'Run `docker pull "${image}:latest"`.\n'
                '```bash\ndocker pull "${engineering}:latest"\n```\n'
                '```graphql\nquery($owner:String!, $repo:String!) { viewer { login } }\n```\n'
                'Read $engineering:own-it and `$old-tools:check setup`.\n'
            )
            result = lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)

            for path, target, example in [
                (reference, '$engineering:own-itt', 'Read {}.'),
                (reference, '$engineering:own-itt', 'Set `{{"prompt":"{}"}}`.'),
                (reference, '$image:latest', 'Run `docker pull "{}"`.'),
                (skill / 'SKILL.md', '$modern:own-it', 'Use `{} setup`.'),
                (skill / 'agents/openai.yaml', '$engineering:check', 'Use {}.'),
                (root / 'plugins/modern/skills/own-it/SKILL.md', '$eng:own-itt', 'Use "{}".'),
            ]:
                with self.subTest(target=target, example=example):
                    original = path.read_text()
                    path.write_text(original.rstrip() + ' ' + example.format(target) + '\n')
                    result = lint(root)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(
                        f'{path.relative_to(root)}:{len(original.splitlines())}: '
                        f'unknown plugin skill {target}', result.stderr,
                    )
                    if target == '$image:latest':
                        self.assertIn('${image}:latest', result.stderr)
                    path.write_text(original)

            # A different plugin's name can coincide with this skill's short name.
            metadata = root / 'plugins/legacy/skills/engineering/agents/openai.yaml'
            header = metadata.read_text().partition('default_prompt:')[0]
            metadata.write_text(header + 'default_prompt: Use $engineering:own-it.\n')
            result = lint(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('must mention $engineering or $old-tools:engineering', result.stderr)

            for prompt in ('$engineering: write a plan.', '$old-tools:engineering:write a plan.'):
                with self.subTest(prompt=prompt):
                    metadata.write_text(header + f'default_prompt: "Use {prompt}"\n')
                    result = lint(root)
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_codex_plugin_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.agents').symlink_to(ROOT / '.agents', target_is_directory=True)
            for manifest in ('modern/plugin.json', 'legacy/.codex-plugin/plugin.json'):
                path = root / 'plugins' / manifest
                path.parent.mkdir(parents=True)
                path.write_text('{"name": "example"}')

            for location in ('plugins/modern', 'plugins/legacy', '.'):
                skill = root / location / 'skills/demo'
                (skill / 'agents').mkdir(parents=True)
                (skill / 'agents/openai.yaml').write_text(
                    'interface:\n  display_name: Demo\n'
                    '  short_description: Demonstrate a valid skill prompt\n'
                    '  default_prompt: Use $demo to demonstrate\n'
                )
                content = b'---\nname: demo\ndescription: Demonstrate\n---\n'
                budget = 8000 if location == 'plugins/modern' else 8001
                (skill / 'SKILL.md').write_bytes(content.ljust(budget - 2) + 'ą'.encode())

            result = lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            target = root / 'plugins/modern/skills/demo/SKILL.md'
            target.write_bytes(target.read_bytes() + b'\n')
            result = lint(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('plugins/modern/skills/demo/SKILL.md', result.stderr)
            self.assertIn('8001', result.stderr)
            self.assertIn('8000', result.stderr)


if __name__ == '__main__':
    unittest.main()

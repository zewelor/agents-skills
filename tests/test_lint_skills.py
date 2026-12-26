"""Exercise the CLI against both plugin formats and standalone skills."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SkillPromptLimit(unittest.TestCase):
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

            def lint():
                return subprocess.run(
                    [sys.executable, '-B', ROOT / 'scripts/lint-skills.py'],
                    cwd=root, capture_output=True, text=True,
                )

            result = lint()
            self.assertEqual(result.returncode, 0, result.stderr)
            target = root / 'plugins/modern/skills/demo/SKILL.md'
            target.write_bytes(target.read_bytes() + b'\n')
            result = lint()
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('plugins/modern/skills/demo/SKILL.md', result.stderr)
            self.assertIn('8001', result.stderr)
            self.assertIn('8000', result.stderr)


if __name__ == '__main__':
    unittest.main()

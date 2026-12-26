"""Install local marketplace plugins without using a signed-in Codex profile."""

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def check_marketplace(home):
    def plugin(*args):
        output = subprocess.check_output(
            ['codex', 'plugin', *args, '--json'],
            cwd=home, env={'PATH': os.environ['PATH'], 'HOME': home, 'CODEX_HOME': home},
        )
        return json.loads(output)

    marketplace = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
    registered = {
        (entry['name'], Path(entry['source']['path']))
        for entry in marketplace['plugins']
        if entry['source']['source'] == 'local'
    }
    packages = set()
    for package in (ROOT / 'plugins').iterdir():
        for manifest in (package / 'plugin.json', package / '.codex-plugin/plugin.json'):
            if manifest.is_file():
                metadata = json.loads(manifest.read_text())
                if not metadata.get('name'):
                    raise ValueError(f'Missing plugin name in {manifest}')
                packages.add((metadata['name'], package.relative_to(ROOT)))
    if registered != packages:
        raise ValueError(f'Marketplace and plugin manifests disagree: {registered ^ packages}')

    name = plugin('marketplace', 'add', ROOT)['marketplaceName']
    for plugin_name, relative in sorted(registered):
        selector = f'{plugin_name}@{name}'
        print(f'Installing {selector}', flush=True)
        installed = Path(plugin('add', selector)['installedPath'])
        package = ROOT / relative
        for path in package.rglob('*'):
            if path.is_file():
                copy = installed / path.relative_to(package)
                if copy.read_bytes() != path.read_bytes():
                    raise ValueError(f'Installed file differs from {path}')
                if path.stat().st_mode & 0o100 and not copy.stat().st_mode & 0o100:
                    raise ValueError(f'Installed file lost execute permission: {path}')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as home:
        check_marketplace(home)

"""Install local marketplace plugins without using a signed-in Codex profile."""

import json
import os
import shutil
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


def check_local_update(home):
    repo = Path(home) / 'source'
    remote = 'https://example.invalid/skills.git'
    env = dict(PATH=os.environ['PATH'], HOME=home, CODEX_HOME=home,
               GIT_CONFIG_NOSYSTEM='1', GIT_ALLOW_PROTOCOL='file')

    def run(*args, check=True):
        return subprocess.run(args, cwd=home, env=env, check=check, capture_output=True)

    def plugin(*args):
        return json.loads(run('codex', 'plugin', *args, '--json').stdout)

    # Route the Git marketplace to a disposable local repository, even offline.
    git = ['git', '--no-pager', '-C', repo]
    run('git', '--no-pager', 'init', '--template=', '-b', 'main', repo)
    run(*git, 'config', '--global', f'url.{repo.as_uri()}.insteadOf', remote)
    for path in ('.agents/plugins', 'plugins/engineering', 'plugins/planning-and-writing'):
        shutil.copytree(ROOT / path, repo / path)
    run(*git, 'add', '.')
    run(*git, '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
        'commit', '-qm', 'Fixture')

    update = ROOT / 'scripts/update-local-plugins'
    run(update)
    plugin('marketplace', 'add', remote)
    run(update)
    if plugin('list', '--marketplace', 'zewelor')['installed']:
        raise ValueError('Update installed an absent plugin')

    copies = {}
    for name, skill in [('engineering', 'guided-review'), ('planning-and-writing', 'explain')]:
        installed = Path(plugin('add', f'{name}@zewelor')['installedPath'])
        path = Path('skills') / skill / 'SKILL.md'
        source = repo / 'plugins' / name / path
        source.write_text(source.read_text() + '\nUpdated instructions.\n')
        copies[installed / path] = source
    run(*git, '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
        'commit', '-qam', 'Update both plugins')
    run(update)
    for copy, source in copies.items():
        if copy.read_bytes() != source.read_bytes():
            raise ValueError(f'Installed skill was not refreshed: {copy}')

    repo.rename(Path(home) / 'offline')
    if run(update, check=False).returncode == 0:
        raise ValueError('Update masked an unavailable Git remote')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as home:
        check_marketplace(home)
    with tempfile.TemporaryDirectory() as home:
        check_local_update(home)

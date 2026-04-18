#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
INSTALLER = SKILL_ROOT / 'scripts' / 'install_grace_core_memory_1_0.py'
VALIDATOR = SKILL_ROOT / 'scripts' / 'validate_grace_core_memory_1_0.py'
BACKUP = SKILL_ROOT / 'scripts' / 'backup_grace_core_memory_1_0.py'


def find_package_script() -> Path:
    candidates = []
    env = os.environ.get('SKILL_CREATOR_PACKAGE_SCRIPT')
    if env:
        candidates.append(Path(env).expanduser())
    candidates.extend([
        Path.home() / '.nvm' / 'versions' / 'node' / 'v24.14.0' / 'lib' / 'node_modules' / 'openclaw' / 'skills' / 'skill-creator' / 'scripts' / 'package_skill.py',
    ])
    for path in candidates:
        if path.exists():
            return path.resolve()
    raise FileNotFoundError('Could not locate package_skill.py; set SKILL_CREATOR_PACKAGE_SCRIPT explicitly.')


PACKAGE = find_package_script()


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, text=True, capture_output=True, check=True)


def assert_true(cond: bool, message: str) -> None:
    if not cond:
        raise AssertionError(message)


def write_pending_task(workspace: Path) -> None:
    (workspace / '.pending-task-recovery.json').write_text(
        json.dumps({'pendingTask': 'Resume the interrupted rebalance analysis', 'interruptedAt': '2026-04-17T00:00:00Z'}),
        encoding='utf-8',
    )


def run_plugin_smoke(workspace: Path, extension_root: Path) -> None:
    ext_index = extension_root / 'grace-core-memory-1-0-wal' / 'index.js'
    js = f"""
import register from {json.dumps(str(ext_index))};
const handlers = {{}};
const api = {{ on(name, fn) {{ handlers[name] = fn; }} }};
register(api);
const ctx = {{ workspaceDir: {json.dumps(str(workspace))}, sessionKey: 'agent:main:main' }};
const first = await handlers.before_prompt_build({{ messages: [{{ role: 'user', content: 'hello wal' }}], context: {{ sessionKey: 'agent:main:main' }} }}, ctx);
await handlers.agent_end({{ messages: [{{ role: 'assistant', content: 'hello back' }}], context: {{ sessionKey: 'agent:main:main' }} }}, ctx);
const second = await handlers.before_prompt_build({{ messages: [{{ role: 'user', content: 'continue please' }}], context: {{ sessionKey: 'agent:main:main' }} }}, ctx);
console.log(JSON.stringify({{ first, second }}));
"""
    result = run(['node', '--input-type=module', '-e', js])
    data = json.loads(result.stdout.strip())
    first_prepend = data.get('first', {}).get('prependSystemContext', '')
    second_prepend = data.get('second', {}).get('prependSystemContext', '')
    wal_file = workspace / '.session_states' / 'agent-main-main.md'
    wal_text = wal_file.read_text(encoding='utf-8')
    assert_true('hello wal' in wal_text, 'WAL plugin did not record user input')
    assert_true('hello back' in wal_text, 'WAL plugin did not record agent response')
    assert_true('PENDING TASK' in first_prepend, 'WAL plugin did not inject pending task on first resume turn')
    assert_true('RECENT WAL' in second_prepend, 'WAL plugin did not inject recent WAL on follow-up turn')
    assert_true(not (workspace / '.pending-task-recovery.json').exists(), 'Pending task file was not consumed')


def run_compaction_smoke(workspace: Path) -> None:
    wal_file = workspace / '.session_states' / 'agent-main-main.md'
    old = wal_file.stat().st_mtime - (60 * 60 * 48)
    os.utime(wal_file, (old, old))
    compact = workspace / 'scripts' / 'session-compact.py'
    run([sys.executable, str(compact), '--workspace', str(workspace), '--hours', '24'])
    archive = workspace / 'memory' / 'information'
    archives = list(archive.glob('*.md'))
    assert_true(any(p.name != 'README.md' for p in archives), 'Compaction did not archive old WAL files')


def main() -> int:
    with tempfile.TemporaryDirectory(prefix='grace-memory-qa-') as tmp:
        root = Path(tmp)
        workspace = root / 'workspace'
        extension_root = root / 'extensions'
        config = root / 'openclaw.json'
        dist = root / 'dist'

        config.write_text(json.dumps({'existing': True, 'plugins': {'entries': {'other-plugin': {'enabled': True}}}}, indent=2) + '\n', encoding='utf-8')

        install = run([
            sys.executable,
            str(INSTALLER),
            '--target', str(workspace),
            '--extension-root', str(extension_root),
            '--config', str(config),
            '--json',
        ])
        install_result = json.loads(install.stdout)
        assert_true(install_result['extension_installed'], 'Installer did not install extension')
        assert_true(install_result['extension_enabled_in_config'], 'Installer did not enable plugin in config')
        assert_true(bool(install_result.get('config_backup_path')), 'Installer did not back up existing config before editing it')

        config_after = json.loads(config.read_text(encoding='utf-8'))
        assert_true(config_after.get('existing') is True, 'Installer did not preserve existing config fields')
        assert_true(config_after.get('plugins', {}).get('entries', {}).get('other-plugin', {}).get('enabled') is True, 'Installer removed existing plugin entries')

        second_install = run([
            sys.executable,
            str(INSTALLER),
            '--target', str(workspace),
            '--extension-root', str(extension_root),
            '--config', str(config),
            '--json',
        ])
        second_install_result = json.loads(second_install.stdout)
        assert_true(bool(second_install_result['skipped']), 'Second install should skip existing files when --force is not used')

        agents_md = workspace / 'AGENTS.md'
        assert_true(agents_md.exists(), 'Installer did not create AGENTS.md')
        agents_text = agents_md.read_text(encoding='utf-8')
        assert_true('Session startup protocol' in agents_text, 'AGENTS.md is missing startup protocol guidance')
        assert_true('.session_states/' in agents_text, 'AGENTS.md is missing WAL/session state guidance')

        validate = run([
            sys.executable,
            str(VALIDATOR),
            '--target', str(workspace),
            '--extension-root', str(extension_root),
            '--config', str(config),
            '--json',
        ])
        validate_result = json.loads(validate.stdout)
        assert_true(validate_result['ok'], f"Validation failed: {validate_result}")

        backup = run([sys.executable, str(BACKUP), '--target', str(workspace), '--json'])
        backup_result = json.loads(backup.stdout)
        assert_true(bool(backup_result['copied']), 'Backup did not copy any files')

        write_pending_task(workspace)
        run_plugin_smoke(workspace, extension_root)
        run_compaction_smoke(workspace)

        package = run([sys.executable, str(PACKAGE), str(SKILL_ROOT), str(dist)])
        assert_true('Successfully packaged skill' in package.stdout, 'Skill packaging did not succeed')
        artifact = dist / 'grace-core-memory-1-0.skill'
        assert_true(artifact.exists(), 'Packaged skill artifact missing')

        print(json.dumps({
            'ok': True,
            'workspace': str(workspace),
            'extension_root': str(extension_root),
            'config': str(config),
            'artifact': str(artifact),
            'package_script_found': True,
        }, ensure_ascii=False, indent=2))
        return 0


if __name__ == '__main__':
    raise SystemExit(main())

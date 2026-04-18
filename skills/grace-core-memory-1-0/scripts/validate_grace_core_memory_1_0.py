#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

REQUIRED_WORKSPACE_FILES = [
    'AGENTS.md',
    'TOOLS.md',
    'MEMORY.md',
    'SESSION-STATE.md',
    '.session_states/README.md',
    '.session_states/watchdog.md',
    'memory/information/README.md',
    'memory/knowledge/grace-core-memory.md',
    'memory/knowledge/compaction-distilled.md',
    'memory/wisdom/lessons.md',
    'scripts/session-compact.py',
    'scripts/session-state-backup.sh',
]

REQUIRED_EXTENSION_FILES = [
    'package.json',
    'index.js',
]

EXECUTABLE_WORKSPACE_FILES = [
    'scripts/session-compact.py',
    'scripts/session-state-backup.sh',
]


def validate_workspace(target: Path) -> dict:
    missing = [rel for rel in REQUIRED_WORKSPACE_FILES if not (target / rel).exists()]
    non_executable = [rel for rel in EXECUTABLE_WORKSPACE_FILES if (target / rel).exists() and not os.access(target / rel, os.X_OK)]
    return {
        'target': str(target),
        'missing_workspace_files': missing,
        'non_executable_workspace_files': non_executable,
    }


def validate_extension(extension_root: Path | None, config_path: Path | None) -> dict:
    result = {
        'missing_extension_files': [],
        'plugin_enabled': None,
        'config_path': str(config_path) if config_path else None,
    }
    if extension_root:
        ext_dir = extension_root / 'grace-core-memory-1-0-wal'
        result['extension_dir'] = str(ext_dir)
        result['missing_extension_files'] = [rel for rel in REQUIRED_EXTENSION_FILES if not (ext_dir / rel).exists()]
    if config_path and config_path.exists():
        try:
            config = json.loads(config_path.read_text(encoding='utf-8'))
            enabled = bool(config.get('plugins', {}).get('entries', {}).get('grace-core-memory-1-0-wal', {}).get('enabled'))
            result['plugin_enabled'] = enabled
        except Exception as exc:
            result['config_error'] = str(exc)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description='Validate a Grace Core Memory 1.0 install.')
    parser.add_argument('--target', default='.', help='Workspace root')
    parser.add_argument('--extension-root', help='OpenClaw extensions root')
    parser.add_argument('--config', help='OpenClaw config file path')
    parser.add_argument('--json', action='store_true', help='Emit JSON')
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    ext_root = Path(args.extension_root).expanduser().resolve() if args.extension_root else None
    config_path = Path(args.config).expanduser().resolve() if args.config else None

    workspace_result = validate_workspace(target)
    extension_result = validate_extension(ext_root, config_path)
    ok = (
        not workspace_result['missing_workspace_files']
        and not workspace_result['non_executable_workspace_files']
        and not extension_result['missing_extension_files']
        and (extension_result['plugin_enabled'] in (None, True))
    )

    result = {
        'ok': ok,
        **workspace_result,
        **extension_result,
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print('PASS' if ok else 'FAIL')
        for key, value in result.items():
            if key != 'ok':
                print(f'{key}={value}')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())

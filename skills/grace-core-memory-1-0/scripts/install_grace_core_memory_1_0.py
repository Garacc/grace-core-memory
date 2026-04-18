#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_TEMPLATE = SKILL_ROOT / 'assets' / 'templates' / 'workspace'
EXTENSION_TEMPLATE = SKILL_ROOT / 'assets' / 'templates' / 'openclaw-extension' / 'grace-core-memory-1-0-wal'


def now_stamp() -> str:
    return datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')


def make_executable_if_needed(path: Path) -> None:
    if path.suffix in {'.sh', '.py'}:
        path.chmod(path.stat().st_mode | 0o755)


def copy_tree(src: Path, dst: Path, force: bool, summary: dict) -> None:
    for path in sorted(src.rglob('*')):
        rel = path.relative_to(src)
        target = dst / rel
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and not force:
            summary['skipped'].append(str(rel))
            continue
        shutil.copy2(path, target)
        make_executable_if_needed(target)
        summary['written'].append(str(rel))


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        return {}
    try:
        return json.loads(config_path.read_text(encoding='utf-8'))
    except Exception as exc:
        raise RuntimeError(f'Config file is not valid JSON: {config_path} ({exc})') from exc


def backup_existing_config(config_path: Path) -> str | None:
    if not config_path.exists():
        return None
    backup_path = config_path.with_name(config_path.name + f'.bak.{now_stamp()}')
    shutil.copy2(config_path, backup_path)
    return str(backup_path)


def ensure_plugin_enabled(config_path: Path, summary: dict) -> None:
    config = load_config(config_path)
    backup_path = backup_existing_config(config_path)
    if backup_path:
        summary['config_backup_path'] = backup_path
    plugins = config.setdefault('plugins', {})
    entries = plugins.setdefault('entries', {})
    entry = entries.setdefault('grace-core-memory-1-0-wal', {})
    entry['enabled'] = True
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main() -> int:
    parser = argparse.ArgumentParser(description='Install Grace Core Memory 1.0 into a workspace.')
    parser.add_argument('--target', required=True, help='Target workspace root')
    parser.add_argument('--force', action='store_true', help='Overwrite existing files')
    parser.add_argument('--skip-extension', action='store_true', help='Do not install the WAL extension template')
    parser.add_argument('--extension-root', default='~/.openclaw/extensions', help='OpenClaw extensions root')
    parser.add_argument('--config', default='~/.openclaw/openclaw.json', help='OpenClaw config path to enable the extension')
    parser.add_argument('--json', action='store_true', help='Emit JSON summary')
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    extension_root = Path(args.extension_root).expanduser().resolve()
    config_path = Path(args.config).expanduser().resolve()

    summary = {
        'target': str(target),
        'written': [],
        'skipped': [],
        'extension_installed': False,
        'extension_enabled_in_config': False,
    }

    target.mkdir(parents=True, exist_ok=True)
    copy_tree(WORKSPACE_TEMPLATE, target, args.force, summary)

    if not args.skip_extension:
        ext_target = extension_root / 'grace-core-memory-1-0-wal'
        ext_target.mkdir(parents=True, exist_ok=True)
        ext_summary = {'written': [], 'skipped': []}
        copy_tree(EXTENSION_TEMPLATE, ext_target, args.force, ext_summary)
        summary['extension_dir'] = str(ext_target)
        summary['extension_written'] = ext_summary['written']
        summary['extension_skipped'] = ext_summary['skipped']
        summary['extension_installed'] = True
        ensure_plugin_enabled(config_path, summary)
        summary['config_path'] = str(config_path)
        summary['extension_enabled_in_config'] = True

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for key, value in summary.items():
            print(f'{key}={value}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

BACKUP_ITEMS = [
    'MEMORY.md',
    'SESSION-STATE.md',
    '.session_states',
    'memory',
    'scripts/session-compact.py',
    'scripts/session-state-backup.sh',
]


def now_stamp() -> str:
    return datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')


def backup_target(target: Path) -> dict:
    out = target / '.grace-core-memory-backups' / now_stamp()
    out.mkdir(parents=True, exist_ok=True)
    copied = []
    for rel in BACKUP_ITEMS:
        src = target / rel
        if not src.exists():
            continue
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
        copied.append(rel)
    return {'backup_dir': str(out), 'copied': copied}


def main() -> int:
    parser = argparse.ArgumentParser(description='Backup an existing Grace Core Memory 1.0 workspace.')
    parser.add_argument('--target', default='.', help='Workspace root to back up')
    parser.add_argument('--json', action='store_true', help='Emit JSON summary')
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    result = backup_target(target)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"backup_dir={result['backup_dir']}")
        for item in result['copied']:
            print(f"copied={item}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

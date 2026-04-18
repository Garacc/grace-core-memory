#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def backup_file(path: Path, backup_root: Path) -> None:
    stamp = now_utc().strftime('%Y%m%d-%H%M%S')
    out = backup_root / f"{path.name}.{stamp}.bak"
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, out)


def compact_workspace(workspace: Path, hours: int = 24) -> int:
    session_dir = workspace / '.session_states'
    info_dir = workspace / 'memory' / 'information'
    backup_dir = workspace / '.session-state-bak'
    info_dir.mkdir(parents=True, exist_ok=True)
    backup_dir.mkdir(parents=True, exist_ok=True)

    threshold = now_utc() - timedelta(hours=hours)
    processed = 0

    for wal_file in sorted(session_dir.glob('*.md')):
        if wal_file.name == 'README.md':
            continue
        mtime = datetime.fromtimestamp(wal_file.stat().st_mtime, timezone.utc)
        if mtime >= threshold:
            continue
        backup_file(wal_file, backup_dir)
        archive = info_dir / f"{now_utc().date()}.md"
        existing = archive.read_text(encoding='utf-8') if archive.exists() else ''
        block = f"\n\n# Archived from {wal_file.name}\n\n" + wal_file.read_text(encoding='utf-8')
        archive.write_text(existing + block, encoding='utf-8')
        wal_file.write_text(f"# Session State — {wal_file.stem}\n\n", encoding='utf-8')
        processed += 1

    return processed


def main() -> int:
    parser = argparse.ArgumentParser(description='Compact old per-session WAL files into memory/information/.')
    parser.add_argument('--workspace', default='.', help='Target workspace root')
    parser.add_argument('--hours', type=int, default=24, help='Archive WAL files older than this many hours by mtime')
    args = parser.parse_args()

    workspace = Path(args.workspace).expanduser().resolve()
    count = compact_workspace(workspace, hours=args.hours)
    print(f'compacted {count} session file(s)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

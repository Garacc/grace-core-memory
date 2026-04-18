#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-.}"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="$TARGET/.grace-core-memory-backups/$STAMP"
mkdir -p "$OUT"

copy_if_exists() {
  local path="$1"
  if [ -e "$TARGET/$path" ]; then
    mkdir -p "$OUT/$(dirname "$path")"
    cp -R "$TARGET/$path" "$OUT/$path"
    echo "backed up: $path"
  fi
}

copy_if_exists MEMORY.md
copy_if_exists SESSION-STATE.md
copy_if_exists .session_states
copy_if_exists memory
copy_if_exists scripts/session-compact.py

echo "backup complete: $OUT"

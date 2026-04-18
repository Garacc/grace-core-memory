#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILL_DIR="$REPO_ROOT/skills/grace-core-memory-1-0"
OUT_DIR="$REPO_ROOT/dist"

if [[ -n "${SKILL_CREATOR_PACKAGE_SCRIPT:-}" ]]; then
  PACKAGE_SCRIPT="$SKILL_CREATOR_PACKAGE_SCRIPT"
elif [[ -f "$HOME/.nvm/versions/node/v24.14.0/lib/node_modules/openclaw/skills/skill-creator/scripts/package_skill.py" ]]; then
  PACKAGE_SCRIPT="$HOME/.nvm/versions/node/v24.14.0/lib/node_modules/openclaw/skills/skill-creator/scripts/package_skill.py"
else
  echo "Could not find package_skill.py. Set SKILL_CREATOR_PACKAGE_SCRIPT." >&2
  exit 1
fi

mkdir -p "$OUT_DIR"
python3 "$PACKAGE_SCRIPT" "$SKILL_DIR" "$OUT_DIR"
echo "Built: $OUT_DIR/grace-core-memory-1-0.skill"

#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$REPO_ROOT/skills/grace-core-memory-1-0/scripts/qa_grace_core_memory_1_0.py"

---
name: grace-core-memory-1-0
description: Install, validate, explain, or repair a foundational Grace Core Memory system with per-session WAL, layered markdown memory, compaction, backup, and session recovery.
metadata:
  openclaw:
    emoji: "🧠"
---

# Grace Core Memory 1.0

This skill is the **installer-grade** version of Grace Core Memory 1.0.
Use it when the goal is to **set up or verify a complete 1.0 memory foundation**, not just explain the architecture.

## Quick actions

- Install a new 1.0 foundation:
  - `python3 scripts/install_grace_core_memory_1_0.py --target <workspace>`
- Validate an existing install:
  - `python3 scripts/validate_grace_core_memory_1_0.py --target <workspace>`
- Create a recoverable backup before risky edits:
  - `python3 scripts/backup_grace_core_memory_1_0.py --target <workspace>`
- Run the end-to-end acceptance check:
  - `python3 scripts/qa_grace_core_memory_1_0.py`

## Core workflow

1. If the user needs a fresh setup, run the installer.
2. If a workspace already exists, back it up before overwrite.
3. Let the installer preserve existing config, install the WAL plugin template, and create a config backup before enabling the plugin.
4. Let the installer also lay down `AGENTS.md` and `TOOLS.md` so the behavior layer is installed together with the file layer.
5. Validate the result after install or repair.
6. Read references only when needed:
   - architecture → `references/architecture.md`
   - compaction → `references/compaction.md`
   - recovery → `references/recovery.md`
   - installation details → `references/installation.md`

## What this skill installs

- layered markdown memory structure
- `.session_states/` WAL workspace
- `AGENTS.md` startup and memory protocol
- `TOOLS.md` for environment-specific notes
- `MEMORY.md`
- `SESSION-STATE.md`
- minimal daily / wisdom / knowledge scaffolding
- a starter `session-compact.py`
- a backup helper script
- a minimal OpenClaw WAL plugin template
- default plugin enablement in OpenClaw config

## Product boundary

Grace Core Memory 1.0 focuses on:
- per-session WAL
- WAL reverse injection
- pending task recovery
- layered markdown memory
- compaction, backup, and recovery discipline

Keep the scope tight and foundational.
This skill is for durable memory, continuity, and recoverability.

## Core rules

1. Keep markdown files as the source of truth.
2. Back up before overwriting existing memory files.
3. Keep WAL/session continuity separate from long-term distilled memory.
4. Keep compaction conservative and recoverable.
5. Always validate after install or repair.

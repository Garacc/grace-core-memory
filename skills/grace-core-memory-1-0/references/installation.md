# Grace Core Memory 1.0 Installation

## Goal

A user should be able to hand this skill to an agent and have the agent build a usable Grace Core Memory 1.0 foundation.

## Entry points

### Install
```bash
python3 scripts/install_grace_core_memory_1_0.py --target <workspace>
```

### Validate
```bash
python3 scripts/validate_grace_core_memory_1_0.py --target <workspace>
```

### Backup
```bash
python3 scripts/backup_grace_core_memory_1_0.py --target <workspace>
```

### QA acceptance
```bash
python3 scripts/qa_grace_core_memory_1_0.py
```

## Installed components

### Workspace files
- `AGENTS.md`
- `TOOLS.md`
- `MEMORY.md`
- `SESSION-STATE.md`
- `.session_states/README.md`
- `.session_states/watchdog.md`
- `memory/knowledge/grace-core-memory.md`
- `memory/knowledge/compaction-distilled.md`
- `memory/wisdom/lessons.md`
- `memory/information/README.md`
- `scripts/session-compact.py`
- `scripts/session-state-backup.sh`

### OpenClaw extension template
- `extensions/grace-core-memory-1-0-wal/package.json`
- `extensions/grace-core-memory-1-0-wal/index.js`

## Install flow

1. Copy workspace templates into the target workspace.
2. Install the minimal WAL extension template.
3. Back up an existing OpenClaw config before editing it.
4. Enable the plugin entry in the provided OpenClaw config JSON while preserving unrelated config fields.
5. Validate the resulting file layout.
6. Use QA acceptance to verify install, idempotent re-install behavior, backup, plugin smoke behavior, compaction, and packaging.

## Intended outcome

After installation, the workspace has a usable 1.0 memory skeleton, an explicit agent startup protocol, and a minimal WAL extension template that can:
- append per-session logs
- inject recent WAL into prompt assembly
- inject pending task recovery context
- record assistant responses
- give the agent an `AGENTS.md` file that explains startup, write, compaction, and recovery behavior

## Important limitation

This skill gives a **complete 1.0 foundation**.
It optimizes for setup completeness, clarity, and recoverability.

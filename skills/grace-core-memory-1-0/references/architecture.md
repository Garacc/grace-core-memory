# Grace Core Memory 1.0 Architecture

## Purpose

Grace Core Memory 1.0 gives an agent durable memory in a multi-session environment.
Its job is to ensure the agent can persist, continue, compact, and recover.

## Core layers

### 1. Per-session WAL
Each active session writes to its own markdown log under `.session_states/`.

Examples:
- `.session_states/telegram-direct-<user-id>.md`
- `.session_states/webchat-main.md`
- `.session_states/subagent-<id>.md`
- `.session_states/watchdog.md`

Role:
- preserve local continuity
- avoid cross-session write collisions
- keep recent turns debuggable and recoverable

### 2. Information layer
Compaction archives older raw material into `memory/information/`.

Role:
- preserve raw history after WAL trimming
- keep long-lived source records available
- avoid infinite WAL growth

### 3. Knowledge layer
Distilled patterns, decisions, and reusable context live in `memory/knowledge/`.

Role:
- turn raw records into structured reusable knowledge
- store implementation notes, architecture notes, and distilled session outputs

### 4. Wisdom layer
Principles and long-horizon lessons live in `memory/wisdom/` and `MEMORY.md`.

Role:
- store stable preferences, invariant rules, and durable lessons
- remain sparse and curated

## Design principle

1. WAL stores immediacy.
2. Information stores raw history.
3. Knowledge stores distilled reuse.
4. Wisdom stores stable principles.

Do not collapse these layers into one file.
The product value of 1.0 comes from this separation.

## Short-term continuity mechanisms

### WAL reverse injection
Read recent WAL entries back into prompt assembly so the agent retains immediate continuity across turns.

### Pending task recovery
Restore interrupted current work after restart or session interruption.

These mechanisms belong to the continuity layer and help the agent keep short-term working continuity stable.

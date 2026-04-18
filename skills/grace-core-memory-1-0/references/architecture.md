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

## Write path and continuity loop

### Automatic write path
In the current 1.0 implementation, the WAL extension is the automatic write path.

1. `before_prompt_build`
   - read current `sessionKey`
   - extract last user message
   - read recent WAL tail for the same session
   - load pending task recovery if present
   - append new user input into `.session_states/<session>.md`
2. `agent_end`
   - extract last assistant response
   - append it into the same WAL file

This creates a simple continuity loop:

```text
turn happens
→ append raw turn into per-session WAL
→ read recent WAL back on the next turn
```

### WAL reverse injection
Read recent WAL entries back into prompt assembly so the agent retains immediate continuity across turns.

### Pending task recovery
Restore interrupted current work after restart or session interruption.

These mechanisms belong to the continuity layer and help the agent keep short-term working continuity stable.

## `SESSION-STATE.md` versus `.session_states/`

These are different layers with different jobs.

### `.session_states/`
- raw
- per-session
- chronological
- append-oriented
- continuity-first

### `SESSION-STATE.md`
- summarized
- active
- curated
- task-oriented
- readability-first

In the current starter implementation, `SESSION-STATE.md` is not automatically rebuilt from all WAL files.
It is an explicit active-summary file rather than an opaque merge product.

## Conflict avoidance strategy

Grace Core Memory 1.0 avoids many conflicts by isolating writes per session.
Telegram, web chat, cron jobs, and subagents do not all append to one shared live file.

This starter version does not include a sophisticated cross-session merge engine for active summaries.
Instead, it keeps the raw continuity layer explicit and the summary layer curated.

## Compaction mechanics

The starter compactor works by file age (`mtime`) and defaults to a 24-hour threshold.
When a WAL file is older than the threshold, it:

1. creates a backup under `.session-state-bak/`
2. appends the entire old WAL into `memory/information/YYYY-MM-DD.md`
3. resets the original WAL file back to a minimal header

This means the current 1.0 compactor prioritizes conservative archival over aggressive automatic summarization.

## Layer classification rules

### `memory/information/`
Raw archived records.
Use this layer when preserving source history matters more than compression.

### `memory/knowledge/`
Distilled reusable notes.
Use this layer for reusable context, implementation notes, patterns, and decisions.

### `memory/wisdom/`
Stable principles and lessons.
Use this layer only for high-signal ideas that should remain useful over a long horizon.

## Recovery strategy

Recovery should move outward from the nearest reliable source:

1. live per-session WAL in `.session_states/`
2. backup copies in `.session-state-bak/`
3. raw archive in `memory/information/`
4. pending-task recovery files
5. curated summaries such as `SESSION-STATE.md` and `MEMORY.md`

The core idea is simple: keep enough explicit intermediate states that memory loss becomes recoverable instead of mysterious.

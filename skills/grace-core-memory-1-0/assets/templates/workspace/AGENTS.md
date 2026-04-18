# AGENTS.md - Grace Core Memory 1.0

This workspace uses Grace Core Memory 1.0.

## Session startup protocol

At session start, the agent should read these files in order when they exist:

1. `AGENTS.md`
2. `SESSION-STATE.md`
3. `MEMORY.md`
4. `TOOLS.md`

If recent memory files exist, also read relevant material under:
- `.session_states/`
- `memory/information/`
- `memory/knowledge/`
- `memory/wisdom/`

## Memory write protocol

### Automatic continuity layer
- Raw per-session continuity is written into `.session_states/<session>.md` by the WAL plugin.
- User input is appended on `before_prompt_build`.
- Assistant output is appended on `agent_end`.

### Active summary layer
- `SESSION-STATE.md` is the current working summary.
- Use it for current task state, constraints, pending actions, and recovery notes.
- Keep it concise and actively maintained.

### Long-term layers
- `memory/information/` → archived raw history
- `memory/knowledge/` → distilled reusable notes
- `memory/wisdom/` → durable principles and lessons
- `MEMORY.md` → curated long-term memory

## Compaction protocol

- Per-session WAL files live under `.session_states/`.
- Old WAL files can be compacted into `memory/information/`.
- Backup before destructive rewrites.
- Prefer conservative archival over opaque automation.

## Recovery protocol

When continuity is lost, recover in this order:

1. `.session_states/<session>.md`
2. `.session-state-bak/`
3. `memory/information/`
4. pending task recovery files
5. `SESSION-STATE.md`
6. `MEMORY.md`

## Core rule

Grace Core Memory 1.0 prefers:
- explicit files
- readable state
- conservative compaction
- recoverable failure modes

over hidden or overly clever memory automation.

# .session_states

This directory stores per-session WAL files.
Each active session should write to its own markdown file.

## Expected pattern

- `telegram-direct-<id>.md`
- `webchat-main.md`
- `subagent-<id>.md`
- `watchdog.md`

## Entry format

```md
## User Input [ISO timestamp]
[{"type":"text","text":"..."}]

## Agent Response [ISO timestamp]
[{"type":"text","text":"..."}]
```

## Rule

Do not merge all sessions into one file.
Session-level isolation is the foundation of Grace Core Memory 1.0.

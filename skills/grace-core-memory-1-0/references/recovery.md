# Grace Core Memory 1.0 Recovery and Backup

## Purpose

Grace Core Memory 1.0 must survive:
- gateway restarts
- interrupted sessions
- compaction mistakes
- partial WAL corruption
- context resets

Recovery is a first-class product feature, not an afterthought.

## Recovery surfaces

### 1. WAL continuity recovery
Use recent per-session WAL to restore immediate local context.

### 2. Pending task recovery
Recover in-flight task state when the agent is interrupted before normal completion.

### 3. Backup-based file recovery
Use pre-overwrite backups from `.session-state-bak/` when compaction or write logic damages a WAL file.

### 4. Session transcript cross-validation
If WAL content is malformed, recover from session JSONL or equivalent transcript source when available.

## Minimum recovery discipline

1. Keep per-session WAL isolated.
2. Back up before destructive writes.
3. Preserve raw archives before distilling.
4. Make lock/skip behavior explicit during compaction.
5. Prefer recoverable skips over risky concurrent writes.

## Failure modes to watch

### Write collision
Symptom:
- overlapping writes corrupt WAL content

Mitigation:
- per-session file isolation
- compaction marker / writer skip behavior

### Regex or parser truncation
Symptom:
- JSON body partially extracted
- nested content cut off

Mitigation:
- bracket-counting extraction
- transcript-based recovery path

### Silent overwrite damage
Symptom:
- session file rewritten incorrectly with no rollback path

Mitigation:
- mandatory backup creation before overwrite

### Lost current task
Symptom:
- history exists but in-flight work disappears after restart

Mitigation:
- pending task recovery
- WAL reverse injection for recent turns

## Recovery rule of thumb

When choosing between speed and recoverability, choose recoverability.
A memory product can tolerate some conservatism.
It cannot tolerate silent loss.

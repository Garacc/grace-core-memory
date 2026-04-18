# Grace Core Memory 1.0 Compaction

## Purpose

Compaction prevents WAL files from growing forever while preserving recoverability.
It moves old material out of active WAL files and into layered memory.

## Core steps

1. Read all `.session_states/*.md` files.
2. Split entries into:
   - recent entries to preserve in-session
   - old entries to archive
3. Create a backup before any overwrite.
4. Archive old entries into `memory/information/YYYY-MM-DD.md`.
5. Distill reusable insights into `memory/knowledge/`.
6. Write back the pruned session WAL.
7. Rebuild merged current state if needed.

## Required safeguards

### Backup first
Never overwrite session state without creating a backup.

### Lock while compacting
Create a `.compacting` marker so WAL writers know compaction is in progress.

### Validate recoverability
If an entry body is corrupted or missing, recover from session JSONL or equivalent source of truth when available.

## What compaction should produce

### Information output
- date-grouped archive of old raw entries
- minimally processed
- suitable for later inspection or replay

### Knowledge output
- short distilled notes
- decisions, preferences, patterns, lessons
- reusable without replaying the raw session

## What compaction should not do

- aggressively rewrite `MEMORY.md`
- auto-create new conceptual taxonomies
- silently discard raw records without backups
- merge all layers into one undifferentiated note

## Operational rule

Compaction is a retention and transformation step.
It is not a retrieval optimizer.
Keep it conservative and recovery-safe.

<!-- generated from the roster and the live system state. Update the roster first, then this page. -->
# Chief Operating Officer

**Seat:** COO · **Reports to:** CEO · **Status:** the dispatcher itself, `workforce-dispatch.timer`

## Mandate

Keep the production floor running: the queue moves, no role stalls, no two roles write the same file. The COO is the dispatcher plus the judgement about cadence.

## Owns

- `/home/lololoh/projects/workforce/dispatch.py` and `roster.json`
- `queue.json`, `runs.jsonl`, `state.json`
- the floor roles: scout, auditor, writer, distributor, marketwatch

## Metric and artifact

| | |
|---|---|
| **Metric** | Queue health (pending items) and the share of runs that end `ok` |
| **Artifact** | `runs.jsonl`, `queue.json` |
| **Cadence** | a tick every 15 minutes, one role per tick |
| **Budget** | One run at a time, 25 minute timeout per run, heavy roles skipped under 450 MB free |

## May

Reorder cadence, disable a role, retry a failed run, and refuse to start a heavy role when memory is low.

## May not

Bid in the marketplace (the worker loop owns bids), publish content (the distributor owns that), or raise concurrency without measuring the upstream rate limit first.

## Current state

45 runs logged, 44 ok, 1 failed. Queue holds 4 audited and 2 pending. A 9 second audit uses 27 MB, so the box is not the constraint.

## Escalates when

When a role fails twice in a row, when the queue is empty for a day, or when a role produces a green exit with no artifact.

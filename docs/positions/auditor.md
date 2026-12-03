<!-- generated from the roster and the live system state. Update the roster first, then this page. -->
# Floor role: auditor

**Seat:** AUDITOR · **Reports to:** COO · **Status:** roster role `auditor`, every 60 min, model deepseek-flash

## Mandate

Run MintScope on queued tokens and record verdicts.

## Owns

- `docs/data/<symbol>.json` and `.md`, the audit bundle
- `queue.json` status per item
- never `docs/blog/`

## Metric and artifact

| | |
|---|---|
| **Metric** | Green runs that produced their artifact, not green runs alone |
| **Artifact** | one audit bundle per queued token |
| **Cadence** | every 60 minutes |
| **Budget** | toolsets `terminal,file` , memory guard on |

## May

Run audits, write bundles, mark an item error and move on.

## May not

Publish a page, edit blog HTML, or change a score by hand.

## Current state

17 runs logged, 16 ok. Last run 2026-12-03T10:21Z ended `ok` in 69.3 s.

## Escalates when

To the COO when the artifact is missing after a green exit.

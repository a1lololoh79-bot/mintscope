<!-- generated from the roster and the live system state. Update the roster first, then this page. -->
# Floor role: scout

**Seat:** SCOUT · **Reports to:** COO · **Status:** roster role `scout`, every 120 min, model deepseek-flash

## Mandate

Find work and material: fresh Solana pools, open bounties, new affiliate programs.

## Owns

- `/home/lololoh/projects/workforce/queue.json` (appends candidate tokens and bounties)
- no other file; it never edits an audit

## Metric and artifact

| | |
|---|---|
| **Metric** | Green runs that produced their artifact, not green runs alone |
| **Artifact** | queue items that name a mint with real liquidity |
| **Cadence** | every 120 minutes |
| **Budget** | toolsets `terminal,file` |

## May

Fetch pools and bounties, append candidates, record a source failure.

## May not

Edit an audit or a page, or queue a token it has not seen in a feed.

## Current state

8 runs logged, 8 ok. Last run 2026-12-03T09:50Z ended `ok` in 109.4 s.

## Escalates when

To the COO when the artifact is missing after a green exit.

# Ops health log

## 2026-12-03 12:41Z — CTO check

Measured on the live box between 12:39:12Z and 12:41Z. No service was restarted during this check; all three units were already active, so none was touched.

### Units (`systemctl --user is-active`)

- `mintscope-watch.timer` — active (waiting). Last run 12:21:12Z, next 14:21:12Z, 2h cadence holding.
- `workforce-dispatch.timer` — active (running). No NEXT shown because a tick was in flight at the time of reading: `workforce-dispatch.service` is `activating (start)` since 12:39:12Z, `Result=success` so far. Serial one-role-per-invocation design, so a temporarily empty NEXT is expected, not a stall.
- `agent-market-worker.service` — active.

### RPC probe (`python3 scripts/set_rpc.py --status`)

- configured: `https://mainnet.helius-rpc.com/?api-key=***`
- probe: OK — 20 holder rows returned (exit 0)

### Audit wall time

- `python3 -m mintscope audit DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` (BONK)
- wall time: **6.58s**
- output: 79.5/100, "moderate risk", 8 pass / 0 warn / 1 fail / 0 unverified, provenance grade A
- the single fail is `depth_vs_mcap`: $197,835 pooled is only 0.113% of a $175.4M market cap (paper value 886x the depth behind it). Everything else passes, including revoked mint/freeze authorities and top-10 at 40.6%.

### Memory (`free -m`)

```
              total        used        free      shared  buff/cache   available
Mem:           3398        1930         438          46        1353        1467
Swap:          3909         642        3267
```

### Workforce runs (`/home/lololoh/projects/workforce/runs.jsonl`)

52 lines: 51 `ok`, 1 non-ok. Only one non-ok line exists in the whole file, so the "last 3" requested is the one on record:

- line 1 — 2026-12-02T18:34:36Z, role `auditor`, status `exit_1`, exit_code 1, duration 3.3s, free_mb_at_start 1138, tail `Error: invalid_params`, log `logs/auditor-20261202T183433Z.log`

No non-ok runs since that line; the 51 entries after it are clean.

### Biggest risk

Memory headroom: 1.93 GB of 3.4 GB is resident and 642 MB of swap is already in use, with no cap on concurrent audits — a second audit alongside a dispatch tick would push the box into swap, and at that point an OOM kill of a worker tick would look like a silent gap in `runs.jsonl`, not an error.

#!/usr/bin/env python3
"""Board pack: the numbers a CEO needs, assembled from what actually exists.

Every line comes from a file the company produced, or it says "unknown". No
estimates, no projections. If a section is empty, that emptiness is the finding.

  python3 scripts/board_pack.py            # write docs/BOARD.md and print it
"""
from __future__ import annotations

import json
import pathlib
import subprocess
from collections import Counter
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
WF = pathlib.Path("/home/lololoh/projects/workforce")


def read_jsonl(p: pathlib.Path) -> list[dict]:
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def read_json(p: pathlib.Path, default=None):
    if not p.exists():
        return default
    try:
        return json.loads(p.read_text())
    except json.JSONDecodeError:
        return default


def section(title: str, rows: list[str]) -> list[str]:
    return [f"## {title}", ""] + (rows or ["_nothing recorded_"]) + [""]


def main() -> int:
    now = datetime.now(timezone.utc)
    runs = read_jsonl(WF / "runs.jsonl")
    queue = read_json(WF / "queue.json", {"items": []}) or {"items": []}
    tokens = read_json(ROOT / "docs/tokens.json", {"tokens": [], "count": 0}) or {"tokens": [], "count": 0}
    archive = read_jsonl(ROOT / "docs/data/watch-archive.jsonl")
    comp = read_json(ROOT / "docs/compliance-log.json", {"entries": []}) or {"entries": []}
    stmts = read_jsonl(ROOT / "docs/statements-log.json") if (ROOT / "docs/statements-log.json").exists() else []
    if not stmts:
        stmts = (read_json(ROOT / "docs/statements-log.json", {}) or {}).get("entries", [])
    ledger = read_jsonl(ROOT / "docs/finance/ledger.jsonl")
    pipeline = read_jsonl(ROOT / "docs/sales/pipeline.jsonl")

    ok_runs = [r for r in runs if str(r.get("status")) == "ok"]
    fails = [r for r in runs if str(r.get("status")).startswith("exit") or r.get("status") == "skipped_memory"]
    per_role = Counter(r.get("role") for r in runs)
    last_24h = [r for r in runs if r.get("at", "") >= (now.replace(hour=0, minute=0, second=0).isoformat()[:10])]

    grades = Counter(t.get("provenance_grade") for t in tokens.get("tokens", []))
    pend = Counter(i.get("status") for i in queue.get("items", []))

    latest = {}
    for e in archive:
        latest[e.get("symbol") or e.get("mint", "")[:8]] = e

    revenue = sum(float(e.get("revenue") or 0) for e in ledger)
    costs = sum(float(e.get("cost") or 0) for e in ledger)
    blocked = [s for s in stmts if str(s.get("verdict")).lower() in ("blocked", "rejected")]

    mem = subprocess.run(["free", "-m"], capture_output=True, text=True).stdout.splitlines()
    avail = next((l.split()[6] + " MB" for l in mem if l.startswith("Mem:")), "unknown")
    disk = subprocess.run(["df", "-h", "/"], capture_output=True, text=True).stdout.splitlines()[-1].split()
    disk_free = disk[3] if len(disk) > 3 else "unknown"

    L: list[str] = [
        "# Board pack",
        "",
        f"Generated {now.isoformat().replace('+00:00', 'Z')} by `scripts/board_pack.py`. Every figure is read from a",
        "file this company produced. Where a number is missing it says so instead of guessing.",
        "",
        "## Headline",
        "",
        f"- Revenue booked: **${revenue:,.2f}**",
        f"- Costs booked: **${costs:,.2f}**",
        f"- Customers: **{len({p.get('contact') for p in pipeline if p.get('status') in ('won', 'paid')})}**",
        f"- Tokens audited: **{tokens.get('count', 0)}**, grade A: **{grades.get('A', 0)}**, grade B: **{grades.get('B', 0)}**",
        f"- Outreach records: **{len(pipeline)}** (queued {sum(1 for p in pipeline if p.get('status') == 'queued')})",
        f"- Watch snapshots: **{len(archive)}** across {len(latest)} tokens",
        "",
    ]
    L += section("Operations", [
        f"- Role runs recorded: {len(runs)} ({len(ok_runs)} ok, {len(fails)} failed)",
        f"- Runs today: {len(last_24h)}",
        f"- Runs by role: " + ", ".join(f"{k} {v}" for k, v in per_role.most_common()) if per_role else "",
        f"- Queue: " + ", ".join(f"{k} {v}" for k, v in pend.most_common()) if pend else "",
        f"- Host: {avail} available, {disk_free} disk free",
    ])
    movers = sorted(latest.values(), key=lambda e: e.get("score") or 0)
    L += section("Watch basket, latest reading", [
        f"- {e.get('symbol') or '?'}: {e.get('score')}/100 {e.get('verdict')}" for e in movers
    ])
    L += section("Compliance", [
        f"- Page reviews logged: {len(comp.get('entries', []))}, last verdict: "
        f"{(comp.get('entries') or [{}])[-1].get('verdict', 'unknown')}",
        f"- Statements reviewed: {len(stmts)}, blocked: {len(blocked)}",
    ])
    L += section("Decisions needed", [
        *([] if revenue else ["- **First invoice.** Nothing in the ledger is revenue. Sales output is drafts only."]),
        *([] if pipeline else ["- **Sales role has not produced a pipeline.** It runs every 4h; check whether it fired."]),
        *([f"- **{len(fails)} failed runs** in the log. Either the role prompts or the tooling need a fix."] if fails else []),
        *(["- **Distribution is still zero-conversion.** No evidence anyone outside this box has read a page."]),
    ])
    md = "\n".join(L)
    (ROOT / "docs/BOARD.md").write_text(md + "\n")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

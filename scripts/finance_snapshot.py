#!/usr/bin/env python3
"""Finance snapshot: read the balances that can be read, record only what is measured.

The X developer console is a browser session, not an API, so it is read through the
already logged in Chromium on port 9223. Everything else comes from an HTTP endpoint.
Anything that cannot be read is written as `unknown`, never estimated.

  python3 scripts/finance_snapshot.py            # append a ledger row, print a summary
  python3 scripts/finance_snapshot.py --dry-run  # print only
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER = ROOT / "docs/finance/ledger.jsonl"
PUBLISHED = ROOT / "docs/growth/published.jsonl"
CONSOLE = "https://console.x.com/accounts/2128029701755318559"
CDP_PORT = 9223


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def deepseek_balance() -> dict:
    key = None
    for p in (pathlib.Path.home() / ".hermes/.env", pathlib.Path.home() / ".config/mintscope/deepseek.env"):
        if p.exists():
            for line in p.read_text().splitlines():
                if line.strip().startswith("DEEPSEEK_API_KEY"):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not key:
        return {"usd": "unknown", "reason": "no DEEPSEEK_API_KEY in env files"}
    try:
        req = urllib.request.Request("https://api.deepseek.com/user/balance",
                                     headers={"Authorization": f"Bearer {key}"})
        d = json.loads(urllib.request.urlopen(req, timeout=20).read())
        usd = cny = None
        # DeepSeek keeps two independent wallets. The USD figure sitting still while the
        # CNY figure falls means the calls are billing against CNY, so both are recorded.
        for info in (d.get("balance_infos") or []):
            cur = (info.get("currency") or "").upper()
            val = float(info.get("total_balance") or 0)
            if cur == "USD":
                usd = val
            elif cur == "CNY":
                cny = val
        # A CNY balance is not a dollar balance. Report the currency that was read.
        if usd is None and cny is not None:
            return {"usd": "unknown", "cny": cny, "currency": "CNY",
                    "reason": "account reports CNY only; a USD figure would need an FX rate we have not fixed"}
        return {"usd": usd, "cny": cny, "currency": "USD"}
    except Exception as e:
        return {"usd": "unknown", "reason": f"{type(e).__name__}: {e}"[:120]}


def console_balance() -> dict:
    """Read Total / paid / free credits from the X developer console."""
    try:
        sys.path.insert(0, "/home/lololoh/projects/workforce")
        import cdp_nav
        targets = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json/list", timeout=8).read())
    except Exception as e:
        return {"total": "unknown", "reason": f"chromium not reachable: {type(e).__name__}"}
    page = next((t for t in targets if "console.x.com" in t.get("url", "")), None)
    try:
        if page is None:
            cdp_nav.new_tab(CONSOLE)
            targets = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json/list", timeout=8).read())
            page = next((t for t in targets if "console.x.com" in t.get("url", "")), None)
        if page is None:
            return {"total": "unknown", "reason": "no console tab and could not open one"}
        p = cdp_nav.Page(page["webSocketDebuggerUrl"])
        p.call("Runtime.enable")
        p.call("Page.enable")
        p.call("Page.navigate", url=CONSOLE)
        import time
        time.sleep(6)
        text = p.call("Runtime.evaluate", expression="document.body.innerText",
                      returnByValue=True)["result"].get("value", "")
    except Exception as e:
        return {"total": "unknown", "reason": f"{type(e).__name__}: {e}"[:120]}

    if "Total Balance" not in text:
        return {"total": "unknown", "reason": "console page did not show a balance (login expired?)"}
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    def amount_after(label: str):
        for i, line in enumerate(lines):
            if line == label:
                for nxt in lines[i + 1:i + 5]:
                    m = re.fullmatch(r"\$?([\d,]+\.\d{2})", nxt)
                    if m:
                        return float(m.group(1).replace(",", ""))
        return None

    total = amount_after("Total Balance")
    paid = amount_after("Credits")
    free = amount_after("Free Credits")
    return {"total": total, "paid": paid, "free": free, "read_at": now()}


def counts() -> dict:
    on_disk = len([p for p in (ROOT / "docs/data").glob("*.json")
                   if not any(k in p.name for k in ("batch", "watch", "tokens"))])
    published = None
    site = ROOT / "docs/tokens.json"
    if site.exists():
        try:
            published = int(json.loads(site.read_text()).get("count") or 0)
        except Exception:
            published = None
    audits = published if published else on_disk
    posts = 0
    if PUBLISHED.exists():
        posts = len([l for l in PUBLISHED.read_text().splitlines() if l.strip()])
    return {"audits": audits, "on_disk": on_disk, "x_posts": posts}


def revenue() -> float:
    if not LEDGER.exists():
        return 0.0
    total = 0.0
    for line in LEDGER.read_text().splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("kind") == "revenue":
            total += float(row.get("amount_usd") or 0)
    return round(total, 2)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    ds = deepseek_balance()
    x = console_balance()
    c = counts()
    rev = revenue()

    row = {
        "date": datetime.now(timezone.utc).date().isoformat(),
        "captured_at": now(),
        "kind": "snapshot",
        "source": "scripts/finance_snapshot.py",
        "deepseek_usd": ds.get("usd"),
        "deepseek_cny": ds.get("cny"),
        "deepseek_note": ds.get("reason"),
        "x_credits_total_usd": x.get("total"),
        "x_credits_paid_usd": x.get("paid"),
        "x_credits_free_usd": x.get("free"),
        "x_credits_note": x.get("reason"),
        "audits_total": c["audits"],
        "audit_bundles_on_disk": c.get("on_disk"),
        "x_posts": c["x_posts"],
        "revenue": rev,
        "cost": None,
        "cost_per_audit_usd": "unknown",
        "basis": {
            "deepseek": "GET https://api.deepseek.com/user/balance",
            "x": f"developer console read through CDP :{CDP_PORT}, not an API estimate",
            "audits": "count of docs/data/*.json excluding batch/watch/tokens",
            "posts": "lines in docs/growth/published.jsonl",
            "revenue": "sum of kind=revenue rows in this ledger",
        },
    }

    if not args.dry_run:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        with LEDGER.open("a") as f:
            f.write(json.dumps(row) + "\n")

    print(f"deepseek  ${ds.get('usd')} usd / Y{ds.get('cny')} cny"
          f"{'  (' + str(ds.get('reason')) + ')' if ds.get('reason') else ''}")
    prev = None
    if LEDGER.exists():
        for line in reversed(LEDGER.read_text().splitlines()):
            if line.strip():
                try:
                    row_prev = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if row_prev.get("kind") == "snapshot" and row_prev.get("captured_at") != row.get("captured_at"):
                    prev = row_prev
                    break
    if prev and isinstance(prev.get("deepseek_cny"), (int, float)) and isinstance(ds.get("cny"), (int, float)):
        d_cny = round(prev["deepseek_cny"] - ds["cny"], 2)
        d_usd = (round(prev.get("deepseek_usd") - ds.get("usd"), 2)
                 if isinstance(prev.get("deepseek_usd"), (int, float)) and isinstance(ds.get("usd"), (int, float)) else "unknown")
        print(f"spend     since {str(prev.get('captured_at'))[:16]}Z: CNY {d_cny:.2f}, USD {d_usd}")
        if abs(d_cny) > 0.01 and d_usd == 0:
            print("NOTE: spend is landing on the CNY wallet while USD is unchanged. Budget in CNY.")
    print(f"x credits ${x.get('total')}  paid={x.get('paid')} free={x.get('free')}"
          f"{'  (' + str(x.get('reason')) + ')' if x.get('reason') else ''}")
    print(f"audits    {c['audits']}   x posts {c['x_posts']}")
    print(f"revenue   ${rev:.2f}")
    print("ledger    " + ("dry run, nothing written" if args.dry_run else "row appended"))

    # Flags the CFO is expected to raise, not silently absorb.
    if isinstance(x.get("free"), (int, float)) and x["free"] < 1.0:
        print("FLAG: free X credits below $1, paid balance starts draining")
    if isinstance(x.get("total"), (int, float)) and x["total"] < 2.0:
        print("FLAG: X balance below $2, posting should stop until topped up")
    if rev == 0:
        print("FLAG: revenue is zero, so every line above is cost")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

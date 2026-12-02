#!/usr/bin/env python3
"""Audit the newest Solana pools and aggregate the results.

Pulls the newest pools from CoinGecko's onchain endpoint, takes the distinct base
tokens, runs the normal MintScope audit on each, and writes an aggregate JSON +
a markdown summary. Every per-token number stays in the JSON so the summary can
be re-derived.
"""
import json, sys, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mintscope.audit import audit
from mintscope import coingecko as cg
from mintscope.evidence import Ledger

OUT = Path("docs/data")
OUT.mkdir(parents=True, exist_ok=True)

client = cg.CoinGecko(ledger=Ledger())
pools = client.onchain_pools.__self__  # keep reference for clarity
raw = client.get_json("/onchain/networks/solana/new_pools?page=1", "new pools")[0]
data = raw.get("data", [])

tokens, seen = [], set()
for p in data:
    base = (((p.get("relationships") or {}).get("base_token") or {}).get("data") or {}).get("id", "")
    mint = base.split("_", 1)[-1] if base.startswith("solana_") else ""
    if mint and mint not in seen:
        seen.add(mint)
        tokens.append({"mint": mint, "pool": (p.get("attributes") or {}).get("name"),
                       "reserve_usd": float((p.get("attributes") or {}).get("reserve_in_usd") or 0)})

print(f"{len(tokens)} distinct tokens from {len(data)} new pools")
rows = []
for t in tokens[:20]:
    try:
        b = audit(t["mint"])
    except Exception as exc:
        print("audit failed", t["mint"][:8], exc); continue
    s = b["summary"]
    rows.append({
        "mint": t["mint"], "symbol": b["subject"].get("symbol"), "pool": t["pool"],
        "score": s["score"], "verdict": s["verdict"],
        "reserve_usd": b["liquidity"].get("reserve_usd"),
        "pool_age_hours": b["liquidity"].get("pool_age_hours"),
        "top10_pct": b["chain_facts"].get("top10_share_pct"),
        "fails": [f["id"] for f in b["findings"] if f["status"] == "fail"],
        "unknowns": [f["id"] for f in b["findings"] if f["status"] == "unknown"],
    })
    print(f"  {rows[-1]['symbol'] or t['mint'][:6]:>10} score={s['score']:>5} fails={len(rows[-1]['fails'])}")

n = len(rows)
def pct(k): return round(100 * sum(1 for r in rows if k in r["fails"]) / n, 1) if n else 0
reserves = [r["reserve_usd"] for r in rows if r["reserve_usd"]]
ages = [r["pool_age_hours"] for r in rows if r["pool_age_hours"] is not None]
summary = {
    "audited_at": rows[0] and __import__("datetime").datetime.utcnow().isoformat() + "Z",
    "n": n,
    "median_reserve_usd": round(statistics.median(reserves), 0) if reserves else None,
    "median_pool_age_hours": round(statistics.median(ages), 2) if ages else None,
    "fail_rate_by_check": {k: pct(k) for k in ["liquidity", "depth_vs_mcap", "pool_age", "price_impact", "concentration", "authorities", "turnover"]},
    "share_with_any_fail": round(100 * sum(1 for r in rows if r["fails"]) / n, 1) if n else 0,
    "share_high_or_worse": round(100 * sum(1 for r in rows if r["verdict"] in ("high risk", "extreme risk")) / n, 1) if n else 0,
    "rows": rows,
}
(OUT/"new-pools-batch.json").write_text(json.dumps(summary, indent=2))

md = [f"# Batch audit: the {n} newest Solana pools", "",
      f"Median pooled liquidity: ${summary['median_reserve_usd']:,.0f}  " if summary['median_reserve_usd'] else "",
      f"Median pool age: {summary['median_pool_age_hours']} hours  " if summary['median_pool_age_hours'] is not None else "",
      f"Tokens failing at least one check: {summary['share_with_any_fail']}%  ",
      f"Tokens at high or extreme risk: {summary['share_high_or_worse']}%", "",
      "| check | share of tokens failing |", "|---|---|"]
md += [f"| {k} | {v}% |" for k, v in summary["fail_rate_by_check"].items()]
md += ["", "| token | score | verdict | reserve | age (h) | fails |", "|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['symbol'] or r['mint'][:6]} | {r['score']} | {r['verdict']} | "
              f"${r['reserve_usd']:,.0f} | {r['pool_age_hours']} | {', '.join(r['fails']) or '-'} |")
(OUT/"new-pools-batch.md").write_text("\n".join(md) + "\n")
print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=1))

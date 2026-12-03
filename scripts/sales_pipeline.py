#!/usr/bin/env python3
"""Build the sales pipeline records for the 5 selected tokens.

Every figure below is read straight out of docs/data/<SYMBOL>.json (the audit
bundle) at build time - nothing is typed in by hand. Contacts are only those
found in the token's onchain metadata (site / X handle) or, failing that, the
fee payer of the mint's first transaction (the deployer = pool creator).

Writes one JSON object per line to docs/sales/pipeline.jsonl. Sends nothing.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

DATA = Path("docs/data")
OUT = Path("docs/sales/pipeline.jsonl")
LINK = "https://a1lololoh79-bot.github.io/mintscope/t/{mint}.html"

# symbol -> report file, contact, channel, contact provenance note
SELECTION = [
    ("mmrich", "mmrich.json", "9VscirYpuoVanZbbL2FdRtoDxzA5L2kA18piz71ua8zN",
     "onchain-deployer",
     "no site/X in onchain metadata; fee payer of mint's first tx qpfBspHtvpzH8tpccQpCD8tCLyGAtawdJca587Nr9MASGkyYtTZqYMcGsCh8UdRo1EccE9rUk2pWJvm2mcEsmka"),
    ("SCRVAN", "SCRVAN.json", "92PPpyHi7i5XC8PRdgZ2ycuJycbksmG9xb2u6J4C8wmX",
     "onchain-deployer",
     "no site/X in onchain metadata; fee payer of mint's first tx 254DgNHiiSLBTJSN3y2HkiJ7QBHJuxxrV6d4AmmWAFEX4irFpovRmEeZppjsjBqUKj5iu3sB6dYXiKsNHo4YK2HY"),
    ("SOOTS", "SOOTS.json", "7ETWxhrz4cKDHDHzPK3fSisVRWCrnbBWgJtnQ8wVbyvi",
     "onchain-deployer",
     "no site/X in onchain metadata; fee payer of mint's first tx 56uDdMSumbbzqU76EG5UezFMoTPCRE1DRkpKCaasTtcbSEyFYUAUBccrH7ShyNswM3Khgh59fwSXNFTq1NWTXqoo"),
    ("QN", "QN.json", "https://pqc.market/coin/hzP5V1qtKZhTPbdRzG6N6axkZ823DM3PJ2CSpkxZ32H",
     "web-launchpad-page",
     "website field of token metadata (metadata URI https://j7m.io/metadata/6c36ff10b8044a52.json); page operator is pqc.market, not the deployer"),
    ("kittylick", "kittylick.json", "BVimmj1LEBWkcDJr48ieAo2uLCXJ5EwtWWUtbyuQYEYo",
     "onchain-deployer",
     "no site/X in onchain metadata; fee payer of mint's first tx 2wB62ozTwfytsaFH4W1nTxZskA5Um4B2qs1UZErMC8xKVuhNtKomsdumtA1cE3jVmp65ZFrHHUMF1y8Sm7xGBx56"),
]


def usd(v: float) -> str:
    if v >= 1000:
        return f"${v:,.0f}"
    return f"${v:,.2f}" if v >= 1 else f"${v:.2f}"


def build(sym: str, fname: str, contact: str, channel: str, note: str, at: str) -> dict:
    d = json.loads((DATA / fname).read_text())
    mint = d["mint"]
    liq = d["liquidity"]["primary_pool"]
    pool_usd = d["liquidity"]["reserve_usd"]
    impact = next(f for f in d["findings"] if f["id"] == "price_impact")
    pct = impact["inputs"]["estimated_impact_pct"]
    vol = liq.get("volume_24h_usd") or 0
    buyers, sellers = liq.get("buyers_24h"), liq.get("sellers_24h")
    buys, sells = liq.get("buys_24h"), liq.get("sells_24h")
    buyers = 0 if buyers is None else buyers
    sellers = 0 if sellers is None else sellers
    buys = 0 if buys is None else buys
    sells = 0 if sells is None else sells
    age = d["liquidity"]["pool_age_hours"]
    link = LINK.format(mint=mint)

    finding = (
        f"Pooled liquidity {usd(pool_usd)} across one {liq['dex']} pool, "
        f"estimate: a $1,000 sell moves price {pct:.1f}% (constant-product, against half the reserve). "
        f"24h: {buys:.0f} buys / {sells:.0f} sells from {buyers:.0f} buyers / {sellers:.0f} sellers on "
        f"{usd(vol)} volume; pool age {age:.1f}h."
    )

    if sym == "QN":
        draft = (
            f"Hi - MintScope audit of $QN: {usd(pool_usd)} pooled, so a $1,000 sell is estimated to move the price "
            f"{pct:.0f}% (constant-product estimate from live reserves). {buyers:.0f} wallets traded in 24h against "
            f"that depth. Free full audit with sources on every figure: {link}"
        )
    else:
        draft = (
            f"Hi - MintScope audits Solana tokens. ${sym}'s one pool holds {usd(pool_usd)}, so a $1,000 sell is "
            f"estimated to move the price ~{pct:.0f}% (constant-product estimate from live reserves), on "
            f"{usd(vol)} of 24h volume. Worth knowing before you size up marketing. Free full audit, "
            f"figures traced to source: {link}"
        )

    assert len(draft) < 400, (sym, len(draft))
    # Record keys are exactly the agreed schema; `note` is surfaced in the printout only.
    return {"at": at, "symbol": sym, "mint": mint, "finding": finding,
            "contact": contact, "channel": channel, "status": "queued", "draft": draft}, note


def main() -> int:
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    built = [build(*sel, at=at) for sel in SELECTION]
    records = [r for r, _ in built]
    if OUT.exists():  # the pipeline is an append-only log; never queue the same mint twice
        seen = {json.loads(l)["mint"] for l in OUT.read_text().splitlines() if l.strip()}
        skip = [r["symbol"] for r in records if r["mint"] in seen]
        records = [r for r in records if r["mint"] not in seen]
        if skip:
            print("already queued, skipped:", ", ".join(skip))
        if not records:
            return 0
    notes = {r["symbol"]: n for r, n in built}
    with OUT.open("a", encoding="utf-8") as fh:
        for r in records:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    for r in records:
        print(f"\n[{r['symbol']}] {r['channel']} -> {r['contact']}")
        print(f"  finding: {r['finding']}")
        print(f"  contact provenance: {notes[r['symbol']]}")
        print(f"  draft ({len(r['draft'])} chars):\n  {r['draft']}")
    print(f"\nappended {len(records)} records to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

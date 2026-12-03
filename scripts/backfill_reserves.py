#!/usr/bin/env python3
"""Backfill token items in workforce/queue.json that were queued with a null reserve.

The GeckoTerminal public new_pools feed returns null reserves and 429s quickly,
so a token can enter the queue without a usable liquidity figure. This walks the
null rows, finds their top pool on the keyed CoinGecko onchain host, and fills
reserve_usd in place. Values that stay null on the keyed host are reported, not
guessed at. The queue is replaced atomically via scout.write_queue.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import scout                                              # noqa: E402
from mintscope import coingecko as cg                     # noqa: E402
from mintscope.evidence import FetchError, Ledger          # noqa: E402


def top_pool(client: cg.CoinGecko, mint: str) -> dict | None:
    data, _ = client.get_json(
        f"/onchain/networks/solana/tokens/{mint}/pools?page=1&sort=h24_volume_usd_desc",
        "pools for reserve backfill")
    pools = (data or {}).get("data") or []
    return pools[0] if pools else None


def main() -> int:
    items, wrapped = scout.load_queue()
    todo = [i for i in items if i.get("type") == "token" and i.get("reserve_usd") is None]
    if not todo:
        print("backfill: no null reserves in queue")
        return 0

    client = cg.CoinGecko(ledger=Ledger())
    if not client.api_key:
        print("backfill: no key at ~/.config/mintscope/coingecko.key")
        return 1

    filled = 0
    for item in todo:
        mint = item["mint"]
        try:
            pool = top_pool(client, mint)
            attrs = (pool or {}).get("attributes") or {}
            reserve = attrs.get("reserve_in_usd")
            if reserve is None and attrs.get("address"):
                data, _ = client.get_json(
                    f"/onchain/networks/solana/pools/{attrs['address']}", "pool detail")
                reserve = (((data or {}).get("data") or {}).get("attributes") or {}).get("reserve_in_usd")
            if reserve is None:
                print(f"  {item.get('symbol') or mint[:8]}: still null (no pool or no locked liquidity)")
                continue
            item["reserve_usd"] = float(reserve)
            filled += 1
            print(f"  {item.get('symbol') or mint[:8]}: {item['reserve_usd']:.2f}")
        except (FetchError, AttributeError, TypeError, ValueError) as err:
            print(f"  {item.get('symbol') or mint[:8]}: {str(getattr(err, 'detail', err))[:100]}")

    if filled:
        scout.write_queue(items, wrapped)
        print(f"backfill: filled {filled}/{len(todo)} null reserve(s)")
    else:
        print("backfill: nothing filled; queue untouched")
    return 0


if __name__ == "__main__":
    sys.exit(main())

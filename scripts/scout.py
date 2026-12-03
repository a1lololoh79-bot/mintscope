#!/usr/bin/env python3
"""Scout: keep workforce/queue.json stocked with new Solana tokens and open bounties.

Sources
  * GeckoTerminal public API  - /networks/solana/new_pools (no key)
  * CoinGecko onchain         - same payload on the keyed host, used only when the
                                queue is short of pending tokens
  * Superteam Earn            - /api/listings (no key)

The queue is only ever replaced atomically (temp file in the same directory then
rename), so a crash mid-write can never leave it half-parsed.
"""
from __future__ import annotations

import datetime as dt
import fcntl
import json
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mintscope import coingecko as cg                      # noqa: E402
from mintscope.evidence import FetchError, Ledger, fetch_json  # noqa: E402

QUEUE = ROOT / "workforce" / "queue.json"
LOCK = ROOT / "workforce" / ".queue.lock"

GT_POOLS = "https://api.geckoterminal.com/api/v2/networks/solana/new_pools"
GT_POOL = "https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}"
CG_POOLS = "/onchain/networks/solana/new_pools?page=1"
EARN = "https://earn.superteam.fun/api/listings"
EARN_LISTING = "https://earn.superteam.fun/listing/{slug}/"

TOKEN_TARGET = 5
# Wrapped SOL / stablecoins show up as base tokens on pairs quoted the other way
# round. They are never the "new token" a scout is looking for.
QUOTES = {
    "So11111111111111111111111111111111111111112",
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
}

failures: list[str] = []


# ------------------------------------------------------------------ queue ---
def load_queue() -> tuple[list[dict], bool]:
    """Return (items, wrapped) - wrapped means the file uses {"items": [...]}."""
    if not QUEUE.exists():
        return [], False
    raw = QUEUE.read_text()
    if not raw.strip():
        return [], False
    data = json.loads(raw)                       # let a corrupt file fail loudly
    if isinstance(data, list):
        return data, False
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        return data["items"], True
    raise ValueError(f"{QUEUE} is neither a list nor an object with an 'items' list")


def write_queue(items: list[dict], wrapped: bool) -> None:
    payload = {"items": items} if wrapped else items
    blob = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    json.loads(blob)                             # refuse to write anything unparsable
    QUEUE.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(QUEUE.parent), prefix=".queue.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as fh:
            fh.write(blob)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_name, 0o664)                # mkstemp defaults to 0600
        os.replace(tmp_name, QUEUE)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def pending(items: list[dict], kind: str) -> int:
    return sum(1 for i in items
               if i.get("type") == kind and i.get("status", "pending") == "pending")


def known(items: list[dict], key: str) -> set[str]:
    return {str(i.get(key)) for i in items if i.get(key)}


# ----------------------------------------------------------------- tokens ---
def pools_to_tokens(pools: list[dict], limit: int) -> list[dict]:
    """Newest pools first -> distinct base-token rows, skipping quote assets."""
    rows, seen = [], set()
    pools = sorted(pools, key=lambda p: (p.get("attributes") or {}).get("pool_created_at") or "",
                   reverse=True)
    for p in pools:
        a = p.get("attributes") or {}
        rel = ((p.get("relationships") or {}).get("base_token") or {}).get("data") or {}
        pid = rel.get("id") or ""
        mint = pid.split("_", 1)[1] if pid.startswith("solana_") else ""
        if not mint or mint in seen or mint in QUOTES:
            continue
        seen.add(mint)
        reserve = a.get("reserve_in_usd")
        try:
            reserve = float(reserve) if reserve is not None else None
        except (TypeError, ValueError):
            reserve = None
        rows.append({
            "mint": mint,
            "name": a.get("name"),
            "pool": a.get("address"),
            "reserve_usd": reserve,
        })
        if len(rows) >= limit:
            break
    return rows


_KEYED: cg.CoinGecko | None = None


def keyed_reserve(pool_addr: str) -> float | None:
    """Reserve for a pool on the keyed CoinGecko onchain host.

    Separate from fill_reserves so tests can inject it: the public host is
    reachable without a key, but the fallback is not.
    """
    global _KEYED
    if _KEYED is None:
        _KEYED = cg.CoinGecko(ledger=Ledger())
    if not _KEYED.api_key:
        raise FetchError(GT_POOL.format(pool=pool_addr),
                         "no coingecko key at ~/.config/mintscope/coingecko.key")
    data, _ = _KEYED.get_json(f"/onchain/networks/solana/pools/{pool_addr}", "reserve backfill")
    raw = (((data or {}).get("data") or {}).get("attributes") or {}).get("reserve_in_usd")
    return float(raw) if raw is not None else None


def fill_reserves(rows: list[dict], pause: float = 0.4) -> int:
    """GT's new_pools feed omits reserve_in_usd; read it from each pool record.

    The list endpoint is a cheap firehose and returns null reserves, while the
    per-pool endpoint carries the number. Only rows that are about to enter the
    queue are fetched (<= TOKEN_TARGET calls), and a rate-limit failure leaves
    the reserve as None rather than dropping the token.

    The public host 429s after a handful of calls, so a null (or a failed public
    read) is retried once on the keyed CoinGecko onchain host. A null reserve on
    both hosts means the pair genuinely has no locked liquidity yet.
    """
    filled = 0
    for row in rows:
        if row.get("reserve_usd") is not None or not row.get("pool"):
            continue
        try:
            data, _ = fetch_json(GT_POOL.format(pool=row["pool"]), timeout=25, attempts=2)
            raw = (((data or {}).get("data") or {}).get("attributes") or {}).get("reserve_in_usd")
            if raw is not None:
                row["reserve_usd"] = float(raw)
                filled += 1
                time.sleep(pause)
                continue
        except (FetchError, AttributeError, TypeError, ValueError) as err:
            public_err = str(getattr(err, "detail", err))[:80]
        else:
            public_err = "reserve_in_usd null"
        try:
            reserve = keyed_reserve(row["pool"])
            if reserve is None:
                failures.append(f"reserve {row['pool'][:8]}: null on both hosts")
            else:
                row["reserve_usd"] = reserve
                filled += 1
        except (FetchError, AttributeError, TypeError, ValueError) as err:
            failures.append(f"geckoterminal reserve {row['pool'][:8]}: "
                            f"{public_err} / keyed: {str(getattr(err, 'detail', err))[:60]}")
        time.sleep(pause)
    return filled


def symbol_from(name: Any, mint: str) -> str:
    """Pool names are "<base symbol> / <quote symbol>", so the base is the symbol.

    Reading it from the payload avoids a per-token call to the token endpoint,
    which the free public host rate-limits aggressively (429 after a handful of
    calls, and the fallback would be the same string anyway).
    """
    base = str(name or "").split("/")[0].strip()
    return base or mint[:6]


def token_item(row: dict, now: str) -> dict:
    return {"type": "token", "mint": row["mint"], "symbol": symbol_from(row["name"], row["mint"]),
            "reserve_usd": row["reserve_usd"], "added_at": now}


def add_tokens(items: list[dict], rows: list[dict], limit: int, now: str) -> int:
    have = known(items, "mint")
    added = 0
    for row in rows:
        if added >= limit:
            break
        if row["mint"] in have:
            continue
        items.append(token_item(row, now))
        have.add(row["mint"])
        added += 1
    return added


# ---------------------------------------------------------------- bounties ---
def parse_deadline(value: Any) -> dt.datetime | None:
    if not value:
        return None
    try:
        stamp = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=dt.timezone.utc)


def add_bounties(items: list[dict], now: dt.datetime) -> tuple[int, int]:
    try:
        data, _ = fetch_json(EARN, timeout=30)
    except FetchError as err:
        failures.append(f"superteam: {err.detail[:120]}")
        return 0, 0
    if not isinstance(data, list):
        failures.append("superteam: unexpected payload (not a list)")
        return 0, 0

    have = known(items, "url")
    added = expired = 0
    for listing in data:
        if not isinstance(listing, dict):
            continue
        slug = (listing.get("slug") or "").strip()
        deadline = parse_deadline(listing.get("deadline"))
        if str(listing.get("status", "")).upper() != "OPEN" or not slug or deadline is None:
            continue
        if deadline <= now:
            expired += 1
            continue
        url = EARN_LISTING.format(slug=slug)
        if url in have:
            continue
        items.append({
            "type": "bounty",
            "title": listing.get("title") or slug,
            "url": url,
            "deadline": listing["deadline"],
        })
        have.add(url)
        added += 1
    return added, expired


# ------------------------------------------------------------------- main ---
def main() -> int:
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        now_dt = dt.datetime.now(dt.timezone.utc)
        now = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        items, wrapped = load_queue()
        before = len(items)
        added = {"token": 0, "bounty": 0}

        # 1. GeckoTerminal public new pools.
        try:
            data, _ = fetch_json(GT_POOLS)
            pools = data.get("data") or []
            have = known(items, "mint")
            rows = [r for r in pools_to_tokens(pools, len(pools)) if r["mint"] not in have]
            rows = rows[:TOKEN_TARGET]
            fill_reserves(rows)                  # list feed has null reserves
            added["token"] += add_tokens(items, rows, TOKEN_TARGET, now)
        except (FetchError, AttributeError) as err:
            failures.append(f"geckoterminal: {str(getattr(err, 'detail', err))[:120]}")

        # 2. Keyed CoinGecko onchain pools, only if still short of the target.
        short = TOKEN_TARGET - pending(items, "token")
        if short > 0:
            try:
                client = cg.CoinGecko(ledger=Ledger())
                if not client.api_key:
                    failures.append("coingecko: no key at ~/.config/mintscope/coingecko.key")
                else:
                    data, _ = client.get_json(CG_POOLS, "new pools (queue top-up)")
                    pools = data.get("data") or []
                    have = known(items, "mint")
                    rows = [r for r in pools_to_tokens(pools, len(pools)) if r["mint"] not in have]
                    rows = rows[:short]
                    fill_reserves(rows)
                    added["token"] += add_tokens(items, rows, short, now)
            except (FetchError, AttributeError) as err:
                failures.append(f"coingecko: {str(getattr(err, 'detail', err))[:120]}")

        # 3. Superteam Earn, open listings with a future deadline.
        added["bounty"], expired = add_bounties(items, now_dt)

        write_queue(items, wrapped)
        after_items, _ = load_queue()            # reparse what actually landed
        if len(after_items) != len(items):
            raise AssertionError("queue.json round-trip lost items")

    tok, bty = pending(after_items, "token"), pending(after_items, "bounty")
    print(f"added: token={added['token']} bounty={added['bounty']} "
          f"(queue {before} -> {len(after_items)} items)")
    print(f"pending: token={tok} bounty={bty} total={tok + bty}")
    if failures:
        print("failed: " + " | ".join(failures[:6])
              + (f" | +{len(failures) - 6} more" if len(failures) > 6 else ""))
    elif expired:
        print(f"failed: none (skipped {expired} superteam listing(s) past deadline)")
    else:
        print("failed: none")
    return 0


if __name__ == "__main__":
    sys.exit(main())

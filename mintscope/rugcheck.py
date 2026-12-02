"""Fallback holder data from the public RugCheck API, cached on disk.

Why this exists: ``getTokenLargestAccounts`` is refused by every free Solana RPC
we tried (403 on publicnode, 429 on Alchemy's demo key and on mainnet-beta for
that specific method). Rather than print "unknown" for the most important
concentration check, MintScope falls back to RugCheck's public report, records
it as its own ledger source, and says so in the report. The fallback is labelled
everywhere it is used - it is never presented as chain data of our own reading.

The full report is ~2.5 MB and takes 5-45s, so the shaped summary is cached per
mint. The cache is keyed by mint and holds nothing but the numbers we print.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from .evidence import FetchError, Ledger, fetch_json

BASE = os.environ.get("RUGCHECK_BASE_URL", "https://api.rugcheck.xyz/v1")
ENABLED = os.environ.get("MINSCOPE_RUGCHECK_FALLBACK", "1") not in ("0", "false", "no")
TTL_SECONDS = float(os.environ.get("MINSCOPE_RUGCHECK_TTL_HOURS", "6")) * 3600
CACHE_DIR = Path(os.environ.get("MINSCOPE_CACHE_DIR",
                                Path.home() / ".cache" / "mintscope")) / "rugcheck"


def _cache_path(mint: str) -> Path:
    return CACHE_DIR / f"{mint}.json"


def _read_cache(mint: str) -> dict[str, Any] | None:
    p = _cache_path(mint)
    if not p.exists():
        return None
    try:
        blob = json.loads(p.read_text())
    except (ValueError, OSError):
        return None
    if time.time() - blob.get("_cached_at", 0) > TTL_SECONDS:
        return None
    return blob.get("summary")


def _write_cache(mint: str, summary: dict[str, Any]) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    p = _cache_path(mint)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps({"_cached_at": time.time(), "summary": summary}))
    tmp.replace(p)


def holder_summary(mint: str, ledger: Ledger) -> dict[str, Any] | None:
    """Top-10 share and holder count from RugCheck, or None when unavailable."""
    if not ENABLED:
        return None
    cached = _read_cache(mint)
    if cached is not None:
        return cached

    url = f"{BASE}/tokens/{mint}/report"
    try:
        data, src = fetch_json(url, {"Accept": "application/json"}, timeout=75,
                               attempts=1, ledger=ledger, kind="rugcheck",
                               note="holder fallback report (cached 6h)")
    except FetchError:
        return None

    holders = data.get("topHolders") or []
    pcts = [float(h.get("pct") or 0) for h in holders[:10]]
    summary = {
        "source_id": src.id if src else None,
        "top10_share_pct": sum(pcts) if pcts else None,
        "holder_count": data.get("totalHolders"),
        "mint_authority": data.get("mintAuthority"),
        "freeze_authority": data.get("freezeAuthority"),
        "token_program": data.get("tokenProgram"),
        "reported_risks": [r.get("name") for r in (data.get("risks") or []) if r.get("name")],
        "top_holders": [
            {"address": h.get("address"), "pct": round(float(h.get("pct") or 0), 3),
             "owner": h.get("owner"), "insider": h.get("insider")}
            for h in holders[:10]
        ],
    }
    _write_cache(mint, summary)
    return summary

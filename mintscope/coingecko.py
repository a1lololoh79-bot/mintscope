"""Coingecko client.

Two data planes are used:

  * CoinGecko market data (``/coins/solana/contract/{mint}``) - works on the
    public API, no key. Gives price, market cap, FDV, 24h volume, supply.
  * CoinGecko onchain data (``/onchain/networks/solana/tokens/{mint}``) - needs
    a key (Demo/Analyst/Pro). Gives liquidity reserves, pool-level volume,
    buyers/sellers, and pool creation time, which is what actually decides
    whether a token is tradeable.

The key header differs by plan; we detect once and remember.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from .evidence import FetchError, Ledger, fetch_json

PUBLIC_BASE = "https://api.coingecko.com/api/v3"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"
KEY_FILE = Path(os.environ.get("COINGECKO_KEY_FILE",
                               Path.home() / ".config" / "mintscope" / "coingecko.key"))

# Plans differ in both host and header name. Demo/Analyst keys answer on
# api.coingecko.com with x-cg-demo-api-key; Pro keys only answer on
# pro-api.coingecko.com with x-cg-pro-api-key. A Pro key sent to the public
# host returns error_code 10010 ("please change your root URL"), so the client
# detects the plane on the first call and remembers it.
PLANES = {
    "demo": (PUBLIC_BASE, "x-cg-demo-api-key"),
    "pro": (PRO_BASE, "x-cg-pro-api-key"),
}


def _key_from_file() -> str:
    """Read a key saved at ~/.config/mintscope/coingecko.key (mode 600).

    Keeps the key out of shell history and out of .env files that get committed.
    """
    try:
        return KEY_FILE.read_text().strip()
    except OSError:
        return ""


class CoinGecko:
    def __init__(self, api_key: str | None = None, ledger: Ledger | None = None,
                 base: str | None = None):
        self.api_key = api_key or os.environ.get("COINGECKO_API_KEY", "").strip() or _key_from_file()
        self.ledger = ledger or Ledger()
        self.plane: str | None = None          # "demo" | "pro", detected lazily
        self.onchain_status = "not attempted"
        # An explicit base URL pins the plane and skips detection.
        self._pinned_base = (base or os.environ.get("COINGECKO_BASE_URL") or "").rstrip("/") or None
        if self._pinned_base:
            self.plane = "pro" if "pro-api" in self._pinned_base else "demo"

    # ---------------------------------------------------------------- auth --
    @property
    def base(self) -> str:
        if self._pinned_base:
            return self._pinned_base
        return PLANES[self.plane or "demo"][0]

    def _headers(self) -> dict[str, str]:
        if not self.api_key:
            return {}
        _, header = PLANES[self.plane or "demo"]
        return {header: self.api_key}

    def get_json(self, path: str, note: str) -> tuple[Any, Any]:
        """Fetch a CoinGecko path, detecting the Pro/Demo plane on first use.

        Paths are given relative to /api/v3 (e.g. "/coins/solana/contract/...").
        A Pro key on the public host answers 400/error_code 10010, so the client
        retries once against pro-api.coingecko.com and remembers the choice.
        """
        path = path if path.startswith("/") else "/" + path
        try:
            return fetch_json(self.base + path, self._headers(), ledger=self.ledger,
                              kind="coingecko", note=note)
        except FetchError as err:
            detail = err.detail.lower()
            wants_pro = ("pro api key" in detail or "error_code\":10010" in detail
                         or (self.plane is None and "http 401" in detail))
            if self.plane is None and wants_pro:
                self.plane = "pro"
                return fetch_json(self.base + path, self._headers(), ledger=self.ledger,
                                  kind="coingecko", note=note + " (pro plane)")
            raise

    # ------------------------------------------------------------ endpoints --
    def coin_by_contract(self, mint: str) -> dict[str, Any]:
        data, _ = self.get_json(f"/coins/solana/contract/{mint}", "market data by contract")
        return data

    def onchain_token(self, mint: str) -> dict[str, Any] | None:
        """Token overview including top pools. None when the key cannot read it."""
        if not self.api_key:
            self.onchain_status = (
                "no COINGECKO_API_KEY set: onchain liquidity/pool data unavailable"
            )
            return None
        try:
            data, _ = self.get_json(f"/onchain/networks/solana/tokens/{mint}",
                                    "onchain token overview")
            return data
        except FetchError as err:
            detail = err.detail
            if "HTTP 401" in detail or "HTTP 403" in detail:
                self.onchain_status = ("onchain endpoints rejected the key (401/403); "
                                       "check COINGECKO_API_KEY and its plan.")
            elif self.onchain_status == "not attempted":
                self.onchain_status = f"onchain token read failed: {detail[:160]}"
            return None

    def onchain_pools(self, mint: str, limit: int = 10) -> list[dict[str, Any]]:
        if not self.api_key:
            return []
        try:
            data, _ = self.get_json(
                f"/onchain/networks/solana/tokens/{mint}/pools?page=1&sort=h24_volume_usd_desc",
                "pools by 24h volume")
            return (data.get("data") or [])[:limit]
        except FetchError:
            return []


# ---------------------------------------------------------------- shaping ---
def num(value: Any) -> float | None:
    """Coerce API numbers to float. CoinGecko returns several as strings."""
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def shape_market(coin: dict[str, Any]) -> dict[str, Any]:
    """Pull the fields we use out of /coins/... , keeping None for absent ones."""
    md = coin.get("market_data") or {}
    def g(section: str, key: str) -> Any:
        node = md.get(section) or {}
        return node.get(key) if isinstance(node, dict) else None

    return {
        "id": coin.get("id"),
        "symbol": (coin.get("symbol") or "").upper() or None,
        "name": coin.get("name"),
        "price_usd": num(g("current_price", "usd")),
        "market_cap_usd": num(g("market_cap", "usd")),
        "fdv_usd": num(g("fully_diluted_valuation", "usd")),
        "volume_24h_usd": num(g("total_volume", "usd")),
        "change_24h_pct": num(md.get("price_change_percentage_24h")),
        "circulating_supply": num(md.get("circulating_supply")),
        "total_supply": num(md.get("total_supply")),
        "max_supply": num(md.get("max_supply")),
        "ath_usd": num(g("ath", "usd")),
        "ath_change_pct": num(g("ath_change_percentage", "usd")),
        "last_updated": coin.get("last_updated"),
        "genesis_date": coin.get("genesis_date"),
        "platforms": coin.get("platforms") or {},
    }


def shape_onchain(token_payload: dict[str, Any] | None) -> dict[str, Any] | None:
    if not token_payload:
        return None
    data = token_payload.get("data") or {}
    attrs = data.get("attributes") or {}
    vol = attrs.get("volume_usd") or {}
    rel = data.get("relationships") or {}
    top_pools = ((rel.get("top_pools") or {}).get("data") or [])
    return {
        "address": attrs.get("address"),
        "name": attrs.get("name"),
        "symbol": attrs.get("symbol"),
        "decimals": attrs.get("decimals"),
        "total_supply": num(attrs.get("total_supply")),
        "price_usd": num(attrs.get("price_usd")),
        "fdv_usd": num(attrs.get("fdv_usd")),
        "market_cap_usd": num(attrs.get("market_cap_usd")),
        "reserve_usd": num(attrs.get("total_reserve_in_usd")),
        "volume_24h_usd": num(vol.get("h24")),
        "top_pool_ids": [p.get("id") for p in top_pools if isinstance(p, dict)],
    }


def shape_pool(pool: dict[str, Any]) -> dict[str, Any]:
    a = pool.get("attributes") or {}
    vol = a.get("volume_usd") or {}
    tx = (a.get("transactions") or {}).get("h24") or {}
    chg = a.get("price_change_percentage") or {}
    return {
        "id": pool.get("id"),
        "name": a.get("name"),
        "address": a.get("address"),
        "dex": (pool.get("relationships") or {}).get("dex", {}).get("data", {}).get("id"),
        "reserve_usd": num(a.get("reserve_in_usd")),
        "volume_24h_usd": num(vol.get("h24")),
        "volume_1h_usd": num(vol.get("h1")),
        "price_usd": num(a.get("base_token_price_usd")),
        "fdv_usd": num(a.get("fdv_usd")),
        "market_cap_usd": num(a.get("market_cap_usd")),
        "price_change_24h_pct": num(chg.get("h24")),
        "buys_24h": num(tx.get("buys")),
        "sells_24h": num(tx.get("sells")),
        "buyers_24h": num(tx.get("buyers")),
        "sellers_24h": num(tx.get("sellers")),
        "pool_created_at": a.get("pool_created_at"),
    }

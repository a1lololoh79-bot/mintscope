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
KEY_FILE = Path(os.environ.get("COINGECKO_KEY_FILE",
                               Path.home() / ".config" / "mintscope" / "coingecko.key"))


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
        self.base = (base or os.environ.get("COINGECKO_BASE_URL") or PUBLIC_BASE).rstrip("/")
        self.ledger = ledger or Ledger()
        self._header_name: str | None = None
        self.onchain_status = "not attempted"

    # ---------------------------------------------------------------- auth --
    def _headers(self) -> dict[str, str]:
        if not self.api_key:
            return {}
        if self._header_name:
            return {self._header_name: self.api_key}
        return {"x-cg-demo-api-key": self.api_key}

    def _note_key_failure(self, err: FetchError) -> None:
        if "HTTP 401" in err.detail or "HTTP 403" in err.detail:
            self.onchain_status = (
                "onchain endpoints rejected the key (401/403). Set COINGECKO_API_KEY to a "
                "Demo/Analyst/Pro key to enable liquidity and pool data."
            )

    # ------------------------------------------------------------ endpoints --
    def coin_by_contract(self, mint: str) -> dict[str, Any]:
        url = f"{self.base}/coins/solana/contract/{mint}"
        data, _ = fetch_json(url, self._headers(), ledger=self.ledger,
                             kind="coingecko", note="market data by contract")
        return data

    def onchain_token(self, mint: str) -> dict[str, Any] | None:
        """Token overview including top pools. None when the key cannot read it."""
        if not self.api_key:
            self.onchain_status = (
                "no COINGECKO_API_KEY set: onchain liquidity/pool data unavailable"
            )
            return None
        url = f"{self.base}/onchain/networks/solana/tokens/{mint}"
        try:
            data, _ = fetch_json(url, self._headers(), ledger=self.ledger,
                                 kind="coingecko", note="onchain token overview")
            return data
        except FetchError as err:
            self._note_key_failure(err)
            if self.onchain_status == "not attempted":
                self.onchain_status = f"onchain token read failed: {err.detail[:160]}"
            return None

    def onchain_pools(self, mint: str, limit: int = 10) -> list[dict[str, Any]]:
        if not self.api_key:
            return []
        url = (f"{self.base}/onchain/networks/solana/tokens/{mint}/pools"
               f"?page=1&sort=h24_volume_usd_desc")
        try:
            data, _ = fetch_json(url, self._headers(), ledger=self.ledger,
                                 kind="coingecko", note="pools by 24h volume")
            return (data.get("data") or [])[:limit]
        except FetchError:
            return []


# ---------------------------------------------------------------- shaping ---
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
        "price_usd": g("current_price", "usd"),
        "market_cap_usd": g("market_cap", "usd"),
        "fdv_usd": g("fully_diluted_valuation", "usd"),
        "volume_24h_usd": g("total_volume", "usd"),
        "change_24h_pct": md.get("price_change_percentage_24h"),
        "circulating_supply": md.get("circulating_supply"),
        "total_supply": md.get("total_supply"),
        "max_supply": md.get("max_supply"),
        "ath_usd": g("ath", "usd"),
        "ath_change_pct": g("ath_change_percentage", "usd"),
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
        "total_supply": attrs.get("total_supply"),
        "price_usd": attrs.get("price_usd"),
        "fdv_usd": attrs.get("fdv_usd"),
        "market_cap_usd": attrs.get("market_cap_usd"),
        "reserve_usd": attrs.get("total_reserve_in_usd"),
        "volume_24h_usd": vol.get("h24"),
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
        "reserve_usd": a.get("reserve_in_usd"),
        "volume_24h_usd": vol.get("h24"),
        "volume_1h_usd": vol.get("h1"),
        "price_usd": a.get("base_token_price_usd"),
        "fdv_usd": a.get("fdv_usd"),
        "market_cap_usd": a.get("market_cap_usd"),
        "price_change_24h_pct": chg.get("h24"),
        "buys_24h": tx.get("buys"),
        "sells_24h": tx.get("sells"),
        "buyers_24h": tx.get("buyers"),
        "sellers_24h": tx.get("sellers"),
        "pool_created_at": a.get("pool_created_at"),
    }

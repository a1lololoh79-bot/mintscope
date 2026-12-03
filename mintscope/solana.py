"""Minimal Solana JSON-RPC client for the checks CoinGecko cannot do.

Three facts about an SPL mint live only on chain and decide most of the risk:

  * mint authority / freeze authority still set (the issuer can mint or freeze),
  * holder concentration (largest accounts as a share of supply),
  * Token-2022 extensions such as a transfer fee or a transfer hook.

Everything is read-only. No wallet, no signing, no spending.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from .evidence import FetchError, Ledger

# A keyed endpoint, when configured, goes first: it is the only reliable way to
# call getTokenLargestAccounts, which is what makes a report grade A (every check
# from our own fetch) rather than grade B (holder data borrowed from a third party).
# Install one with scripts/set_rpc.py.
def _keyed_rpc() -> str | None:
    conf = Path.home() / ".config" / "mintscope" / "rpc.env"
    if not conf.exists():
        return None
    for line in conf.read_text().splitlines():
        if line.startswith("SOLANA_RPC_URL="):
            return line.split("=", 1)[1].strip() or None
    return None


_KEYED = _keyed_rpc()

DEFAULT_RPCS = ([_KEYED] if _KEYED else []) + [
    # Alchemy demo key: allows getTokenLargestAccounts, which several "public"
    # endpoints 403 or 429. Rate-limited, hence the fallbacks below.
    "https://solana-mainnet.g.alchemy.com/v2/demo",
    "https://api.mainnet-beta.solana.com",
    "https://solana-rpc.publicnode.com",
]


class SolanaRPC:
    def __init__(self, urls: list[str] | None = None, ledger: Ledger | None = None,
                 timeout: int = 20):
        env = os.environ.get("SOLANA_RPC_URLS", "").strip()
        if urls:
            self.urls = urls
        elif env:
            self.urls = [u.strip() for u in env.split(",") if u.strip()]
        else:
            self.urls = list(DEFAULT_RPCS)
        self.ledger = ledger or Ledger()
        self.timeout = timeout
        self.last_error: str | None = None

    # ------------------------------------------------------------------ rpc --
    def call(self, method: str, params: list[Any]) -> Any:
        payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                              "params": params}).encode()
        errors: list[str] = []
        from urllib.request import Request, urlopen
        from urllib.error import HTTPError, URLError
        import time

        # The free endpoints rate-limit per method, and getTokenLargestAccounts
        # is the first thing they refuse (403 on publicnode, 429 on the rest).
        # So: keep cycling endpoints for up to six attempts with a growing
        # pause. Giving up early would turn a measurable fact into an UNKNOWN,
        # and an UNKNOWN is not free - it caps the score.
        attempts = max(3, len(self.urls))
        for attempt in range(attempts):
            url = self.urls[attempt % len(self.urls)]
            try:
                req = Request(url, data=payload,
                              headers={"Content-Type": "application/json",
                                       "User-Agent": "MintScope/1.0"})
                with urlopen(req, timeout=self.timeout) as resp:
                    body = resp.read().decode("utf-8", "replace")
                self.ledger.add("solana-rpc", url, body, 200, note=method)
                data = json.loads(body)
                if data.get("error"):
                    raise FetchError(url, f"rpc error: {data['error']}")
                return data.get("result")
            except FetchError as err:
                errors.append(err.detail)
                time.sleep(1.0)
            except HTTPError as exc:
                errors.append(f"{url} HTTP {exc.code}")
                if exc.code in (403, 429):
                    time.sleep(min(0.8 * (attempt + 1), 2.5))
                elif exc.code >= 500:
                    time.sleep(1.0)
                else:
                    break
            except URLError as exc:
                errors.append(f"{url} {exc.reason}")
                time.sleep(1.0)
            except Exception as exc:  # malformed body, timeout
                errors.append(f"{url} {type(exc).__name__}")
                time.sleep(1.0)
        self.last_error = "; ".join(errors[-3:])
        raise FetchError(",".join(self.urls), self.last_error or "all RPC endpoints failed")

    # --------------------------------------------------------------- reads --
    def mint_info(self, mint: str) -> dict[str, Any] | None:
        try:
            res = self.call("getAccountInfo", [mint, {"encoding": "jsonParsed"}])
        except FetchError:
            return None
        value = (res or {}).get("value")
        if not value:
            return None
        info = ((value.get("data") or {}).get("parsed") or {}).get("info") or {}
        owner = value.get("owner")
        extensions = []
        for ext in info.get("extensions") or []:
            name = ext.get("extension") or ext.get("state", {}).get("type")
            if name:
                extensions.append(str(name))
        return {
            "program": (value.get("data") or {}).get("program"),
            "program_id": owner,
            "decimals": info.get("decimals"),
            "supply_raw": info.get("supply"),
            "mint_authority": info.get("mintAuthority"),
            "freeze_authority": info.get("freezeAuthority"),
            "is_initialized": info.get("isInitialized"),
            "extensions": extensions,
            "is_token_2022": owner == "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb",
        }

    def largest_accounts(self, mint: str, limit: int = 20) -> list[dict[str, Any]]:
        try:
            res = self.call("getTokenLargestAccounts", [mint])
        except FetchError:
            return []
        out = []
        for row in (res or {}).get("value") or []:
            out.append({
                "address": row.get("address"),
                "amount": row.get("amount"),
                "ui_amount": row.get("uiAmount"),
            })
        return out[:limit]

    # Programs that custody token supply for a pool or curve rather than for a person.
    # A fresh token's biggest "holder" is usually the bonding curve and the pool vault,
    # so counting them as concentration makes every new token look like a pile of insiders.
    POOL_PROGRAMS = {
        "6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P": "pump.fun bonding curve",
        "pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA": "pump.fun AMM",
        "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8": "Raydium AMM",
        "CAMMCzo5YL8w4VFF8KVHrK22GGUsp5VTaW7grrKgrWqK": "Raydium CLMM",
        "whirLbMiicVdio4qvUfM5KAg6Ct8VwpYzGff3uctyCc": "Orca Whirlpool",
        "LBUZKhRxPF3XUpBCjp4YzTKgLccjZhTSDM9YuVaPwxo": "Meteora DLMM",
        "cpamdpZCGKUy5JxQXB4dcpGPiikHawvSWAd6mEn1sGG": "Meteora DAMM",
        "JUP6LkbZbjS1jKKwapdHNy74zcZ3tLUZoi5QNyVTaV4": "Jupiter",
        "SoLFiHG9TfgtdUXUjWAxi3LtvYuFyDLVhBWxdMZxyCe": "SolFi",
    }

    def classify_holders(self, largest: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Label each large token account as pool custody or a wallet.

        Wallets on Solana are owned by the System Program. A token account whose owner
        is controlled by anything else is program custody: an AMM vault, a bonding
        curve, or a locker. Those hold supply on behalf of the market, not of a person.
        """
        addrs = [a["address"] for a in largest if a.get("address")]
        if not addrs:
            return []
        try:
            accounts = self.call("getMultipleAccounts", [addrs, {"encoding": "jsonParsed"}]).get("value") or []
        except FetchError:
            return []
        owners = []
        for acc in accounts:
            info = (((acc or {}).get("data") or {}).get("parsed") or {}).get("info") or {}
            owners.append(info.get("owner"))
        try:
            owner_accs = self.call(
                "getMultipleAccounts", [[o for o in owners if o], {"encoding": "base64"}]).get("value") or []
        except FetchError:
            owner_accs = []
        by_owner = {o: (acc or {}) for o, acc in zip([o for o in owners if o], owner_accs)}
        out = []
        for row, owner in zip(largest, owners):
            acc = by_owner.get(owner) or {}
            prog = acc.get("owner")
            label = self.POOL_PROGRAMS.get(prog)
            kind = "pool" if (label or (prog and prog != "11111111111111111111111111111111")) else "wallet"
            out.append({**row, "owner": owner, "owner_program": prog,
                        "kind": kind, "pool_label": label})
        return out

    def token_supply(self, mint: str) -> dict[str, Any] | None:
        try:
            res = self.call("getTokenSupply", [mint])
        except FetchError:
            return None
        return (res or {}).get("value")

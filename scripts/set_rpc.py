#!/usr/bin/env python3
"""Validate and install a Solana RPC endpoint so audits can reach grade A.

Grade A means every check came from a fetch MintScope made itself. The blocker is
getTokenLargestAccounts: every keyless public endpoint refuses it (403, 429, or
method-disabled), so holder concentration falls back to a third-party report and
the report is stamped grade B.

  python3 scripts/set_rpc.py --url "https://mainnet.helius-rpc.com/?api-key=XXXX"
  python3 scripts/set_rpc.py --status

Writes ~/.config/mintscope/rpc.env (mode 600) and proves the endpoint works by
calling getTokenLargestAccounts against BONK before saving it.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

CONF = Path.home() / ".config" / "mintscope" / "rpc.env"
PROBE_MINT = "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"  # BONK


def probe(url: str) -> tuple[bool, str]:
    body = json.dumps({"jsonrpc": "2.0", "id": 1,
                       "method": "getTokenLargestAccounts", "params": [PROBE_MINT]}).encode()
    try:
        req = urllib.request.Request(url, data=body,
                                     headers={"Content-Type": "application/json",
                                              "User-Agent": "MintScope/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read())
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}: {e.read()[:140].decode(errors='replace')}"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"
    if "error" in d:
        return False, f"RPC error: {(d['error'] or {}).get('message')}"
    rows = ((d.get("result") or {}).get("value")) or []
    if not rows:
        return False, "endpoint answered but returned no holder rows"
    return True, f"{len(rows)} holder rows returned"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    current = ""
    if CONF.exists():
        for line in CONF.read_text().splitlines():
            if line.startswith("SOLANA_RPC_URL="):
                current = line.split("=", 1)[1].strip()

    if args.status or not args.url:
        if not current:
            print("no keyed RPC configured - every audit will be grade B")
            print("get a free key at helius.dev (or quicknode.com), then:")
            print('  python3 scripts/set_rpc.py --url "https://mainnet.helius-rpc.com/?api-key=XXXX"')
            return 1
        ok, detail = probe(current)
        masked = current.split("api-key=")[0] + ("api-key=***" if "api-key=" in current else "")
        print(f"configured: {masked}")
        print(f"probe: {'OK' if ok else 'FAILED'} - {detail}")
        return 0 if ok else 1

    url = args.url.strip()
    if not url.startswith("https://"):
        print("refusing a non-https endpoint", file=sys.stderr); return 2
    ok, detail = probe(url)
    print(f"probe: {'OK' if ok else 'FAILED'} - {detail}")
    if not ok:
        print("not saved: an endpoint that cannot answer getTokenLargestAccounts "
              "cannot produce a grade A report", file=sys.stderr)
        return 1
    CONF.parent.mkdir(parents=True, exist_ok=True)
    CONF.write_text(f"SOLANA_RPC_URL={url}\n")
    os.chmod(CONF, 0o600)
    print(f"saved {CONF} (600). Re-run the benchmark to flip the index to grade A.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

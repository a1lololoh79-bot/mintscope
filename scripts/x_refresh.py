#!/usr/bin/env python3
"""Refresh the X OAuth2 user token before posting.

X access tokens last two hours. The grant carries offline.access, so the
refresh token in x_tokens.json can mint a new pair without a browser. This
writes the new pair atomically and keeps a copy of the old one, because a
refresh with rotation invalidates the previous refresh token: saving half of
the response loses the account.

Usage:
  python3 scripts/x_refresh.py            # refresh only if expired or close to it
  python3 scripts/x_refresh.py --force
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CONF = pathlib.Path.home() / ".config" / "agent-market-worker"
TOKENS = CONF / "x_tokens.json"
ENV = CONF / "x.env"
# xurl (installed 2026-12-07) holds a second copy of the same grant under the same
# app and refreshes it on its own schedule. Two refreshers on one rotating grant
# means whichever runs second is holding a dead refresh token: that is how every
# pair in x_tokens.json came back 400 on 2026-12-08 while xurl's copy still worked.
XURL = pathlib.Path.home() / ".xurl" / "auth.yml"
TOKEN_URL = "https://api.x.com/2/oauth2/token"
MARGIN = 300  # seconds of headroom before an expiry counts as expired


def load_client() -> tuple[str, str]:
    vals = {}
    for line in ENV.read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals["X_CLIENT_ID"], vals["X_CLIENT_SECRET"]


def seconds_left(tok: dict) -> float:
    return tok["obtained_at"] + tok.get("expires_in", 7200) - time.time()


def refresh(tok: dict, client_id: str, client_secret: str) -> dict:
    body = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": tok["refresh_token"],
        "client_id": client_id,
    }).encode()
    basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    req = urllib.request.Request(TOKEN_URL, data=body, method="POST", headers={
        "Authorization": f"Basic {basic}",
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "MintScope/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def load_xurl() -> dict | None:
    """The xurl store's grant, or None when xurl was never set up.

    Parsed line by line rather than with a YAML library: the file is small, its
    shape is fixed, and the value here is a fallback, not a general parser.
    """
    if not XURL.exists():
        return None
    text = XURL.read_text()
    def grab(key: str) -> str | None:
        m = re.search(rf"^\s*{key}:\s*(\S+)\s*$", text, re.M)
        return m.group(1) if m else None
    out = {"client_id": grab("client_id"), "client_secret": grab("client_secret"),
           "refresh_token": grab("refresh_token"), "access_token": grab("access_token")}
    return out if out["client_id"] and out["refresh_token"] else None


def sync_xurl(tok: dict) -> bool:
    """Write the fresh pair into the xurl store so the two copies stay the same grant.

    Skipped silently when xurl is absent. Without this the next xurl refresh
    rotates the token out from under x_tokens.json and X posting dies again with
    a 400 that looks like a revocation.
    """
    if not XURL.exists():
        return False
    text = XURL.read_text()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bak = XURL.with_name(f"auth.yml.pre-sync-{stamp}")
    bak.write_text(text)
    os.chmod(bak, 0o600)
    for key, val in (("access_token", tok["access_token"]),
                     ("refresh_token", tok["refresh_token"]),
                     ("expiration_time", str(tok["obtained_at"] + tok["expires_in"]))):
        text, n = re.subn(rf"^(\s*){key}:\s*\S+\s*$", rf"\g<1>{key}: {val}", text, count=1, flags=re.M)
        if n != 1:
            print(f"xurl sync: could not rewrite {key}", file=sys.stderr)
            return False
    tmp = XURL.with_suffix(".yml.tmp")
    tmp.write_text(text)
    os.chmod(tmp, 0o600)
    tmp.replace(XURL)
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    tok = json.loads(TOKENS.read_text())
    left = seconds_left(tok)
    if left > MARGIN and not args.force:
        print(f"token still valid for {left:.0f}s, no refresh")
        return 0
    if "refresh_token" not in tok:
        print("no refresh token in x_tokens.json", file=sys.stderr)
        return 2

    client_id, client_secret = load_client()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup = TOKENS.with_name(f"x_tokens.json.pre-refresh-{stamp}")
    backup.write_text(TOKENS.read_text())
    os.chmod(backup, 0o600)

    try:
        d = refresh(tok, client_id, client_secret)
    except urllib.error.HTTPError as e:
        detail = e.read()[:300].decode(errors="replace")
        alt = load_xurl()
        if not alt:
            print("refresh failed:", e.code, detail, file=sys.stderr)
            return 3
        print(f"x_tokens.json refresh failed ({e.code}); trying the xurl store", file=sys.stderr)
        try:
            d = refresh({"refresh_token": alt["refresh_token"]},
                        alt["client_id"], alt["client_secret"])
        except urllib.error.HTTPError as e2:
            print("refresh failed in both stores:", e2.code,
                  e2.read()[:300].decode(errors="replace"), file=sys.stderr)
            return 3

    new = {
        "access_token": d["access_token"],
        "refresh_token": d.get("refresh_token", tok["refresh_token"]),
        "expires_in": d.get("expires_in", 7200),
        "obtained_at": int(time.time()),
        "scope": d.get("scope", tok.get("scope", "")),
        "token_type": d.get("token_type", "bearer"),
    }
    tmp = TOKENS.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(new, indent=2))
    os.chmod(tmp, 0o600)
    tmp.replace(TOKENS)
    synced = sync_xurl(new)
    print(f"refreshed, valid for {new['expires_in']}s, old token saved to {backup.name}"
          f"{', xurl store synced' if synced else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

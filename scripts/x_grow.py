#!/usr/bin/env python3
"""Grow the X account deliberately: follow a curated list, capped, and keep score.

Following is the cheap half. What actually converts is replying where the audience
already is, so this records the follower count before and after each run and keeps
a dated history in docs/growth/history.jsonl - a growth claim with no series is a
guess, and we already learned that lesson with figures.

  python3 scripts/x_grow.py --limit 5
  python3 scripts/x_grow.py --status
  python3 scripts/x_grow.py --limit 5 --dry-run
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

CFG = pathlib.Path.home() / ".config" / "agent-market-worker" / "x_tokens.json"
TARGETS = pathlib.Path("docs/growth/targets.json")
HISTORY = pathlib.Path("docs/growth/history.jsonl")
STATE = pathlib.Path("docs/growth/state.json")
API = "https://api.x.com/2"


def token() -> str:
    return json.loads(CFG.read_text())["access_token"]


def call(method: str, path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {token()}",
                                          "Content-Type": "application/json",
                                          "User-Agent": "a1scope/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"error": e.code, "detail": e.read()[:300].decode(errors="replace")}


def me() -> dict:
    return (call("GET", "/users/me?user.fields=public_metrics").get("data") or {})


def lookup(handle: str) -> dict:
    return (call("GET", f"/users/by/username/{handle}?user.fields=public_metrics").get("data") or {})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = json.loads(TARGETS.read_text())
    state = json.loads(STATE.read_text()) if STATE.exists() else {"followed": {}, "days": {}}
    today = dt.date.today().isoformat()
    done_today = state["days"].get(today, 0)

    account = me()
    if not account:
        print("cannot read own account - token may lack users.read", flush=True)
        return 2
    metrics = account.get("public_metrics") or {}
    print(f"@{account.get('username')} followers={metrics.get('followers_count', '?')} "
          f"following={metrics.get('following_count', '?')} posts={metrics.get('tweet_count', '?')}")

    if args.status:
        print(f"followed so far: {len(state['followed'])} | today: {done_today}/{cfg['policy']['max_follows_per_day']}")
        recent = [l for l in HISTORY.read_text().splitlines()][-5:] if HISTORY.exists() else []
        for line in recent:
            d = json.loads(line)
            print(f"  {d['at'][:16]} followers={d.get('followers')} following={d.get('following')} new={d.get('followed')}")
        return 0

    budget = min(args.limit, cfg["policy"]["max_follows_per_run"],
                 max(0, cfg["policy"]["max_follows_per_day"] - done_today))
    if budget <= 0:
        print("daily follow cap reached"); return 0

    results, newly = [], 0
    for t in cfg["targets"]:
        if newly >= budget:
            break
        handle = t["handle"]
        if handle.lower() in state["followed"]:
            continue
        u = lookup(handle)
        if not u.get("id"):
            results.append((handle, "lookup failed")); continue
        if args.dry_run:
            print(f"  would follow @{handle} ({u.get('public_metrics', {}).get('followers_count', '?')} followers)")
            newly += 1
            continue
        r = call("POST", f"/users/{account['id']}/following", {"target_user_id": u["id"]})
        if (r.get("data") or {}).get("following"):
            state["followed"][handle.lower()] = {"at": dt.datetime.now(dt.timezone.utc).isoformat(), "why": t["why"]}
            newly += 1
            results.append((handle, "followed"))
        else:
            results.append((handle, f"failed: {str(r.get('detail') or r.get('error'))[:80]}"))
        time.sleep(cfg["policy"]["min_seconds_between"])

    if not args.dry_run and newly:
        state["days"][today] = done_today + newly
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state, indent=2))
        after = me()
        m2 = after.get("public_metrics") or {}
        HISTORY.parent.mkdir(parents=True, exist_ok=True)
        with HISTORY.open("a") as fh:
            fh.write(json.dumps({"at": dt.datetime.now(dt.timezone.utc).isoformat(),
                                 "followed": newly, "followers": m2.get("followers_count"),
                                 "following": m2.get("following_count")}) + "\n")

    for h, st in results:
        print(f"  {h:<18} {st}")
    print(f"followed {newly} this run")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

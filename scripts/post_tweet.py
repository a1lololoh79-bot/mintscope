#!/usr/bin/env python3
"""Post a tweet only if the statement gate approves it.

Runs scripts/statement_check.py first; refuses to send when it blocks. This is the
enforcement point that matters — a policy nobody runs before pressing send is
decoration.

Usage:
  python3 scripts/post_tweet.py --text "..." --evidence https://...
  python3 scripts/post_tweet.py --file draft.txt --evidence https://... [--reply-to ID]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

CREDS = Path.home() / ".config/agent-market-worker/x_tokens.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--text")
    src.add_argument("--file")
    ap.add_argument("--evidence", required=True, help="URL backing any figures in the text")
    ap.add_argument("--reply-to", default=None)
    args = ap.parse_args()

    text = args.text if args.text is not None else Path(args.file).read_text()

    gate = subprocess.run(
        [sys.executable, "scripts/statement_check.py", "--platform", "x",
         "--evidence", args.evidence, "--text", text],
        capture_output=True, text=True)
    print(gate.stdout.strip())
    if gate.returncode != 0:
        print("\nrefusing to post: fix the findings, then re-run", file=sys.stderr)
        return 1

    body = {"text": text}
    if args.reply_to:
        body["reply"] = {"in_reply_to_tweet_id": args.reply_to}
    tok = json.loads(CREDS.read_text())
    req = urllib.request.Request("https://api.x.com/2/tweets",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {tok['access_token']}",
                 "Content-Type": "application/json", "User-Agent": "MintScope/1.0"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read())
    except urllib.error.HTTPError as e:
        print("post failed:", e.code, e.read()[:300].decode(), file=sys.stderr)
        return 2
    tid = d["data"]["id"]
    print(f"posted: https://x.com/A1lololoh79/status/{tid}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

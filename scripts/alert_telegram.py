#!/usr/bin/env python3
"""Send new watch-archive alerts to Telegram through the existing gateway bot.

No second bot, no token handling here: it shells out to `hermes send -t telegram`,
which reuses the gateway's configured credentials. State is a byte offset into the
JSONL archive, so each alert is sent once even if the timer runs often.

  python3 scripts/alert_telegram.py            # send anything new
  python3 scripts/alert_telegram.py --test     # prove the channel works
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

ARCHIVE = pathlib.Path("docs/data/watch-archive.jsonl")
STATE = pathlib.Path.home() / ".local/state/mintscope/alert-offset.json"


def send(text: str) -> tuple[bool, str]:
    p = subprocess.run(["hermes", "send", "-t", "telegram", "--", text],
                       capture_output=True, text=True, timeout=60)
    return p.returncode == 0, (p.stdout or p.stderr).strip()[-160:]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()

    if args.test:
        ok, detail = send("MintScope alert channel test. Not investment advice.")
        print("test:", "sent" if ok else "failed", "|", detail)
        return 0 if ok else 1

    if not ARCHIVE.exists():
        print("no archive yet"); return 0

    state = json.loads(STATE.read_text()) if STATE.exists() else {"offset": 0}
    data = ARCHIVE.read_bytes()
    start = int(state.get("offset") or 0)
    if start > len(data):          # archive was rotated or rewritten
        start = 0
    chunk = data[start:]
    sent = 0
    for raw in chunk.splitlines():
        if not raw.strip():
            continue
        try:
            e = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if not e.get("alert"):
            continue
        text = (f"{e.get('symbol') or e.get('mint','?')[:8]} score dropped to "
                f"{e.get('score')}/100 ({e.get('verdict')}) at {e.get('at','')}.\n"
                f"Failing: {', '.join(e.get('fails') or []) or 'none'}\n"
                f"https://a1lololoh79-bot.github.io/mintscope/t/{e.get('mint')}.html\n"
                f"Not investment advice.")
        ok, detail = send(text)
        print(("sent " if ok else "FAILED ") + text.splitlines()[0])
        sent += 1

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"offset": len(data), "sent_last_run": sent}))
    print(f"{sent} alert(s) sent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

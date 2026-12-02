#!/usr/bin/env python3
"""Read Gmail through the logged-in desktop Chromium (CDP), not IMAP.

Why: this box has no Google OAuth token and no app password. What it does have
is the VNC Chromium profile at /home/lololoh/vnc-chrome, already signed in to
Gmail, exposing DevTools on port 9222. That session is the mailbox.

Usage:
  python3 scripts/gmail_cdp.py search "coingecko"
  python3 scripts/gmail_cdp.py read "coingecko"        # opens first match, prints body
  python3 scripts/gmail_cdp.py key "coingecko"         # extract CG-… key and store it

Requires: the vnc chromium running with --remote-debugging-port=9222 on :1.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cdp_client import CDP  # vendored stdlib CDP client, same folder

KEY_FILE = Path.home() / ".config" / "mintscope" / "coingecko.key"
KEY_RE = re.compile(r"\b(CG-[A-Za-z0-9]{8,})\b")


def connect() -> CDP:
    return CDP(port=int(os.environ.get("CDP_PORT", "9222")), url_filter="mail.google.com")


def wait_text(c: CDP, minimum: int = 600, tries: int = 6) -> str:
    txt = ""
    for _ in range(tries):
        time.sleep(5)
        txt = c.eval("document.body.innerText") or ""
        if len(txt) >= minimum:
            break
    return txt


def cmd_search(c: CDP, query: str) -> int:
    c.call("Page.navigate", url=f"https://mail.google.com/mail/u/0/#search/{quote(query)}")
    txt = wait_text(c)
    print(txt[:2500])
    return 0


def open_first(c: CDP) -> str:
    c.eval("""(() => {const rows=[...document.querySelectorAll('tr.zA, div[role=main] tr')];
      const r=rows.find(x=>!(x.innerText||'').startsWith('From'))||rows[0];
      if(r){r.click(); return true;} return false;})()""")
    time.sleep(6)
    return c.eval("document.body.innerText") or ""


def cmd_read(c: CDP, query: str) -> int:
    cmd_search(c, query)
    txt = open_first(c)
    print("\n===== MESSAGE =====\n")
    print(txt[:4000])
    return 0


def cmd_key(c: CDP, query: str) -> int:
    cmd_search(c, query)
    txt = open_first(c)
    match = KEY_RE.search(txt)
    if not match:
        print("no CG- key found in the opened message", file=sys.stderr)
        return 1
    key = match.group(1)
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    KEY_FILE.write_text(key)
    os.chmod(KEY_FILE, 0o600)
    print(f"stored key -> {KEY_FILE}  masked: {key[:5]}...{key[-4:]}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Gmail via the desktop Chromium session")
    ap.add_argument("action", choices=["search", "read", "key"])
    ap.add_argument("query")
    args = ap.parse_args()

    c = connect()
    try:
        return {"search": cmd_search, "read": cmd_read, "key": cmd_key}[args.action](c, args.query)
    finally:
        c.close()


if __name__ == "__main__":
    raise SystemExit(main())

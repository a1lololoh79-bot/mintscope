#!/usr/bin/env python3
"""Fetch the Coingecko Analyst key from Gmail over IMAP and store it safely.

Credentials: an app password at ~/.config/gmail/app-password (mode 600).
Output:      ~/.config/mintscope/coingecko.key (mode 600)
Printing:    masked key only. The full key is never written to stdout, so it
             does not land in shell history, logs or transcripts.

Usage: python3 scripts/gmail_key.py [--show-subjects]
"""
from __future__ import annotations

import argparse
import imaplib
import os
import re
import sys
from email.header import decode_header
from email.message import Message
from email import message_from_bytes
from pathlib import Path

ACCOUNT = os.environ.get("GMAIL_USER", "a1lololoh79@gmail.com")
PASSWORD_FILE = Path(os.environ.get("GMAIL_APP_PASSWORD_FILE",
                                    Path.home() / ".config" / "gmail" / "app-password"))
KEY_FILE = Path(os.environ.get("COINGECKO_KEY_FILE",
                               Path.home() / ".config" / "mintscope" / "coingecko.key"))

# Coingecko keys are CG-<alnum>; be generous about length so a new format still matches.
KEY_RE = re.compile(r"\b(CG-[A-Za-z0-9]{8,})\b")


def decode(value: str | None) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    out = []
    for text, enc in parts:
        out.append(text.decode(enc or "utf-8", "replace") if isinstance(text, bytes) else text)
    return "".join(out)


def _part_text(part: Message) -> str:
    payload = part.get_payload(decode=True)
    if not isinstance(payload, (bytes, bytearray)):
        return ""
    return bytes(payload).decode(part.get_content_charset() or "utf-8", "replace")


def body_text(msg: Message) -> str:
    if msg.is_multipart():
        chunks = [_part_text(part) for part in msg.walk()
                  if part.get_content_type() in ("text/plain", "text/html")]
        return "\n".join(c for c in chunks if c)
    return _part_text(msg)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--show-subjects", action="store_true",
                    help="list recent Coingecko subjects without extracting a key")
    ap.add_argument("--sender", default="coingecko", help="sender substring to search for")
    args = ap.parse_args()

    if not PASSWORD_FILE.exists():
        print(f"missing app password file: {PASSWORD_FILE}", file=sys.stderr)
        return 2
    password = PASSWORD_FILE.read_text().strip().replace(" ", "")

    M = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    try:
        M.login(ACCOUNT, password)
    except imaplib.IMAP4.error as exc:
        print(f"login failed: {exc}", file=sys.stderr)
        return 3

    M.select("INBOX")
    typ, data = M.search(None, "FROM", args.sender)
    ids = data[0].split() if data and data[0] else []
    if not ids:
        typ, data = M.search(None, "TEXT", "coingecko")
        ids = data[0].split() if data and data[0] else []
    print(f"{len(ids)} candidate message(s) from/to coingecko")

    found = None
    for mid in reversed(ids[-15:]):          # newest first
        typ, raw = M.fetch(mid, "(RFC822)")
        if typ != "OK" or not raw or not isinstance(raw[0], tuple):
            continue
        payload = raw[0][1]
        if not isinstance(payload, (bytes, bytearray)):
            continue
        msg = message_from_bytes(bytes(payload))
        subject = decode(msg.get("Subject"))
        date = msg.get("Date", "")
        text = body_text(msg)
        if args.show_subjects:
            print(f"- {date} | {subject}")
            continue
        match = KEY_RE.search(text) or KEY_RE.search(subject)
        if match:
            found = (match.group(1), subject, date)
            break

    M.logout()

    if args.show_subjects:
        return 0
    if not found:
        print("no CG- key found in recent messages. Re-run with --show-subjects to inspect subjects.")
        return 1

    key, subject, date = found
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    KEY_FILE.write_text(key)
    os.chmod(KEY_FILE, 0o600)
    print(f"stored key from '{subject}' ({date}) -> {KEY_FILE}")
    print(f"masked: {key[:5]}...{key[-4:]}  length={len(key)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

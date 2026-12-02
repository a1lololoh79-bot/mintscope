"""Command line entry point: audit a mint, or watch a list autonomously."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from .audit import audit, render_html, render_markdown


def _write(path: str, text: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def cmd_audit(args: argparse.Namespace) -> int:
    bundle = audit(args.mint, with_onchain=not args.no_onchain)
    md = render_markdown(bundle)
    if args.md:
        _write(args.md, md)
    if args.html:
        _write(args.html, render_html(bundle))
    if args.json:
        _write(args.json, json.dumps(bundle, indent=2))
    if not (args.md or args.html or args.json):
        print(md)
    else:
        s = bundle["summary"]
        print(f"{bundle['subject'].get('symbol') or args.mint[:8]}: "
              f"{s['verdict']} ({s['score']}/100) "
              f"- {s['counts']['pass']} pass / {s['counts']['warn']} warn / "
              f"{s['counts']['fail']} fail / {s['counts']['unknown']} unverified")
    return 0


def cmd_watch(args: argparse.Namespace) -> int:
    """Poll a watchlist, alert on a worsening verdict, append a JSONL journal."""
    watchlist = [line.split("#", 1)[0].strip() for line in Path(args.file).read_text().splitlines()
                 if line.split("#", 1)[0].strip()]
    state_path = Path(args.state)
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    journal = Path(args.journal)
    cycles = 0

    while True:
        for mint in watchlist:
            try:
                bundle = audit(mint, with_onchain=not args.no_onchain)
            except Exception as exc:  # keep the loop alive, record the failure
                print(f"{mint}: audit failed: {exc}", file=sys.stderr, flush=True)
                continue
            s = bundle["summary"]
            prev = state.get(mint) or {}
            prev_score = prev.get("score")
            prev_verdict = prev.get("verdict")
            alert = prev_score is not None and s["score"] < prev_score - args.drop
            entry = {
                "at": bundle["generated_at"], "mint": mint,
                "symbol": bundle["subject"].get("symbol"),
                "score": s["score"], "verdict": s["verdict"],
                "fails": [f["id"] for f in bundle["findings"] if f["status"] == "fail"],
                "unknowns": [f["id"] for f in bundle["findings"] if f["status"] == "unknown"],
                "alert": bool(alert),
            }
            with journal.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry) + "\n")
            state[mint] = {"score": s["score"], "verdict": s["verdict"],
                           "at": bundle["generated_at"]}
            state_path.write_text(json.dumps(state, indent=2))
            print(f"{entry['symbol'] or mint[:8]}: {s['verdict']} {s['score']}/100"
                  + ("  <-- ALERT" if alert else ""), flush=True)
            if alert and args.webhook:
                _post(args.webhook, entry)
        cycles += 1
        if args.cycles and cycles >= args.cycles:
            return 0
        time.sleep(max(60, args.interval))


def _post(url: str, payload: dict) -> None:
    from urllib.request import Request, urlopen
    body = json.dumps(payload).encode()
    req = Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            print(f"  webhook -> {resp.status}", flush=True)
    except Exception as exc:
        print(f"  webhook failed: {exc}", file=sys.stderr, flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mintscope",
        description="Audit a Solana token against CoinGecko market/onchain data and Solana RPC facts.")
    sub = parser.add_subparsers(dest="command", required=True)

    a = sub.add_parser("audit", help="Audit one token mint")
    a.add_argument("mint", help="SPL token mint address")
    a.add_argument("--md", help="write the Markdown report here")
    a.add_argument("--html", help="write the standalone HTML report here")
    a.add_argument("--json", help="write the evidence bundle here")
    a.add_argument("--no-onchain", action="store_true",
                   help="skip CoinGecko onchain endpoints (no API key needed)")
    a.set_defaults(func=cmd_audit)

    w = sub.add_parser("watch", help="Poll a watchlist and alert on score drops")
    w.add_argument("--file", default="watchlist.txt")
    w.add_argument("--interval", type=int, default=900)
    w.add_argument("--cycles", type=int, default=0, help="0 = run forever")
    w.add_argument("--out", default="reports")
    w.add_argument("--state", default="reports/watch_state.json")
    w.add_argument("--journal", default="reports/watch.jsonl")
    w.add_argument("--drop", type=float, default=8.0,
                   help="alert when the score falls by more than this many points")
    w.add_argument("--webhook", default=os.environ.get("MINSCOPE_WEBHOOK", ""))
    w.add_argument("--no-onchain", action="store_true")
    w.set_defaults(func=cmd_watch)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

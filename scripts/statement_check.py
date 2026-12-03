#!/usr/bin/env python3
"""Statement gate: review outgoing public text before it is posted.

Enforces S1-S6 in docs/COMPLIANCE.md, appends every review to
docs/statements-log.json, and exits non-zero when the text should not be sent.

Usage:
  python3 scripts/statement_check.py --text "Pooled liquidity was $1,761" \
      --platform x --evidence https://.../newest-pools-batch.html
  python3 scripts/statement_check.py --file draft.txt --platform moltbook
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

RULES_VERSION = "2026-12-02.1"
LOG = Path("docs/statements-log.json")

ACCUSATIONS = ("scam", "fraud", "ponzi", "rug pull", "rugged", "thief", "thieves",
               "criminal", "steal", "stole", "liar", "lying", "fake team", "exit scam")
ABSOLUTES = ("guaranteed", "risk-free", "risk free", "can't lose", "cannot lose",
             "always profitable", "never fails", "sure thing")
ADVICE = ("you should buy", "you should sell", "invest in", "ape in", "buy now",
          "don't buy", "sell now", "load up", "guaranteed returns")
DISCLOSURE = ("affiliate", "referral link", "may earn a commission")
AFFILIATE_MARKERS = ("ref=95350655", "binance.com/register", "nansen.ai/r/")
NOT_ADVICE = re.compile(r"not investment advice", re.I)
FIGURE = re.compile(r"(\$\s?[\d,]{2,}|\d+(\.\d+)?%)")


def check(text: str, platform: str, evidence: str | None) -> dict:
    low = text.lower()
    findings = []

    for phrase in ACCUSATIONS:                       # S1
        if phrase in low:
            findings.append(("S1", f"accusation language: '{phrase}' - state the measurement instead"))
            break
    for phrase in ABSOLUTES:                         # S2
        if phrase in low:
            findings.append(("S2", f"absolute/guarantee claim: '{phrase}'"))
            break
    for phrase in ADVICE:                            # S3
        if phrase in low:
            findings.append(("S3", f"advice phrasing: '{phrase}'"))
            break
    if FIGURE.search(text) and not (evidence or "http" in low):   # S4
        findings.append(("S4", "numeric claim without a source link or evidence URL"))
    if any(m in low for m in AFFILIATE_MARKERS) and not any(d in low for d in DISCLOSURE):  # S5
        findings.append(("S5", "affiliate link without disclosure"))
    # S6 applies to asset-specific figures or explicit risk/return claims, not to
    # a tool announcement. Saying "we built an auditor" needs no disclaimer;
    # saying "this pool moved 38%" does.
    # An asset claim is a figure, not a topic word. Talking about liquidity while
    # describing a logging habit is not a risk claim, and forcing a disclaimer onto
    # it trains people to ignore the disclaimer where it matters.
    asset_specific = bool(FIGURE.search(text))
    if asset_specific and not NOT_ADVICE.search(text):
        findings.append(("S6", "asset-specific figures without 'not investment advice'"))

    return {"platform": platform, "text": text, "evidence": evidence,
            "findings": [{"rule": r, "detail": d} for r, d in findings],
            "verdict": "approved" if not findings else "blocked"}


def main() -> int:
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--text")
    src.add_argument("--file")
    ap.add_argument("--platform", default="x")
    ap.add_argument("--evidence", default=None, help="URL or citation backing any figures")
    ap.add_argument("--override", nargs=2, action="append", default=[], metavar=("RULE", "REASON"))
    args = ap.parse_args()

    text = args.text if args.text is not None else Path(args.file).read_text()
    res = check(text, args.platform, args.evidence)

    overrides = {r: reason for r, reason in args.override}
    kept = []
    for f in res["findings"]:
        if f["rule"] in overrides:
            f["detail"] += f" [OVERRIDE: {overrides[f['rule']]}]"
            res.setdefault("overrides", []).append({"rule": f["rule"], "reason": overrides[f["rule"]]})
        else:
            kept.append(f)
    res["findings"] = kept
    res["verdict"] = "approved" if not kept else "blocked"

    entry = {"reviewed_at": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
             "rules_version": RULES_VERSION, **res}
    log = json.loads(LOG.read_text()) if LOG.exists() else {"entries": []}
    log["entries"].append(entry)
    LOG.write_text(json.dumps(log, indent=2))

    print(f"{res['verdict'].upper()} · {len(kept)} finding(s) · {len(text)} chars")
    for f in kept:
        print(f"  {f['rule']}: {f['detail']}")
    print(f"  logged -> {LOG}")
    return 0 if not kept else 1


if __name__ == "__main__":
    raise SystemExit(main())

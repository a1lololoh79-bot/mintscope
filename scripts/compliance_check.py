#!/usr/bin/env python3
"""Compliance gate for published content.

Checks every HTML page under docs/ against the rules in docs/COMPLIANCE.md,
appends a review record to docs/compliance-log.json, and exits non-zero if any
page fails. Run it before committing content; a failing page should not ship.

Usage:
  python3 scripts/compliance_check.py              # check all pages
  python3 scripts/compliance_check.py --page docs/blog/x.html
  python3 scripts/compliance_check.py --override C7 "comparison page, figures linked in table"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

RULES_VERSION = "2026-12-02.1"
DOCS = Path("docs")
LOG = DOCS / "compliance-log.json"

AFFILIATE_MARKERS = ("ref=95350655", "binance.com/register", "nansen.ai/r/", "birdeye")
DISCLOSURE_PATTERNS = (r"affiliate disclosure", r"may earn a commission", r"referral link")
NOT_ADVICE = re.compile(r"not investment advice", re.I)
PROHIBITED = ("guaranteed", "risk-free", "will make you", "can't lose", "cannot lose", "guaranteed funded")
JURISDICTION = re.compile(r"restricted (jurisdiction|countr)|not available in|geoblock", re.I)
SOURCE_LINK = re.compile(r"(github\.com/[^\"']*(data|blob)|docs/data/|source)", re.I)
# A figure without a date is a claim with an expiry nobody can see.
DATED = re.compile(r"20\d\d-\d\d-\d\d")
STALENESS_NOTICE = re.compile(r"(as of|changes every block|re-run (the )?(audit|before acting))", re.I)
MALAYSIA = re.compile(r"malaysia", re.I)
FIGURES = re.compile(r"(\$\s?[\d,]{2,}|\d+(\.\d+)?%)")


def strip_tags(html: str) -> str:
    return re.sub(r"<[^>]+>", " ", html)


def check_page(path: Path) -> dict:
    html = path.read_text()
    text = strip_tags(html)
    low = text.lower()
    findings = []

    affiliate = [m for m in AFFILIATE_MARKERS if m in html]
    has_affiliate = bool(affiliate)

    # C1 / C2 disclosure
    if has_affiliate:
        if not any(re.search(p, low) for p in DISCLOSURE_PATTERNS):
            findings.append(("C1", "affiliate link without disclosure"))
        else:
            # Both offsets must come from the SAME string. Comparing an index in the
            # raw HTML with one in the tag-stripped text made every long page look
            # like a distant disclosure.
            raw_low = html.lower()
            first_link = min((raw_low.find(m) for m in affiliate if raw_low.find(m) >= 0), default=-1)
            disc = min((raw_low.find(p) for p in ("affiliate disclosure", "may earn a commission")
                        if raw_low.find(p) >= 0), default=-1)
            if first_link >= 0 and disc >= 0 and abs(disc - first_link) > 2500:
                findings.append(("C2", "disclosure more than ~2500 chars from the link"))

        # C3 rel=sponsored on affiliate anchors
        for m in re.finditer(r"<a\b[^>]*href=\"([^\"]+)\"[^>]*>", html):
            tag, href = m.group(0), m.group(1)
            if any(k in href for k in ("ref=95350655", "binance.com/register")):
                if "sponsored" not in tag:
                    findings.append(("C3", "affiliate anchor missing rel=sponsored"))

        # C6 jurisdiction notice
        if not JURISDICTION.search(text):
            findings.append(("C6", "exchange link without restricted-jurisdiction notice"))

        # C8 Malaysian targeting
        if MALAYSIA.search(text):
            findings.append(("C8", "Malaysia mentioned alongside an affiliate exchange link"))

    # C4 not-advice
    financial = bool(re.search(r"(market cap|liquidity|token|trading|exchange|price)", low))
    if financial and not NOT_ADVICE.search(text):
        findings.append(("C4", "financial page without a not-investment-advice line"))

    # C5 prohibited claims
    for phrase in PROHIBITED:
        if phrase in low:
            findings.append(("C5", f"prohibited claim: '{phrase}'"))

    # C7 sourced figures
    if FIGURES.search(text) and not SOURCE_LINK.search(html):
        findings.append(("C7", "figures present without a source/dataset link"))

    # C9 dated figures: a number that never expires is a number nobody can check
    if FIGURES.search(text) and not (DATED.search(text) and STALENESS_NOTICE.search(text)):
        findings.append(("C9", "figures without a date and a staleness notice "
                               "(\"as of <timestamp> ... data changes every block\")"))

    return {"page": str(path), "affiliate_links": affiliate, "findings": findings,
            "verdict": "pass" if not findings else "fail"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", action="append", default=None)
    ap.add_argument("--override", nargs=2, action="append", default=[],
                    metavar=("RULE", "REASON"))
    args = ap.parse_args()

    pages = ([Path(p) for p in args.page] if args.page
             else sorted(DOCS.glob("*.html")) + sorted(DOCS.glob("blog/*.html")) + sorted(DOCS.glob("t/*.html")))
    results = [check_page(p) for p in pages]

    overrides = {r: reason for r, reason in args.override}
    for res in results:
        kept = []
        for rule, detail in res["findings"]:
            if rule in overrides:
                detail += f" [OVERRIDE: {overrides[rule]}]"
                res.setdefault("overrides", []).append({"rule": rule, "reason": overrides[rule]})
            else:
                kept.append((rule, detail))
        res["findings"] = kept
        res["verdict"] = "pass" if not kept else "fail"

    entry = {
        "reviewed_at": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
        "rules_version": RULES_VERSION,
        "pages": results,
        "verdict": "pass" if all(r["verdict"] == "pass" for r in results) else "fail",
    }
    LOG.parent.mkdir(parents=True, exist_ok=True)
    log = json.loads(LOG.read_text()) if LOG.exists() else {"entries": []}
    log["entries"].append(entry)
    LOG.write_text(json.dumps(log, indent=2))

    fails = 0
    for r in results:
        mark = "PASS" if r["verdict"] == "pass" else "FAIL"
        print(f"[{mark}] {r['page']}")
        for rule, detail in r["findings"]:
            print(f"        {rule}: {detail}")
            fails += 1
    print(f"\n{len(results)} pages · {fails} finding(s) · log: {LOG}")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

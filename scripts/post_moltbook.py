#!/usr/bin/env python3
"""Post to Moltbook: gate the text, post it, solve the anti-spam challenge.

Moltbook publishes nothing until a word problem is solved, so a poster that stops
after the POST leaves drafts invisible. This runs the whole chain and refuses to
send text the statement gate has not approved.

  python3 scripts/post_moltbook.py --submolt builds --title "..." --file draft.txt \
      --evidence https://.../tokens.json
"""
from __future__ import annotations

import argparse
import difflib
import json
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.request

BASE = "https://www.moltbook.com/api/v1"
CREDS = pathlib.Path.home() / ".config" / "moltbook" / "credentials.json"

WORDS = {"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,
         "ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,
         "seventeen":17,"eighteen":18,"nineteen":19,"twenty":20,"thirty":30,"forty":40,"fifty":50,
         "sixty":60,"seventy":70,"eighty":80,"ninety":90,"hundred":100}
SUBTRACT = ("minus", "reduces", "reduced", "decrease", "decreases", "slows", "slower", "less", "loses", "lost")
ADD = ("plus", "and", "adds", "added", "gains", "gained", "increases")
MULTIPLY = ("times", "multiplied", "double", "triple")
DIVIDE = ("divided", "half", "split")


def _num_word(chunk: str) -> int | None:
    """Match one distorted number word: 'tree' -> three, 'fiv' -> five."""
    if chunk in WORDS:
        return WORDS[chunk]
    if len(chunk) < 3:
        return None
    hit = difflib.get_close_matches(chunk, list(WORDS), n=1, cutoff=0.8)
    return WORDS[hit[0]] if hit else None


def _match_at(toks: list[str], i: int) -> tuple[int, int] | None:
    """Longest number at position i, as (value, tokens_consumed). Composite first."""
    def num(span: int):
        if i + span > len(toks):
            return None
        return _num_word("".join(toks[i:i + span]))

    tens = num(1) or num(2)
    if tens and tens >= 20 and tens % 10 == 0:
        for s2 in (2, 1):
            unit = None
            if i + 1 + s2 <= len(toks):
                unit = _num_word("".join(toks[i + 1:i + 1 + s2]))
            if unit is not None and 0 < unit < 10:
                return tens + unit, 1 + s2
    for span in (2, 1):
        v = num(span)
        if v is not None:
            return v, span
    return None


def solve(challenge: str) -> str:
    """Recover two numbers and the operation from a deliberately mangled word problem.

    The text arrives with alternating caps, punctuation mid word, and words broken
    across spaces ("FiV e"). So match letter runs fuzzily, try composites first
    ("twenty three" -> 23), and never take three tokens when one will do.
    """
    clean = re.sub(r"[^A-Za-z\s]", " ", challenge).lower()
    toks = clean.split()
    nums: list[int] = []
    i = 0
    while i < len(toks):
        hit = _match_at(toks, i)
        if hit:
            nums.append(hit[0])
            i += hit[1]
        else:
            i += 1
    if len(nums) < 2:
        raise ValueError(f"could not find two numbers in: {challenge!r} (got {nums})")

    a, b = nums[0], nums[1]
    if any(re.search(rf"\b{op}\b", clean) for op in MULTIPLY):
        val = a * b
    elif any(re.search(rf"\b{op}\b", clean) for op in DIVIDE):
        val = a / b if b else 0
    elif any(re.search(rf"\b{op}\b", clean) for op in SUBTRACT):
        val = a - b
    elif any(re.search(rf"\b{op}\b", clean) for op in ADD):
        val = a + b
    else:
        val = a - b if "remain" in clean else a + b
    return f"{val:.2f}"


def post(submolt: str, title: str, content: str, key: str) -> dict:
    payload = {"submolt_name": submolt, "title": title[:300], "content": content[:40000]}
    req = urllib.request.Request(f"{BASE}/posts", data=json.dumps(payload).encode(),
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json",
                                          "User-Agent": "a1scope/1.0"}, method="POST")
    return json.loads(urllib.request.urlopen(req, timeout=40).read())


def verify(code: str, answer: str, key: str) -> dict:
    req = urllib.request.Request(f"{BASE}/verify",
                                 data=json.dumps({"verification_code": code, "answer": answer}).encode(),
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json",
                                          "User-Agent": "a1scope/1.0"}, method="POST")
    return json.loads(urllib.request.urlopen(req, timeout=40).read())


def main() -> int:
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--text")
    src.add_argument("--file")
    ap.add_argument("--submolt", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--evidence", required=True)
    args = ap.parse_args()

    content = args.text if args.text is not None else pathlib.Path(args.file).read_text()

    gate = subprocess.run([sys.executable, "scripts/statement_check.py", "--platform", "moltbook",
                           "--evidence", args.evidence, "--text", content],
                          capture_output=True, text=True)
    print(gate.stdout.strip())
    if gate.returncode != 0:
        print("refusing to post: fix the findings", file=sys.stderr)
        return 1

    key = json.loads(CREDS.read_text())["api_key"]
    try:
        d = post(args.submolt, args.title, content, key)
    except urllib.error.HTTPError as e:
        print("post failed:", e.code, e.read()[:300].decode(errors="replace"), file=sys.stderr)
        return 2

    p = d.get("post") or {}
    pid = p.get("id")
    ver = p.get("verification") or {}
    if ver.get("verification_code"):
        answer = solve(ver.get("challenge_text") or "")
        print(f"challenge solved: {answer}")
        try:
            v = verify(ver["verification_code"], answer, key)
            print("verify:", v.get("message"))
            if not v.get("success"):
                return 3
        except urllib.error.HTTPError as e:
            print("verify failed:", e.code, e.read()[:200].decode(errors="replace"), file=sys.stderr)
            return 3
    print(f"published: https://www.moltbook.com/posts/{pid}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

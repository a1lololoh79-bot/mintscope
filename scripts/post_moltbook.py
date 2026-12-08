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
from collections.abc import Set as AbstractSet
from functools import lru_cache

BASE = "https://www.moltbook.com/api/v1"
CREDS = pathlib.Path.home() / ".config" / "moltbook" / "credentials.json"

UNITS = {"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9}
TEENS = {"ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,
         "seventeen":17,"eighteen":18,"nineteen":19}
TENS = {"twenty":20,"thirty":30,"forty":40,"fifty":50,"sixty":60,"seventy":70,"eighty":80,"ninety":90}
WORDS = {"zero":0, **UNITS, **TEENS, **TENS, "hundred":100}
SUBTRACT = ("minus", "reduces", "reduced", "decrease", "decreases", "slows", "slower", "less", "loses", "lost")
ADD = ("plus", "and", "adds", "added", "gains", "gained", "increases")
MULTIPLY = ("times", "multiplied", "multiplies", "multiply", "multiplying", "double", "triple")
DIVIDE = ("divided", "half", "split")
# Order matters: "and" is filler in "swims at twenty and slows by five", so a
# subtraction word has to win over a conjunction.
OP_PRIORITY = (("multiply", MULTIPLY), ("divide", DIVIDE), ("subtract", SUBTRACT), ("add", ADD))
OP_WORDS = frozenset().union(*(set(words) for _, words in OP_PRIORITY))
# A mangled operation word is matched fuzzily only when the fragment is nearly
# the word. "lObSt" (from "lobster") scored 0.889 against "lost" and turned a
# 23 + 7 challenge into a subtraction, so the bar is 0.92 and the length may
# differ by at most two letters.
OP_FUZZY_CUTOFF = 0.92
OP_FUZZY_LEN_GAP = 2
# A mangled number is a letter run that is exactly a number word, or close enough
# to one. "for" scores 0.857 against "four" and was being read as 4, which is how
# 26 times 32 came out as 4 times 20. The fix is that only joined fragments are
# fuzzy matched, never a single token.
FUZZY_MIN_LEN = 4
FUZZY_CUTOFF = 0.80


def _norm(s: str) -> str:
    """Collapse doubled letters: mangling duplicates them ("twenntyy")."""
    return re.sub(r"(.)\1+", r"\1", s)


def _closest(chunk: str, fuzzy: bool = True) -> tuple[int, float] | None:
    """One number word, exact or fuzzy, with the quality of the match.

    Fuzzy is for shattered words, which arrive as several fragments joined back
    together. A single token has to be exact: "then" scores 0.857 against "ten"
    and "for" scores 0.857 against "four", and neither is a number.
    """
    if chunk in WORDS:
        return WORDS[chunk], 1.0
    if not fuzzy or len(chunk) < FUZZY_MIN_LEN:
        return None
    cn = _norm(chunk)
    best = None
    for word, val in WORDS.items():
        ratio = difflib.SequenceMatcher(None, cn, _norm(word)).ratio()
        if ratio >= FUZZY_CUTOFF and (best is None or ratio > best[1]):
            best = (val, ratio)
    return best


def _spelling(word: str, chunk: str, cutoff: float = 0.80) -> tuple[int, float] | None:
    """A number word corrupted in place, with no extra letters on either end.

    Equal length is what separates a mangled spelling from junk glued onto a
    number. "twenntyy" is six letters against "twenty", so it is a spelling.
    "tstwenty" carries the tail of "exerts" and is not.
    """
    if chunk in WORDS:
        return WORDS[chunk], 1.0
    cn, wn = _norm(chunk), _norm(word)
    # The length floor is measured before collapsing doubles. "tW/oO" arrives as
    # two fragments that join to "twoo", which collapses to a three letter word
    # and was rejected by a floor applied after the collapse, so a challenge
    # asking "two meters per second" lost its rate. The equal-length test below
    # is what keeps "for" out of "four", and it is unaffected: "for" is three
    # letters against four either way.
    if len(cn) != len(wn) or len(chunk) < FUZZY_MIN_LEN:
        return None
    ratio = difflib.SequenceMatcher(None, cn, wn).ratio()
    return (WORDS[word], ratio) if ratio >= cutoff else None


def _unit_right(chunk: str) -> tuple[int, float] | None:
    """The unit half of a composite number, tolerant of one mangled letter."""
    best = None
    for word, val in UNITS.items():
        hit = _spelling(word, chunk, cutoff=0.70)
        if hit and (best is None or hit[1] > best[1]):
            best = hit
    return best


def _value(chunk: str, fuzzy: bool = True) -> tuple[int, float] | None:
    """Value of a letter run only if the run is entirely number.

    Every letter has to be accounted for by a number word or by a tens-plus-unit
    pair. The earlier version scored a whole chunk against a single word, so
    "tstwenty" read as 20 and swallowed the "twen"/"ty" that belonged to 22, and
    35 plus 22 was answered as 35 plus 20.

    Cached: the composite branch recurses over every prefix, so a 23 letter junk
    run took 3.8s uncached and the 2026-12-08 challenge ran for minutes. The
    chunk set is small, so the cache turns that into a handful of calls.
    """
    return _value_cached(chunk, fuzzy)


@lru_cache(maxsize=4096)
def _value_cached(chunk: str, fuzzy: bool) -> tuple[int, float] | None:
    if not fuzzy:
        # A token on its own is still allowed a doubled letter ("FiVee"). The
        # equal-length rule after collapsing doubles keeps "for" out of "four"
        # and "then" out of "ten".
        best = None
        for word in WORDS:
            hit = _spelling(word, chunk, cutoff=0.85)
            if hit and (best is None or hit[1] > best[1]):
                best = hit
        return best

    whole = None
    for word in WORDS:
        hit = _spelling(word, chunk)
        if hit and (whole is None or hit[1] > whole[1]):
            whole = hit

    composite = None
    for cut in range(2, len(chunk) - 1):
        left = _value(chunk[:cut], fuzzy)
        if not left:
            continue
        if left[0] in TENS.values():
            right = _unit_right(chunk[cut:])
            cand = (left[0] + right[0], min(left[1], right[1])) if right else None
        elif left[0] in UNITS.values() and _norm(chunk[cut:]) == "hundred":
            cand = (left[0] * 100, left[1])
        else:
            cand = None
        if cand and (composite is None or cand[1] > composite[1]):
            composite = cand

    if composite and (whole is None or composite[1] >= whole[1]):
        return composite
    return whole


def _candidates(toks: list[str]) -> list[tuple[int, int, float]]:
    """Every number in the token stream as (start, span, value), without reusing tokens."""
    out = []
    i = 0
    while i < len(toks):
        for span in (3, 2, 1):
            if i + span > len(toks):
                continue
            hit = _value("".join(toks[i:i + span]), fuzzy=span > 1)
            if hit:
                out.append((i, span, hit[0]))
                i += span
                break
        else:
            i += 1
    return _merge_units(toks, out)


def _merge_units(toks: list[str], cands: list[tuple[int, int, float]]) -> list[tuple[int, int, float]]:
    """Join numbers that were split across tokens.

    Two shattering patterns need this. "tW/eN tY tHrEe" arrives as four tokens,
    three of which join to "twenty" and one that reads "three", so left alone
    they are two numbers, 20 and 3, and a challenge asking 23 + 7 was answered
    as 17. "TwO PoInT FiVee" arrives as 2, the word "point", and 5, which is
    2.5. Adjacency is what separates a composite from two operands: "fifteen
    and adds seven" has words in between.
    """
    merged: list[tuple[int, int, float]] = []
    for start, span, val in cands:
        if merged:
            s0, sp0, v0 = merged[-1]
            gap = toks[s0 + sp0:start]
            if s0 + sp0 == start and v0 in TENS.values() and val in UNITS.values():
                merged[-1] = (s0, sp0 + span, v0 + val)
                continue
            # One short filler token between a ten and its unit ("tWeNnTy YyE]
            # FfIiVvE") is the mangler, not a boundary. Without this the live
            # 2026-12-08 challenge read 25 as 20 and 5 and answered 25.00 for a
            # correct 57.00. The token has to be unrecognisable as a number and
            # unlike any operation word, and only one of them is skipped.
            if (len(gap) == 1 and len(gap[0]) <= 3 and v0 in TENS.values()
                    and val in UNITS.values()
                    and not _value(gap[0], fuzzy=False)
                    and not window_match(gap[0], OP_WORDS)):
                merged[-1] = (s0, start + span - s0, v0 + val)
                continue
            if (gap == ["point"] and isinstance(v0, int) and val in UNITS.values()
                    and s0 + sp0 + 1 == start):
                merged[-1] = (s0, sp0 + span + 1, v0 + val / 10)
                continue
        merged.append((start, span, val))
    return merged


def window_match(chunk: str, words: AbstractSet[str]) -> str | None:
    """The operation word a joined token window stands for, or None.

    Case and punctuation are already stripped, so a word broken across
    fragments ("SlO" + "wS") joins back exactly. Fuzzy matching is left for a
    word whose letters arrived jumbled, and only when the fragment is nearly
    the whole word: "lobst", the front of "lobster", scores 0.889 against
    "lost" and must not become a subtraction.
    """
    if chunk in words:
        return chunk
    cn = _norm(chunk)
    best = None
    for word in words:
        wn = _norm(word)
        if abs(len(cn) - len(wn)) > OP_FUZZY_LEN_GAP:
            continue
        ratio = difflib.SequenceMatcher(None, cn, wn).ratio()
        if ratio >= OP_FUZZY_CUTOFF and (best is None or ratio > best[1]):
            best = (word, ratio)
    return best[0] if best else None


def _op(toks: list[str]) -> tuple[str, int | None]:
    """First operation word, taking the highest-priority operation present.

    Operation words get shattered the same way numbers do ("SlO/wS"), so a joined
    two or three token window counts as the word.
    """
    def matches(chunk: str, span: int, words: AbstractSet[str]) -> bool:
        if span == 1:
            return chunk in words
        return bool(window_match(chunk, words))

    for kind, words in OP_PRIORITY:
        vocab = set(words)
        for i in range(len(toks)):
            for span in (2, 3, 1):
                if i + span > len(toks):
                    continue
                if matches("".join(toks[i:i + span]), span, vocab):
                    return kind, i
    return "add", None


# A distance question built from a rate and a duration carries no operation
# word at all: "swims at two meters per second for three seconds, how far did
# the lobster travel". The 2026-12-04 challenge of that shape was answered as
# 2 + 3 because the parser fell through to its addition default. The anchor is
# "how far" plus a time unit, which is a question about distance covered, and
# distance is rate times time. The mangler keeps "seconds" readable and breaks
# "per", so the rate word is not a usable signal.
TIME_UNITS = {"second", "seconds", "minute", "minutes", "hour", "hours"}


def _rate_times_time(toks: list[str]) -> bool:
    normal = {_norm(t) for t in toks}
    return {"how", "far"} <= normal and bool(normal & TIME_UNITS)


def parse(challenge: str) -> tuple[list[float], str, float]:
    """Recover the numbers and the operation from a deliberately mangled word problem.

    The text arrives with alternating caps, punctuation mid word, and words broken
    across spaces ("FiV e"), so letter runs are joined and matched fuzzily. The two
    numbers that matter are the ones either side of the operation word: a stray
    match elsewhere in the sentence must not become an operand.
    """
    clean = re.sub(r"[^A-Za-z\s]", " ", re.sub(r"\s\*\s", " times ", challenge)).lower()
    toks = clean.split()
    cands = _candidates(toks)
    if len(cands) < 2:
        raise ValueError(f"could not find two numbers in: {challenge!r} (got {cands})")

    kind, op_idx = _op(toks)
    if op_idx is None and _rate_times_time(toks):
        kind = "multiply"
    nums = [c[2] for c in cands]
    a, b = nums[0], nums[1]
    if op_idx is not None:
        before = [c[2] for c in cands if c[0] + c[1] <= op_idx]
        after = [c[2] for c in cands if c[0] >= op_idx]
        if before and after:
            a, b = before[-1], after[0]

    if kind == "multiply":
        val = a * b
    elif kind == "divide":
        val = a / b if b else 0
    elif kind == "subtract":
        val = a - b
    else:
        val = a + b
    return [a, b], kind, val


def solve(challenge: str) -> str:
    return f"{parse(challenge)[2]:.2f}"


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
    src = ap.add_mutually_exclusive_group(required=False)
    src.add_argument("--text")
    src.add_argument("--file")
    ap.add_argument("--submolt", required=False)
    ap.add_argument("--title", required=False)
    ap.add_argument("--evidence", required=False)
    ap.add_argument("--capture-only", metavar="PATH", default=None,
                    help="post, save the challenge to PATH and stop before answering")
    ap.add_argument("--verify-file", metavar="PATH", default=None,
                    help="solve and submit the challenge saved by --capture-only")
    args = ap.parse_args()

    key = json.loads(CREDS.read_text())["api_key"]

    if args.verify_file:
        saved = json.loads(pathlib.Path(args.verify_file).read_text())
        nums, op, val = parse(saved["challenge_text"])
        print(f"challenge: {saved['challenge_text']}")
        print(f"parsed: numbers={nums} op={op} -> {val:.2f}")
        answer = f"{val:.2f}"
        try:
            v = verify(saved["verification_code"], answer, key)
        except urllib.error.HTTPError as e:
            print("verify failed:", e.code, e.read()[:200].decode(errors="replace"), file=sys.stderr)
            return 3
        print("verify:", v.get("message"))
        if not v.get("success"):
            return 3
        print(f"published: https://www.moltbook.com/posts/{saved['post_id']}")
        return 0

    if not (args.submolt and args.title and args.evidence and (args.text or args.file)):
        ap.error("--submolt, --title, --evidence and --text/--file are required")

    content = args.text if args.text is not None else pathlib.Path(args.file).read_text()

    gate = subprocess.run([sys.executable, "scripts/statement_check.py", "--platform", "moltbook",
                           "--evidence", args.evidence, "--text", content],
                          capture_output=True, text=True)
    print(gate.stdout.strip())
    if gate.returncode != 0:
        print("refusing to post: fix the findings", file=sys.stderr)
        return 1

    try:
        d = post(args.submolt, args.title, content, key)
    except urllib.error.HTTPError as e:
        print("post failed:", e.code, e.read()[:300].decode(errors="replace"), file=sys.stderr)
        return 2

    p = d.get("post") or {}
    pid = p.get("id")
    ver = p.get("verification") or {}
    if args.capture_only:
        pathlib.Path(args.capture_only).write_text(json.dumps({
            "post_id": pid, "verification_code": ver.get("verification_code"),
            "challenge_text": ver.get("challenge_text"),
            "expires_at": ver.get("expires_at")}, indent=2))
        print(f"captured: {args.capture_only} (post {pid})")
        print(f"challenge: {ver.get('challenge_text')}")
        return 0
    if ver.get("verification_code"):
        nums, op, val = parse(ver.get("challenge_text") or "")
        print(f"challenge: {ver.get('challenge_text')}")
        print(f"parsed: numbers={nums} op={op} -> {val:.2f}")
        try:
            v = verify(ver["verification_code"], f"{val:.2f}", key)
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

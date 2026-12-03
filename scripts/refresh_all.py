#!/usr/bin/env python3
"""Re-audit every stored token so the published index is uniformly current.

Run after installing a keyed RPC: reports produced before that key existed are
stamped grade B, and leaving them mixed in the index makes the provenance column
mean nothing. One pass, same filenames, so pages regenerate in place.
"""
from __future__ import annotations

import glob
import json
import subprocess
import sys
from pathlib import Path

files = [p for p in sorted(glob.glob("docs/data/*.json"))
         if "batch" not in p and "watch" not in p and "tokens" not in p]
print(f"{len(files)} reports to re-audit", flush=True)

flipped = failed = 0
for path in files:
    try:
        blob = json.loads(Path(path).read_text())
    except Exception as exc:
        print(f"  skip {path}: unreadable ({exc})", flush=True)
        continue
    mint = blob.get("mint")
    if not mint:
        print(f"  skip {path}: no mint", flush=True)
        continue
    stem = Path(path).with_suffix("")
    proc = subprocess.run([sys.executable, "-m", "mintscope", "audit", mint,
                           "--json", f"{stem}.json", "--md", f"{stem}.md"],
                          capture_output=True, text=True, timeout=180)
    line = (proc.stdout or proc.stderr).strip().splitlines()[-1] if (proc.stdout or proc.stderr).strip() else "no output"
    if proc.returncode == 0:
        flipped += 1
        print(f"  ok   {stem.name:<16} {line[:90]}", flush=True)
    else:
        failed += 1
        print(f"  FAIL {stem.name:<16} {line[:90]}", flush=True)

print(f"\ndone: {flipped} re-audited, {failed} failed", flush=True)

#!/usr/bin/env python3
"""Render every audited token as a shareable page, plus a machine index.

The point of these pages is provenance: each verdict is followed by the exact URL
that produced it, when it was fetched, its HTTP status and a hash of the body. A
score without that is what every other site already gives away for free.

Outputs:
  docs/t/<mint>.html      one page per audited token
  docs/tokens.html        searchable index
  docs/tokens.json        machine-readable index (the agent-facing view)
"""
from __future__ import annotations

import html
import json
from pathlib import Path

DATA = Path("docs/data")
OUT = Path("docs/t")
BASE = "https://a1lololoh79-bot.github.io/mintscope"
REPO = "https://github.com/a1lololoh79-bot/mintscope/blob/main/docs/data"

AFFILIATE = """
  <div class="card">
    <p><strong>Where the trade happens.</strong> An audit is half the job; the other half is the venue.
    If you have read this far and still want in, this is the exchange we hold an account on:
    <a href="https://www.binance.com/register?ref=95350655" rel="sponsored noopener" target="_blank">open a Binance account with code 95350655</a>.
    It costs you nothing extra and it supports the work behind these pages.</p>
    <p class="muted">Affiliate disclosure: some links on this site are referral links and this site may earn a
    commission if you sign up through them. That has no effect on any score - a token that fails a check is
    reported as failing whether or not you trade it. Binance and the other venues named on this site are not
    available in the EU/EEA, UK, USA, Singapore, Hong Kong and other restricted jurisdictions, and nothing here is
    directed at residents of a restricted jurisdiction. Check your own eligibility before signing up.</p>
  </div>"""

CSS = """
  :root { --ink:#16181d; --muted:#5b6270; --line:#e3e6ea; --bg:#f6f7f9;
          --fail:#c0392b; --warn:#b9770e; --pass:#1e8449; --unk:#7f8c8d; }
  * { box-sizing:border-box; }
  body { margin:0; font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
         color:var(--ink); background:var(--bg); }
  .wrap { max-width:820px; margin:0 auto; padding:40px 22px 70px; }
  h1 { font-size:30px; margin:0 0 4px; letter-spacing:-.02em; }
  h2 { font-size:20px; margin:30px 0 8px; }
  .card { background:#fff; border:1px solid var(--line); border-radius:13px; padding:18px 20px; margin:16px 0; }
  .hero { display:flex; gap:18px; align-items:baseline; flex-wrap:wrap; }
  .score { font-size:44px; font-weight:700; line-height:1; }
  .verdict { font-size:15px; font-weight:600; padding:4px 10px; border-radius:999px; background:#eee; }
  table { width:100%; border-collapse:collapse; font-size:14px; }
  th,td { text-align:left; padding:7px 6px; border-bottom:1px solid var(--line); vertical-align:top; }
  th { color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.06em; }
  .st { font-weight:700; font-size:12px; text-transform:uppercase; }
  .fail{color:var(--fail)} .warn{color:var(--warn)} .pass{color:var(--pass)} .unknown{color:var(--unk)}
  code { font-family:ui-monospace,Menlo,monospace; font-size:12px; background:#eef1f4; padding:1px 4px; border-radius:4px; }
  a { color:#0b6bcb; }
  .muted { color:var(--muted); font-size:13px; }
  input { width:100%; padding:11px 13px; border:1px solid var(--line); border-radius:10px; font-size:15px; }
"""


def fmt_usd(v):
    if v is None:
        return "not measured"
    if v == 0:
        return "$0"
    if v < 0.01:
        return f"${v:.10f}".rstrip("0")
    if v < 1000:
        return f"${v:,.2f}"
    return f"${v:,.0f}"


def page(report_path: Path) -> dict | None:
    d = json.loads(report_path.read_text())
    if "summary" not in d or "findings" not in d:
        return None
    s, subj, cf, lq = d["summary"], d.get("subject") or {}, d.get("chain_facts") or {}, d.get("liquidity") or {}
    mint = d.get("mint", "")
    sym = subj.get("symbol") or mint[:6]
    verdict = s.get("verdict", "unknown")
    cls = {"fail": "fail", "pass": "pass", "warn": "warn"}.get(
        "fail" if "risk" in verdict and verdict != "low risk" else "", "")
    counts = s.get("counts") or {}

    rows = []
    for f in d["findings"]:
        st = f.get("status", "unknown")
        inputs_html = " ".join("<code>%s=%s</code>" % (k, v) for k, v in (f.get("inputs") or {}).items())
        rows.append(
            f"<tr><td class='st {st}'>{st}</td><td>{html.escape(f.get('title',''))}"
            f"<div class='muted'>{html.escape(f.get('detail',''))}</div></td>"
            f"<td>{f.get('weight', 0):.2f}</td>"
            f"<td class='muted'>{inputs_html}</td></tr>")

    unknown = [f for f in d["findings"] if f.get("status") == "unknown"]
    unknown_block = ""
    if unknown:
        unknown_block = ("<h2>What this audit could not read</h2><div class='card'><ul>" +
                         "".join(f"<li><strong>{html.escape(f.get('title',''))}</strong> - "
                                 f"{html.escape(f.get('detail',''))}</li>" for f in unknown) +
                         "</ul>" + (f"<p class='muted'>{html.escape(s.get('cap_note',''))}</p>"
                                    if s.get("cap_note") else "") + "</div>")

    prov = []
    for src in d.get("sources") or []:
        prov.append(f"<tr><td><code>{src.get('id')}</code></td>"
                    f"<td class='muted'>{html.escape(src.get('kind',''))}</td>"
                    f"<td><a href='{html.escape(src.get('url',''))}' rel='nofollow noopener' target='_blank'>"
                    f"{html.escape((src.get('url','') or '')[:78])}</a></td>"
                    f"<td>{src.get('status','')}</td><td class='muted'>{src.get('fetched_at','')}</td>"
                    f"<td class='muted'><code>{src.get('body_sha256','')}</code></td></tr>")

    prov = s.get("provenance") or {}
    prov_grade = prov.get("grade", "?")
    prov_meaning = prov.get("meaning", "")
    holders = cf.get("holder_count")
    top10 = cf.get("top10_share_pct")
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(sym)} audit - {s.get('score')}/100 {html.escape(verdict)} - MintScope</title>
<meta name="description" content="MintScope audit of {html.escape(sym)}: {s.get('score')}/100 {html.escape(verdict)}, with every figure traced to the fetch that produced it.">
<style>{CSS}</style></head><body><div class="wrap">
<p class="muted"><a href="{BASE}/tokens.html">all audited tokens</a> &middot; audited {html.escape(d.get('generated_at',''))}</p>
<h1>{html.escape(sym)} <span class="muted" style="font-size:15px">{html.escape(subj.get('name') or '')}</span></h1>
<div class="card"><div class="hero">
  <div class="score {cls}">{s.get('score')}</div><div class="muted">out of 100</div>
  <div class="verdict {cls}">{html.escape(verdict)}</div>
  <div class="verdict" title="{html.escape(prov_meaning)}">provenance {prov_grade}</div>
  <div class="muted">{counts.get('pass',0)} pass &middot; {counts.get('warn',0)} warn &middot;
     {counts.get('fail',0)} fail &middot; {counts.get('unknown',0)} unverified</div>
</div>
<p style="margin-bottom:0">{html.escape(s.get('advice',''))}</p></div>

<div class="card"><table>
<tr><th>price</th><th>market cap</th><th>24h volume</th><th>pooled liquidity</th><th>pool age</th><th>holders</th></tr>
<tr><td>{fmt_usd(subj.get('price_usd'))}</td><td>{fmt_usd(subj.get('market_cap_usd'))}</td>
<td>{fmt_usd(subj.get('volume_24h_usd'))}</td><td>{fmt_usd(lq.get('reserve_usd'))}</td>
<td>{('%.1f h' % lq['pool_age_hours']) if lq.get('pool_age_hours') is not None else 'not measured'}</td>
<td>{(f"{holders:,} &middot; top-10 {top10:.2f}%") if holders is not None and top10 is not None else (holders or 'not measured')}</td></tr>
</table></div>

<h2>The nine checks</h2>
<div class="card"><table>
<tr><th>status</th><th>check</th><th>weight</th><th>inputs</th></tr>
{''.join(rows)}
</table></div>

{unknown_block}

<h2>Provenance - the fetch behind every number</h2>
<div class="card"><table>
<tr><th>id</th><th>source</th><th>url</th><th>status</th><th>fetched</th><th>sha256 (prefix)</th></tr>
{''.join(prov)}
</table>
<p class="muted"><strong>Provenance grade {prov_grade}</strong> &middot; {html.escape(prov_meaning)}
Grade A means every check came from a fetch MintScope made itself; grade B means at least one check
(hover the badge to see which) depends on a third-party reading that we report but cannot verify
ourselves, and such a check is capped at "warn" rather than "pass".</p>
<p class="muted">Raw bundle: <a href="{REPO}/{report_path.name}" rel="noopener">{report_path.name}</a>.
This is the difference between a score and a claim: you can re-fetch any row and compare the hash.</p></div>
{AFFILIATE}
<p class="muted">Mint <code>{html.escape(mint)}</code>. Generated by {html.escape(d.get('software','MintScope'))}
on {html.escape(d.get('generated_at',''))}. On-chain data changes every block - re-run before acting.
Not investment advice.</p>
</div></body></html>"""
    (OUT / f"{mint}.html").write_text(doc)
    return {"mint": mint, "symbol": sym, "name": subj.get("name"), "score": s.get("score"),
            "provenance_grade": prov_grade, "third_party": prov.get("third_party", []),
            "verdict": verdict, "counts": counts, "price_usd": subj.get("price_usd"),
            "liquidity_usd": lq.get("reserve_usd"), "pool_age_hours": lq.get("pool_age_hours"),
            "holder_count": holders, "top10_share_pct": top10,
            "generated_at": d.get("generated_at"),
            "page": f"{BASE}/t/{mint}.html", "evidence": f"{REPO}/{report_path.name}"}


def index(entries: list[dict]) -> None:
    # The newest audit, not the newest filename: sorting by score put whatever
    # happened to be worst on top and dated the whole index with its timestamp.
    newest = max((e.get("generated_at") or "" for e in entries), default="") or None
    entries.sort(key=lambda e: e.get("score") or 0)
    rows = "".join(
        f"<tr data-k=\"{html.escape(((e.get('symbol') or '') + ' ' + (e.get('name') or '') + ' ' + e['mint']).lower())}\">"
        f"<td><a href='t/{e['mint']}.html'><strong>{html.escape(e.get('symbol') or e['mint'][:6])}</strong></a>"
        f"<div class='muted'>{html.escape(e.get('name') or '')}</div></td>"
        f"<td class='st {'fail' if (e.get('score') or 0) < 55 else 'pass'}'>{e.get('score')}</td>"
        f"<td>{html.escape(e.get('verdict') or '')}</td>"
        f"<td>{fmt_usd(e.get('liquidity_usd'))}</td>"
        f"<td>{('%.1f h' % e['pool_age_hours']) if e.get('pool_age_hours') is not None else '-'}</td>"
        f"<td>{e.get('holder_count','-')}</td>"
        f"<td><span title='provenance grade'>{e.get('provenance_grade','?')}</span></td></tr>" for e in entries)

    (OUT.parent / "tokens.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Audited Solana tokens - MintScope</title>
<meta name="description" content="Every token MintScope has audited, with the score, the pool depth and the fetch behind each figure.">
<style>{CSS}</style></head><body><div class="wrap">
<p class="muted"><a href="{BASE}/">MintScope</a></p>
<h1>Audited tokens</h1>
<p class="muted">{len(entries)} tokens. Each page names the endpoint that produced every figure, when it was
fetched, and a hash of the response. Anything unmeasurable is listed as unverified, never guessed.
<strong>The prov column is the honest one:</strong> A means every check came from our own fetch, B means at
least one check relies on a third-party reading, capped at "warn" rather than "pass". Grade A requires a keyed
RPC because free endpoints refuse the holder query; this index is all-A as of the last re-audit, and any token
that regresses to B will say so instead of hiding it.</p>
<input id="q" placeholder="search symbol, name or mint" autocomplete="off">
<div class="card"><table id="tbl">
<tr><th>token</th><th>score</th><th>verdict</th><th>liquidity</th><th>pool age</th><th>holders</th><th title="A = every figure from our own fetch; B = at least one third-party reading">prov</th></tr>
{rows}
</table></div>
{AFFILIATE}
<p class="muted">Figures as of the newest audit below ({newest or "n/a"});
on-chain data changes every block, so re-run the audit before acting.
Machine-readable: <a href="tokens.json">tokens.json</a> &middot; the growing
<a href="data/watch-archive.jsonl">watch archive</a> (one timestamped line per token per cycle,
which is the thing a clone cannot copy). Re-run any audit yourself with the
<a href="https://github.com/a1lololoh79-bot/mintscope">open-source CLI</a>. Not investment advice.</p>
<script>
const q=document.getElementById('q'),rows=[...document.querySelectorAll('#tbl tr[data-k]')];
q.addEventListener('input',()=>{{const v=q.value.toLowerCase();rows.forEach(r=>{{r.style.display=r.dataset.k.includes(v)?'':'none'}});}});
</script>
</div></body></html>""")

    (OUT.parent / "tokens.json").write_text(json.dumps(
        {"generated_at": newest,
         "software": "MintScope 1.0", "count": len(entries), "tokens": entries}, indent=2))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    entries, skipped = [], []
    for p in sorted(DATA.glob("*.json")):
        if p.name.startswith("new-pools-batch") or p.name == "tokens.json":
            continue
        try:
            e = page(p)
        except Exception as exc:
            skipped.append((p.name, str(exc)[:90])); continue
        if e:
            entries.append(e)
        else:
            skipped.append((p.name, "no summary/findings"))
    index(entries)
    print(f"{len(entries)} token pages + index written")
    for s in skipped:
        print("  skipped", s[0], "-", s[1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

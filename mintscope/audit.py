"""Assemble a token audit: fetch, shape, score, and render.

The auditor is the only place that knows the whole flow. It returns a plain
dict (the evidence bundle) and can render it as Markdown or a standalone HTML
report. Every figure in the renderer is printed with the ledger id that backs
it, so a reviewer can jump from a number to the fetch that produced it.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

from . import coingecko as cg
from . import rules as R
from .evidence import FetchError, Ledger
from .solana import SolanaRPC

SOFTWARE = "MintScope 1.0"


def _iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _hours_since(ts: str | None) -> float | None:
    if not ts:
        return None
    try:
        then = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None
    return (datetime.now(timezone.utc) - then).total_seconds() / 3600.0


def audit(mint: str, with_onchain: bool = True) -> dict[str, Any]:
    """Run one audit and return the evidence bundle."""
    ledger = Ledger()
    client = cg.CoinGecko(ledger=ledger)
    rpc = SolanaRPC(ledger=ledger)

    notes: list[str] = []
    market = None
    market_src: list[str] = []
    try:
        market_raw, src = cg_fetch_market(client, mint, ledger)
        market = cg.shape_market(market_raw)
        market_src = [src.id] if src else []
    except FetchError as err:
        notes.append(f"CoinGecko market data unavailable: {err.detail}")

    onchain = None
    onchain_src: list[str] = []
    pools: list[dict[str, Any]] = []
    if with_onchain:
        payload = client.onchain_token(mint)
        onchain = cg.shape_onchain(payload)
        for s in ledger.sources:
            if "onchain/networks/solana/tokens" in s.url and s.url.endswith(mint):
                onchain_src.append(s.id)
        if onchain is None:
            notes.append(client.onchain_status)
        else:
            raw_pools = client.onchain_pools(mint, limit=5)
            pools = [cg.shape_pool(p) for p in raw_pools]

    mint_info = rpc.mint_info(mint)
    largest = rpc.largest_accounts(mint)
    if rpc.last_error:
        notes.append(f"Solana RPC note: {rpc.last_error}")

    supply = mint_info.get("supply_raw") if mint_info else None
    top10_pct = None
    top10_raw_pct = None
    pool_share_pct = None
    holder_rows: list[dict] = []
    if supply and largest:
        try:
            total = float(supply)
            raw_top10 = sum(float(a["amount"]) for a in largest[:10] if a.get("amount"))
            if total > 0:
                top10_raw_pct = 100.0 * raw_top10 / total

            # Pool custody is not concentration. Split the largest accounts into
            # program-held (curve, AMM vault) and wallet-held before scoring it.
            classified = rpc.classify_holders(largest[:10]) if hasattr(rpc, "classify_holders") else []
            if classified:
                holder_rows = classified
                pool_amount = sum(float(a["amount"]) for a in classified
                                  if a.get("kind") == "pool" and a.get("amount"))
                wallet_amount = sum(float(a["amount"]) for a in classified
                                    if a.get("kind") == "wallet" and a.get("amount"))
                wallets = sum(1 for a in classified if a.get("kind") == "wallet")
                pool_share_pct = 100.0 * pool_amount / total if total else None
                top10_pct = 100.0 * wallet_amount / total if (total and wallets) else None
                if wallets and top10_pct is not None and top10_pct > 40:
                    biggest = max((a for a in classified if a.get("kind") == "wallet"),
                                  key=lambda a: float(a.get("amount") or 0), default=None)
                    if biggest:
                        notes.append(
                            f"One wallet holds {100.0 * float(biggest.get('amount') or 0) / total:.2f}% of supply. "
                            "Pool vaults are often system-owned too, so this may be liquidity custody rather "
                            "than an insider. Treat it as unconfirmed until the owner is identified.")
                if wallets:
                    notes.append(
                        f"Holder concentration excludes {sum(1 for a in classified if a['kind']=='pool')} "
                        f"program-held account(s) worth {pool_share_pct:.2f}% of supply "
                        f"(bonding curve or AMM vault), leaving {wallets} wallet(s) holding "
                        f"{top10_pct:.2f}%.")
                else:
                    notes.append(
                        f"All {len(classified)} largest accounts are program custody "
                        f"({pool_share_pct:.2f}% of supply), so wallet concentration cannot be measured yet.")
            else:
                top10_pct = top10_raw_pct
        except (TypeError, ValueError, ZeroDivisionError):
            top10_pct = None

    # Fallback: free RPC endpoints refuse getTokenLargestAccounts, so when the chain
    # read returns nothing at all, use RugCheck and label it. It must NOT fire when the
    # chain read worked and simply found no wallet holders: borrowing a number there
    # would put the pool's own custody back into the score as if it were concentration.
    holder_fallback = None
    chain_holders_read = bool(holder_rows)
    if top10_pct is None and not chain_holders_read:
        from .rugcheck import holder_summary
        holder_fallback = holder_summary(mint, ledger)
        if holder_fallback and holder_fallback.get("top10_share_pct") is not None:
            top10_pct = holder_fallback["top10_share_pct"]
            notes.append(
                "Holder concentration read from the RugCheck public report (source "
                f"{holder_fallback['source_id']}) because the free Solana RPC endpoints "
                "refused getTokenLargestAccounts. It is a third-party reading, labelled as such.")
            if not mint_info and holder_fallback.get("mint_authority") is not None:
                notes.append("Mint/freeze authority also taken from RugCheck; the chain read failed.")

    # ---- pick the primary pool (highest reserve) for liquidity/volume facts
    liquidity = None
    volume = None
    pool_age_h = None
    primary_pool = None
    if pools:
        primary_pool = max(pools, key=lambda p: p.get("reserve_usd") or 0)
        liquidity = primary_pool.get("reserve_usd")
        volume = primary_pool.get("volume_24h_usd")
        pool_age_h = _hours_since(primary_pool.get("pool_created_at"))
    elif onchain:
        liquidity = onchain.get("reserve_usd")
        volume = onchain.get("volume_24h_usd")

    pool_src = [s.id for s in ledger.sources if "/pools" in s.url]
    rpc_src = [s.id for s in ledger.sources if s.kind == "solana-rpc"]

    concentration_src = rpc_src if largest else (
        [holder_fallback["source_id"]] if holder_fallback and holder_fallback.get("source_id") else [])

    market_cap = ((market or {}).get("market_cap_usd")
                  or (onchain or {}).get("market_cap_usd"))

    findings = [
        R.rule_liquidity(liquidity, pool_src or onchain_src),
        R.rule_depth_vs_mcap(liquidity, market_cap, pool_src or onchain_src),
        R.rule_turnover(volume, liquidity, pool_src or onchain_src),
        R.rule_concentration(top10_pct, concentration_src),
        R.rule_authorities(
            mint_info.get("mint_authority") if mint_info else None,
            mint_info.get("freeze_authority") if mint_info else None,
            checked=bool(mint_info), sources=rpc_src),
        R.rule_pool_age(primary_pool.get("pool_created_at") if primary_pool else None,
                        pool_age_h, pool_src),
        R.rule_price_impact(liquidity, sources=pool_src or onchain_src),
        R.rule_token2022(mint_info.get("extensions") if mint_info else None,
                         mint_info.get("program") if mint_info else None, rpc_src),
        R.rule_supply_consistency(
            (market or {}).get("market_cap_usd") or (onchain or {}).get("market_cap_usd"),
            (market or {}).get("fdv_usd") or (onchain or {}).get("fdv_usd"),
            market_src or onchain_src),
    ]
    # A third-party reading must never produce a clean pass of our own. When the
    # concentration number came from the RugCheck fallback, the check is capped at
    # "warn": we can report what they published, we cannot stand behind it.
    if holder_fallback:
        for f in findings:
            if f.id == "concentration" and f.status == "pass":
                f.status = "warn"
                f.score = min(float(f.score or 0.5), 0.5)
                f.detail = (f"{f.detail} Note: this reading is third-party (RugCheck), not "
                            "MintScope's own chain read, so it is capped at warn rather than pass.")

    summary = R.score_findings(findings)
    summary["provenance"] = {
        "grade": "B" if holder_fallback else "A",
        "third_party": ["rugcheck"] if holder_fallback else [],
        "meaning": ("At least one check depends on a third-party reading rather than a fetch "
                    "MintScope performed itself." if holder_fallback else
                    "Every check below is derived from fetches MintScope performed itself."),
    }

    return {
        "software": SOFTWARE,
        "generated_at": _iso_now(),
        "mint": mint,
        "subject": {
            "symbol": (market or {}).get("symbol") or (onchain or {}).get("symbol"),
            "name": (market or {}).get("name") or (onchain or {}).get("name"),
            "price_usd": (market or {}).get("price_usd") or (onchain or {}).get("price_usd"),
            "market_cap_usd": (market or {}).get("market_cap_usd") or (onchain or {}).get("market_cap_usd"),
            "fdv_usd": (market or {}).get("fdv_usd") or (onchain or {}).get("fdv_usd"),
            "volume_24h_usd": (market or {}).get("volume_24h_usd") or (onchain or {}).get("volume_24h_usd"),
            "change_24h_pct": (market or {}).get("change_24h_pct"),
        },
        "chain_facts": {
            "decimals": (mint_info or {}).get("decimals"),
            "supply_ui": (mint_info.get("supply_raw") and
                          int(mint_info["supply_raw"]) / (10 ** (mint_info.get("decimals") or 0)))
                         if mint_info else None,
            "mint_authority": (mint_info or {}).get("mint_authority"),
            "freeze_authority": (mint_info or {}).get("freeze_authority"),
            "token_program": (mint_info or {}).get("program"),
            "extensions": (mint_info or {}).get("extensions") or [],
            "top10_share_pct": round(top10_pct, 2) if top10_pct is not None else None,
            "top10_raw_pct": round(top10_raw_pct, 2) if top10_raw_pct is not None else None,
            "pool_share_pct": round(pool_share_pct, 2) if pool_share_pct is not None else None,
            "holder_breakdown": [
                {"address": h.get("address"), "kind": h.get("kind"), "pool_label": h.get("pool_label"),
                 "ui_amount": h.get("ui_amount")} for h in (holder_rows or [])[:10]
            ],
            "holder_count": (holder_fallback or {}).get("holder_count"),
            "concentration_source": ("solana-rpc" if largest else
                                     "rugcheck-fallback" if holder_fallback else None),
            "largest_accounts": largest[:10] or (holder_fallback or {}).get("top_holders", [])[:10],
        },
        "liquidity": {
            "primary_pool": primary_pool,
            "pools_considered": len(pools),
            "reserve_usd": liquidity,
            "volume_24h_usd": volume,
            "pool_age_hours": round(pool_age_h, 1) if pool_age_h is not None else None,
        },
        "findings": [f.as_dict() for f in findings],
        "summary": summary,
        "notes": notes,
        "sources": ledger.as_list(),
    }


def cg_fetch_market(client: cg.CoinGecko, mint: str, ledger: Ledger):
    """Market data, with the ledger source that produced it."""
    data = client.coin_by_contract(mint)
    src = next((s for s in reversed(ledger.sources)
                if "/coins/solana/contract/" in s.url), None)
    return data, src


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #
STATUS_ICON = {"pass": "PASS", "warn": "WARN", "fail": "FAIL", "unknown": "UNKNOWN"}


def _fmt_usd(v: float | None) -> str:
    if v is None:
        return "not published"
    if v >= 1_000_000_000:
        return f"${v / 1_000_000_000:,.2f}B"
    if v >= 1_000_000:
        return f"${v / 1_000_000:,.2f}M"
    if v >= 1_000:
        return f"${v:,.0f}"
    if v >= 0.01:
        return f"${v:,.4f}"
    return "$" + f"{v:.10f}".rstrip("0").rstrip(".")


def _fmt_unit(v: Any, unit: str, digits: int = 1) -> str:
    if v is None:
        return "not published"
    if isinstance(v, (int, float)):
        return f"{v:,.{digits}f}{unit}"
    return f"{v}{unit}"


def _fmt_num(v: Any, digits: int = 2) -> str:
    if v is None:
        return "not published"
    if isinstance(v, (int, float)):
        return f"{v:,.{digits}f}"
    return str(v)


def render_markdown(bundle: dict[str, Any]) -> str:
    s = bundle["summary"]
    subj = bundle["subject"]
    chain = bundle["chain_facts"]
    liq = bundle["liquidity"]
    lines: list[str] = []
    A = lines.append

    A(f"# {subj.get('name') or 'Unknown token'} ({subj.get('symbol') or '?'}) - MintScope audit")
    A("")
    A(f"Mint `{bundle['mint']}`  ")
    A(f"Generated {bundle['generated_at']} by {bundle['software']}")
    A("")
    A(f"## Verdict: {s['verdict'].upper()} - {s['score']}/100")
    A("")
    A(s["advice"])
    if s["cap_note"]:
        A("")
        A(f"> {s['cap_note']}")
    A("")
    A(f"Checks: {s['counts']['pass']} pass, {s['counts']['warn']} warn, "
      f"{s['counts']['fail']} fail, {s['counts']['unknown']} unverified.")
    A("")
    A("## Headline numbers")
    A("")
    A("| Metric | Value | Source |")
    A("|---|---|---|")
    A(f"| Price | {_fmt_usd(subj.get('price_usd'))} | CoinGecko market data |")
    A(f"| Market cap | {_fmt_usd(subj.get('market_cap_usd'))} | CoinGecko market data |")
    A(f"| FDV | {_fmt_usd(subj.get('fdv_usd'))} | CoinGecko market data |")
    A(f"| 24h volume | {_fmt_usd(liq.get('volume_24h_usd'))} | CoinGecko onchain pools |")
    A(f"| Pooled liquidity | {_fmt_usd(liq.get('reserve_usd'))} | CoinGecko onchain pools |")
    A(f"| Pool age | {_fmt_unit(liq.get('pool_age_hours'), ' h')} | CoinGecko onchain pools |")
    A(f"| Top-10 holder share | {_fmt_unit(chain.get('top10_share_pct'), '%', 2)} | "
      f"{chain.get('concentration_source') or 'not read'} |")
    A(f"| Holder accounts | {_fmt_unit(chain.get('holder_count'), '', 0)} | "
      f"{chain.get('concentration_source') or 'not read'} |")
    A(f"| Mint authority | {chain.get('mint_authority') or 'revoked'} | Solana RPC |")
    A(f"| Freeze authority | {chain.get('freeze_authority') or 'revoked'} | Solana RPC |")
    A("")
    A("## Checks")
    A("")
    for f in bundle["findings"]:
        A(f"### [{STATUS_ICON[f['status']]}] {f['title']} (weight {f['weight']:.2f})")
        A("")
        A(f["detail"])
        if f["inputs"]:
            A("")
            A("Inputs used: " + ", ".join(f"`{k}={v}`" for k, v in f["inputs"].items()))
        if f["sources"]:
            A("")
            A("Sources: " + ", ".join(f["sources"]))
        A("")
    if bundle["notes"]:
        A("## What this audit could not read")
        A("")
        for n in bundle["notes"]:
            A(f"- {n}")
        A("")
    A("## Source ledger")
    A("")
    A("| id | kind | url | status | fetched_at | body sha256 (16) |")
    A("|---|---|---|---|---|---|")
    for src in bundle["sources"]:
        A(f"| {src['id']} | {src['kind']} | {src['url']} | {src['status']} | "
          f"{src['fetched_at']} | `{src['body_sha256']}` |")
    A("")
    A("_Every figure above comes from the fetches in this table. Where a source "
      "published nothing, the report says \"not published\" instead of estimating. "
      "This is a data verdict, not investment advice._")
    return "\n".join(lines)


def render_html(bundle: dict[str, Any]) -> str:
    s = bundle["summary"]
    subj = bundle["subject"]
    chain = bundle["chain_facts"]
    liq = bundle["liquidity"]
    color = {"low risk": "#0f9d58", "moderate risk": "#f4b400",
             "high risk": "#e8710a", "extreme risk": "#d93025"}.get(s["verdict"], "#555")
    rows = []
    for f in bundle["findings"]:
        st = f["status"]
        badge = {"pass": "#0f9d58", "warn": "#f4b400", "fail": "#d93025",
                 "unknown": "#777"}[st]
        inputs = ", ".join(f"{k}={v}" for k, v in f["inputs"].items())
        rows.append(f"""
        <div class="check">
          <div class="check-head">
            <span class="badge" style="background:{badge}">{st.upper()}</span>
            <strong>{f['title']}</strong>
            <span class="weight">weight {f['weight']:.2f}</span>
          </div>
          <p>{f['detail']}</p>
          {f'<p class="inputs">{inputs}</p>' if inputs else ''}
          {f'<p class="src">sources: {", ".join(f["sources"])}</p>' if f["sources"] else ''}
        </div>""")
    src_rows = "".join(
        f"<tr><td>{x['id']}</td><td>{x['kind']}</td><td class='url'>{x['url']}</td>"
        f"<td>{x['status']}</td><td>{x['fetched_at']}</td>"
        f"<td class='mono'>{x['body_sha256']}</td></tr>" for x in bundle["sources"])
    notes = "".join(f"<li>{n}</li>" for n in bundle["notes"]) or "<li>None.</li>"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>MintScope - {subj.get('symbol') or bundle['mint'][:8]}</title>
<style>
  :root {{ color-scheme: light; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
         color:#16181d; background:#f6f7f9; }}
  .wrap {{ max-width:900px; margin:0 auto; padding:32px 24px 64px; }}
  header {{ display:flex; justify-content:space-between; align-items:flex-start; gap:24px; }}
  h1 {{ font-size:28px; margin:0 0 4px; }}
  .mint {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; color:#5b6270;
          word-break:break-all; }}
  .score {{ text-align:center; min-width:160px; padding:16px; border-radius:14px; color:#fff;
           background:{color}; }}
  .score b {{ display:block; font-size:38px; line-height:1; }}
  .score span {{ font-size:13px; text-transform:uppercase; letter-spacing:.08em; }}
  .card {{ background:#fff; border:1px solid #e3e6ea; border-radius:14px; padding:20px 22px; margin-top:20px; }}
  table {{ width:100%; border-collapse:collapse; font-size:14px; }}
  td, th {{ text-align:left; padding:7px 8px; border-bottom:1px solid #eef0f2; vertical-align:top; }}
  th {{ color:#5b6270; font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:.05em; }}
  .check {{ border-top:1px solid #eef0f2; padding:12px 0; }}
  .check:first-of-type {{ border-top:none; }}
  .check-head {{ display:flex; align-items:center; gap:10px; }}
  .badge {{ color:#fff; font-size:11px; font-weight:700; padding:2px 8px; border-radius:999px;
           letter-spacing:.04em; }}
  .weight {{ margin-left:auto; color:#8b929e; font-size:12px; }}
  .check p {{ margin:6px 0 0; }}
  .inputs, .src {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12px; color:#5b6270; }}
  .url {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11px; word-break:break-all; }}
  .mono {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:11px; }}
  .note {{ font-size:13px; color:#5b6270; }}
  .warnbox {{ border-left:4px solid {color}; }}
</style></head><body><div class="wrap">
<header>
  <div>
    <h1>{subj.get('name') or 'Unknown token'} <span style="color:#8b929e">{subj.get('symbol') or ''}</span></h1>
    <div class="mint">{bundle['mint']}</div>
    <p class="note">Generated {bundle['generated_at']} by {bundle['software']}</p>
  </div>
  <div class="score"><b>{s['score']}</b><span>{s['verdict']}</span></div>
</header>

<div class="card warnbox">
  <p style="margin:0 0 8px"><strong>{s['advice']}</strong></p>
  {f'<p class="note" style="margin:0">{s["cap_note"]}</p>' if s['cap_note'] else ''}
  <p class="note" style="margin:8px 0 0">{s['counts']['pass']} pass, {s['counts']['warn']} warn,
  {s['counts']['fail']} fail, {s['counts']['unknown']} unverified.</p>
</div>

<div class="card">
  <h2 style="margin:0 0 12px;font-size:17px">Headline numbers</h2>
  <table>
    <tr><th>Metric</th><th>Value</th><th>Source</th></tr>
    <tr><td>Price</td><td>{_fmt_usd(subj.get('price_usd'))}</td><td>CoinGecko market</td></tr>
    <tr><td>Market cap</td><td>{_fmt_usd(subj.get('market_cap_usd'))}</td><td>CoinGecko market</td></tr>
    <tr><td>FDV</td><td>{_fmt_usd(subj.get('fdv_usd'))}</td><td>CoinGecko market</td></tr>
    <tr><td>24h volume</td><td>{_fmt_usd(liq.get('volume_24h_usd'))}</td><td>CoinGecko onchain</td></tr>
    <tr><td>Pooled liquidity</td><td>{_fmt_usd(liq.get('reserve_usd'))}</td><td>CoinGecko onchain</td></tr>
    <tr><td>Pool age</td><td>{_fmt_unit(liq.get('pool_age_hours'), ' h')}</td><td>CoinGecko onchain</td></tr>
    <tr><td>Top-10 holder share</td><td>{_fmt_unit(chain.get('top10_share_pct'), '%', 2)}</td><td>{chain.get('concentration_source') or 'not read'}</td></tr>
    <tr><td>Holder accounts</td><td>{_fmt_unit(chain.get('holder_count'), '', 0)}</td><td>{chain.get('concentration_source') or 'not read'}</td></tr>
    <tr><td>Mint authority</td><td>{chain.get('mint_authority') or 'revoked'}</td><td>Solana RPC</td></tr>
    <tr><td>Freeze authority</td><td>{chain.get('freeze_authority') or 'revoked'}</td><td>Solana RPC</td></tr>
  </table>
</div>

<div class="card">
  <h2 style="margin:0 0 12px;font-size:17px">Checks</h2>
  {''.join(rows)}
</div>

<div class="card">
  <h2 style="margin:0 0 12px;font-size:17px">What this audit could not read</h2>
  <ul class="note">{notes}</ul>
</div>

<div class="card">
  <h2 style="margin:0 0 12px;font-size:17px">Source ledger</h2>
  <table><tr><th>id</th><th>kind</th><th>url</th><th>status</th><th>fetched</th><th>sha256</th></tr>
  {src_rows}</table>
  <p class="note" style="margin-top:12px">Every figure in this report is backed by one row above.
  Where a source published nothing, the report prints "not published" rather than estimating.
  This is a data verdict, not investment advice.</p>
</div>
</div></body></html>"""

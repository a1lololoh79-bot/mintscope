"""Deterministic risk rules.

Each rule returns a status (pass / warn / fail / unknown), a 0-1 score, the
exact inputs it used, and the ledger source ids those inputs came from. Nothing
here guesses: a missing input makes the rule `unknown`, and unknown critical
rules cap the headline score instead of being silently dropped.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field, asdict
from typing import Any

MIN_LIQUIDITY_USD = float(os.environ.get("MINSCOPE_MIN_LIQUIDITY_USD", "25000"))
MAX_TOP10_PCT = float(os.environ.get("MINSCOPE_MAX_TOP10_PCT", "60"))
MIN_POOL_AGE_HOURS = float(os.environ.get("MINSCOPE_MIN_POOL_AGE_HOURS", "72"))
MAX_IMPACT_1K_PCT = float(os.environ.get("MINSCOPE_MAX_IMPACT_1K_PCT", "5"))
PROBE_TRADE_USD = float(os.environ.get("MINSCOPE_PROBE_TRADE_USD", "1000"))


@dataclass
class Finding:
    id: str
    title: str
    weight: float
    status: str                    # pass | warn | fail | unknown
    score: float | None            # 0..1, None when unknown
    detail: str
    inputs: dict[str, Any] = field(default_factory=dict)
    sources: list[str] = field(default_factory=list)
    critical: bool = False

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def _pass(fid, title, weight, detail, inputs, sources, critical=False, score=1.0) -> Finding:
    return Finding(fid, title, weight, "pass", score, detail, inputs, sources, critical)


def _warn(fid, title, weight, detail, inputs, sources, score=0.45, critical=False) -> Finding:
    return Finding(fid, title, weight, "warn", score, detail, inputs, sources, critical)


def _fail(fid, title, weight, detail, inputs, sources, critical=False) -> Finding:
    return Finding(fid, title, weight, "fail", 0.0, detail, inputs, sources, critical)


# --------------------------------------------------------------------------- #
# Individual rules
# --------------------------------------------------------------------------- #
def rule_liquidity(liquidity_usd: float | None, sources: list[str]) -> Finding:
    fid, title, weight = "liquidity", "Trading liquidity", 0.20
    if liquidity_usd is None:
        return Finding(fid, title, weight, "unknown", None,
                       "No pool reserve figure was published for this token, so depth cannot be measured.",
                       {}, sources, critical=True)
    inputs = {"liquidity_usd": liquidity_usd, "floor_usd": MIN_LIQUIDITY_USD}
    if liquidity_usd < MIN_LIQUIDITY_USD / 4:
        return _fail(fid, title, weight,
                     f"${liquidity_usd:,.0f} of pooled liquidity is far below the ${MIN_LIQUIDITY_USD:,.0f} floor; "
                     "ordinary sells will move the price.", inputs, sources, critical=True)
    if liquidity_usd < MIN_LIQUIDITY_USD:
        return _warn(fid, title, weight,
                     f"${liquidity_usd:,.0f} of pooled liquidity is under the ${MIN_LIQUIDITY_USD:,.0f} floor.",
                     inputs, sources)
    # depth is good; scale score up to 3x the floor
    score = min(1.0, 0.6 + 0.4 * min(liquidity_usd / (MIN_LIQUIDITY_USD * 3), 1.0))
    return _pass(fid, title, weight,
                 f"${liquidity_usd:,.0f} pooled, which clears the ${MIN_LIQUIDITY_USD:,.0f} floor.",
                 inputs, sources, critical=True, score=score)


def rule_turnover(volume_24h: float | None, liquidity_usd: float | None,
                  sources: list[str]) -> Finding:
    fid, title, weight = "turnover", "Volume against liquidity", 0.10
    if not volume_24h or not liquidity_usd:
        return Finding(fid, title, weight, "unknown", None,
                       "24h volume or reserves missing; turnover cannot be computed.",
                       {"volume_24h_usd": volume_24h, "liquidity_usd": liquidity_usd},
                       sources, critical=False)
    ratio = volume_24h / liquidity_usd
    inputs = {"volume_24h_usd": volume_24h, "liquidity_usd": liquidity_usd,
              "volume_to_liquidity": round(ratio, 3)}
    if ratio < 0.01:
        return _fail(fid, title, weight,
                     f"24h volume is {ratio:.3f}x the pooled liquidity: the market is effectively dormant.",
                     inputs, sources)
    if ratio > 20:
        return _warn(fid, title, weight,
                     f"24h volume is {ratio:.1f}x the pooled liquidity, a level that often means wash or "
                     "incentive-driven churn rather than steady demand.", inputs, sources)
    return _pass(fid, title, weight,
                 f"24h volume is {ratio:.2f}x the pooled liquidity, inside the 0.01x-20x band.",
                 inputs, sources)


def rule_concentration(top10_pct: float | None, sources: list[str]) -> Finding:
    fid, title, weight = "concentration", "Holder concentration", 0.16
    if top10_pct is None:
        return Finding(fid, title, weight, "unknown", None,
                       "Largest-account balances could not be read from the chain, so concentration is unverified.",
                       {}, sources, critical=True)
    inputs = {"top10_share_pct": round(top10_pct, 2), "ceiling_pct": MAX_TOP10_PCT}
    if top10_pct > 80:
        return _fail(fid, title, weight,
                     f"The ten largest accounts hold {top10_pct:.1f}% of supply; a single seller can clear the book.",
                     inputs, sources, critical=True)
    if top10_pct > MAX_TOP10_PCT:
        return _warn(fid, title, weight,
                     f"The ten largest accounts hold {top10_pct:.1f}%, above the {MAX_TOP10_PCT:.0f}% ceiling.",
                     inputs, sources, critical=True, score=0.4)
    score = 1.0 - min(top10_pct / 100.0, 0.6)
    return _pass(fid, title, weight,
                 f"The ten largest accounts hold {top10_pct:.1f}% of supply, under the {MAX_TOP10_PCT:.0f}% ceiling.",
                 inputs, sources, critical=True, score=score)


def rule_authorities(mint_authority: str | None, freeze_authority: str | None,
                     checked: bool, sources: list[str]) -> Finding:
    fid, title, weight = "authorities", "Mint and freeze authority", 0.13
    if not checked:
        return Finding(fid, title, weight, "unknown", None,
                       "The mint account could not be read, so authority status is unverified.",
                       {}, sources, critical=True)
    inputs = {"mint_authority": mint_authority, "freeze_authority": freeze_authority}
    if mint_authority and freeze_authority:
        return _fail(fid, title, weight,
                     "Both authorities are live: the issuer can mint new supply and freeze any holder's account.",
                     inputs, sources, critical=True)
    if mint_authority:
        return _warn(fid, title, weight,
                     "The mint authority is still live: supply can be increased at will.", inputs, sources,
                     score=0.25, critical=True)
    if freeze_authority:
        return _warn(fid, title, weight,
                     "The freeze authority is still live: the issuer can freeze holder accounts.",
                     inputs, sources, score=0.5, critical=True)
    return _pass(fid, title, weight,
                 "Mint and freeze authorities are both revoked.", inputs, sources, critical=True)


def rule_pool_age(created_at: str | None, age_hours: float | None, sources: list[str]) -> Finding:
    fid, title, weight = "pool_age", "Pool age", 0.08
    if age_hours is None:
        return Finding(fid, title, weight, "unknown", None,
                       "The pool creation time was not published, so age is unverified.",
                       {"pool_created_at": created_at}, sources)
    inputs = {"pool_created_at": created_at, "age_hours": round(age_hours, 1),
              "floor_hours": MIN_POOL_AGE_HOURS}
    if age_hours < MIN_POOL_AGE_HOURS / 3:
        return _fail(fid, title, weight,
                     f"The main pool is {age_hours:.1f}h old, well inside the {MIN_POOL_AGE_HOURS:.0f}h floor; "
                     "there is no history to judge.", inputs, sources)
    if age_hours < MIN_POOL_AGE_HOURS:
        return _warn(fid, title, weight,
                     f"The main pool is {age_hours:.1f}h old, under the {MIN_POOL_AGE_HOURS:.0f}h floor.",
                     inputs, sources)
    return _pass(fid, title, weight,
                 f"The main pool is {age_hours / 24:.1f} days old.", inputs, sources)


def rule_price_impact(liquidity_usd: float | None, trade_usd: float = PROBE_TRADE_USD,
                      sources: list[str] | None = None) -> Finding:
    """Constant-product estimate for a probe trade, stated as an estimate."""
    fid, title, weight = "price_impact", "Price impact on a probe trade", 0.08
    sources = sources or []
    if not liquidity_usd:
        return Finding(fid, title, weight, "unknown", None,
                       "Reserves missing; cannot estimate slippage.", {}, sources)
    impact_pct = 100.0 * trade_usd / (liquidity_usd + trade_usd)
    inputs = {"trade_usd": trade_usd, "liquidity_usd": liquidity_usd,
              "estimated_impact_pct": round(impact_pct, 2),
              "method": "constant product, x*y=k, one-sided trade against half the pool reserve"}
    if impact_pct > MAX_IMPACT_1K_PCT * 3:
        return _fail(fid, title, weight,
                     f"A ${trade_usd:,.0f} sell would move the price about {impact_pct:.1f}% (estimate).",
                     inputs, sources)
    if impact_pct > MAX_IMPACT_1K_PCT:
        return _warn(fid, title, weight,
                     f"A ${trade_usd:,.0f} sell would move the price about {impact_pct:.1f}% (estimate).",
                     inputs, sources)
    return _pass(fid, title, weight,
                 f"A ${trade_usd:,.0f} sell would move the price about {impact_pct:.2f}% (estimate).",
                 inputs, sources)


def rule_token2022(extensions: list[str] | None, program: str | None,
                   sources: list[str]) -> Finding:
    fid, title, weight = "extensions", "Token program extensions", 0.05
    risky = [e for e in (extensions or [])
             if any(k in e.lower() for k in ("transferfee", "transferhook", "permanentdelegate", "confidential"))]
    inputs = {"program": program, "extensions": extensions or []}
    if not extensions:
        return _pass(fid, title, weight,
                     "No Token-2022 extensions that change transfer behaviour were found.",
                     inputs, sources)
    if risky:
        return _warn(fid, title, weight,
                     "Token-2022 extensions change how transfers behave: " + ", ".join(risky) +
                     ". Fees or hooks apply to every transfer.", inputs, sources, score=0.3)
    return _pass(fid, title, weight,
                 "Token-2022 extensions present but none of the transfer-altering kinds: " +
                 ", ".join(extensions), inputs, sources)


def rule_supply_consistency(market_cap: float | None, fdv: float | None,
                            sources: list[str]) -> Finding:
    fid, title, weight = "supply", "Circulating supply against FDV", 0.06
    if not market_cap or not fdv:
        return Finding(fid, title, weight, "unknown", None,
                       "Market cap or FDV missing, so the unlocked share cannot be computed.",
                       {"market_cap_usd": market_cap, "fdv_usd": fdv}, sources)
    ratio = market_cap / fdv if fdv else None
    inputs = {"market_cap_usd": market_cap, "fdv_usd": fdv,
              "circulating_share_of_fdv": round(ratio, 3) if ratio else None}
    if ratio is not None and ratio < 0.25:
        return _warn(fid, title, weight,
                     f"Only {ratio * 100:.1f}% of FDV is circulating: the rest is future supply that can hit the market.",
                     inputs, sources, score=0.3)
    return _pass(fid, title, weight,
                 f"{ratio * 100:.1f}% of FDV is circulating." if ratio else "Supply figures agree.",
                 inputs, sources)


def rule_depth_vs_mcap(liquidity_usd: float | None, market_cap_usd: float | None,
                       sources: list[str]) -> Finding:
    """Pooled depth relative to market cap.

    An absolute liquidity floor is not enough: a token with a $200M valuation and
    $200k of pooled liquidity is thin, even though $200k sounds like a lot. The
    ratio is the honest measure of how much of the paper value can actually exit.
    """
    fid, title, weight = "depth_vs_mcap", "Liquidity against market cap", 0.14
    if not liquidity_usd or not market_cap_usd:
        return Finding(fid, title, weight, "unknown", None,
                       "Liquidity or market cap missing, so relative depth cannot be computed.",
                       {"liquidity_usd": liquidity_usd, "market_cap_usd": market_cap_usd},
                       sources, critical=True)
    ratio_pct = 100.0 * liquidity_usd / market_cap_usd
    inputs = {"liquidity_usd": liquidity_usd, "market_cap_usd": market_cap_usd,
              "liquidity_pct_of_mcap": round(ratio_pct, 3)}
    if ratio_pct < 0.2:
        return _fail(fid, title, weight,
                     f"Pooled liquidity is {ratio_pct:.3f}% of market cap: the paper value is "
                     f"{int(100 / max(ratio_pct, 0.001)):,}x the depth behind it.", inputs, sources,
                     critical=True)
    if ratio_pct < 1.0:
        return _warn(fid, title, weight,
                     f"Pooled liquidity is {ratio_pct:.3f}% of market cap, under the 1% floor; "
                     "exits larger than a small trade move the price.", inputs, sources,
                     score=0.35, critical=True)
    score = min(1.0, 0.6 + 0.4 * min(ratio_pct / 5.0, 1.0))
    return _pass(fid, title, weight,
                 f"Pooled liquidity is {ratio_pct:.2f}% of market cap.", inputs, sources,
                 critical=True, score=score)


# --------------------------------------------------------------------------- #
# Aggregate
# --------------------------------------------------------------------------- #
VERDICTS = [
    (80, "low risk", "The measured risk factors are within normal bounds. This is a data verdict, not investment advice."),
    (60, "moderate risk", "Most checks pass, but at least one material factor is weak. Size any position accordingly."),
    (40, "high risk", "Multiple factors are weak or unverifiable. Treat the token as speculative."),
    (0, "extreme risk", "The measurable factors are bad or unknown. There is no evidence here that supports trading it."),
]


def score_findings(findings: list[Finding]) -> dict[str, Any]:
    scored = [f for f in findings if f.score is not None]
    total_weight = sum(f.weight for f in scored)
    raw = (sum((f.score or 0) * f.weight for f in scored) / total_weight * 100) if total_weight else 0.0

    unknown_critical = [f.id for f in findings if f.status == "unknown" and f.critical]
    capped = raw
    cap_note = None
    if unknown_critical:
        capped = min(raw, 55.0)
        cap_note = ("Score capped at 55 because critical inputs are unverified: "
                    + ", ".join(unknown_critical))

    verdict_label, advice = "extreme risk", VERDICTS[-1][2]
    for floor, label, text in VERDICTS:
        if capped >= floor:
            verdict_label, advice = label, text
            break

    # A high weighted average must not hide a weak critical check: if liquidity,
    # depth, concentration or authorities warn or fail, the best this can be is
    # "moderate risk" regardless of the score.
    critical_weak = [f.id for f in findings
                     if f.critical and f.status in ("warn", "fail")]
    if critical_weak and verdict_label == "low risk":
        verdict_label = "moderate risk"
        advice = ("Most checks pass, but " + ", ".join(critical_weak) +
                  " is weak. Size any position accordingly.")

    return {
        "critical_weak": critical_weak,
        "score": round(capped, 1),
        "raw_score": round(raw, 1),
        "verdict": verdict_label,
        "advice": advice,
        "cap_note": cap_note,
        "counts": {
            "pass": sum(1 for f in findings if f.status == "pass"),
            "warn": sum(1 for f in findings if f.status == "warn"),
            "fail": sum(1 for f in findings if f.status == "fail"),
            "unknown": sum(1 for f in findings if f.status == "unknown"),
        },
    }

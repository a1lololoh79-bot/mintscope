"""Rule and render tests. No network: fixtures are hand-built."""
import unittest

from mintscope import rules as R
from mintscope.audit import render_html, render_markdown


class LiquidityRuleTests(unittest.TestCase):
    def test_deep_pool_passes(self):
        f = R.rule_liquidity(500_000, ["s1"])
        self.assertEqual(f.status, "pass")
        self.assertGreater(f.score, 0.6)

    def test_thin_pool_fails(self):
        f = R.rule_liquidity(3_000, ["s1"])
        self.assertEqual(f.status, "fail")
        self.assertTrue(f.critical)

    def test_missing_liquidity_is_unknown_and_critical(self):
        f = R.rule_liquidity(None, [])
        self.assertEqual(f.status, "unknown")
        self.assertIsNone(f.score)


class AuthorityRuleTests(unittest.TestCase):
    def test_both_revoked_passes(self):
        f = R.rule_authorities(None, None, checked=True, sources=["s1"])
        self.assertEqual(f.status, "pass")

    def test_live_mint_authority_warns(self):
        f = R.rule_authorities("9xQe", None, checked=True, sources=["s1"])
        self.assertEqual(f.status, "warn")
        self.assertLess(f.score, 0.5)

    def test_unreadable_mint_is_unknown(self):
        f = R.rule_authorities(None, None, checked=False, sources=[])
        self.assertEqual(f.status, "unknown")


class ConcentrationRuleTests(unittest.TestCase):
    def test_whale_heavy_fails(self):
        self.assertEqual(R.rule_concentration(92, ["s1"]).status, "fail")

    def test_healthy_distribution_passes(self):
        self.assertEqual(R.rule_concentration(28, ["s1"]).status, "pass")


class DepthRuleTests(unittest.TestCase):
    def test_paper_valuation_over_thin_pool_fails(self):
        # $192M cap behind a $216k pool: the case that fooled the first scoring pass
        f = R.rule_depth_vs_mcap(215_708, 191_860_000, ["s1"])
        self.assertEqual(f.status, "fail")
        self.assertLess(f.inputs["liquidity_pct_of_mcap"], 0.2)

    def test_deep_relative_pool_passes(self):
        self.assertEqual(R.rule_depth_vs_mcap(5_000_000, 50_000_000, ["s1"]).status, "pass")

    def test_missing_market_cap_is_unknown_critical(self):
        f = R.rule_depth_vs_mcap(200_000, None, [])
        self.assertEqual(f.status, "unknown")
        self.assertTrue(f.critical)


class ScoringTests(unittest.TestCase):
    def test_unknown_critical_caps_score(self):
        findings = [R.rule_liquidity(None, []), R.rule_authorities(None, None, True, [])]
        out = R.score_findings(findings)
        self.assertLessEqual(out["score"], 55)
        self.assertIn("capped", out["cap_note"])

    def test_all_pass_scores_high(self):
        findings = [
            R.rule_liquidity(900_000, ["s1"]),
            R.rule_concentration(20, ["s1"]),
            R.rule_authorities(None, None, True, ["s1"]),
            R.rule_turnover(50_000, 900_000, ["s1"]),
        ]
        self.assertGreaterEqual(R.score_findings(findings)["score"], 80)

    def test_verdict_bands(self):
        self.assertEqual(R.score_findings([])["verdict"], "extreme risk")


def _bundle():
    findings = [
        R.rule_liquidity(120_000, ["s2"]).as_dict(),
        R.rule_concentration(41.5, ["s3"]).as_dict(),
    ]
    return {
        "software": "MintScope test",
        "generated_at": "2026-12-02T00:00:00Z",
        "mint": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
        "subject": {"symbol": "BONK", "name": "Bonk", "price_usd": 0.00002,
                    "market_cap_usd": 1_500_000, "fdv_usd": 2_000_000,
                    "volume_24h_usd": 200_000, "change_24h_pct": 1.2},
        "chain_facts": {"decimals": 5, "mint_authority": None, "freeze_authority": None,
                        "top10_share_pct": 41.5, "extensions": [], "largest_accounts": []},
        "liquidity": {"reserve_usd": 120_000, "volume_24h_usd": 200_000,
                      "pool_age_hours": 400.0, "pools_considered": 3,
                      "primary_pool": {"pool_created_at": "2026-11-01T00:00:00Z"}},
        "findings": findings,
        "summary": R.score_findings([R.rule_liquidity(120_000, ["s2"]),
                                     R.rule_concentration(41.5, ["s3"])]),
        "notes": ["CoinGecko onchain: no key set"],
        "sources": [{"id": "s1", "kind": "coingecko", "url": "https://example/1",
                     "fetched_at": "2026-12-02T00:00:00Z", "status": 200,
                     "body_sha256": "abc123abc123abcd", "note": ""}],
    }


class RenderTests(unittest.TestCase):
    def test_markdown_contains_verdict_and_ledger(self):
        md = render_markdown(_bundle())
        self.assertIn("MintScope audit", md)
        self.assertIn("Source ledger", md)
        self.assertIn("https://example/1", md)

    def test_html_is_standalone_and_escapes_nothing_broken(self):
        html = render_html(_bundle())
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("Source ledger", html)
        self.assertIn("BONK", html)



if __name__ == "__main__":
    unittest.main()

class VerdictTests(unittest.TestCase):
    def test_critical_warning_blocks_low_risk_label(self):
        findings = [R.rule_liquidity(900_000, ["s1"]),
                    R.rule_depth_vs_mcap(215_000, 190_000_000, ["s1"]),
                    R.rule_concentration(20, ["s1"]),
                    R.rule_authorities(None, None, True, ["s1"])]
        out = R.score_findings(findings)
        self.assertNotEqual(out["verdict"], "low risk")
        self.assertIn("depth_vs_mcap", out["critical_weak"])

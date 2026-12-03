"""Scout queue-shaping tests. No network: feeds and clock are injected."""
import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import scripts.scout as S


def pool(mint, name, created, reserve="12.5"):
    return {"attributes": {"name": name, "pool_created_at": created, "reserve_in_usd": reserve},
            "relationships": {"base_token": {"data": {"id": f"solana_{mint}"}}}}


class PoolShapingTests(unittest.TestCase):
    def test_newest_first_and_symbol_from_name(self):
        rows = S.pools_to_tokens([pool("A" * 40, "OLD / SOL", "2026-01-01T00:00:00Z"),
                                  pool("B" * 40, "NEW / SOL", "2026-12-01T00:00:00Z")], 5)
        self.assertEqual([r["mint"] for r in rows], ["B" * 40, "A" * 40])
        self.assertEqual(S.symbol_from(rows[0]["name"], rows[0]["mint"]), "NEW")

    def test_duplicates_and_quote_assets_dropped(self):
        rows = S.pools_to_tokens([pool("A" * 40, "X / SOL", "2026-12-01T00:00:00Z"),
                                  pool("A" * 40, "X / USDC", "2026-11-01T00:00:00Z"),
                                  pool(S.QUOTES and "So11111111111111111111111111111111111111112",
                                       "SOL / USDC", "2026-12-02T00:00:00Z")], 5)
        self.assertEqual([r["mint"] for r in rows], ["A" * 40])

    def test_limit_and_null_reserve(self):
        rows = S.pools_to_tokens([pool(str(i) * 40, f"T{i} / SOL", f"2026-12-0{i}T00:00:00Z", None)
                                  for i in range(1, 9)], 5)
        self.assertEqual(len(rows), 5)
        self.assertIsNone(rows[0]["reserve_usd"])

    def test_malformed_pool_skipped(self):
        rows = S.pools_to_tokens([{"attributes": {"name": "nope"}}, pool("C" * 40, "OK / SOL", "x")], 5)
        self.assertEqual([r["mint"] for r in rows], ["C" * 40])

    def test_symbol_falls_back_to_mint_prefix(self):
        self.assertEqual(S.symbol_from("", "ABCDEFGH"), "ABCDEF")
        self.assertEqual(S.symbol_from(None, "ABCDEFGH"), "ABCDEF")


class ReserveFillTests(unittest.TestCase):
    def test_pool_endpoint_fills_null_reserve_and_failure_is_kept(self):
        calls = []

        def fake(url, **kw):
            calls.append(url)
            if "BAD" in url:
                raise S.FetchError(url, "429 rate limited")
            if "NULL" in url:
                return {"data": {"attributes": {"reserve_in_usd": None}}}, None
            return {"data": {"attributes": {"reserve_in_usd": "123.45"}}}, None

        orig, orig_fail, orig_keyed = S.fetch_json, list(S.failures), S.keyed_reserve

        def fake_keyed(pool_addr):
            if "BAD" in pool_addr:
                raise S.FetchError(pool_addr, "keyed 404")
            return 99.5

        S.fetch_json, S.keyed_reserve = fake, fake_keyed
        try:
            rows = [{"pool": "GOOD1", "reserve_usd": None},
                    {"pool": "BAD1", "reserve_usd": None},
                    {"pool": "NULL1", "reserve_usd": None},
                    {"pool": None, "reserve_usd": None},
                    {"pool": "SKIP1", "reserve_usd": 9.0}]
            filled = S.fill_reserves(rows, pause=0)
            failures = list(S.failures)
        finally:
            S.fetch_json = orig
            S.keyed_reserve = orig_keyed
            S.failures[:] = orig_fail
        self.assertEqual(filled, 2)                # GOOD1 public, NULL1 via keyed host
        self.assertEqual(rows[0]["reserve_usd"], 123.45)
        self.assertEqual(rows[2]["reserve_usd"], 99.5)
        self.assertIsNone(rows[1]["reserve_usd"])
        self.assertEqual(len(calls), 3)            # SKIP1 has a reserve, None pool skipped
        self.assertTrue(any("429" in f for f in failures))


class QueueMutationTests(unittest.TestCase):
    def test_dedupe_against_existing_and_cap(self):
        items = [{"type": "token", "mint": "A" * 40, "symbol": "A", "reserve_usd": 1,
                  "added_at": "2026-12-02T00:00:00Z"}]
        rows = S.pools_to_tokens([pool("A" * 40, "A / SOL", "2026-12-02T00:00:00Z"),
                                  pool("B" * 40, "B / SOL", "2026-12-01T00:00:00Z")], 5)
        self.assertEqual(S.add_tokens(items, rows, 1, "2026-12-02T01:00:00Z"), 1)
        self.assertEqual([i["mint"] for i in items], ["A" * 40, "B" * 40])

    def test_pending_ignores_bounties_and_done_tokens(self):
        items = [{"type": "token", "mint": "x"}, {"type": "token", "mint": "y", "status": "done"},
                 {"type": "bounty", "url": "u"}]
        self.assertEqual(S.pending(items, "token"), 1)

    def test_bounties_only_future_and_open(self):
        now = dt.datetime(2026, 12, 2, tzinfo=dt.timezone.utc)
        feed = [
            {"status": "OPEN", "slug": "live", "title": "Live", "deadline": "2026-12-05T00:00:00.000Z"},
            {"status": "OPEN", "slug": "past", "title": "Past", "deadline": "2026-11-01T00:00:00.000Z"},
            {"status": "CLOSED", "slug": "closed", "title": "Closed", "deadline": "2027-01-01T00:00:00.000Z"},
            {"status": "OPEN", "slug": "nd", "title": "No deadline", "deadline": None},
        ]
        orig = S.fetch_json
        S.fetch_json = lambda *a, **k: (feed, None)
        try:
            items = []
            added, expired = S.add_bounties(items, now)
        finally:
            S.fetch_json = orig
        self.assertEqual((added, expired), (1, 1))
        self.assertEqual(items, [{"type": "bounty", "title": "Live",
                                  "url": "https://earn.superteam.fun/listing/live/",
                                  "deadline": "2026-12-05T00:00:00.000Z"}])


class AtomicWriteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self._q, self._l = S.QUEUE, S.LOCK
        S.QUEUE, S.LOCK = self.dir / "queue.json", self.dir / ".lock"

    def tearDown(self):
        S.QUEUE, S.LOCK = self._q, self._l
        self.tmp.cleanup()

    def test_missing_file_is_empty_and_written_as_list(self):
        self.assertEqual(S.load_queue(), ([], False))
        S.write_queue([{"type": "token"}], False)
        self.assertEqual(S.load_queue(), ([{"type": "token"}], False))
        self.assertFalse([p for p in self.dir.iterdir() if p.name.startswith(".queue.")])

    def test_wrapped_form_is_preserved(self):
        S.QUEUE.write_text(json.dumps({"items": [{"type": "token"}]}))
        items, wrapped = S.load_queue()
        self.assertTrue(wrapped)
        S.write_queue(items + [{"type": "bounty"}], wrapped)
        self.assertIn("items", json.loads(S.QUEUE.read_text()))

    def test_corrupt_queue_raises_and_is_left_untouched(self):
        S.QUEUE.write_text("{not json")
        with self.assertRaises(json.JSONDecodeError):
            S.load_queue()
        self.assertEqual(S.QUEUE.read_text(), "{not json")


if __name__ == "__main__":
    unittest.main()

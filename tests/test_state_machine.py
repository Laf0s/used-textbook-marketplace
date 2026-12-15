"""Tests for Listing state transitions and life-cycle scenarios (TC1-TC5)."""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT_SRC = Path(__file__).resolve().parents[1] / "src"
if str(ROOT_SRC) not in sys.path:
    sys.path.insert(0, str(ROOT_SRC))

import db
from marketplace import (
    ALLOWED_TRANSITIONS,
    ConflictError,
    ForbiddenError,
    MarketplaceService,
    resolve_transition,
)


class StateTransitionRulesTest(unittest.TestCase):
    def test_valid_transitions_match_lab3_diagram(self):
        expected = [
            ("Available", "buy", "Reserved"),
            ("Available", "cancel", "Cancelled"),
            ("Available", "expire", "Expired"),
            ("Reserved", "confirmHandover", "Sold"),
            ("Reserved", "cancel", "Cancelled"),
        ]
        self.assertEqual(len(ALLOWED_TRANSITIONS), len(expected))
        for start, event, target in expected:
            self.assertEqual(resolve_transition(start, event), target)

    def test_invalid_pairs_raise_conflict(self):
        all_states = ("Available", "Reserved", "Sold", "Cancelled", "Expired")
        all_events = ("buy", "confirmHandover", "cancel", "expire")
        for state in all_states:
            for event in all_events:
                if (state, event) not in ALLOWED_TRANSITIONS:
                    with self.subTest(state=state, event=event):
                        with self.assertRaises(ConflictError):
                            resolve_transition(state, event)


class ListingScenariosTest(unittest.TestCase):
    def setUp(self):
        self.conn = db.connect(":memory:", demo_data=True)
        self.svc = MarketplaceService(self.conn)
        self.ts = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
        self.addCleanup(self.conn.close)

    def test_tc1_main_path_reaches_sold(self):
        reserved = self.svc.buy_textbook(1, 2, "card-4242", now=self.ts)
        self.assertEqual(reserved["status"], "Reserved")
        sold = self.svc.confirm_handover(1, 2)
        self.assertEqual(sold["status"], "Sold")

    def test_tc2_owner_cannot_buy_own_listing(self):
        with self.assertRaises(ForbiddenError):
            self.svc.buy_textbook(1, 1, "card-4242", now=self.ts)
        item = self.svc.get_listing(1)
        self.assertEqual(item["status"], "Available")
        self.assertNotIn("payment", item)

    def test_tc3_buyer_cancellation_refunds_payment(self):
        self.svc.buy_textbook(1, 2, "card-4242", now=self.ts)
        cancelled = self.svc.cancel_listing(1, 2)
        self.assertEqual(cancelled["status"], "Cancelled")
        self.assertTrue(cancelled["payment"]["refunded"])

    def test_tc4_concurrent_second_buy_is_rejected(self):
        self.svc.buy_textbook(1, 2, "card-4242", now=self.ts)
        with self.assertRaises(ConflictError):
            self.svc.buy_textbook(1, 3, "card-9999", now=self.ts)
        item = self.svc.get_listing(1)
        self.assertEqual(item["status"], "Reserved")
        self.assertEqual(item["buyerId"], 2)

    def test_tc5_available_listing_expires_after_30_days(self):
        day_29 = datetime(2026, 12, 31, 9, 59, tzinfo=timezone.utc)
        self.assertEqual(self.svc.expire_stale_listings(now=day_29), [])
        day_30 = datetime(2026, 12, 31, 10, 0, tzinfo=timezone.utc)
        expired = self.svc.expire_stale_listings(now=day_30)
        self.assertEqual([x["id"] for x in expired], [1])
        self.assertEqual(self.svc.get_listing(1)["status"], "Expired")


if __name__ == "__main__":
    unittest.main()

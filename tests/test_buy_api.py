"""Integration tests for the HTTP API (UC2 Buy Textbook and Listing transitions)."""
import http.client
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT_SRC = Path(__file__).resolve().parents[1] / "src"
if str(ROOT_SRC) not in sys.path:
    sys.path.insert(0, str(ROOT_SRC))

import api
import db
from marketplace import MarketplaceService


class MarketplaceApiTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.db_file = str(Path(self.tmpdir.name) / "marketplace_test.db")
        db.connect(self.db_file, demo_data=True).close()

        self.httpd = api.create_server(None, port=0)
        ready = threading.Event()

        def run_server():
            conn = db.connect(self.db_file)
            api.MarketplaceHandler.service = MarketplaceService(conn)
            ready.set()
            self.httpd.serve_forever(poll_interval=0.05)
            conn.close()

        self.thread = threading.Thread(target=run_server, daemon=True)
        self.thread.start()
        ready.wait()
        self.addCleanup(self.thread.join)
        self.addCleanup(self.httpd.server_close)
        self.addCleanup(self.httpd.shutdown)

    def send(self, method, path, body=None):
        client = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port, timeout=5)
        try:
            raw = json.dumps(body).encode("utf-8") if body is not None else None
            headers = {"Content-Type": "application/json"} if raw is not None else {}
            client.request(method, path, body=raw, headers=headers)
            resp = client.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8"))
        finally:
            client.close()

    def fetch_rows(self, sql):
        conn = db.connect(self.db_file)
        try:
            return [tuple(r) for r in conn.execute(sql).fetchall()]
        finally:
            conn.close()

    def test_buy_textbook_succeeds_and_persists(self):
        code, items = self.send("GET", "/listings")
        self.assertEqual(code, 200)
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0]["courses"], ["CS-201"])

        code, bought = self.send("POST", "/listings/1/buy", {"buyerId": 2, "paymentDetails": "card-4242"})
        self.assertEqual(code, 201)
        self.assertEqual(bought["status"], "Reserved")
        self.assertEqual(bought["buyerId"], 2)
        self.assertEqual(bought["courses"], ["CS-201"])
        self.assertEqual(bought["payment"]["amount"], 35.0)

        self.assertEqual(self.fetch_rows("SELECT status, buyer_id FROM listings WHERE id = 1"), [("Reserved", 2)])
        self.assertEqual(self.fetch_rows("SELECT listing_id, amount, refunded FROM payments"), [(1, 35.0, 0)])

    def test_buy_unavailable_listing_returns_409(self):
        self.send("POST", "/listings/1/buy", {"buyerId": 2, "paymentDetails": "card-4242"})
        code, err = self.send("POST", "/listings/1/buy", {"buyerId": 3, "paymentDetails": "card-9999"})
        self.assertEqual(code, 409)
        self.assertIn("not permitted", err["error"])

    def test_buy_own_listing_returns_403_without_payment(self):
        code, err = self.send("POST", "/listings/1/buy", {"buyerId": 1, "paymentDetails": "card-4242"})
        self.assertEqual(code, 403)
        self.assertIn("own listing", err["error"])
        self.assertEqual(self.fetch_rows("SELECT COUNT(*) FROM payments"), [(0,)])

    def test_declined_payment_returns_502_and_leaves_available(self):
        code, err = self.send("POST", "/listings/1/buy", {"buyerId": 2, "paymentDetails": "decline-card"})
        self.assertEqual(code, 502)
        self.assertIn("declined", err["error"])
        self.assertEqual(self.fetch_rows("SELECT status, buyer_id FROM listings WHERE id = 1"), [("Available", None)])
        self.assertEqual(self.fetch_rows("SELECT COUNT(*) FROM payments"), [(0,)])

    def test_confirm_handover_and_cancel_with_refund(self):
        self.send("POST", "/listings/1/buy", {"buyerId": 2, "paymentDetails": "card-4242"})
        code, sold = self.send("POST", "/listings/1/confirmHandover", {"buyerId": 2})
        self.assertEqual((code, sold["status"]), (200, "Sold"))

        self.send("POST", "/listings/2/buy", {"buyerId": 3, "paymentDetails": "card-4242"})
        code, cancelled = self.send("POST", "/listings/2/cancel", {"actorId": 3})
        self.assertEqual((code, cancelled["status"], cancelled["payment"]["refunded"]), (200, "Cancelled", True))

    def test_missing_fields_and_unknown_ids(self):
        self.assertEqual(self.send("GET", "/listings/999")[0], 404)
        self.assertEqual(self.send("POST", "/listings/1/buy", {"buyerId": 2})[0], 400)
        self.assertEqual(self.send("POST", "/listings/999/buy", {"buyerId": 2, "paymentDetails": "card"})[0], 404)


if __name__ == "__main__":
    unittest.main()

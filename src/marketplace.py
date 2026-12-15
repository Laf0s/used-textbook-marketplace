"""Domain service and Listing state machine for Used Textbook Marketplace."""
from datetime import datetime, timedelta, timezone


class MarketplaceError(Exception):
    """Base domain error carrying its HTTP status code."""
    http_status = 400


class ConflictError(MarketplaceError):
    """Invalid state transition or unavailable listing (UC2 extension 4a)."""
    http_status = 409


class ForbiddenError(MarketplaceError):
    """Actor violates an ownership or role guard (UC2 extension 4b, BR-2)."""
    http_status = 403


class PaymentGatewayError(MarketplaceError):
    """Payment Provider declined or failed to process the charge (UC2 extension 5a)."""
    http_status = 502


class ResourceNotFoundError(MarketplaceError):
    """Requested student or listing does not exist."""
    http_status = 404


# Single source of truth for the Listing state machine (docs/3-behavior).
# "expire" represents the time event after(30 days) (BR-3).
ALLOWED_TRANSITIONS = {
    ("Available", "buy"):             "Reserved",
    ("Available", "cancel"):          "Cancelled",
    ("Available", "expire"):          "Expired",
    ("Reserved",  "confirmHandover"): "Sold",
    ("Reserved",  "cancel"):          "Cancelled",
}


def resolve_transition(current_status, event):
    """Return the next Listing status or raise ConflictError if not allowed."""
    next_status = ALLOWED_TRANSITIONS.get((current_status, event))
    if next_status is None:
        raise ConflictError(f"Event '{event}' is not permitted when listing status is '{current_status}'.")
    return next_status


class SimulatedPaymentProvider:
    """Local stand-in for the external Payment Provider (ADR-001)."""

    def charge(self, amount, payment_details):
        """Approve non-empty paymentDetails unless it starts with 'decline' or 'fail'."""
        token = (payment_details or "").strip().lower()
        if not token or token.startswith(("decline", "fail")):
            raise PaymentGatewayError("Payment Provider declined the transaction.")
        return {"approved": True, "amount": amount}


class MarketplaceService:
    """Executes marketplace use cases against SQLite and the Payment Provider."""

    EXPIRY_WINDOW = timedelta(days=30)

    def __init__(self, conn, payment_provider=None):
        self.conn = conn
        self.payment_provider = payment_provider or SimulatedPaymentProvider()

    def list_available(self):
        """UC1 Browse Listings: return all listings with status Available."""
        rows = self.conn.execute(
            "SELECT l.id, l.seller_id AS sellerId, l.textbook_id AS textbookId, t.title AS textbookTitle,"
            " s.name AS sellerName, l.condition, l.price, l.status"
            " FROM listings l JOIN textbooks t ON t.id = l.textbook_id"
            " JOIN students s ON s.id = l.seller_id WHERE l.status = 'Available' ORDER BY l.id"
        ).fetchall()
        items = []
        for r in rows:
            item = dict(r)
            item["courses"] = self._courses_for_textbook(item.pop("textbookId"))
            items.append(item)
        return items

    def get_listing(self, listing_id):
        """Return one listing, its courses, and its payment receipt if paid."""
        row = self.conn.execute(
            "SELECT l.id, l.seller_id AS sellerId, l.buyer_id AS buyerId, l.textbook_id AS textbookId,"
            " t.title AS textbookTitle, s.name AS sellerName, l.condition, l.price,"
            " l.created_at AS createdAt, l.status"
            " FROM listings l JOIN textbooks t ON t.id = l.textbook_id"
            " JOIN students s ON s.id = l.seller_id WHERE l.id = ?",
            (listing_id,),
        ).fetchone()
        if row is None:
            raise ResourceNotFoundError(f"Listing {listing_id} not found.")
        payload = dict(row)
        payload["courses"] = self._courses_for_textbook(payload["textbookId"])
        pay = self.conn.execute(
            "SELECT id, amount, paid_at AS paidAt, refunded FROM payments WHERE listing_id = ?",
            (listing_id,),
        ).fetchone()
        if pay is not None:
            payload["payment"] = {
                "id": pay["id"], "amount": pay["amount"],
                "paidAt": pay["paidAt"], "refunded": bool(pay["refunded"]),
            }
        return payload

    def _courses_for_textbook(self, textbook_id):
        rows = self.conn.execute(
            "SELECT c.code FROM courses c JOIN textbook_courses tc ON tc.course_id = c.id"
            " WHERE tc.textbook_id = ? ORDER BY c.code",
            (textbook_id,),
        ).fetchall()
        return [r["code"] for r in rows]

    def buy_textbook(self, listing_id, buyer_id, payment_details, now=None):
        """UC2 Buy Textbook: validate rules, charge synchronously (ADR-001), and reserve listing."""
        timestamp = (now or datetime.now(timezone.utc)).isoformat()
        if self.conn.execute("SELECT id FROM students WHERE id = ?", (buyer_id,)).fetchone() is None:
            raise ResourceNotFoundError(f"Student {buyer_id} not found.")
        listing = self._require_listing(listing_id)
        target_status = resolve_transition(listing["status"], "buy")
        if buyer_id == listing["seller_id"]:
            raise ForbiddenError("A seller cannot buy their own listing.")

        self.payment_provider.charge(listing["price"], payment_details)

        with self.conn:
            cursor = self.conn.execute(
                "UPDATE listings SET status = ?, buyer_id = ? WHERE id = ? AND status = 'Available'",
                (target_status, buyer_id, listing_id),
            )
            if cursor.rowcount != 1:
                raise ConflictError("Listing is no longer available.")
            self.conn.execute(
                "INSERT INTO payments (listing_id, amount, paid_at, refunded) VALUES (?, ?, ?, 0)",
                (listing_id, listing["price"], timestamp),
            )
        return self.get_listing(listing_id)

    def confirm_handover(self, listing_id, buyer_id):
        """UC3 Confirm Handover: Reserved -> Sold (buyer only)."""
        with self.conn:
            listing = self._require_listing(listing_id)
            target_status = resolve_transition(listing["status"], "confirmHandover")
            if buyer_id != listing["buyer_id"]:
                raise ForbiddenError("Only the buyer who reserved this listing can confirm handover.")
            self.conn.execute("UPDATE listings SET status = ? WHERE id = ?", (target_status, listing_id))
        return self.get_listing(listing_id)

    def cancel_listing(self, listing_id, actor_id):
        """UC4 / UC6 Cancel: seller cancels Available; buyer cancels Reserved with refund (F1, BR-4)."""
        with self.conn:
            listing = self._require_listing(listing_id)
            current_status = listing["status"]
            target_status = resolve_transition(current_status, "cancel")
            if current_status == "Available" and actor_id != listing["seller_id"]:
                raise ForbiddenError("Only the seller can cancel an Available listing.")
            if current_status == "Reserved" and actor_id != listing["buyer_id"]:
                raise ForbiddenError("Only the buyer can cancel a Reserved purchase.")
            self.conn.execute("UPDATE listings SET status = ? WHERE id = ?", (target_status, listing_id))
            if current_status == "Reserved":
                self.conn.execute("UPDATE payments SET refunded = 1 WHERE listing_id = ?", (listing_id,))
        return self.get_listing(listing_id)

    def expire_stale_listings(self, now=None):
        """BR-3: mark Available listings older than 30 days as Expired."""
        cutoff = ((now or datetime.now(timezone.utc)) - self.EXPIRY_WINDOW).isoformat()
        stale = self.conn.execute(
            "SELECT id FROM listings WHERE status = 'Available' AND created_at <= ?", (cutoff,)
        ).fetchall()
        expired = []
        for row in stale:
            with self.conn:
                listing = self._require_listing(row["id"])
                target_status = resolve_transition(listing["status"], "expire")
                self.conn.execute("UPDATE listings SET status = ? WHERE id = ?", (target_status, row["id"]))
            expired.append(self.get_listing(row["id"]))
        return expired

    def _require_listing(self, listing_id):
        row = self.conn.execute("SELECT * FROM listings WHERE id = ?", (listing_id,)).fetchone()
        if row is None:
            raise ResourceNotFoundError(f"Listing {listing_id} not found.")
        return row

# Lab 5 — Build and check

## What was built

One vertical slice of **Used Textbook Marketplace**: the main use case **UC2 Buy Textbook** (from an HTTP API request through the business rules and simulated Payment Provider down to SQLite), together with `GET /listings` (UC1) and the full `Listing` life cycle (`confirmHandover`, `cancel`, and 30-day expiry).

| File | What it is | Model it follows |
|---|---|---|
| [src/db.py](../../src/db.py) | **Database** container: SQLite schema, constraints, and demo data | [ERD](../2-structure/README.md#erd) |
| [src/marketplace.py](../../src/marketplace.py) | `MarketplaceService`, `SimulatedPaymentProvider`, and the `Listing` state machine (`ALLOWED_TRANSITIONS`) | [State machine and state-event table](../3-behavior/README.md#state-machine-listing), [ADR-001](../4-architecture/README.md#adr-001--the-api-charges-payment-provider-synchronously-before-marking-a-listing-reserved) |
| [src/api.py](../../src/api.py) | **API** container: `GET /listings`, `GET /listings/{id}`, `POST /listings/{id}/buy`, `/confirmHandover`, `/cancel` | [Sequence diagram](../3-behavior/README.md#sequence-diagram-uc2-buy-textbook) and [Container view](../4-architecture/README.md#container-view) |
| [tests/test_state_machine.py](../../tests/test_state_machine.py) | 7 automated tests for `ALLOWED_TRANSITIONS` and TC1–TC5 | [State-event table and tests](../3-behavior/README.md#tests-that-follow-from-the-model) |
| [tests/test_buy_api.py](../../tests/test_buy_api.py) | 6 end-to-end HTTP + SQLite integration tests | [UC2 specification](../1-requirements/README.md#use-case-specification-uc2-buy-textbook) |

## How to run it

Requires **Python 3.10 or newer** — no external packages to install (uses `sqlite3`, `http.server`, and `unittest` from the standard library).

Start the API server (creates `marketplace.db` with 3 students, 3 courses, 3 textbooks, and 3 available listings):

```bash
python3 src/api.py
```

Run all automated tests:

```bash
python3 -m unittest discover -s tests -v
```

Expected test output:

```text
Ran 13 tests in 0.375s

OK
```

### Example requests and responses

While `python3 src/api.py` is running (on Windows, use Git Bash for single-quoted JSON):

1. **Main success scenario (UC2 Buy Textbook — `201 Created`):**

```bash
curl -i -X POST http://127.0.0.1:8000/listings/1/buy \
  -H "Content-Type: application/json" \
  -d '{"buyerId": 2, "paymentDetails": "card-4242"}'
```

Response (`201 Created` — listing is now `Reserved` and payment is stored in `payments`):

```json
{
  "id": 1,
  "sellerId": 1,
  "buyerId": 2,
  "textbookId": 1,
  "textbookTitle": "Introduction to Algorithms",
  "sellerName": "Olena Kovalenko",
  "condition": "Good",
  "price": 35.0,
  "createdAt": "2026-12-01T10:00:00+00:00",
  "status": "Reserved",
  "courses": [
    "CS-201"
  ],
  "payment": {
    "id": 1,
    "amount": 35.0,
    "paidAt": "2026-12-15T17:24:16.496720+00:00",
    "refunded": false
  }
}
```

2. **Refused request — extension 4a (listing already Reserved — `409 Conflict`):**

```bash
curl -i -X POST http://127.0.0.1:8000/listings/1/buy \
  -H "Content-Type: application/json" \
  -d '{"buyerId": 3, "paymentDetails": "card-9999"}'
```

Response (`409 Conflict` — nothing is changed in `Database`):

```json
{
  "error": "Event 'buy' is not permitted when listing status is 'Reserved'."
}
```

3. **Refused request — extension 4b (seller tries to buy own listing — `403 Forbidden`):**

```bash
curl -i -X POST http://127.0.0.1:8000/listings/2/buy \
  -H "Content-Type: application/json" \
  -d '{"buyerId": 1, "paymentDetails": "card-4242"}'
```

Response (`403 Forbidden` — nothing is stored):

```json
{
  "error": "A seller cannot buy their own listing."
}
```

4. **Refused request — extension 5a (Payment Provider declines — `502 Bad Gateway`):**

```bash
curl -i -X POST http://127.0.0.1:8000/listings/2/buy \
  -H "Content-Type: application/json" \
  -d '{"buyerId": 3, "paymentDetails": "decline-card"}'
```

Response (`502 Bad Gateway` — listing stays `Available`, no payment row created):

```json
{
  "error": "Payment Provider declined the transaction."
}
```

## The state machine in the code

Every transition of `Listing` is decided in one place in [src/marketplace.py](../../src/marketplace.py) (`ALLOWED_TRANSITIONS` and `resolve_transition`):

```python
ALLOWED_TRANSITIONS = {
    ("Available", "buy"):             "Reserved",
    ("Available", "cancel"):          "Cancelled",
    ("Available", "expire"):          "Expired",
    ("Reserved",  "confirmHandover"): "Sold",
    ("Reserved",  "cancel"):          "Cancelled",
}

def resolve_transition(current_status, event):
    next_status = ALLOWED_TRANSITIONS.get((current_status, event))
    if next_status is None:
        raise ConflictError(f"Event '{event}' is not permitted when listing status is '{current_status}'.")
    return next_status
```

Any `(status, event)` pair outside `ALLOWED_TRANSITIONS` raises `ConflictError` (`409 Conflict`), covering every `reject` and `n/a` cell of the Lab 3 state-event table.

## Code against the models

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Lab 1 — UC2 Buy Textbook: main scenario + extensions `4a`, `4b`, `5a` | `POST /listings/{id}/buy` in `src/api.py` and `MarketplaceService.buy_textbook()` in `src/marketplace.py` handle success (`201`) and all three extensions (`409`, `403`, `502`) | convergence | — |
| 2 | Lab 1 — UC2 precondition: *The buyer is signed in* | No authentication layer; `buyerId` is passed directly in the JSON request body | absence | **accept** for the MVP slice: auth is outside the single-use-case scope, but must be added before any real deployment so users cannot act as another student |
| 3 | Lab 1 — UC5 Publish Listing | Not implemented as an API endpoint; listings are loaded as demo data in `src/db.py` | absence | **accept** for the MVP slice: Lab 5 focuses on UC2. As a consequence, the `1..*` rule ("a textbook is used in at least one course") is only exercised by the demo seed until UC5 is built |
| 4 | Lab 2 — ERD: 6 tables (`students`, `textbooks`, `courses`, `textbook_courses`, `listings`, `payments`) and non-key rules (`buyer_id != seller_id`, `price > 0`, `amount > 0`) | Identical 6 tables, keys, and `CHECK` constraints in `src/db.py` | convergence | — |
| 5 | Lab 2 — ERD: `payments.refunded` has type `boolean` | Stored as `INTEGER NOT NULL DEFAULT 0 CHECK (refunded IN (0, 1))` in SQLite, converted to JSON `bool` in `get_listing()` | divergence | **accept:** SQLite has no native boolean type; `0`/`1` with a `CHECK` constraint is the standard SQLite representation while the API still exposes `true`/`false` |
| 6 | Lab 3 — State machine: 5 transitions and 5 states of `Listing` | `ALLOWED_TRANSITIONS` in `src/marketplace.py` has the exact 5 transitions and 5 state names; tested exhaustively in `tests/test_state_machine.py` | convergence | — |
| 7 | Lab 3 — State machine time event `after(30 days)` (BR-3) | Event is named `"expire"` in `ALLOWED_TRANSITIONS` and triggered via `expire_stale_listings()`, but no background scheduler runs it automatically | divergence (name), absence (scheduler) | **accept:** `after(30 days)` is UML notation for a time event, so `"expire"` is clearer in code and documented in a comment; periodic scheduling is deferred past the MVP |
| 8 | Lab 3 — Sequence diagram shows one HTTP call (`POST /listings/{id}/buy`) with responses `201`, `409`, `403`, `502` | `src/api.py` also exposes `GET /listings`, `GET /listings/{id}`, `POST /listings/{id}/confirmHandover`, `/cancel`, plus `400` and `404` error codes | divergence | **accept:** the extra endpoints support browsing and testing the full `Listing` life cycle from Labs 1 and 3, and `400`/`404` handle malformed or unknown requests |
| 9 | Lab 4 — C4 Container view: **Web App** container (`HTML, JavaScript`) | Not built; requests are exercised via `curl` and `tests/test_buy_api.py` | absence | **accept** for the MVP: the API and database vertical slice is verified first before adding browser pages |
| 10 | Lab 4 — C4 external system **Payment Provider** (`HTTPS`) and ADR-001 | `SimulatedPaymentProvider.charge()` in `src/marketplace.py` simulates synchronous approval/decline without network calls, and `buy_textbook()` commits `listings` + `payments` in one SQLite transaction | absence (real network), convergence (ADR-001 flow) | **accept:** Lab 5 allows simulating the external system; keeping the same synchronous flow preserves ADR-001 behavior and makes extension `5a` deterministic to test |

**What the comparison showed.** The core vertical slice (`UC2 Buy Textbook`), the 6-table ERD with its `CHECK` constraints, and all 5 transitions of the `Listing` state machine match Labs 1–4 closely. The differences are either SQLite/Python technicalities (`0`/`1` booleans, `"expire"` event name, `400`/`404` validation) or deliberate MVP boundaries (no sign-in, no Web App UI, simulated Payment Provider, no UC5 endpoint or cron scheduler yet), each documented with its trade-off.

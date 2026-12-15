# Lab 4 — Architecture

The model is a single code file: [workspace.dsl](workspace.dsl) (Structurizr DSL). Both pictures below are **views of
that one model**, exported from it — nothing was drawn by hand.

## System context view

Who uses Used Textbook Marketplace, and which other systems does it need?

![System context view of Used Textbook Marketplace](context.svg)

## Container view

What runs inside Used Textbook Marketplace, with which technology, and who talks to whom?

![Container view of Used Textbook Marketplace](containers.svg)

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, JavaScript | browser pages for buyers and sellers; holds no business rules |
| **API** | Python | enforces all business rules (BR-1..BR-4), the `Listing` state machine, and calls to `Payment Provider` |
| **Database** | SQLite | stores `students`, `textbooks`, `courses`, `textbook_courses`, `listings`, and `payments` |

How the model agrees with the other labs:

- The **persons** (`Buyer`, `Seller`) and the **external system** (`Payment Provider`) are the actors of the [use case diagram](../1-requirements/README.md).
- The **containers** (`Web App`, `API`, `Database`) are the system participants of the [sequence diagram](../3-behavior/README.md), and every message of that diagram travels along a relationship of this view: `Web App → API → Database` and `API → Payment Provider`.

## ADR-001 — The API charges Payment Provider synchronously before marking a listing Reserved

**Status:** accepted

**Context.** When a buyer purchases a textbook (UC2, steps 4–6), the system must charge the `Payment Provider`, record a row in `payments`, and change `listings.status` from *Available* to *Reserved*. Two requirements make this tricky: (1) if the Payment Provider declines or does not respond (extension 5a), nothing must be stored and the listing must remain *Available*; (2) if two buyers submit `buy` for the same listing seconds apart (Lab 3, Finding F2), only one purchase may succeed (BR-1).

**Decision.** The `API` validates the listing status and `buyer != seller` (BR-1, BR-2), calls `Payment Provider` synchronously inside the `POST /listings/{id}/buy` request, and only after approval updates `listings.status` to *Reserved* (with `WHERE status = 'Available'`) and inserts the payment into `payments` inside a single SQLite transaction.

**Consequences.**

- ✓ If payment fails or times out (extension 5a), nothing is written to `Database` and the listing remains *Available* immediately.
- ✓ The buyer receives a confirmed reservation and payment receipt in one request (UC2, step 7) without polling.
- ✓ No extra message broker or background payment worker container is needed, keeping the architecture to three containers.
- ✗ The buyer waits while `API` waits for `Payment Provider`, so slow provider responses directly increase the latency of `POST /listings/{id}/buy`.
- ✗ If `API` crashes after `Payment Provider` approves the charge but before SQLite commits the transaction, the charge succeeds without a `payments` row and requires manual reconciliation or an idempotent refund.

**Alternatives that were rejected.** *Reserve first and charge asynchronously in a background worker:* keeps the HTTP response faster, but adds a queue/worker container and leaves the buyer unsure whether payment succeeded. *Charge directly from the Web App:* reduces API load, but exposes payment confirmation to the browser and makes it harder to keep `listings` and `payments` consistent atomically.

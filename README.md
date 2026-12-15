# Used Textbook Marketplace

Used Textbook Marketplace is a small web system for university students to buy and sell used textbooks on campus. Sellers publish listings for textbooks they no longer need, specifying the course, condition, and price; buyers browse available listings, pay through a payment provider to reserve a book, and confirm handover when they receive it. Today this happens in chaotic student group chats and on campus bulletin boards: books are often promised to two buyers at once, listings stay up long after the book is sold, and students have no reliable way to track payments or cancellations.

| | |
|---|---|
| **Author** | Yatsyshyn Andrii, IPZ-33 |
| **Roles** | Buyer, Seller |
| **Main use case** | UC2 Buy Textbook |
| **Entity with a life cycle** | Listing: Available → Reserved → Sold, Cancelled, or Expired |
| **External system** | Payment Provider (simulated in Lab 5 by `SimulatedPaymentProvider`, which approves/declines charges locally and stores receipts in `payments`) |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; specification of UC2 | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Run the code

Python 3.10 or newer; no external dependencies required.

```bash
python3 src/api.py
```

```bash
python3 -m unittest discover -s tests -v
```

Details and example requests: [docs/5-build](docs/5-build/README.md#how-to-run-it).

## Business rules

| # | Rule |
|---|---|
| BR-1 | A listing can be purchased only while its status is *Available*. |
| BR-2 | A user cannot buy their own listing (the buyer and the seller must be different people). |
| BR-3 | A listing that remains *Available* for 30 days without being bought expires automatically. |
| BR-4 | A buyer can cancel a purchase and receive a refund only while the listing is *Reserved* (before handover is confirmed). |

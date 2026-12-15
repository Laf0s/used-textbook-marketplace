# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — 2026-12-14

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Gave my committed `docs/1-requirements/use-case-diagram.puml` and `docs/1-requirements/README.md` with the Lab 1 Step 6 review prompt to check verb+noun naming, actor placement, scenario steps, extensions, and name consistency. |
| **What I accepted** | Added a short **Terms used above** note defining *Available listing* and *Reserved listing* so both terms keep one unambiguous meaning in later labs. Checked the result against the Lab 1 checklist. |
| **What I rejected, and why** | Rejected the suggestion to add an `Admin` actor with `Manage Users` and a separate `Log in` use case: `Log in` is a precondition rather than a user goal, and an admin role is outside the scope of this small campus marketplace. |

## Lab 2 — 2026-12-14

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Gave my committed `docs/1-requirements/README.md` and `docs/2-structure/README.md` with the Lab 2 Step 6 review prompt to check domain classes, attributes, multiplicities, crow's-foot alignment in the ERD, and missing nouns from UC2. |
| **What I accepted** | Added the rule that listing prices and payment amounts must be positive (`CHECK (price > 0)` and `CHECK (amount > 0)`) to the list of rules that keys cannot enforce. Verified every multiplicity, crow's-foot end, and table name against the Lab 2 checklist. |
| **What I rejected, and why** | Rejected the suggestion to add `User` as a superclass with `Buyer` and `Seller` subclasses and to add a `Notification` class: one `Student` class with `publishes` and `buys` associations already models both roles cleanly without empty inheritance, and no use case asks for stored notifications. |

## Lab 3 — 2026-12-15

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Gave my committed `docs/1-requirements/README.md`, `docs/2-structure/README.md`, and `docs/3-behavior/README.md` with the Lab 3 Step 9 review prompt to check sequence diagram alignment with UC2, synchronous replies, state machine reachability, and the state-event table. |
| **What I accepted** | None — all sequence messages, replies, `alt` branches, guards, and state-event table cells already matched Labs 1–2 and passed the Lab 3 checklist. |
| **What I rejected, and why** | Rejected two suggestions: (1) adding a `PaymentFailed` state to `Listing` — extension 5a of UC2 keeps the listing `Available` if payment fails, so an extra state would disagree with `ListingStatus` in Lab 2 and prevent other buyers from purchasing it; (2) having `Buyer` call `Payment Provider` directly in the sequence diagram — `API` must call `Payment Provider` server-side before updating `Database`. |

## Lab 4 — 2026-12-15

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Gave my committed `docs/4-architecture/workspace.dsl` and `docs/4-architecture/README.md` together with Labs 1 and 3 to review C4 naming consistency, container responsibilities, relationship labels/technologies, and ADR-001 completeness. |
| **What I accepted** | Added the short **Alternatives that were rejected** paragraph to `ADR-001` so the rejected options (asynchronous worker and browser-direct payment) are documented explicitly on the page. Verified all items of the Lab 4 checklist. |
| **What I rejected, and why** | Rejected the suggestion to add separate `Redis Cache` and `Message Broker` containers: this is a small campus marketplace and adding infrastructure containers not needed by any use case would overcomplicate the architecture and contradict ADR-001. |

## Lab 5 — 2026-12-15

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Asked for help structuring the Python + SQLite implementation (`src/db.py`, `src/marketplace.py`, `src/api.py`), writing unit/integration tests for UC2 and TC1–TC5, and reviewing the "Code against the models" comparison table against Labs 1–4. |
| **What I accepted** | Used a single `ALLOWED_TRANSITIONS` dictionary with `resolve_transition()` for the `Listing` state machine, conditional `UPDATE ... WHERE status = 'Available'` inside one SQLite transaction per ADR-001, and `http.client` in integration tests so localhost tests pass even when system HTTP proxy variables are set. Verified by running all 13 automated tests (`OK`) and testing every endpoint live with `curl`, including SQLite persistence across server restart. |
| **What I rejected, and why** | Rejected adding FastAPI and SQLAlchemy dependencies: Python's built-in `http.server`, `sqlite3`, and `unittest` keep the repository zero-install and easy for the lecturer to run on any machine. |

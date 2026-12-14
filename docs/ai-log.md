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

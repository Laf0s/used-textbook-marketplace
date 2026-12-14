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

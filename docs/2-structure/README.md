# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR
    class Student {
        name
        email
    }
    class Textbook {
        title
        author
        isbn
    }
    class Course {
        code
        name
    }
    class Listing {
        condition
        price
        createdAt
        status : ListingStatus
    }
    class Payment {
        amount
        paidAt
        refunded
    }
    class ListingStatus {
        <<enumeration>>
        Available
        Reserved
        Sold
        Cancelled
        Expired
    }
    Student "1" -- "0..*" Listing : publishes
    Student "0..1" -- "0..*" Listing : buys
    Listing "0..*" -- "1" Textbook : is for
    Textbook "0..*" -- "1..*" Course : is used in
    Listing "1" -- "0..1" Payment : is paid by
    Listing ..> ListingStatus
```

How to read it:

- A **Student** publishes any number of **Listings** (as a seller); a listing is published by exactly one student.
- A **Student** buys any number of **Listings** (as a buyer); a listing is bought by at most one student (none while it is *Available*).
- A **Listing** is for exactly one **Textbook**; the same textbook can be offered in any number of listings by different students.
- A **Textbook** is used in one or more **Courses**; a course can use any number of textbooks — many-to-many.
- A **Listing** is paid by at most one **Payment** (none until a buyer purchases it); a payment is for exactly one listing.
- There is **no composition** in this model, on purpose. A listing connects a seller, a buyer, and a textbook rather than being a part of them, and a payment must remain in the history even if a listing is cancelled.

A rule that the diagram cannot show: **a student cannot buy their own listing** (the student on the `buys` association must be different from the student on the `publishes` association, BR-2), and **a listing can be bought only while its status is *Available*** (BR-1).

## ERD

```mermaid
erDiagram
    students ||--o{ listings : publishes
    students |o--o{ listings : buys
    listings }o--|| textbooks : "is for"
    textbooks ||--|{ textbook_courses : "is used in"
    courses ||--o{ textbook_courses : uses
    listings ||--o| payments : "is paid by"
    students {
        integer id PK
        text name
        text email UK
    }
    textbooks {
        integer id PK
        text title
        text author
        text isbn UK
    }
    courses {
        integer id PK
        text code UK
        text name
    }
    textbook_courses {
        integer textbook_id PK, FK
        integer course_id PK, FK
    }
    listings {
        integer id PK
        integer seller_id FK
        integer buyer_id FK
        integer textbook_id FK
        text condition
        real price
        text created_at
        text status
    }
    payments {
        integer id PK
        integer listing_id FK, UK
        real amount
        text paid_at
        boolean refunded
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `Student` (and `Textbook`, `Course`, `Listing`, `Payment`) | tables `students`, `textbooks`, `courses`, `listings`, `payments` | a class becomes a table; its name is plural and lower-case |
| — (domain classes show no identifier) | `id PK` in every entity table | each table needs a primary key so other tables can reference a row |
| `Listing.createdAt`, `Payment.paidAt` | `listings.created_at`, `payments.paid_at` | an attribute becomes a column; names change from camelCase to snake_case |
| `Student.email`, `Textbook.isbn`, `Course.code` | `UK` | a value that must not repeat becomes a unique key |
| `Student "1" -- "0..*" Listing : publishes` | `listings.seller_id` FK | one-to-many: the foreign key is placed on the "many" side |
| `Student "0..1" -- "0..*" Listing : buys` | `listings.buyer_id` FK (nullable) | optional one-to-many: nullable foreign key on the "many" side (`NULL` until bought) |
| `Listing "0..*" -- "1" Textbook : is for` | `listings.textbook_id` FK | one-to-many: foreign key on the "many" side |
| `Textbook "0..*" -- "1..*" Course : is used in` | table `textbook_courses (textbook_id, course_id)` | many-to-many: a join table with a two-column primary key |
| `Listing "1" -- "0..1" Payment : is paid by` | `payments.listing_id` FK, UK | one-to-zero-or-one: a unique foreign key on the optional side ensures at most one payment per listing |
| `status : ListingStatus` | `listings.status` | an enumeration becomes a text column with a fixed set of allowed values |

**Rules that the keys cannot enforce — and where they will be enforced:**

- *A student cannot buy their own listing* (BR-2): enforced by a `CHECK (buyer_id IS NULL OR buyer_id != seller_id)` constraint in the database schema and checked in the application code before requesting payment.
- *A listing can be purchased only while its status is Available* (BR-1): enforced in the application code (state machine transition check) inside the purchase transaction.
- *A textbook is used in at least one course* (`1..*`): foreign keys cannot require "at least one" child row; enforced in the application code that creates a textbook and its `textbook_courses` links in the same transaction.
- *A listing price and payment amount must be positive*: keys cannot enforce numeric ranges; enforced by `CHECK (price > 0)` and `CHECK (amount > 0)` constraints in the database schema.

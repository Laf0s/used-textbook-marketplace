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
    first_classes ||--o{ second_classes : verb
    first_classes {
        integer id PK
        text attribute_one
        text attribute_two
    }
    second_classes {
        integer id PK
        integer first_class_id FK
        text attribute_one
        text status
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `FirstClass` | table `first_classes` | a class becomes a table; its name is plural and lower-case |
| `FirstClass "1" -- "0..*" SecondClass` | `second_classes.first_class_id` FK | one-to-many: the foreign key is on the "many" side |
| _TODO_ | | |
| _TODO_ | | |

**A rule the ERD cannot express — and where it will be enforced:**

- _TODO_

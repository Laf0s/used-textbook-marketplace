# Lab 3 — Behavior

## Sequence diagram: UC2 Buy Textbook

```mermaid
sequenceDiagram
    actor Buyer
    participant Web as Web App
    participant API
    participant DB as Database
    participant Payment as Payment Provider

    Note over Buyer,Web: the list of available listings is on the screen (steps 1–2)
    Buyer->>Web: buy(listing, paymentDetails)
    Web->>API: POST /listings/{id}/buy
    API->>DB: read listing by id
    DB-->>API: listing row
    alt listing is not Available (4a)
        API-->>Web: 409 Conflict, listing is no longer available
        Web-->>Buyer: shows unavailability message
    else buyer is the seller of this listing (4b)
        API-->>Web: 403 Forbidden, cannot buy own listing
        Web-->>Buyer: shows refusal message
    else listing is Available and buyer != seller
        API->>Payment: charge(amount, paymentDetails)
        Payment-->>API: payment result
        alt payment declined or provider unavailable (5a)
            API-->>Web: 502 Bad Gateway, payment failed
            Web-->>Buyer: shows payment failure message
        else payment approved
            API->>DB: insert payment and update listing (Reserved, buyer_id)
            DB-->>API: saved
            API-->>Web: 201 Created, reservation and receipt
            Web-->>Buyer: shows confirmed reservation and receipt
        end
    end
```

How it follows the use case ([UC2](../1-requirements/README.md#use-case-specification-uc2-buy-textbook)):

| Use case | In the diagram |
|---|---|
| steps 1–2: buyer selects a listing, system shows details | not drawn: the note at the top says where the diagram starts. The list is loaded with `GET /listings` (UC1 Browse Listings) |
| steps 3–4: buyer confirms purchase, system checks status and seller | `buy`, `POST /listings/{id}/buy`, the read from `Database` |
| extension 4a: listing is no longer Available | first branch of outer `alt`: `409 Conflict` |
| extension 4b: buyer is the seller of this listing | second branch of outer `alt`: `403 Forbidden` |
| step 5: system requests payment from Payment Provider | `charge(amount, paymentDetails)` and `payment result` in the third branch |
| extension 5a: Payment Provider declines or does not respond | first branch of inner `alt`: `502 Bad Gateway`, nothing written to `Database` |
| steps 6–7: record payment, mark listing Reserved, show receipt | second branch of inner `alt`: insert payment + update listing, `201 Created` |

**Web App**, **API**, and **Database** are the containers of the [C4 model](../4-architecture/README.md); **Buyer** is one of its persons, and **Payment Provider** is its external system.

## State machine: SecondClass

<!-- Replace SecondClass with the name of YOUR entity with a life cycle. -->

```mermaid
stateDiagram-v2
    direction LR
    [*] --> StateOne : create
    StateOne --> StateTwo : eventOne [guard] / effect
    StateOne --> StateFour : eventTwo
    StateTwo --> StateThree : eventThree
    StateThree --> [*]
    StateFour --> [*]
```

The states are the values of the enumeration in the [class diagram](../2-structure/README.md).

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an
error, nothing changes), **ignore** (nothing changes, no error) or **n/a** (the event cannot occur in this state).
No cell stays empty.

| State \ Event | eventOne | eventTwo | eventThree |
|---|---|---|---|
| **StateOne** | → StateTwo, if the guard holds; else reject | → StateFour | _TODO_ |
| **StateTwo** | _TODO_ | _TODO_ | → StateThree |
| **StateThree** | _TODO_ | _TODO_ | _TODO_ |
| **StateFour** | _TODO_ | _TODO_ | _TODO_ |

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | _TODO: State × event_ | _TODO: what you had not thought about_ | _TODO: what you decided, and what you changed in the diagram_ |

## Tests that follow from the model (optional now — you automate at least one in Lab 5)

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | _TODO_ | _TODO_ | the main path |
| TC2 | _TODO_ | _TODO_ | a "reject" cell |

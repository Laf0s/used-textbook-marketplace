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

## State machine: Listing

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Available : publish
    Available --> Reserved : buy [buyer != seller and payment approved] / record payment
    Available --> Cancelled : cancel [by seller]
    Available --> Expired : after(30 days)
    Reserved --> Sold : confirmHandover [by buyer]
    Reserved --> Cancelled : cancel [by buyer] / refund payment
    Sold --> [*]
    Cancelled --> [*]
    Expired --> [*]
```

The states are the values of `ListingStatus` in the [class diagram](../2-structure/README.md).
A transition reads `trigger [guard] / effect`: *buy* succeeds only if the buyer is not the seller (BR-2) and the Payment Provider approves the payment, recording the payment as its effect.

## State-event table

Every state meets every event (excluding `publish`, which creates the listing). A cell says what happens: **→ State** (a transition), **reject** (the user gets an error, nothing changes) or **n/a** (the event cannot occur in this state). No cell stays empty.

| State \ Event | `buy` | `confirmHandover` | `cancel` | `after(30 days)` |
|---|---|---|---|---|
| **Available** | → Reserved, if buyer ≠ seller and payment approved; else reject | reject | → Cancelled, if by seller; else reject | → Expired |
| **Reserved** | reject **(F2)** | → Sold, if by buyer; else reject | → Cancelled, if by buyer (refund payment) **(F1)**; else reject | n/a |
| **Sold** | reject | reject | reject | n/a |
| **Cancelled** | reject | reject | reject | n/a |
| **Expired** | reject | reject | reject | n/a |

*n/a:* the 30-day expiry timer runs only while the listing is *Available* (BR-3).

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | Reserved × cancel | The first draft only allowed `cancel` from *Available* (seller removing an unsold listing). Filling the table revealed that a buyer may need to cancel a *Reserved* purchase before handover (UC4, BR-4), otherwise the payment would be stuck. | Allowed. Added transition **Reserved → Cancelled : cancel [by buyer] / refund payment**. |
| **F2** | Reserved × buy | Two buyers can view the same *Available* listing at the same time and submit `buy` seconds apart; the second `buy` arrives when the listing is already *Reserved*. | **Reject**, with `409 Conflict` ("listing is no longer available"). The code must check the current status inside a database transaction at purchase time, not trust what the buyer saw earlier. |

## Tests that follow from the model

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | `publish`, `buy` (valid buyer, approved payment), `confirmHandover` | `Sold` | the main path |
| TC2 | `publish`, `buy` (buyer == seller) | `buy` is rejected; listing stays `Available` | the guard (BR-2) |
| TC3 | `publish`, `buy`, `cancel` (by buyer) | `Cancelled`; payment marked refunded | F1 (BR-4) |
| TC4 | `publish`, `buy` (buyer A), `buy` (buyer B) | second `buy` is rejected; listing stays `Reserved` for buyer A | F2 (BR-1) |
| TC5 | `publish`, 30 days pass | `Expired` | the time event (BR-3) |

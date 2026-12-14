# Lab 1 — Requirements

## Use case diagram

![Use case diagram of Used Textbook Marketplace](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Buyer** | primary, a person | find a used textbook, pay to reserve it, and confirm handover (or cancel before handover) |
| **Seller** | primary, a person | publish listings for used textbooks and cancel listings that are no longer for sale |
| **Payment Provider** | supporting, an external system | the system uses it to charge payments and process refunds |

## Use case specification: UC2 Buy Textbook

| Field | Content |
|---|---|
| **Primary actor** | Buyer |
| **Level** | user goal |
| **Precondition** | The buyer is signed in. |
| **Success guarantee** | A payment is recorded for the listing, the listing status is set to *Reserved* for this buyer, and the listing is no longer available to other buyers. |

**Main success scenario**

1. Buyer selects a listing from the list of available listings.
2. System shows the textbook's title, course, condition, price, and seller.
3. Buyer confirms the purchase and provides payment details.
4. System checks that the listing is still *Available* and that the buyer is not the seller of the listing.
5. System requests payment of the listing price from the Payment Provider.
6. System records the payment and changes the listing status to *Reserved* for this buyer.
7. System shows the buyer the confirmed reservation and payment receipt.

**Extensions**

- **4a.** The listing is no longer *Available* (another buyer bought it or the seller cancelled it):
  System refuses the purchase and informs the buyer that the listing is no longer available. The use case continues at step 1.
- **4b.** The buyer is the seller of this listing:
  System refuses the purchase because a seller cannot buy their own listing. The use case ends.
- **5a.** The Payment Provider declines the payment or does not respond:
  System does not record a payment, keeps the listing *Available*, and informs the buyer that the payment failed. The use case ends.

**Terms used above.** *Available listing* — a listing with the status *Available* that has not been reserved, sold, cancelled, or expired. *Reserved listing* — a paid listing held for one buyer until the textbook is handed over in person.

---
name: bugbounty-payments
description: >
  Payment testing for authorized targets. Use for price tampering, currency, rounding, payment callbacks, coupons, gift cards, points, and refunds.
---

# Bug bounty: payments and coupons

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Before you start

- Read the program's rules on payments. Ask before testing anything that moves real money or goods. `(general knowledge)`
- Use your own accounts, the cheapest item and the smallest amounts. Prove a gain once, then cancel, refund and report it. `(general knowledge)`
- Draw the flow from basket to order record. At each step, note who sets the amount, currency and order ID. `(general knowledge)`

## Order and basket timing

- **Add items while paying.** Open the payment page for a cheap basket. In a second tab with the same session, add another item, then pay on the first page. Check which items the receipt marks as paid. No race is needed, because the provider holds the old total. (NCC Financial p.5)
- **Change what sets the cost.** Do the same with quantity, delivery method and address. (NCC Financial p.5) Address can also change tax and import fees, and editing the profile address after ordering may update the order. (NCC Financial p.7)
- **Edit after completion.** Replay the earlier "update order" requests against a paid order, quote or policy. One insurer let a paid certificate be changed to a more expensive vehicle and a later end date. (NCC Financial p.6)
- **Parallel spending.** Race transfers, purchases, single-use codes and point transfers. (NCC Financial pp.4-5, 18) Note whether a negative balance is reset to zero, since that turns an overdraft into a gain. (NCC Financial p.5)

## Tampering with the request

- **Price that is ignored, until it is not.** A server may ignore the client's price for normal items and use it for others. In one shop, sale items in the basket switched on the client's price, negative values included. Retest with discounted items. (NCC Financial p.6)
- **Prices with tolerance.** Submit the real price plus or minus 0.01 while changing the currency, country, device type or referral parameter. If it is accepted, find how far the margin goes. (NCC Financial pp.15-16)
- **Currency.** Keep the number and change the code sent to the provider, such as GBP to INR. The bug is a shop that checks "20 paid" but not "20 of what". (NCC Financial pp.6-7)
- **Negative transfer.** Between two of your own accounts, send a small negative amount. If it is accepted, the money moves the other way and the sender is credited. (BB from Scratch p.41)
- **Fractional quantity.** If zero and negative values are removed, try `0.01`, `0.51` or `0.996`. (NCC Financial p.7)
- **Extras.** Add gift wrap or timed delivery at a late step and see whether it is charged. (NCC Financial p.7)
- **Repeat or remove a parameter.** Send `amount=2&amount=3`: the shop and the payment gateway may read different copies. This also applies to XML tags and JSON keys. Then try an empty value, no `=` sign, and no parameter at all. (NCC Financial p.8)
- **Extra fields.** Add order properties the form does not show, such as due date, status or delivery address. (NCC Financial p.8)
- **Skip strong authentication.** Look for a parameter that turns 3-D Secure on or off. (NCC Financial p.9)
- **Break a neighbour's validation.** Put text in one numeric field and a decimal in another. If both are checked in one block that swallows errors, the first failure skips the second check. (NCC Financial p.9)

## Payment callbacks

- **Amount on return.** If the result comes back through the browser, change the amount before paying and restore it in the return URL. (NCC Financial p.6)
- **Replay a success.** Capture one genuine success callback, start a second order and send the callback with the new ID. One site signed every field except the transaction ID. (NCC Financial p.9)
- **Swap encrypted values.** A price field that is encrypted on its own can be copied from a cheap item to an expensive one. (NCC Financial p.10)
- **Signature without delimiters.** If the signed text joins fields with nothing between them, digits can move from one field to the next with the same signature: reference `X` with amount `89` signs the same as reference `X8` with amount `9`. (NCC Financial p.18)
- **Weak signing.** Short secrets can be guessed offline, and a hash of `secret + data` may allow length extension. (NCC Financial p.18) HMAC is not open to length extension. `(general knowledge)`
- **Decryption helper.** If the same encryption is used across the site, another page may show the decrypted value, or encrypt text of your choice. (NCC Financial p.18)
- **Client-side trust.** Apps may unlock paid content from an unsigned server response. (NCC Financial pp.7-8) It is a server bug only if the server then provides the paid service. `(general knowledge)`

## Numbers

Try these in price, quantity, amount, ID and code fields, one at a time.

| Value | Why | Source |
|---|---|---|
| `-1`, `-100` | May reverse the direction of a transfer or refund; `-1` can also be a special internal value | NCC Financial p.12 |
| Just above and below each limit | Range checks are often off by one | NCC Financial p.12 |
| `2147483647`, then one more | A 32-bit integer may wrap to a negative number | NCC Financial p.12 |
| `0`, `0.00`, `-0.00`, `1e-50` | Pass a "not zero" check but charge nothing | NCC Financial pp.12-13 |
| `9e99`, `1e-1` | Large or fractional values that fit a length limit or avoid the dot | NCC Financial p.13 |
| `NaN`, `Infinity` | Accepted by some Java and .NET parsers | NCC Financial pp.13-14 |
| `1234`, `1234.00`, `01234` | One ID in several spellings; may pass a "one per order" check | NCC Financial p.12 |
| `(10)`, `10-`, `$10`, `1,,2` | Regional formats that two components may read differently | NCC Financial pp.13-14 |

`NaN` is useful because every comparison with it is false, so `if (amount > limit)` does not reject it. JSON has no `NaN`, so send it as a string. `(general knowledge)`

Do not send extreme values where they could corrupt shared totals or stock. `(general knowledge)`

- **Cancelled, then approved.** Start a payment, cancel it, then send its ID to the approve step. In one wallet, the money was still added. (WHA pp.348-350)
- **Send to yourself.** Use one account as both sender and receiver. One bank credited the amount without a matching debit. (WHA p.350)
- **Negative top-up.** `topup=-50` took money from the other user's wallet. Test only between your own two accounts. (WHA pp.352-353)
- **Limits set in the app.** Send a card limit or loan amount above the offered maximum. A later redesign may have removed the server's check. (WHA pp.353-354, 356-357)

## Rounding and currency

- **Two precisions.** Deposit `10.0049`. If the shop credits that amount but the bank charges `10.00`, the difference is a gain. Compare every place that stores or shows the amount. (NCC Financial p.11)
- **Convert there and back.** Convert a tiny amount to another currency and back. When each step rounds to two decimals, some amounts return more than you started with. Fees or a buy/sell spread usually remove the gain. (NCC Financial pp.10-11)
- **Buy in one currency, refund in another.** Also change the account's currency after a deposit. (NCC Financial p.11)
- **Different rates per method.** Deposit by one method and withdraw by another. Slow or inconsistent rates can leave a profit. (NCC Financial pp.19-20)
- Show one cycle and calculate the rest. Repeating it hundreds of times adds no proof and is real theft. `(general knowledge)`

## Coupons, offers and points

- **Treat points and gift cards as money.** Repeat the negative, rounding and race tests on them. (NCC Financial p.16)
- **Guessable codes.** Compare codes issued to your own accounts for a pattern. (NCC Financial p.16) Do not guess live codes, which belong to customers. `(general knowledge)`
- **Stacking.** Combine offers meant to be exclusive, such as buy-one-get-one with three-for-two. (NCC Financial p.16)
- **Qualify, then remove.** Add items to reach a discount, apply it, then take them out. Also use one full-price item to unlock a basket-wide code, then remove that item. (NCC Financial pp.16-17)
- **Wrong scope.** Try expired codes, another user's code, a new-customer code on a renewal, and a sister brand's code. (NCC Financial p.16)
- **Which item is free?** In three-for-two, vary the order and mix of prices. The discount may fall on the last item, not the cheapest. Try four items, and check whether a free gift counts as one of the three. (NCC Financial p.17)
- **Self-funding loops.** Buy gift cards with a discount or with other gift cards, or earn points on a purchase paid with points. (NCC Financial p.16)
- **Refund after spending.** Earn points, spend them, then refund the purchase. Check that points and free items are taken back. (NCC Financial p.17)
- **Point transfer.** Look for it in account closure and lost-card replacement as well as the menu; it can pool sign-up bonuses. (NCC Financial p.18)
- **Stock state.** An out-of-stock item may be reduced or free in an offer yet still be shipped. (NCC Financial p.17) Do not create a shortage by ordering and cancelling; that harms real buyers. `(general knowledge)`

## Test modes and hidden APIs

- **Payment type switch.** Change a numeric payment type. One value may route the live order to the test gateway. (NCC Financial p.19)
- **Test data.** See whether provider test cards or leftover test pages work in production. (NCC Financial p.19)
- **Host header.** An internal test hostname in `Host` may select the test configuration. (NCC Financial p.19)
- **Older channels.** Mobile, tablet and point-of-sale APIs may lack the website's checks, including access control on balance changes. (NCC Financial pp.18-19)

## Cards and digital goods

- **Stored card display.** Search checkout responses for the full number of your own test card. The security code must never appear in a response. (NCC Financial p.15)
- **Duplicate-card check.** A message that a card is "already registered" reveals that another account uses it. Prove it with one card across your own two accounts. (NCC Financial p.15) The two-account method is `(general knowledge)`.
- **Direct downloads.** Request a paid file's URL from an account that has not bought it. (NCC Financial p.18)

## Proving impact

- Show the business record, not the cart: the paid order, credited balance or issued licence. `(general knowledge)`
- Give expected and actual amounts, the loss per use, and whether it can be repeated or automated. `(general knowledge)`
- List the order IDs and what you cancelled. `(general knowledge)`

## False positives

- The changed price shows on the page, but the provider charges the right amount or the order is held for review. `(general knowledge)`
- The browser shows "success", but the server waits for the provider's own notification. `(general knowledge)`
- Offers that combine by design, or a published price tolerance. Check the terms and the accepted margin first. (Margin: NCC Financial p.16)
- No reaction to tampering is not a finding by itself. The guide lists missing misuse detection as a test (WSTG pp.371-372), but bounty programs rarely pay for it. `(general knowledge)`

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- NCC Financial = Common Security Issues in Financially-Oriented Web Applications (NCC Group, 2019)
- BB from Scratch = Bug Bounty from Scratch (Santiago Vázquez)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-access-control`, `bugbounty-oauth-saml`, `bugbounty-jwt-sessions`, `bugbounty-account-takeover`, `bugbounty-rate-limits`, `bugbounty-business-logic`, `bugbounty-race-conditions`, `bugbounty-web-cache`

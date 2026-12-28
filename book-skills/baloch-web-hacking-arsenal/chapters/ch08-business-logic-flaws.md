# Chapter 8: Business Logic Flaws

## Core Idea
Scanners miss these. Study each flow, then break its order, its values or its timing (pp.347-364).

## Reference Tables
| Flaw | Test |
|---|---|
| cancelled payment | send its session ID to the approve step (pp.348-350) |
| self transfer | same account as sender and receiver (p.350) |
| top-up | negative amount (pp.352-353) |
| card limits | values over the maximum (pp.353-354) |
| cart cookie | same cart before and after login (pp.354-356) |
| loan | amount above the offered range (pp.356-357) |
| referral | your own number as the friend (pp.357-358) |
| race | votes, invitations, coupons (pp.359-364) |

## Anti-patterns
- **Regex without anchors**: `/\d/` passes any text that holds one digit (p.351).

## Key Takeaways
1. A check lost in a later redesign leaves only the browser's limit (p.357).
2. Duplicate invitations left a user that the admin could not delete (p.362).

## Connects To
- **Ch 7**: parameter tampering.

---
name: bugbounty-business-logic
description: >
  Business logic flaws on authorized targets. Use for skipped steps, workflow abuse, trust in client values, limits, and features used in unintended ways.
---

# Bug bounty: business logic

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Business logic

### What to look for
- **Valid requests used in the wrong way.** Nothing is malformed, so scanners miss these flaws. (Bootcamp p.301, p.304; Playbook 1 p.60)
- **Multi-step flows.** Checkout, signup, verification, approval and refund. Ask what each step assumes the previous one checked. (Hackerish p.83; Bootcamp p.302-303)
- **New features.** A payment option added last week has had the least testing. Read the product's blog and docs. (Bootcamp p.306)
- **New features built on old ones.** A new route may reach the same result without the old checks. One paid page upgrade granted ownership and skipped identity verification. (Zseano p.33, p.65)
- **Written limits and "coming soon" notices.** Test whether the server enforces each one: a loan cap, a winners-only claim page, a disabled plan. (Zseano p.32-34)
- **Client-side rules.** A limit enforced only in the browser may not exist on the server. (Hackerish p.83)
- **Hand-offs between systems.** Note where data passes to a partner, warehouse or payment provider; each side may assume the other checked it. (WSTG pp.357-358)

### How to test
1. Complete the flow normally and record every request. Mark each parameter that sets an amount, type, status or ID. (Bootcamp p.306)
2. Write each rule as a sentence ("one coupon per account", "only paid plans can export"), then craft the request that breaks it. (general knowledge)
3. Change one value at a time and look at the final state (order, invoice, balance), not the immediate reply. (general knowledge)

### Techniques
- **Skip or reorder steps.** Request a later stage directly, repeat a completed one, or go back after approval. (Bootcamp p.302-303) Repeat and go-back cases are (general knowledge).
  - A page or stage number in the request may decide the next step. Change it. (NCC Financial p.9)
- **Return with bad values.** Some apps save input to the session even when validation fails. Pass a step with valid data, replay that step with invalid data, then go on from the later page. (NCC Financial p.5)
- **Reset a "used" flag.** If a hidden field records that a one-time discount was taken, send the unused value again. (WSTG p.359)
- **Repeat a limited function.** Go back to the page after using it, or empty and refill the cart, and see whether the allowance returns. (WSTG p.367)
- **Collect the benefit, then cancel.** Start an order that adds points, cancel or shrink it, and check whether the points stay. (WSTG pp.355, 369-370)
- **Edit after approval.** Content or data checked when created may not be checked when edited. (WSTG pp.369-370)
- **Hold a quote.** Start a purchase at today's price and complete it after the price changes. See how long the old price is honoured. (WSTG p.365) Do not hold seats or stock on a live site, which blocks real buyers. (general knowledge)
- **Hidden debug options.** Look for test or debug parameters and see whether they change behaviour. (WSTG pp.359-360)
- **Timing as a hint.** A step that takes longer for one outcome can reveal the result in advance. (WSTG p.364)
- **Change two values together.** A tampered price may be rejected alone but accepted when a second field triggers another code path. Hold the bad value fixed and vary the others one by one. (NCC Financial p.9)
- **Contradictory parameters.** Send fields from two paths together. If `saved_card=1` means "already verified", add it to an order with a new, unverified card number. (Bootcamp p.303-304)
- **Edit the amount.** Lower a price or total sent by the client. (Bootcamp p.306-307) Also try the currency, decimals and rounding. (general knowledge)
- **Switch the payment type.** Claim a gift card or another method you do not have. (Bootcamp p.307)
- **Sandbox cards in production.** Published test card numbers may pass as valid payment. Changing the account country can expose other payment methods with weaker checks. (Zseano p.52, p.65) Get the program's agreement first, since this can look like fraud. (general knowledge)
- **Negative quantities.** Offset one item with another: with items at $40 and $70, quantities `4` and `-2` total $20. The combined total stays positive, which passes a simple "total > 0" check. (Tips img.15)
- **Unlock paid features in the page.** Remove `disabled` from a control, then submit. It is a bug only if the server performs the paid action. (Tips img.30)
- **Unreleased features.** Look in scripts for flags, change `false` to `true` in the response, and see whether the server accepts the action. (Zseano p.51, p.62)
- **Tampered payment result.** Change the payment response in transit. (Tips img.61) Also replay a success callback; the server should verify its signature, amount and order ID. (general knowledge)
- **Coupons and credits.** Reuse a code, stack codes, apply one after the total is fixed, or refund an order bought with credit. (general knowledge)

Use the program's test cards or the cheapest item. Cancel orders, and tell the program about anything that ships. (general knowledge)

### Paid report patterns

- **Same feature, other client.** Twitter's website asked for an extra check from a new IP address; the mobile app did not. $560. Compare web, mobile, old API versions and partner apps for every security step. (Real-World pp.338-340; old versions `(general knowledge)`)
- **New feature meets old feature.** Reports you closed yourself scored 0, and the new average counted them, so a bad score could be raised. H1 106305, $500. For each launch, list the older actions that feed it. (Real-World pp.340-341)
- **Framework default.** Rails once accepted every parameter, and GitHub had left it that way. Learn the default of the stack, then test whether the team changed it. (Real-World pp.335-336)

### Values you are not meant to change

- **Encrypted price or token.** You need not break it. Copy the value from a cheaper item into the request for a dearer one. (WAHH2 pp.160, 190)
- **Find an encoder or decoder.** Another page may encrypt your text, or show a decrypted value in an error. (WAHH2 pp.145, 160)
- **Disabled fields.** The browser does not send them, so they never show in proxy history. Search responses for `disabled`, then send the field yourself. (WAHH2 pp.167-169)
- **One bad field at a time.** With several bad values, the server stops at the first and the rest go untested. (WAHH2 p.167)
- **Counters kept by the client.** A failed-attempt count or a discount in a cookie can be edited or dropped. (WAHH2 pp.157, 199)
- **Referer as proof of the previous step.** Set it to the page that the server expects. (WAHH2 p.158)
- **Script that signs or scrambles input.** Do not reverse it fully. Set a breakpoint after validation and before encoding, change the value there, and let the page do the rest. (Same idea with an applet: WAHH2 pp.179, 183-186; breakpoint method `(general knowledge)`)
- **Editing a cached script.** If the proxy shows `304`, remove `If-None-Match` and `If-Modified-Since` to get the full file. (WAHH2 pp.164-165)
- **Not a finding by itself:** validation in the browser is normal. Report only what the server then accepts. (WAHH2 pp.167, 191)

### Logic patterns from real applications

- **Leave a parameter out.** Remove the name as well as the value, one at a time, then finish the whole flow. One app took a missing `existingPassword` to mean "an administrator is asking" and changed anyone's password. (WAHH2 pp.445-446)
- **Send a field at the wrong step.** If every step saves whatever it receives, a value from step 1 sent again in step 6 may skip its check. In an insurance app this set the price. (WAHH2 pp.448-449)
- **Send another role's field.** Record what the reviewer or admin submits, then add those names to your own request. The same app let applicants approve themselves. (WAHH2 p.449)
- **Mix two features in one session.** While logged in, start registration, recovery or a quote for your second account, then return to the main pages. A shared session object may now hold the other person. (WAHH2 pp.450-452)
- **Negative amounts and approval limits.** `-20000` is below a 10,000 limit, and sending it from B to A moves money from A to B. (WAHH2 pp.452-453)
- **Discount for a bundle.** Add everything, get the discount, remove the items you do not want. (WAHH2 p.454)
- **Search that counts hidden results.** If you see only the number of matches, add words to the query and watch it go from 1 to 0. This can read a private document piece by piece. (WAHH2 pp.459-460) Use a document from your second account.
- **Shared error page.** If an error redirects to a page of details, open that page from another session. It may show the last error of any user. (WAHH2 pp.460-462) Trigger both errors yourself, and do not keep polling a live site. (general knowledge)
- **Swap encrypted values.** Put the remember-me cookie where the screen-name cookie goes. If the page prints it decrypted, that page reads all your tokens. If you choose the screen name, it also encrypts text for you, which can forge a login. (WAHH2 pp.443-444)
- **Two logins at the same moment** can swap accounts when an ID sits in a shared variable. (WAHH2 pp.462-463) It needs heavy traffic to show, so agree on the test with the program first.

- **Refer yourself.** Put your own number or email in the "friend" field, and see whether the reward is paid, and paid again. (WHA pp.357-358)
- **Cart that survives login.** If the cart cookie stays the same before and after login, someone who knows it can add items to that person's order, such as a gift card sent elsewhere. Use two accounts of your own. (WHA pp.354-356)
- **Check without anchors.** In source, `/\d/` accepts any text with one digit in it. It should be `/^\d+$/`. (WHA p.351)

## Proving impact

- **Logic:** give the rule, the request that breaks it and the resulting record, with the loss per use and whether it repeats. Impact here is not obvious to triagers, so spell it out. (Bootcamp p.307)

## False positives

- The cart shows a changed price but the server recalculates it at payment. (general knowledge)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Hackerish
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- NCC Financial = Common Security Issues in Financially-Oriented Web Applications (NCC Group, 2019)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-access-control`, `bugbounty-oauth-saml`, `bugbounty-jwt-sessions`, `bugbounty-account-takeover`, `bugbounty-rate-limits`, `bugbounty-payments`, `bugbounty-race-conditions`, `bugbounty-web-cache`

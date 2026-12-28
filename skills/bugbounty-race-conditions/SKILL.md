---
name: bugbounty-race-conditions
description: >
  Race condition testing for authorized targets. Use for limit overruns, double spending, single-use codes, parallel requests, and single-packet attacks.
---

# Bug bounty: race conditions

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Race conditions

### What to look for
- **Check, act, record.** The server checks a condition, performs the action, then records it. Requests that arrive between the check and the record all pass. (Bootcamp p.233-235)
- **Usual places:** transfers, withdrawals, gift cards, votes, likes, scores and payments. (Bootcamp p.235-236; NCC Financial pp.4-5)
- **Less obvious places:** invite or seat limits, coupon redemption, one-time codes and trial activation. (general knowledge)
- **API copies of the feature.** An API route may race even when the web form does not. (Bootcamp p.392)

### How to test
1. **Choose an action that should succeed exactly once.** With a balance of 3,000, race transfers of 3,000. An amount that always fails, or one you could repeat anyway, proves nothing. (Bootcamp p.237)
2. **Send copies in parallel.** The simplest form is `curl ... & curl ... & curl ...`. (Bootcamp p.236-237)
   - Note: separate connections add network jitter. Better: one HTTP/2 connection that releases the final bytes of 10-30 requests together (the "single-packet attack" in Turbo Intruder, or a parallel tab group in Repeater). For HTTP/1.1, hold back the last byte of each request.
3. **Compare the final state with the limit.** Read the balance or count from the destination account. (Bootcamp p.237)
4. **Reset and retry.** Timing varies, so one failed run means little. (Bootcamp p.237-238) Keep batches small; more volume is not more proof, and it risks disrupting the service. (general knowledge)
5. **If nothing lands, check for locking.** Some frameworks run requests from one session in sequence. Use two sessions on the same object. (NCC Financial p.4; the locking point is (general knowledge))

Test between two accounts you own and reverse any gain. (general knowledge)

- **Look at what is left behind.** Parallel invitations for one email made several entries, and the admin could not delete the user. (WHA p.362) A coupon applied in parallel pushed a total below zero. (WHA pp.363-364)

### Email change against email confirmation
- **Idea.** Two different requests race: one confirms address A while the other changes the account to address B. If the server does not lock the record, B ends up marked as verified. (Web: Shopify race report)
- **Test.** Set the account to your address A and keep the confirmation link unopened. Submit the change to B, then open the link while the change is still processing. The change took about 1.1-2.5 seconds in the report, so the delay needed tuning over several tries. (Web: Shopify race report) Use your own second mailbox as B. (general knowledge)
- **Impact depends on what trusts the verified address.** In Shopify's Partners Dashboard, a matching staff email was converted automatically to a collaborator account, giving store access with no merchant action. The fix locked the record and required store approval. (Web: Shopify race report)
- **Other targets:** phone numbers, invitations and domain verification. (general knowledge)
- Note: do not confuse this with report 270981, a $20,000 Shopify bug from the same feature. That was a logic error: two partner accounts sharing one business email let a pending collaborator request approve itself. It was not a race. (Web: Shopify collaborator report)

## Proving impact

- **Race:** give setup, command, expected and actual totals, and say that several tries may be needed. (Bootcamp p.237-238) Add your success rate, such as 4 of 10 runs. (general knowledge)

### Paid report patterns

- **Single-use invite.** Two accounts opened the same link and accepted together; the second try worked. Two browser windows side by side were enough. H1 119354. (Real-World pp.291-294)
- **Count limit.** Three invites allowed, seven sent. Keybase, $350, H1 115007. (Real-World pp.294-295)
- **Background job.** The check runs when the job is queued, the action later. Change the condition in between: a payout address switched after the total was computed was paid twice. HackerOne, $1,000. (Real-World pp.296-298)
  Clues: "processing" states, a receipt before the money moves, payouts in batches. `(general knowledge)`
- **Email change against confirmation.** Hold two requests: change the address to one you do not own, and confirm your own link. Send them together. The unowned address became verified, and that gave store access. Shopify, $15,250, H1 300305. (Real-World pp.298-300)
- **Read the last fix.** That bug came from studying an earlier $20,000 report on the same feature. (Real-World pp.299-301)

Repeat a failed race several times before you drop it. (Real-World p.301) Money tests need your own accounts, small amounts and a policy that allows them. `(general knowledge)`

## False positives

- Several "success" replies to a race, with only one effect recorded. (general knowledge)

## Chains

- Race on a code or invite check → access control bypass. (Bootcamp p.235; Decoded p.54)

## Research sources

- Shopify race report: "Ability to bypass partner email confirmation to take over any store given an employee email", HackerOne report 300305, disclosed 2018. https://hackerone.com/reports/300305
- Shopify collaborator report: "Shopify admin authentication bypass using partners.shopify.com", HackerOne report 270981, disclosed 2017. https://hackerone.com/reports/270981

Products named are examples, not targets. Fix status is as each article gave it.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Decoded (Curtis)
- NCC Financial = Common Security Issues in Financially-Oriented Web Applications (NCC Group, 2019)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-access-control`, `bugbounty-oauth-saml`, `bugbounty-jwt-sessions`, `bugbounty-account-takeover`, `bugbounty-rate-limits`, `bugbounty-business-logic`, `bugbounty-payments`, `bugbounty-web-cache`

---
name: bugbounty-rate-limits
description: >
  Missing or weak rate limits on authorized targets. Use for rate limit bypasses, CAPTCHA flaws, and showing impact from unlimited attempts.
---

# Bug bounty: rate limits and CAPTCHA

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Rate limits and CAPTCHA

### Where a missing limit matters
Login, one-time codes and reset codes; endpoints without access control; and endpoints that return bulk sensitive data. On its own, a missing limit is low severity. (Bootcamp p.391-392)

### How to test
- Get permission and follow the program's limits. The book suggests 100-200 quick requests; start well below that and stop at the first block. Test logged out and at each role, since limits can differ. (Bootcamp p.392)
- For codes, use your own account: send wrong codes up to a modest count, then the right one. If it still works, there is no effective lockout. (general knowledge)
- Calculate feasibility in the report from code length, lifetime and observed rate, rather than running the whole search. (general knowledge)

### Bypasses
- **Spoofed client IP.** Vary `X-Forwarded-For`, `X-Originating-IP`, `X-Remote-IP` or `X-Remote-Addr`. (Tips img.34) If a new value resets the counter, the limit trusts a client header. The fuller header list is in `bugbounty-access-control`.
- **CAPTCHA.** Remove the parameter, replay a used token, change POST to GET or PUT, or send the JSON body as form data. (Tips img.34)
  - Submit a wrong answer on purpose, clear cookies if it appears only after failures, skip to the step after it, and try the mobile API. Look for the answer in the image name, alt text or a hidden field. (WSTG p.149)
- **Counter keys.** Change the case of the username, add a trailing space, or use an alternate route to the same action. (general knowledge)

Note: rotating real IP addresses to get around a block shows little and often breaks program rules.

### CAPTCHA mistakes to look for

- **The answer is on the page:** in the image address, a hidden field or a comment. (WAHH2 p.646)
- **One solved answer works again** in later requests. (WAHH2 p.647)
- **The check runs only if the field is there.** Leave out the whole parameter. (WAHH2 p.647)

- **Easy CAPTCHA images.** Save a few from your own session and run `tesseract -l eng captcha.png out`. If plain OCR reads most of them, the control does not stop a script. A small sample is enough proof. (WHA pp.303-305)
- **Path variants.** Try the same endpoint with other letter case, or with `%00`, `%01` or `%0A` at the end. (WHA pp.300-301) Send the client IP header twice as well; two layers may read different ones. (WHA p.300)

## Proving impact

- **Rate limit:** link it to a result such as code guessing or data exposure. (Bootcamp p.391-392)

## False positives

- SMS or email flooding is often excluded by name. One report was closed as not applicable for that reason. (Hackerish p.26-27)
- A limit may exist above the rate you tested. Say what you sent, not "no limit". (Bootcamp p.392)

## Chains

- No rate limit + guessable ID + missing ownership check → bulk data exposure. (Bootcamp p.392)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Hackerish
- Tips (screenshots, by image number)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-access-control`, `bugbounty-oauth-saml`, `bugbounty-jwt-sessions`, `bugbounty-account-takeover`, `bugbounty-business-logic`, `bugbounty-payments`, `bugbounty-race-conditions`, `bugbounty-web-cache`

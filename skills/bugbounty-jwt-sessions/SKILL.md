---
name: bugbounty-jwt-sessions
description: >
  Token and session testing for authorized targets. Use for JWT signature and claim flaws, session fixation, cookies, logout, and token lifetime.
---

# Bug bounty: JWT and sessions

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What to look for

- **Token inventory.** Record where each token is created, stored and sent, and whether it is a session ID or a JWT. (Hackerish p.82)

## JWT

Decode the header and payload first. They are encoded, not encrypted, so look for sensitive data as well as identity claims. (Bootcamp p.67, p.69; Playbook 2 p.151-152)

- **Signature not checked.** Change a claim and keep, corrupt or remove the signature. (Bootcamp p.68; Playbook 2 p.153-154)
- **`alg: none`.** Set the algorithm to none and leave the signature empty, keeping the trailing dot. (Bootcamp p.68; Playbook 2 p.154-155) Try case variants such as `None` and `nOnE`. (general knowledge)
- **RS256 → HS256 confusion.** If the server lets the header choose the algorithm, sign with HMAC using the RSA *public* key as the secret. (Bootcamp p.68; Playbook 2 p.156-158) The key bytes must match exactly, including PEM newlines; look in `/.well-known/jwks.json`. (general knowledge)
- **Weak HMAC secret.** Crack one of your own tokens offline with a wordlist; this sends no traffic to the target. (Bootcamp p.68-69; Playbook 2 p.155)
- **Key theft.** File read, XXE or SSRF may expose the signing key. (Bootcamp p.69)
- **Claims and key headers.** Check that `exp`, `aud` and `iss` are enforced, then test `kid`, `jku` and `jwk` handling. (general knowledge)

- **Command for a weak HS256 key:** `hashcat -a 0 -m 16500 token.txt jwt.secrets.list`. The Wallarm `jwt-secrets` list holds common keys. (WHA pp.325-326)

## Sessions

- **Invalidation.** Save a session, then log out, change the password or reset it, and replay the old session. Logout should kill it on the server. (Bootcamp p.65-66, p.342) Stateless tokens are the usual offenders. (Tips img.92)
  - With SSO there are at least two sessions. Log out of the app and see whether the portal signs you straight back in; then log out of the portal and test the app. (WSTG pp.208-209)
- **Fixation and timeout.** Check that the session ID changes at login and expires when idle. (Decoded p.54)
  - Fixation test: save the cookies from before login, log in as your victim account, restore the saved set and call a page that needs login. Then plant the attacker's pre-login cookies the same way. Cookies named `__Host-` or `__Secure-` can be left out of what an attacker could plant. (WSTG pp.197-198)
  - You also need a way to set the victim's cookie, such as a sibling subdomain. (general knowledge)
  - If the cookie holds a time value, move it forward and see whether the session outlives its limit. (WSTG pp.211-212)
- **Session puzzling.** One session variable may serve two features. Start a password reset for account B, stop before proving ownership, then open pages that need login. If the reset stored B's name in the variable the login check reads, you are in. (WSTG p.213)
- **Token structure.** Collect tokens while changing one factor at a time: account, IP address or time. Decode them, split them on delimiters and find the fixed and the moving parts. Burp Sequencer measures randomness. (WSTG pp.187-190)
- **Cookies sent over HTTP.** Without `Secure`, and without HSTS on the whole domain, someone on the network can trigger an `http://` request and read the cookie. A parent-domain cookie also needs HSTS to cover subdomains. (WSTG p.215) Many programs treat a missing flag alone as informative. (general knowledge)
- **Shared parent-domain cookies.** One XSS or subdomain takeover on any sibling host can receive a cookie set with `Domain=example.com`. Prove it by logging in as yourself and checking that your own cookie arrives. (Bootcamp p.334-335, p.343-344) `HttpOnly` stops scripts, but not a server on the taken-over host. (general knowledge)
- **Basic auth.** The header is only base64 of `user:password`, sent with every request. It matters where TLS is missing. (Playbook 2 p.148-150)

### Planting a cookie

A session or CSRF defence may fail once you can set a cookie in the victim's browser. Ways to do it: (WAHH2 pp.572-573)

1. A preferences feature that copies a name and value into a cookie.
2. A header injection bug. See `bugbounty-http-headers`.
3. XSS on any subdomain or sibling that may set cookies for the parent domain.

Then test fixation, double-submit tokens, and scripts that trust the cookie's value. (WAHH2 p.573)

- **Fixation without login.** Take a guest token, enter personal data as the "victim", then open the confirm page with the same token elsewhere. (WAHH2 pp.574-576)
- **Second login.** Log in while already logged in as another user. If the token stays the same, fixation is possible. (WAHH2 p.575)
- **Invented token.** If the server accepts a token it never issued, the attack needs no preparation and lasts longer. (WAHH2 pp.575-576)
- `__Host-` cookies block planting from a subdomain. `(general knowledge)`

- **Signed framework cookies.** `cookiemonster -cookie "<value>"` tries to identify and decode session cookies from several frameworks and to find a weak or default signing key. Change only your own session to prove it. (Web Cheat Sheet pp.26-27)

## Custom tokens

Large frameworks usually make good session IDs. Look harder at tokens the team made itself: reset links, remember-me, CSRF, order-status and download links. (WAHH2 p.246)

1. **Find the part that counts.** Change one character at a time and see which changes are ignored. Leave those out. (WAHH2 p.248)
2. **Vary one input.** Use accounts named `A`, `AA`, `AAA`, `AAAB` and compare the tokens. Repeating output suggests XOR or simple encoding. (WAHH2 p.248)
3. **Decode, then subtract.** Turn base64 into hex numbers and subtract each from the next. A constant difference means that the next token can be calculated. (WAHH2 pp.250-251)
4. **Sample twice, minutes apart.** A counter that skipped values shows other users' tokens. A second part that jumped with the clock is a timestamp. (WAHH2 pp.251-253)
5. **Read Sequencer results with care.** Random-looking output can still be predictable, such as the hash of a counter. A failed test may still be impractical to exploit. (WAHH2 p.258)
6. **Repeat from another IP address and account.** Your own sequence may not predict anyone else's. (WAHH2 p.259)

Prove it by predicting a token of your own second account. Do not guess live users' tokens. (general knowledge)

### Encrypted tokens you can still change

- **Is it a block cipher?** Make the username longer by one character at a time. A jump of 8 or 16 bytes in the token says yes. (WAHH2 p.268)
- **ECB: move blocks.** Equal input blocks give equal output blocks. Register a name that places a chosen value on a block boundary, then copy that block over the user ID. (WAHH2 pp.260-262)
- **CBC: flip bits.** Changing one block ruins it but edits the next block in a controlled way. Run Intruder's "bit flipper" over your token against a page that shows your name. Look for a run of replies that are still logged in but show another or an unknown user. (WAHH2 pp.263-267)
- **Find a decryptor.** One app encrypted file names with the same key, and its "file not found" error showed the decrypted text. Paste other encrypted values there. (WAHH2 pp.267-268)
- If nothing works, lengthen the username one step at a time and repeat, so that the blocks line up. (WAHH2 p.269)
- Try this on any encrypted parameter, not only sessions. (WAHH2 p.267)
- A MAC or an authenticated mode such as GCM should stop all of these. (general knowledge)

### Where tokens escape

- **Support and log pages** that list active sessions with their tokens. (WAHH2 p.273)
- **Tokens in the URL.** Search for `;jsessionid=` and similar. They reach logs and may reach other sites through `Referer`. (WAHH2 pp.273-274) `Note:` modern browsers send only the origin to other sites by default, so check the page's `Referrer-Policy`.

## Chat mini apps (Telegram, WeChat)

The backend must verify Telegram's `initData` with its HMAC before trusting the user ID in it; test by changing a field on your own account. (MiniApp paper pp.16-17) WeChat mini programs can forge requests to each other where the receiver does not check the sender's `appId`. (MiniApp paper p.2)

## Proving impact

- Log in as your own second account, show its identity page, and stop. (general knowledge)
- State the victim interaction needed and the token lifetime. (general knowledge)

## False positives

- A public `client_id`, or a forged JWT the server rejects. (general knowledge)
- Pages visible with the browser's Back button after logout come from local cache. (Tips img.42) Note: that tip calls it a bug; it is usually low or informative unless the server still honors the session.
- A CSRF token that stays the same for a whole session is an accepted design. (Hackerish p.20-22)

## Chains

- Cached private page → leaked token; see `bugbounty-web-cache`. (Playbook 2 p.194, p.201-202)

## Citations

- MiniApp paper = Comparing WeChat Mini Program and Telegram MiniApp security architectures

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Decoded (Curtis)
- Tips (screenshots, by image number)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF
- Web Cheat Sheet = Web Attacks Cheat Sheet (riramar)

## Related skills

`bugbounty-access-control`, `bugbounty-oauth-saml`, `bugbounty-account-takeover`, `bugbounty-rate-limits`, `bugbounty-business-logic`, `bugbounty-payments`, `bugbounty-race-conditions`, `bugbounty-web-cache`, `bugbounty-session-lifecycle`, `bugbounty-cookie-tossing`

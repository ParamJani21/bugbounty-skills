---
name: bugbounty-account-takeover
description: >
  Account takeover testing for authorized targets. Use for login, lockout, username enumeration, password reset, email change, and MFA, 2FA or OTP bypass.
---

# Bug bounty: login, reset and MFA

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What to look for

- **Every login surface.** Main site, subdomains, mobile API and staging may enforce different rules. (Tips img.14, img.21; Bootcamp p.306)
  - Make a grid of channels (web, mobile, partner site, call centre) against functions (register, log in, log out, change and reset password). Test the cells that exist in only one channel or have weaker checks. (WSTG pp.166-167)

## Login and lockout

- **Login flag in the request.** Look for values such as `authenticated=no` in the URL, form or cookie, and change them. (WSTG p.152)
- **Loose comparison.** In PHP, a boolean `true` loosely equals any non-empty string. Where login data arrives as JSON or a serialized cookie, send `true` in place of the password or token. (Serialized case: WSTG p.155; JSON is (general knowledge))
- **Lockout.** Use an account you can afford to lock, and do it last. Send three wrong passwords and then the right one, then four, then five, and note when it locks and how it unlocks. (WSTG pp.148-149) Do not lock accounts you do not own. (general knowledge)
- **Username enumeration.** Compare login, signup and reset replies for a known and an unknown name: text, length, status, redirect parameters and page title. (WSTG pp.134-136) Compare timing as well, since sending a real reset email takes longer. (WSTG p.136) It is often excluded on its own; see False positives.
- **Generated passwords.** Create several accounts of your own and compare any initial passwords for a pattern. (WSTG pp.146-147)
- **Remember me.** Check that the stored value is a random token with an end date, not encoded credentials. (WSTG p.157)

### Deeper login checks

Use your own accounts. Guess passwords only if the policy allows it.

- **Lockout that still answers.** Lock your account, then send the right and a wrong password. Different replies mean that guessing can go on during the lock. (WAHH2 pp.200-201)
- **Counter tied to the session.** Drop the cookie on every attempt and see whether the count restarts. (WAHH2 pp.200-201)
- **Weak comparison.** Try your own password without its last character, with the case changed, and without symbols. (WAHH2 pp.216-217)
- **Password change as a side door.** It may lack the limits of the login page. Add a `username` parameter, named as on the login form, and see whether it replaces the current user. (WAHH2 p.208)
- **Order of checks.** Send a wrong new-password confirmation. If the reply still says whether the old password is right, it can be guessed without changing anything. (WAHH2 p.208)
- **Same name twice.** Register one username twice with different passwords, then with the same one. "Already exists" only for the same password reveals that password. (WAHH2 pp.217-218)
- **Fail-open login.** For each login parameter: send it empty, leave it out, make it very long, change its type, repeat it. An exception may count as success. (WAHH2 pp.221-222)
- **Remember-me by name or number.** Look for `RememberUser=name` or a short ID, and try your second account's value. (WAHH2 pp.212-213)
- **Impersonation for support staff.** Look for a hidden "log in as" page, or a cookie that names the account in use. (WAHH2 pp.214-215)
- **Activation links.** Register several accounts quickly and compare the links. Use one twice, also after a lockout. (WAHH2 p.220)
- **Password in a redirect.** Check whether login bounces through a URL that carries it. (WAHH2 pp.206-207)

**Several login steps** (WAHH2 pp.223-226)

1. Mark every value that is sent more than once, or that you did not type.
2. Go straight to step 3, skip a step, and change the order.
3. Use user A in one step and user B in the next.
4. Set progress flags yourself, such as `stage2complete=true`.
5. If a secret question changes each time, leave and come back. When a new question appears, an attacker can wait for the one they know. If the question is sent with the answer, choose it.

## Password reset

Request resets only for accounts and mailboxes you own.

- **Second recipient.** Try `email=A&email=B`, a JSON array, and `,`, `%20` or `|` as separators. (Tips img.43, img.75, img.79)
- **Mail header injection.** `email=A%0d%0acc:B`. (Tips img.43, img.75)
- **Poisoned link host.** Change `Host`, or add `X-Forwarded-Host`, and read the link in the email. (Tips img.75, img.79) The token leaks only if the link is opened. (general knowledge)
- **Token in the response.** Read the reset response, and retry the endpoint with `.json`. (Tips img.2, img.75)
- **Token not bound to the user.** Use account A's token with account B's email. Also try removing the token and reusing a spent one. (Tips img.75, img.79)
- **Predictable tokens.** Collect several of your own and look for time, user ID or email in them. (Tips img.79, img.84)
- **Short numeric codes.** Check attempt limits as described in `bugbounty-rate-limits`. (Tips img.79)
- **Hints and challenges.** User-chosen questions and hints are often guessable; different replies reveal valid usernames. (Tips img.84)
  - Check whether the user can pick which question to answer, and whether wrong answers are limited. (WSTG p.163)
- **Old password sent back.** A reset that emails the current password shows it is not hashed. (WSTG p.165)
- **User ID in the reset request.** This is an IDOR; see `bugbounty-access-control`. (Playbook 2 p.176)

- **Decode the token.** Ask for two resets on your own accounts and decode the tokens layer by layer. In one test, base64 held hex, and the hex was the username, so anyone's token could be built. (WHA pp.310-312) Prove it on your second account.

## MFA

- **Skip the step.** After the password, request the post-MFA page directly. (Bootcamp p.302-303)
- **Blank code.** Send an empty value. (Tips img.14; 2FA Notes p.6) Also try `null` and `000000` (2FA Notes p.5), and a missing parameter. (general knowledge)
- **Second step not tied to the first.** Log in as A. If the code page identifies the user by a cookie or field, change it to B and submit. (2FA Notes p.1)
- **Code not tied to the user.** Request a code as A and use it, unspent, in B's login. (2FA Notes p.3)
- **Pass flag kept in the session.** In one browser session start both logins, complete the code for A, then continue B's flow. A single "passed" flag lets B through. (2FA Notes pp.3-4)
- **Reuse and expiry.** Submit a used code again, straight away and a day later. Request several and check whether older ones still work. (2FA Notes p.2)
- **Code leaked.** Read the response that triggers the code, and the scripts it loads. (2FA Notes pp.2-3)
- **Delivery mode switch.** Change fields such as `"mode":"sms"` to `"email"` in the verify request. In a Grammarly report this skipped the check while an earlier device trust was still valid. (2FA Notes p.6)
- **Backup codes.** Test them for the same flaws as normal codes. (2FA Notes p.2) Also see whether another account, or a script on the page, can fetch them. (general knowledge)
- **Remember this device.** Look for a guessable cookie or trust based only on IP address. (2FA Notes pp.4-5)
- **Client-controlled flag.** Compare login requests with MFA on and off. If the body carries something like `"mfa":true`, replay it with the "off" value. (Tips img.50)
- **Other entrances.** Look for a subdomain or API that takes the same credentials without MFA. (Tips img.14)
- **Unlimited attempts.** Stop once you show the limit is missing; see `bugbounty-rate-limits`. (Tips img.14)
  - Check whether requesting the code again resets the attempt counter while sending the same code. Test the limit on codes used inside the account too, not only at login. (2FA Notes p.4)
- **CSRF on disable.** Build the disable request from account A and open it in account B's session. (Tips img.14)
  - Try framing the disable page as well. (2FA Notes p.1) Also check that the password it asks for is really verified: send a valid code with a wrong password. (2FA Notes pp.5-6)
- **MFA lost through recovery.** See whether a password reset or email change turns MFA off (2FA Notes p.3), or a reset logs you in without asking for a code. (2FA Notes p.4) Some products do this on purpose, so read the documentation. (general knowledge)
- **Sessions from before MFA.** Log in on two browsers and enable MFA in one. The other often stays valid. (2FA Notes pp.2, 5) Usually low severity. (general knowledge)
- **MFA on an unverified account.** Sign up with an address you have not confirmed and enable MFA. The real owner may then be unable to recover the account. (2FA Notes p.5) Use your own second mailbox. (general knowledge)
- **Response tampering.** Changing a failure response to success in your proxy counts only if the server then issues a working session. (general knowledge)

- **Password check done by the page.** Enter a wrong password before a security setting, then change `false` to `true` in the response. It is a bug only if the server then saves the change. (WHA pp.321-322)

## Other takeover paths

- **Old password not enforced.** Remove the current-password field from the change request. Alone it was rejected as needing device access; with missing CSRF protection and a leaked user ID it became critical. (Tips img.28)
- **CSRF on set-password.** Social-login users may have no old password to supply, so a missing or empty CSRF token is enough. (Bootcamp p.198-199)
- **CSRF on email change, then reset.** (Playbook 1 p.190) If the app confirms new addresses, check whether the confirmation link works in another user's session. (Tips img.55)
- **Unverified registration.** Staging or signup that skips email verification may grant staff rights based on a company address. (Tips img.21) Note: that write-up used a real employee's address. Ask the program for a test address instead.
  - The same applies to page or company claims: one site let any unverified `@company` address skip identity checks. (Zseano p.67)
- **Email normalization.** Register or log in with `%00` inside your own test address, such as `my%00email@example.com`, and see whether it resolves to the existing account. (Zseano p.42, p.44) Use two accounts you own. (general knowledge)
- **Default or reused credentials.** Check vendor defaults on in-scope panels. (Playbook 2 p.58-59) Many programs ban password guessing and spraying, so read the rules first. (Playbook 1 p.60-61)

## Linking social logins

Check that the app links accounts only when the provider says `email_verified` is true, and stores the provider's `iss` and `sub`, not just the email. (OAuth article p.5)

## Proving impact

- Log in as your own second account, show its identity page, and stop. (general knowledge)
- State the victim interaction needed and the token lifetime. (general knowledge)

### Paid report pattern: second factor bound to the wrong user

GitLab checked the code against the `user[login]` sent with it, not against the user who had passed the password step. (Real-World pp.345-347, H1 128085)

1. Use two accounts of your own, both with 2FA. Log in to A up to the code page.
2. In the code request, add or change the user field to B.
3. Submit B's valid code. If you land in B, the password step was skipped.
4. Then check attempt limits and code lifetime, because they decide how practical the attack is. (Real-World p.347)

## False positives

- Username enumeration that enables account lockout was closed as informative. (Hackerish p.25)

## Chains

- CORS that allows any origin + a custom-header CSRF defense → takeover from a single visit. (Hackerish p.56-58)

## Citations

- OAuth article = "the-oauth" write-up (gitbook_s collection)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- 2FA Notes = 2FA Bypass notes
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-access-control`, `bugbounty-oauth-saml`, `bugbounty-jwt-sessions`, `bugbounty-rate-limits`, `bugbounty-business-logic`, `bugbounty-payments`, `bugbounty-race-conditions`, `bugbounty-web-cache`

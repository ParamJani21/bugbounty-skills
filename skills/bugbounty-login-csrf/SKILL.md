---
name: bugbounty-login-csrf
description: >
  Login CSRF and single sign-on ticket testing for authorized targets. Use for reusable login tickets, unsigned social login state, forced account switching, and session planting.
---

# Bug bounty: login CSRF and login tickets

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What it is

The attacker logs the victim in to the **attacker's** account. The victim then saves searches, addresses, files or cards there. `(general knowledge)`

## Test cases

Use accounts A (attacker) and B (victim). Both must be yours.

### 1. Follow one login step by step
Record every redirect after a login. Mark each one-time value: `ticket`, `token`, `key`, `code`, `state`. These carry the login from one host to the next.

### 2. Is the ticket single-use?
Open the same ticket link twice. Bug candidate if the second one also logs in. (Field)

### 3. Is the ticket tied to a browser?
Create it as A. Open it in a clean browser with no cookies. Bug candidate if that browser is now A. (Field)

### 4. Does it replace an existing login?
Open A's ticket in a browser that is logged in as B. Bug if B becomes A with no question. (Field)

### 5. Does it need a click?
Load the ticket link as an image on another site. Bug, and stronger, if the cookie is set without any click. (Field) Browser rules for third-party cookies decide this, so test the current browser. `(general knowledge)`

### 6. How long does it live?
Try it after 10, 30, 60 and 300 seconds. A short life needs a page that fetches a fresh ticket for each visit. (Field)

### 7. Which sibling sites accept it?
Try the same ticket on the other sites of the company. One ticket may open several. (Field)

### 8. Is `state` signed and tied to the browser?
Decode it (base64, then JSON). Change one field, such as the return address or client. (Field)
- Accepted after the change: unsigned.
- Accepted in another browser: not tied to the user.
- Return address inside `state`: test it for an open redirect as well. The server may print an error while the page script still redirects.

### 9. Is the social login key reusable?
Finish the provider step as A and keep the last link. Open it in a clean browser. Bug candidate if it logs in as A. (Field)

## Proving impact

- Show one thing that the victim would save into the wrong account.
- Chain: a stored XSS that only you can see becomes useful once the victim is in your account. `(general knowledge)`
- Say clearly that this does not give access to the victim's own account.

## False positives

- The same browser was used for both steps, so an old cookie did the work. Always use a clean profile.
- The page greets you as A from local storage, but the server knows nobody. Reload an account page to check.

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-csrf`, `bugbounty-oauth-saml`, `bugbounty-jwt-sessions`, `bugbounty-session-lifecycle`, `bugbounty-cookie-tossing`

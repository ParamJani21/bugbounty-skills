---
name: bugbounty-oauth-code-leak
description: >
  Stealing OAuth codes from the page address on authorized targets. Use for return_url prefix checks, dot-dot paths, codes in the fragment, and landing pages that leak location.href.
---

# Bug bounty: leaking OAuth codes from the landing page

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## The idea

You need two weaknesses that look minor alone: (Dirty Dancing pp.6, 11)

1. A valid code can be sent to a page other than the real callback.
2. Something on that page tells another window its address.

## Test cases

### 1. How is the return address compared?
Start from an accepted address and change one thing at a time:

| Change | Tells you |
|---|---|
| Add `/x` or `?x=1` at the end | Only the start is compared |
| Add `/../other` | Dot segments pass the check, and the browser then removes them (Field) |
| Add `#` at the end | The code may be added after `#` (Field) |
| `%2e%2e%2f`, `@`, `\\` | The check and the browser read it differently |

Read how the page adds the code. Script such as `url + (url.includes("?") ? "&" : "?") + "code="` puts the code after a `#` that you supplied. (Field)

### 2. Which pages can you reach?
List every path on the accepted host. Best targets, in order:
- a redirect to another site
- a redirect to a page that loads third-party or analytics scripts
- a page that shows an error and stays open

### 3. Does the code survive a redirect?
A browser keeps the part after `#` through a `Location` redirect, unless the new address has its own `#`. So a code in the fragment can travel to a second host, although the server never sees it. (Field)

### 4. Does the landing page give away its address?
Look for a `message` listener that replies with `location.href` and does not check `event.origin`. Search **shared scripts from other hosts** too: analytics, consent, chat and share widgets. (Dirty Dancing p.11; Field)

```js
// Your page. TYPE is the message name you found in the script.
const w = window.open(LOGIN_URL);
setInterval(() => w.postMessage({ type: "TYPE" }, "*"), 50);
addEventListener("message", e => console.log(e.origin, e.data));
```

- `X-Frame-Options` stops frames, not popups.
- `Cross-Origin-Opener-Policy: same-origin` cuts the link to the popup. Check for it first.
- Test each landing page. The same script may answer on one and not on an error page. (Field)

Other leaks to check: `Referer`, scripts that copy the address to a server, and links that keep the query. `(general knowledge)`

### 5. What does the user have to do?
Count the clicks. First-party apps often skip the permission screen, which leaves one click on the account. (Field)

### 6. Would PKCE stop it?
Not here. The attacker starts the login and picks the `code_challenge`, so the attacker knows the secret. `(general knowledge)`

### 7. Which other clients are open?
Collect public client IDs from scripts and apps. Test the accepted addresses of each with a harmless request, slowly. (Field)

## Proving impact

- Run the whole attack in a normal browser with your own account.
- Show the attacker's page with its own address bar and the received code.
- **Do not exchange the code** unless the program allows it. Say in the report that this step is untested. (Field)
- Recommend fixing both parts: exact address comparison, and an origin check in the script.

## False positives

- The address arrives but the code was removed first, for example by `history.replaceState`.
- The code is bound to something the attacker does not have, such as a client secret.
- It works only in a script with cookies that you set by hand. Repeat it in a browser that logged in normally.

## Citations

- Field = the author's own authorized testing. Targets are not named.
- Dirty Dancing = Account hijacking using "dirty dancing" in sign-in OAuth-flows (Frans Rosen, Detectify)
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-oauth-saml`, `bugbounty-postmessage`, `bugbounty-open-redirect`, `bugbounty-mobile-oauth`, `bugbounty-login-csrf`, `bugbounty-poc-evidence`

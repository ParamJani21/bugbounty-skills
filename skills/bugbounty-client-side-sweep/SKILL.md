---
name: bugbounty-client-side-sweep
description: >
  Browser sweep for authorized targets. Use to list postMessage listeners, prototype pollution, and framing on many pages with a real headless browser before testing by hand.
---

# Bug bounty: client-side sweep

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Why a browser

Listeners from shared scripts do not show up in the page source. A headless browser records them as they are added. (Field)

## Script

Needs Node 22 or later and Chrome or Chromium. It opens each page logged out, in a temporary profile.

```bash
node scripts/sweep.mjs https://example.com/ https://login.example.com/
CHROME=chromium node scripts/sweep.mjs URL
```

For each page it prints the final address, the prototype pollution result, the number of `message` listeners, and the source of every listener without the word `origin`.

## Test cases

### 1. Listeners without an origin check
Read each one that is printed and sort it:

| The listener | Next step |
|---|---|
| Replies with `location.href`, a token or user data | Strong. See `bugbounty-oauth-code-leak` (Field) |
| Writes the data to HTML, `eval` or `location` | Test for XSS |
| Compares `e.source` with a known window | Usually fine |
| Consent, player size, ad visibility | Usually harmless |

Minified wrappers such as `e=>f(e)` hide the check. Open the script and read `f`. A listener **with** the word `origin` can still be weak, so read those on login and payment pages too.

### 2. Shared scripts
The same script runs on many sites. One finding may affect all of them, but the impact depends on what each page has in its address. Start with login pages. (Field)

### 3. Prototype pollution
The script adds `__proto__[x]`, `__proto__.x`, `constructor[prototype][x]` to the query and the fragment, then looks for `x` on an empty object. If one is found, continue with `bugbounty-prototype-pollution`. "No" covers only the start page.

### 4. Framing
Check `X-Frame-Options` and `frame-ancestors` on **logged-in** pages with a real action. A login cookie with `SameSite=None` is sent inside frames, so clickjacking is possible there. (Field) A missing header without a sensitive click is not a bug.

## Limits

- A redirect to a login page means that you tested the login page. Read the printed address.
- Listeners added after a click are missed.
- Three pages at a time is enough. Respect the request limit of the program.

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-postmessage`, `bugbounty-prototype-pollution`, `bugbounty-clickjacking`, `bugbounty-oauth-code-leak`, `bugbounty-xss`

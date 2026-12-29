---
name: bugbounty-cookie-tossing
description: >
  Cookie tossing on authorized targets. Use when you can set a cookie from a subdomain, header injection or XSS, and want to turn it into XSS, login CSRF or a broken security check.
---

# Bug bounty: cookie tossing

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What you need

A way to set a cookie for the parent domain: CRLF in a redirect, XSS on a small subdomain, a subdomain takeover, or a page that stores a parameter in a cookie. `(general knowledge)`

A cookie set this way counts as same-site, so `SameSite` does not protect the site. (Snyk)

## Test cases

### 1. Which hosts receive it?
A cookie for `.example.com` reaches every `*.example.com`, but not `example.org`. List the hosts under the **same** registered domain first. If the main app is on another domain, the chain may end here. (Field)

### 2. Does a script use a cookie unsafely?
Save the page and its scripts. Search for `document.cookie`, `getCookie`, `Cookies.get`. Follow each value to `innerHTML`, `eval`, a script address or a redirect. Bug if your value reaches one of them. If no script reads cookies, note it and move on. (Field)

### 3. Does the server print a cookie?
Send each cookie name with a unique marker and look for the marker in the page. Check quotes and `<` separately. `(general knowledge)`

### 4. Does yours win over the real one?
With two cookies of the same name, the one with the longer `Path` is sent first, and many servers read the first. Set yours with a specific path, such as `/account`. `(general knowledge)`

### 5. Which cookies are security checks?
- **CSRF double submit:** set both the cookie and the form value yourself.
- **OAuth `state` or `nonce` cookie:** plant your own, then send the victim through your login link. (Snyk)
- **Session cookie:** plant your session on one path only, so the victim uses your account for that feature. (Snyk)

### 6. What stops it?
`__Host-` cookies cannot be set for a parent domain. `HttpOnly` stops scripts from overwriting a cookie, but not a header. `(general knowledge)`

## Do not test on real users

Very large cookies can lock a visitor out of a site. Describe this. Try it only in your own temporary profile, if at all.

## Proving impact

Show the value before and after on the second host, then the effect. "I can set a cookie" alone is a weak report.

## Citations

- Field = the author's own authorized testing. Targets are not named.
- Snyk = [Hijacking OAuth flows via Cookie Tossing](https://labs.snyk.io/resources/hijacking-oauth-flows-via-cookie-tossing/). Only a search summary was read, so open the article for details.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-crlf-redirects`, `bugbounty-xss`, `bugbounty-login-csrf`, `bugbounty-jwt-sessions`, `bugbounty-csrf`

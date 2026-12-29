---
name: bugbounty-crlf-redirects
description: >
  CRLF injection in redirects on authorized targets. Use for %0d%0a in a path, injected Set-Cookie headers, HTTP/1.1 against HTTP/2 differences, and deciding real impact.
---

# Bug bounty: CRLF in redirects

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Where to look

Hosts that only redirect: old domains, `http://` to `https://`, `www` to bare name, `.old` to `.new`. A common cause is nginx with `return 301 https://new$uri`, because `$uri` holds the decoded path. The fix is `$request_uri`.

## Test cases

### 1. Does a header appear?
```bash
curl -s -g -D - -o /dev/null "https://TARGET/x%0d%0aX-Probe:%20abc"
```
Bug if `X-Probe: abc` is a header of its own. Text inside `Location` is not enough. Test one harmless header per host. (Field)

### 2. Which path and protocol?
Test each host in four ways: `https` and `http`, `--http1.1` and `--http2`. Try a deeper path as well, since rules differ per folder.
- A bug may exist only on HTTP/1.1. Browsers use HTTP/2 and may show a protocol error, which makes it far weaker. (Field)
- A plain `http://` bug may be out of reach because of HSTS preload. (Field)

### 3. Does a browser accept a cookie?
Inject a short-lived test cookie for the parent domain:

`/x%0d%0aSet-Cookie:%20probe=1;%20Domain=target.com;%20Path=/;%20Max-Age=600`

Then open a **different** subdomain and read `document.cookie`. Check that it was not there before. (Field)

### 4. Can the target of the redirect change?
Inject a second `Location`. A proxy may join the two with a comma, and a browser may refuse both. If the host stays fixed, do not call it an open redirect. (Field)

### 5. Can you add page content?
That needs a blank line, which splits the response.
**Risk:** behind a shared proxy, leftover bytes can reach another visitor. Do not try it on a live shared host without permission. Describe it as possible impact.

### 6. What else can a header do?
`Clear-Site-Data` can log the visitor out of that host. `Access-Control-Allow-Origin` matters only if the response holds private data. `(general knowledge)`

## Raise the impact

A planted cookie is weak until something trusts it. Continue with `bugbounty-cookie-tossing`. If nothing uses it, report what you proved and stop.

## Severity

Cookie on the parent domain in a real browser, one click: usually low to medium. HTTP/1.1 only: low or informative. State both facts. `(general knowledge)`

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-http-headers`, `bugbounty-cookie-tossing`, `bugbounty-nginx-misconfig`, `bugbounty-request-smuggling`, `bugbounty-test-controls`

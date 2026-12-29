---
name: bugbounty-proxy-headers
description: >
  Forwarded header tests for authorized targets. Use for X-Forwarded-Host redirects, header-based open redirects, method override, Host confusion, and deciding whether a reflected host matters.
---

# Bug bounty: headers that proxies trust

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Test cases

Put a unique query value in every request, such as `?cb=RANDOM`, so that you never touch a cached page of real visitors.

### 1. One request with all headers
Send these together with a marker host that you can search for:

`X-Forwarded-Host`, `X-Host`, `X-Forwarded-Server`, `X-Original-Host`, `Forwarded: host=`, `X-Forwarded-Prefix`, `Referer`, `Origin`

If the marker shows up, repeat with one header at a time to find the one that counts. (Field)

### 2. Test the pages that redirect
The front page is rarely enough. Test login, logout, language switch, the same path without its last slash, and `http://`. Look for the marker in `Location`. (Field)

### 3. Fake `Host`
Send a wrong `Host`. Note 404, 503, or a normal page. If the fake name ends up in a return address, check whether the next step accepts it. A login service that refuses it ends the chain. (Field)

### 4. Reflected in the page
| Where the marker is | Meaning |
|---|---|
| Script or link address | Strong if the page is cached |
| A setting such as `host: "..."` | Read how the script uses it |
| Nowhere after a clean request | Not cached. Only you can see it, so it is not a bug (Field) |

### 5. Is it cached?
Send the header once, then request the **same** address three times without it. Bug if the marker is still there. (Field) Never do this without your own unique query value.

### 6. Method override
Send POST with `X-HTTP-Method-Override: PUT` to your own object, then read the object back. `(general knowledge)`

### 7. Trusted client address
Try `X-Forwarded-For: 127.0.0.1` on a page that answers 403. A bug needs new content, not only another status. `(general knowledge)`

## False positives

- **Page size changes.** Sites serve several versions of a page at random. Take three plain samples before you compare. (Field)
- **You set the header yourself.** A visitor's browser will not send it. You need a cache, an email or an internal rule.

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-http-headers`, `bugbounty-web-cache`, `bugbounty-open-redirect`, `bugbounty-access-control`, `bugbounty-test-controls`

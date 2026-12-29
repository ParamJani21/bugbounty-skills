---
name: bugbounty-web-cache
description: >
  Web cache poisoning and web cache deception on authorized targets. Use for unkeyed headers, cache keys, CDN behavior, and private pages stored in a cache.
---

# Bug bounty: web cache attacks

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Web cache poisoning

**Idea.** A cache picks a stored response by its key, commonly the method, host, path and query. If an input outside the key changes the response, one request can alter what everyone gets. (Playbook 2 p.187-189)

1. **Work only on a throwaway key.** Add a unique query value such as `?cb=RANDOM` to every request, so real visitors never receive your response. The book uses this parameter to force a fresh cache entry. (Playbook 2 p.192-193) Note: first confirm that the query is part of the key. If it is not, a cache buster does not protect anyone.
2. **Read the cache signals.** `X-Cache: hit/miss` and a growing `Age` show caching. `Vary` lists extra keyed headers. (Playbook 2 p.188, p.192-193)
3. **Find unkeyed input.** Param Miner guesses headers and parameters. (Playbook 2 p.190-192) Check `X-Forwarded-Host`, `X-Forwarded-Scheme` and `X-Host` by hand. (general knowledge)
4. **Find its effect.** Look for reflection in HTML, script URLs or redirects. (Playbook 2 p.189)
5. **Prove storage.** Send the input with your cache buster, then fetch the same URL *without* the header from a clean client. If the change is still there, it was cached. (Playbook 2 p.189, p.193)

Do not poison a live key, and do not cache error pages; that is denial of service. (general knowledge)

## Web cache deception

**Idea.** The victim opens a crafted link to their own private page. The cache treats it as a static file and stores it, and the attacker then reads the copy. It needs two things: the origin ignores the extra path, and the cache stores by extension despite `no-cache`. (Playbook 2 p.194-196, p.199)

1. Pick a page with private data, such as `/users/me` or account settings. (Playbook 2 p.199)
2. Append a fake static name and check that the private page still renders (Playbook 2 p.197-200):

   | Variant | Example |
   |---|---|
   | Path parameter | `/account.php/x.css` |
   | Encoded newline | `/account.php%0Ax.css` |
   | Encoded semicolon | `/account.php%3Bx.css` |
   | Encoded hash | `/account.php%23x.css` |
   | Encoded question mark | `/account.php%3Fx.css` |

3. Use a new random filename each time. Load it as your victim account, then fetch it from a clean client with no cookies. Private data in that second response is the proof. (Playbook 2 p.201-202) Random names and the clean client are (general knowledge).
4. Try other extensions (`.js`, `.png`, `.jpg`), as cache rules differ. (Playbook 2 p.195)

Note: `SameSite=Lax` cookies are still sent when the victim clicks a link, so they do not prevent this. The attacker must hit the same cache node before the entry expires.

## Proving impact

- **Cache:** show both requests, the cache headers and the clean-client response. (Playbook 2 p.192-193, p.201)

## False positives

- `X-Cache: hit` seen only from your own logged-in browser. Retest from a clean client. (general knowledge)

## Chains

- Unkeyed header + XSS that otherwise only hits yourself → stored XSS through the cache; payloads in `bugbounty-xss`. (Playbook 2 p.186, p.192-193)
- Cache deception on a page that shows a CSRF or API token → account takeover. (Playbook 2 p.194, p.202) The token examples are (general knowledge).

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)

## Related skills

`bugbounty-access-control`, `bugbounty-oauth-saml`, `bugbounty-jwt-sessions`, `bugbounty-account-takeover`, `bugbounty-rate-limits`, `bugbounty-business-logic`, `bugbounty-payments`, `bugbounty-race-conditions`, `bugbounty-proxy-headers`

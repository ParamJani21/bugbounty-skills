---
name: bugbounty-open-redirect
description: >
  Open redirect testing for authorized targets. Use for redirect parameters, URL validation bypasses, Referer redirects, and chaining a redirect into OAuth or SSRF.
---

# Bug bounty: open redirects

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Finding them

- Parameters holding a full or relative URL: `redirect`, `redir`, `next`, `url`, `u`, `n`, `return`, `returnurl`, `dest`, `forward`, `RelayState`. Record any that act as a redirect, whatever the name. (Bootcamp pp.159-161)
- Search engine queries: `site:target.com inurl:%3Dhttp` for absolute URLs, `inurl:%3D%2F` for relative ones, plus the names above. (Bootcamp pp.160-161)
- Try these names on login, logout and register pages even when none is visible, in several letter cases: `returnUrl`, `return_url`, `goto`, `cancelUrl`, `back`, `returnTo`, `follow`, `history`. (Zseano pp.24, 42-43)
- Search proxy history for `url=` and archived URLs for redirect-like values. API documentation often lists a redirect parameter. (Playbook 1 p.103; Playbook 2 pp.69, 178)
- Pages that answer 3xx with no redirect parameter may use the Referer. (Bootcamp p.160)
- Client-side redirects: `location = param` in JavaScript gives no 3xx. Search scripts for `location` fed by `location.hash` or `location.search`. (WSTG pp.387-388)

## How to test

1. Put a domain you control in the parameter and complete the flow. Many redirects fire only after login, logout or signup. (Bootcamp p.161; Playbook 2 p.130)
2. Referer-based: link to the target from a page you host, click it, finish the flow and see where you land. (Bootcamp pp.158-159, 161-162)
3. Read the raw `Location` header, then confirm in a real browser. Parsing differences are the whole point.
4. For client-side redirects, try `javascript:alert(document.domain)`. If it runs, report XSS instead. (WSTG p.388) It fails when the code adds `http://` in front. (WSTG pp.387-388)
   If the word is filtered, break it with an encoded tab or newline: `java%09script:alert(1)`, `java%0d%0ascript:alert(1)`. (Zseano p.26)
5. When a payload passes through several redirects, encode `?`, `&`, `#`, `/` and `\` once per extra hop, or the inner parameters get lost. (Zseano p.25)

## Bypasses

The goal is a URL the validator reads as the target and the browser reads as yours. Reference form: `scheme://userinfo@host:port/path?query#fragment`. (Bootcamp p.162)

| Validator logic | Try | Source |
|---|---|---|
| Must start with the target | `https://target.com.attacker.com` | Bootcamp p.163 |
| Must contain or end with it | `https://attacker.com/target.com` | Bootcamp p.163 |
| Must start *and* end with it | `https://target.com.attacker.com/target.com` or `https://target.com@attacker.com/target.com` | Bootcamp p.163 |
| Treats `\` as an ordinary character | `https://attacker.com\@target.com` (the browser reads `\` as `/`) | Bootcamp p.163 |
| Blocks `http://` and `https://` | `//attacker.com`, `/\attacker.com`, `//\attacker.com` | Tips image 51 |
| Requires a leading `/` | `/%09/attacker.com`, `/%5cattacker.com` | Tips image 51 |
| Normalizes paths | `//attacker.com/%2f..`, `//attacker.com/%2e%2e` | Tips image 51 |
| Decodes more or fewer times than the next step | `https://target.com%252f@attacker.com`, `https://attacker.com%252f@target.com` | Bootcamp p.165 |
| Several checks together | `https://target.com%252f@attacker.com/target.com` | Bootcamp p.166 |
| Must end with the target, but the suffix can sit in a query | `https://attacker.com?c=.target.com/`, `https://attacker.com%3F.target.com/` | Zseano p.24 |
| Compares only the start of the name | `https://target.computer/` for `target.com` (a domain you would need to own) | Zseano p.24 |

- `%09` works because the server decodes it to a tab and browsers strip tabs from URLs, leaving `//attacker.com`. `(general knowledge)`
- Note: Bootcamp lists malformed schemes such as `https:attacker.com` and `https;attacker.com` (p.162). In a `Location` header on an HTTPS page, current browsers treat these as relative paths. `http:attacker.com` from an HTTPS page can still leave the site.
- Note: the book's `data:` redirect (p.164) no longer works as a top-level navigation in current browsers. Keep it only for unusual clients.
- Note: `%ff` and slash look-alikes in the host (pp.165-166) are now mostly rejected by browsers. They remain useful when the *server* converts them to ASCII before redirecting.
- Look-alike letters from other alphabets give a different registered domain. They only defeat a validator that normalizes them. `(general knowledge)`

| Filter or code | Send |
|---|---|
| Looks for lower-case `http://` | `HtTp://YOUR_HOST`, ` http://YOUR_HOST` with a leading space, `http:///YOUR_HOST`, `http:\\YOUR_HOST` |
| Removes `http://` once | `http://http://YOUR_HOST`, `hthttp://tp://YOUR_HOST` |
| Must contain its own URL | `http://YOUR_HOST/?http://target.com`, `http://YOUR_HOST/%23http://target.com` |
| Adds `http://target.com` with no final slash | `.YOUR_HOST`, which gives `target.com.YOUR_HOST` |

(WAHH2 pp.580-581)

- **Other ways to redirect:** a `Refresh` header, a `<meta http-equiv="refresh">` tag, and script calls such as `window.open()`. A search for 3xx alone misses them. (WAHH2 pp.578, 582)
- **Frame target instead of redirect.** If your URL loads in a child frame, the address bar still shows the target. (WAHH2 p.580)

### Characters Chrome accepts

Measured in Chrome 159 with the fuzzing method in JS Hackers pp.25-26. Useful when a filter only blocks `//`.

| Position | Accepted | Example |
|---|---|---|
| Between two slashes | tab, LF, CR, `/`, `\` | `/%09/YOUR_HOST`, `/\YOUR_HOST` |
| Both slashes replaced | `\\` | `\\YOUR_HOST` |
| Before `https:` | codes 1-32 | `%20https://YOUR_HOST` |

The server must decode the character and put it into the link or the script's `location`. In a `Location` header, a raw CR or LF is a different bug: see `bugbounty-http-headers`. `(general knowledge)`

## Impact

- Alone it mainly supports phishing, so it is commonly rated low or dismissed. Check the program's exclusions first. (Bootcamp pp.166-167; Playbook 2 pp.129-130)
- Describe the phishing case in words. Do not build a login clone or collect credentials. `(general knowledge)`

## False positives

- The target shows a warning page before leaving. `(general knowledge)`
- `Location` contains your host only in the path or query, so the browser stays on the target. `(general knowledge)`
- It works only when a proxy changes a request that a victim's browser could not send. `(general knowledge)`

## Paid report patterns

From disclosed reports in Real-World. Try each one on every redirect you meet.

| Pattern | What to send | Case |
|---|---|---|
| Parameter names a whole domain | `domain_name=YOUR_HOST`; the app adds its own path, such as `/admin` | Shopify theme preview, $500, H1 101962 (pp.60-61) |
| Value is glued to the end of a trusted host | Start with a dot: `checkout_url=.YOUR_HOST` gives `store.target.com.YOUR_HOST`. Also try `@YOUR_HOST` | Shopify login, $500, H1 103772 (pp.61-63) |
| Trusted third party behind a warning page | Open a free account on the vendor (help desk, status page). Check whether the target's own link can lead into your tenant, then redirect from there | HackerOne with Zendesk, $500, H1 111968 (pp.63-66) |

- The last one was rejected by the vendor, then paid by the customer once the hacker showed the full path. If one side declines, ask who is really harmed and show it there. (Real-World pp.65-66)
- Page-based redirects count too: `<meta http-equiv="refresh" content="0; url=...">` and `location` writes. (Real-World pp.58-59)

## Chains

- **SSRF filters:** an allowlisted host with an open redirect can forward the server's request elsewhere, if the fetcher follows redirects. (Bootcamp p.167) See `bugbounty-ssrf`.
- **OAuth:** a redirect on an allowed callback host may leak codes or tokens. (Bootcamp p.167) See `bugbounty-oauth-saml`.
- **Secrets in the URL:** when a page with a token in its URL redirects away, the token may leak in the Referer. (Bootcamp p.167)
  Note: browsers now send only the origin cross-site by default. The target must set a looser `Referrer-Policy`.
- **URL allowlists elsewhere:** any feature that trusts links to the target domain accepts the redirecting URL. (Bootcamp p.167)

## Newer research

### Stopping a redirect
- **When:** XSS needs an unused OAuth `code`, or a vulnerable page redirects before the user can click.
- **Test:**
  - Make the callback fail: an oversized `state`, large cookies scoped to the callback path, or a WAF-triggering string in `state`. Then read `location.search`.
  - If a browser error page appears, move the window to `about:blank` and read `navigation.entries()` (Chrome).
  - For an auto-submitting form, open the page from an iframe sandboxed without `allow-forms`.
  - For a script redirect, use up the limit of 200 navigations in 10 seconds from a same-site page. The count carries across same-site pages in Firefox and in Chrome before 142.
- **Impact:** makes the code theft or click possible. (CTBB: Stopping redirects)

## Research sources

- Stopping redirects: "Stopping Redirects", Jorian Woltjer. https://lab.ctbb.show/research/stopping-redirects

Products named are examples, not targets. Fix status is as each article gave it.

## Unicode dot

If `.` is blocked in the target, try the ideographic full stop `%E3%80%82`: `////evil%E3%80%82com`. (Hunting Tips p.9)

## Citations

- Hunting Tips = Bug Bounty Hunting Tips (PDF)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- JS Hackers = JavaScript for Hackers (Gareth Heyes, 2022)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-xss`, `bugbounty-xss-bypass`, `bugbounty-csrf`, `bugbounty-clickjacking`, `bugbounty-cors`, `bugbounty-postmessage`, `bugbounty-prototype-pollution`, `bugbounty-cspt`, `bugbounty-oauth-code-leak`

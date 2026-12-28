---
name: bugbounty-cors
description: >
  Cross-origin data theft on authorized targets. Use for CORS misconfiguration, same-origin policy, JSONP, cross-site script inclusion (XSSI), ORB, and data in browser storage.
---

# Bug bounty: CORS and cross-origin reads

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Basics

- Origin = scheme + host + port. All three must match for script on one page to read another. (Bootcamp pp.69-70, 322)
- The browser may still *send* a cross-origin request with cookies. The policy blocks *reading* the reply. That is why CSRF and data theft are separate bugs. (Bootcamp pp.70, 322)
- Sites loosen the policy on purpose with CORS, `postMessage`, JSONP or `document.domain`. Each is a place to look for mistakes. (Bootcamp pp.322-328)
  Note: Chrome has disabled setting `document.domain` by default. Treat it as legacy.
- Find them in proxy history: search for `Access-Control-Allow-Origin`, `callback=` and `jsonp=`. Look for `message` listeners in browser developer tools. (Bootcamp pp.328-329; Playbook 2 p.69)

## CORS

### How to test

Pick an endpoint that returns private data for the logged-in user. Add an `Origin` header and compare `Access-Control-Allow-Origin` (ACAO) and `Access-Control-Allow-Credentials` (ACAC). (Bootcamp pp.329-330)

| Origin sent | Weakness if echoed | Source |
|---|---|---|
| `https://attacker.com` | Any origin is reflected | Bootcamp pp.323, 330 |
| `null` | Null origin trusted; any site can produce one | Bootcamp pp.323-324, 329 |
| `https://www.target.com.attacker.com` | Prefix-only check | Bootcamp pp.324, 330 |
| `https://eviltarget.com` | Suffix check without a dot | Tips image 26 |
| `https://sub.eviltarget.com` | Regex handles subdomains badly even when the line above fails | Tips image 26 |
| `https://wwwxtarget.com` | Unescaped dot in the regex | `(general knowledge)` |
| `http://target.com` | Plain-HTTP origin trusted: someone on the victim's network can inject a page on that origin and read the HTTPS API | CORS Notes pp.6-7 |
| `https://target.com_.attacker.com` | The server parses the header and stops at the unusual character. The notes give a backtick for Safari and `_` for Chrome and Firefox | CORS Notes pp.7-8 |

- Send a full origin including the scheme. Repeat on several endpoints, since services behind one site can have different policies. (Hackerish pp.57-58)
- Add an `Origin` header to all your traffic and search responses for ACAO. Record a bypass even on a harmless endpoint, because the same check may guard a sensitive one. (Zseano pp.31-32)
- A strict list of subdomains is only as strong as the weakest one: XSS or a takeover there can read the data. `(general knowledge)`
  The injected script must run on the trusted subdomain, whose origin then passes the check. (CORS Notes pp.8-9)
- **Policy hidden until asked.** Some servers send CORS headers only when the request has an `Origin`. A response with other `Access-Control-*` headers but no ACAO also suggests the value is generated per request. (CORS Notes pp.9-10)
- **Read the preflight as well.** Send `OPTIONS` with `Access-Control-Request-Method` and `Access-Control-Request-Headers`. Only GET, HEAD and POST with form, multipart or `text/plain` bodies and ordinary headers skip it; anything else needs the server's agreement. (CORS Notes pp.1-5; WSTG pp.393-394)
- Odd values such as two origins in one ACAO header or `*.target.com` are invalid, so browsers reject them. (CORS Notes p.9)

### Exploitability

A cookie-authenticated read needs all of these: `(general knowledge)`

1. ACAO matches the attacker's origin, or `null`.
2. `Access-Control-Allow-Credentials: true`.
3. The session cookie is actually sent cross-site: `SameSite=None`, and not blocked by the browser. From a trusted sibling subdomain, SameSite does not help the target.
4. The response contains something private.

Confirm from a page on another domain, with your own test account:

```html
<script>
fetch("https://TARGET/api/me", {credentials: "include"})
  .then(r => r.text())
  .then(t => document.body.innerText = t)
</script>
```

For the `null` case, run the same script inside `<iframe sandbox="allow-scripts" srcdoc="...">`. `(general knowledge)`

- **CORS as a CSRF enabler:** if an action is protected only by a required custom header, a permissive policy lets script send it. One such finding gave control of whole accounts across many features. (Hackerish pp.56-58)
- **Missing `Vary: Origin`.** If ACAO is generated per request and the response is cacheable, a copy made for one origin may be served to another. (CORS Notes pp.12-13)
  - Client-side variant: a header is reflected as HTML, and the policy allows any site to send that header. Fetch the URL with the payload in the header, then navigate to it; the browser may show its cached copy and run the script. (CORS Notes p.13)
    Note: browsers now separate the HTTP cache by top-level site, which defeats most cross-site attempts. Prove it in a current browser.

- **`Origin` used as a login.** If the server shows more data for a trusted origin, send that header with `curl` and no cookies. This is an access control bug, and needs no victim. (WHA pp.471-472)

### Not exploitable by itself

- `Access-Control-Allow-Origin: *`: browsers refuse credentials with it, so private cookie-based data stays unreadable. (Bootcamp p.324)
  Exception: unauthenticated services reachable only from the victim's network. `(general knowledge)`
  The same exception covers sites that trust the visitor's IP address, since the victim's browser makes the request. (CORS Notes p.6)
- Public data served with a loose policy. (Bootcamp pp.331-332)
- Authentication by a custom header or secret parameter instead of cookies. (Bootcamp p.331)
- The origin is echoed but ACAC is missing. `(general knowledge)`

## JSONP

- The endpoint wraps data in a function call so that another site can load it with a script tag. If it relies on cookies and returns private data, any site can read it. (Bootcamp pp.326-328)

```html
<script>function cb(d){ document.body.innerText = JSON.stringify(d) }</script>
<script src="https://TARGET/user_info?callback=cb"></script>
```

- Try adding `callback=` or `jsonp=` to ordinary JSON endpoints; support may be undocumented. `(general knowledge)`
- Referer lists and tokens on JSONP can often be bypassed. (Bootcamp p.328) Use the missing-header and lookalike tests in `bugbounty-csrf`.
- Script requests carry cross-site cookies only with `SameSite=None`. `(general knowledge)`
- A JSONP endpoint with public data can still matter as a CSP bypass. See `bugbounty-xss-bypass`.

## Cross-site script inclusion (XSSI)

Any site can load another site's script, and it runs in the loading page. If the script contains data for the logged-in user, that page can collect it. JSONP is the planned version of this; the cases below are accidental. (WSTG p.422)

1. Request every script and script-like URL with and without your session. A difference means it is generated per user. Include files without a `.js` name. (WSTG p.422)
2. See how the data is exposed:
   - **Global variable:** include the script, then read the variable. (WSTG p.423)
   - **Call to a global function:** define a function of that name first and read its arguments. (WSTG pp.423-424)
   - **Array method on private data:** replace the method first, such as `Array.prototype.forEach`; `this` is then the array. (WSTG pp.425-426)

```html
<script src="https://TARGET/js/user-config.js"></script>
<script>document.body.innerText = JSON.stringify(window.userConfig)</script>
```

3. Load it from a different site, logged in to your own test account. The cookie must be `SameSite=None`. `(general knowledge)`

Note: the guide also covers CSV theft, detailed error messages and replacing the `Array` constructor (pp.424-425). Browsers have closed the error and constructor routes. `nosniff` and cross-origin read blocking stop most JSON and CSV from loading as script. A prefix such as `)]}'` is a deliberate defence.

- **Value set inside a function:** include the script, call the function yourself, then read the variable. (WAHH2 p.558)
- **Search for tokens as well as data.** A generated script that holds a CSRF token gives you both. (WAHH2 p.558)
- **Prefix such as `for(;;);`** at the start of a response is a defence: a script include hangs, while the site's own code strips it. (WAHH2 p.560)

## Browser storage

- List `localStorage`, `sessionStorage`, IndexedDB and custom properties on `window`. Look for session tokens, personal data and anything still there after logout. (WSTG pp.418-420) The logout check is `(general knowledge)`.
- In IndexedDB, look for `CryptoKey` objects marked `extractable: true`; script can export those keys. (WSTG p.419)
- Check the other direction too: a stored value that the page later writes into the DOM is an XSS source. (WSTG pp.418, 420)
- Storage is readable only by the same origin, so sensitive data there usually needs XSS to matter. Report the chain, not the storage alone. `(general knowledge)`

## Impact and reporting

- Say exactly which data or action is exposed, to whom, and what the victim must do. Reports that only quote a header are weak. (Bootcamp pp.331-332)
- Show it on your own second account. One record is enough; do not automate collection. `(general knowledge)`
- XSS on an origin already defeats the policy for that origin, so do not report both as separate root causes. (XSS point: Bootcamp p.328)

## Newer research

### Status-code leak past ORB
- **When:** you want to know whether a cross-origin URL returns 2xx or 4xx for the victim.
- **Test:** on your own site, register a service worker that proxies every request with `fetch(event.request)`. Load the URL as a script and compare `onload` with `onerror`.
- **Why:** proxying changes the request destination to `empty`, so a blocked response becomes blank instead of a network error. Only a real 4xx then fires `error`.
- **Impact:** cross-site status leak; no fix mentioned. (CTBB: ORB mystery) To reveal login state, cookies must be sent cross-site. `(general knowledge)`

## Research sources

- ORB mystery: "Solving an ORB mystery", Jorian Woltjer. https://lab.ctbb.show/research/solving-an-orb-mystery

Products named are examples, not targets. Fix status is as each article gave it.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- CORS Notes = CORS Misconfiguration notes
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-xss`, `bugbounty-xss-bypass`, `bugbounty-csrf`, `bugbounty-clickjacking`, `bugbounty-postmessage`, `bugbounty-open-redirect`, `bugbounty-prototype-pollution`, `bugbounty-cspt`

---
name: bugbounty-cspt
description: >
  Client-side path traversal (CSPT) on authorized targets. Use when a route or URL value reaches a fetch path in frontend code, and for CSPT to CSRF or XSS chains.
---

# Bug bounty: client-side path traversal

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Client-side path traversal

### CSPT: route value into `fetch`
- **When:** a single-page app puts a path, query or hash value into an API URL.
- **Test:** put `..%2f` in a dynamic path segment, then `%5c`, `%252f` and `%255c`. Use literal `../` in query and hash values. Watch whether the API request changes path.
- **Why:** the router decodes the value, the code joins it into a URL, and the browser resolves `../` before sending.

| Framework | `%2F` in a path parameter becomes `/`? |
|---|---|
| React Router | Yes, and `%252F` too |
| Vue Router, Nuxt client, Angular, SvelteKit | Yes, single encoding only |
| Ember | Yes for `:param`; wildcards need literal `../` |
| Next.js | No in pages and `useParams()`; yes in route handlers |
| SolidStart | No |

All eight decode query parameters. (CTBB: CSPT frameworks)

- **Impact:** a forged request sent with the victim's session, or XSS when the redirected response is an uploaded file or open redirect that reaches `dangerouslySetInnerHTML`, `v-html`, `{@html}`, `{{{ }}}` or `bypassSecurityTrustHtml`. (CTBB: CSPT frameworks) See `bugbounty-csrf` and `bugbounty-xss`.
- Note: the article says a browser sends `/%2E%2E/` unchanged. Browsers treat encoded dots between real slashes as `..`; encode the slash instead.

### Secondary-context traversal
- **When:** server code builds an internal URL from a route parameter: Next.js route handlers, SvelteKit `+page.server.ts`, Nuxt `getRouterParam(..., {decode: true})`.
- **Test:** send the same payloads directly to the API route.
- **Why:** in Next.js the page keeps `%2F` encoded, but the handler decodes it before its own fetch.
- **Impact:** access to internal services past middleware; SvelteKit server loads skip `hooks.server.ts` when they call an internal service directly. (CTBB: CSPT frameworks) See `bugbounty-ssrf`.
- **Stored variant:** a poisoned Nuxt island payload key redirected fetches to other same-origin endpoints, with `?x=` absorbing the forced `.json` suffix (CVE-2025-59414). It needs a way to poison the payload first. (CTBB: CSPT frameworks)

### CSPT to CSRF: match the source to a sink
- **Why it matters:** the front end adds its own auth and CSRF tokens to the rerouted request, so CSRF tokens and SameSite cookies do not stop it. (Web: CSPT whitepaper)
- **Find sources:** include values stored in the database, not only the URL. (Web: CSPT2CSRF post) Put a canary in every input and search request paths for it; Doyensec's CSPT Burp extension does this passively. (Web: CSPT whitepaper)
- **Write down the limits:** host, method, headers and body are fixed by the source; you control the path and usually the query. (Web: CSPT whitepaper)
- **List sinks with the same limits,** from API docs, JavaScript and proxy history. Two things widen the list: back ends that ignore extra JSON fields, and endpoints that also read query parameters. (Web: CSPT whitepaper)
- **Cut off the leftover suffix:** end the payload with `?`, as in `id=1337/../../anotherEndpoint?`. (Web: CSPT whitepaper)
- **Report** each source and sink pair, with the clicks needed. A Rocket.Chat case needed a button press and had only weak sinks, so it was rated low; a Mattermost one could reach plugin installation. (Web: CSPT whitepaper) Prove it with a harmless sink on your own account. `(general knowledge)`

### GET source chained to a state change
- **When:** the page GETs JSON, then puts an `id` from that JSON into a second request.
- **Test:** upload a JSON file shaped like the expected response, with a traversal string as its `id`. Point the first traversal at the file's download URL, so the second request goes to your chosen sink. For a link from another site, Mattermost needed double URL encoding. (Web: CSPT whitepaper)
- **Other uses of a GET sink:** JSON that the page renders unsafely (XSS), or an open redirect on the API host, which can leak data and the headers the front end set. (Web: CSPT whitepaper)

### JSON gadgets that pass upload checks
The file must still parse with `JSON.parse`. Test the checker locally first. `(general knowledge)`

| Check | Gadget idea |
|---|---|
| `mmmagic`, PDF | `{"id":"../X","%PDF":"1.4"}`, with `%PDF` in the first 1024 bytes |
| `pdflib` | A whole minimal PDF inside one JSON string, line feeds replaced by spaces |
| `file` command, PDF | The same, padded with spaces past its 1 MiB read limit so JSON detection fails |
| `file-type`, image | `{"aaa":"WEBP","_id":"../X"}`, which puts `WEBP` at offset 8 |

(Web: CSPT file upload) For a nesting-depth variant against `file`, see libmagic in `bugbounty-parser-waf`.

## Research sources

- CSPT frameworks: "The Dot-Dot-Slash That Frameworks Hand You: CSPT Across Every Major Frontend Framework", Jonathan Dunn. https://lab.ctbb.show/research/the-dot-dot-slash-that-frameworks-hand-you
- CSPT2CSRF post: "Exploiting Client-Side Path Traversal to Perform Cross-Site Request Forgery - Introducing CSPT2CSRF", Maxence Schmitt, Doyensec, 2024. https://blog.doyensec.com/2024/07/02/cspt2csrf.html
- CSPT whitepaper: "Exploiting Client-Side Path Traversal: CSRF is dead, long live CSRF", Maxence Schmitt, Doyensec, 2024. https://www.doyensec.com/resources/Doyensec_CSPT2CSRF_Whitepaper.pdf
- CSPT file upload: "Bypassing File Upload Restrictions To Exploit Client-Side Path Traversal", Maxence Schmitt, Doyensec, 2025. https://blog.doyensec.com/2025/01/09/cspt-file-upload.html

Products named are examples, not targets. Fix status is as each article gave it.

## Citations

Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

## Related skills

`bugbounty-xss`, `bugbounty-xss-bypass`, `bugbounty-csrf`, `bugbounty-clickjacking`, `bugbounty-cors`, `bugbounty-postmessage`, `bugbounty-open-redirect`, `bugbounty-prototype-pollution`

---
name: bugbounty-parser-waf
description: >
  Bypassing checks because two components read input differently, on authorized targets. Use for path normalization, MIME and Unicode confusion, file type detection, and web application firewall (WAF) gaps.
---

# Bug bounty: parser differences and WAF gaps

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Parser and normalization differentials

### Edge route block versus backend decoding
- **When:** a path such as `/internal/*` returns 403 from a different server than the application.
- **Test:** encode a letter (`/interna%6c/`), then the slash (`/internal%2Fv1/...`), which is what worked here. Compare the `Server` header and error page.
- **Why:** Google Cloud's load balancer decodes only unreserved characters when matching, while Uvicorn/FastAPI decodes the whole path.
- **Impact:** in LangSmith this plus a service key leaked in an API response opened other tenants' deployments and secrets. Fixed the day it was reported. (CTBB: LangSmith path confusion) Stop at one harmless record.

### Double slash and sibling prefix
- **When:** middleware uses `startsWith("/admin")`, and a file sink uses `path.join`.
- **Test:** `//admin/x` and `/\admin/x`. For a file parameter, try `../public_backup/x` against a root of `public`.
- **Why:** Bun's URL parser keeps repeated slashes, while `path.join` collapses them. A string prefix also matches sibling folders.
- **Impact:** authorization bypass or file read. Fix: end the root with a separator or use `path.relative()`. (CTBB: Bun slash) Use `curl --path-as-is`. `(general knowledge)`

### `Content-Type` with a comma
- **When:** the server validates a user-supplied MIME type, then sends back the original string.
- **Test:** `application/json;,text/html`. If the parser needs name-value pairs, use `application/json;=,text/html`.
- **Why:** many libraries stop at the semicolon. Chromium and Firefox split on commas and use the last valid type.
- **Impact:** reflected XSS, even with `nosniff`. Python's `email.message` and Node's `util.MIMEType` accepted the first form; Express and the `content-type` package rejected it. (CTBB: MIME differential)

### Lone surrogates that become `?`
- **When:** wildcards are filtered but JSON Unicode escapes are accepted.
- **Test:** send `D\udc2a\udc2a` for your own record.
- **Why:** an unpaired surrogate becomes a replacement character, and some parsers simplify that to `?`, a single-character wildcard in Solr and Elasticsearch.
- **Impact:** lookup of records without knowing the full values. (CTBB: Unicode surrogates)

### JSON that is detected as something else
- **When:** an upload filter relies on `libmagic`, and you need stored JSON for a CSPT chain.
- **Test:** locally, nest the JSON past the parser's limit and place `%PDF-` bytes near the start, then check with `file`.
- **Why:** JSON detection gives up after about 500 levels in 5.46, or about 10 in the 5.41 that some systems ship, so another signature wins.
- **Impact:** disallowed content is stored. (CTBB: libmagic) Do not send very deep files to a live parser. `(general knowledge)`

## WAF gaps

- **When:** a harmless blocked string such as `cmd=exec` returns 403, giving you a baseline. Results are from the author's lab and depend on configuration.
- **Content type:** repeat the body as `application/json`. `REQUEST_BODY` rules in mod_security2 and Coraza missed it; libmodsecurity3 did not.
- **Encoded path:** try `/%2eenv` for a blocked `/.env`. This worked with Traefik ForwardAuth and Caddy with Coraza.
- **Late body:** over HTTP/2, send HEADERS, wait about 500 ms, then send DATA. HAProxy 2.9 with Coraza over SPOE decided before the body arrived.
- **Body size:** place the marker after 64 KB of padding. HAProxy and Envoy inspected only the first part.
- **Method conversion:** HAProxy turned an HTTP/2 Extended CONNECT into GET, so a rule against CONNECT never matched. (CTBB: h2 WAF)
- **Impact:** a WAF bypass alone is often not a finding. Pair it with a real flaw behind it. `(general knowledge)`

### Is it the WAF or the app?

1. Send an invented parameter with an obvious attack string. The app does not use it, so a block comes from something in front. (WAHH2 p.734)
2. Avoid famous strings. Ask for `/var/log/syslog` instead of `/etc/passwd`, and do not use `alert`. (WAHH2 p.733-734)
3. Send the same parameter in another place: query, body, or both. On ASP.NET, `Request.Params` also reads cookies. (WAHH2 p.734, p.885)
4. Look for inputs with their own encoding or serialization, which the filter may not decode. (WAHH2 p.885)

- **Name the WAF first.** Cookies such as `ns_af` (Citrix), `TS...` (F5) or `barra_counter_session` (Barracuda), a 406 from ModSecurity, a block page, or a silently closed connection all give it away. (WHA pp.506-510)
- **Same parameter twice.** Some servers join repeated values after the WAF has checked each one: `p=1 UNION SELE&p=CT 1,2`. (WHA pp.538-539)
  Note: ASP.NET joins with a comma, which breaks a split word, so place the comma where the syntax allows it `(general knowledge)`.

### Block rules on a name

An exclusion list for the Oracle PL/SQL gateway was fixed and bypassed many times: `%0ASYS.`, `S%FFS.`, `"SYS".`, `<<FOO>>SYS.` (WAHH2 p.728-729) The product is old, but the ideas are reusable: a leading newline, a byte that is converted later, quotes, and a label the back end skips.

Older decoding gaps follow the same idea: `%255c` (decoded twice) and `%c0%af` (overlong slash). (WAHH2 p.726-727)

## Research sources

- LangSmith path confusion: "Chaining service key leakage and path confusion in LangSmith (Resolved)", Vladislav Nechakhin. https://lab.ctbb.show/writeups/chaining-service-key-leakage-and-path-confusion-in-langsmith
- Bun slash: "Slacker Slash: Bypassing Bun Security Middleware via Normalization Desync", Mohamed Salem Eddah. https://lab.ctbb.show/research/bun-slacker-slash
- MIME differential: "Parse and Parse: MIME Validation Bypass to XSS via Parser Differential", Tang Cheuk Hei. https://lab.ctbb.show/research/parse-and-parse-mime-validation-bypass-to-xss-via-parser-differential
- Unicode surrogates: "Unicode surrogates conversion to (simplified) replacement characters", Krzysztof Balas. https://lab.ctbb.show/research/unicode-surrogates-to-replacement-characters
- libmagic: "Abusing libmagic: Inconsistencies That Lead to Type Confusion", Hamid Sj. https://lab.ctbb.show/research/libmagic-inconsistencies-that-lead-to-type-confusion
- h2 WAF: "WAF Bypasses via h2 framing", Diyan Apostolov. https://lab.ctbb.show/research/h2-WAF-Bypasses

Products named are examples, not targets. Fix status is as each article gave it.

## Filters that undo each other

List everything the app does to your input (strip, escape, cut, decode) and work out the order. (WAHH2 p.458)

- **The escape character is not escaped.** If `;` becomes `\;`, send `\;`. It becomes `\\;`, and the semicolon is live again. Put a backslash before every special character you test, in shell and in JavaScript strings. (WAHH2 pp.455-456)
- **Escape, then cut.** Quotes are doubled, then the text is cut to a maximum length. If the cut falls between the two quotes, one is left over. It joins up with the next field, which you also control. (WAHH2 pp.456-457)
  - Test without knowing the length: send a long run of `'`, then `a` followed by the same run. If only one of them errors, the text is being cut. (WAHH2 p.458)
- **Strip once.** `SELSELECTECT` becomes `SELECT`. (WAHH2 p.458)
- **Decode, then strip.** `%<script>3cscript%<script>3e` turns into `%3cscript%3e` after stripping, which matters if a later step decodes again. (WAHH2 p.458)

## Apache "confusion attacks"

Apache modules disagree about whether `r->filename` is a file path or a URL. Look where `RewriteRule` or `<Files>` protects things. (Confusion Attacks slide 27)

- **Path cut with `%3F`:** with a rule mapping `/user/X` to `/var/user/X/profile.yml`, `/user/orange%2Fsecret.yml%3F` returned `secret.yml`. (slide 33)
- **Auth bypass:** `/admin.php` gave 401 and `/admin.php%3Fooo.php` gave 200 behind PHP-FPM. (slide 41)
- **DocumentRoot:** some rewrite rules also resolve absolute system paths, reaching PHP source or example scripts under `/usr/share`. (slides 57-58)
- **Handler confusion:** if a CGI script lets you inject CRLF into its response, `Location:/ooo` plus a `Content-Type` can pick an internal handler such as `server-status`, or a PHP-FPM Unix socket. (slides 95, 99)

These depend on version and config; Apache has released fixes. (general knowledge)

## Citations

- Confusion Attacks = Confusion Attacks: Exploiting Hidden Semantic Ambiguity in Apache HTTP Server (Orange Tsai)

Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-ssrf`, `bugbounty-rce`, `bugbounty-ssti`, `bugbounty-path-traversal`, `bugbounty-file-upload`, `bugbounty-xxe`, `bugbounty-deserialization`, `bugbounty-request-smuggling`, `bugbounty-http-headers`, `bugbounty-other-injection`

# Bug bounty skills

Agent skills for authorized bug bounty, web, API, Android and iOS testing. One small skill per topic,
written from books and write-ups with page citations. Lines marked `Note:` or `(general knowledge)`
do not come from a source. Payloads taken from books have not been tested, so verify them.

Lines marked `Field` come from the author's own authorized testing. Targets are never named. These skills are
split into test cases that say what counts as a bug and what counts as safe.

Use them only on targets you own or are authorized to test.

## Install

```bash
git clone https://github.com/ParamJani21/bugbounty-skills.git
cd bugbounty-skills
./install.sh              # link into Claude Code, Codex, Pi, Gemini and the shared ~/.agents folder
./install.sh --uninstall  # remove the links
```

An agent's skills folder must already exist. Restart any open agent afterwards.
The folders hold links, so keep the clone where it is.

## Layout

| Path | What it is |
|---|---|
| `skills/` | The skills that get installed. Two include a small script |
| `book-skills/` | Per-book working notes, not installed |
| `BOOKS.md` | Sources and how to add a book |
| `checklist.txt` | Which books have been screened |
| `extract_book.py`, `check_duplicates.py` | Helpers for adding books |

The books themselves are not included. New books are turned into notes with
[book-to-skill](https://github.com/virgiliojr94/book-to-skill), which is cloned separately.

## Skills

| Skill | Use for |
|---|---|
| `bugbounty-access-control` | Broken access control on authorized targets. Use for IDOR, BOLA, privilege escalation, 403 bypasses, forced browsing, and information disclosure. |
| `bugbounty-account-takeover` | Account takeover testing for authorized targets. Use for login, lockout, username enumeration, password reset, email change, and MFA, 2FA or OTP bypass. |
| `bugbounty-ai-llm` | AI feature testing for authorized targets. Use for chatbots, LLM apps and agents: prompt injection, tool abuse, unsafe output, data leaks, and system prompts. |
| `bugbounty-android` | Android app testing for authorized targets. Use for APK decompiling, manifest review, exported components, deep links, WebViews, local storage, hardcoded secrets, and proxy setup. |
| `bugbounty-android-dynamic` | Android runtime testing for authorized targets. Use for Frida, Objection, certificate pinning, root detection, Flutter traffic, native hooks, and smali patching. |
| `bugbounty-api` | API testing for authorized targets. Use for REST and SOAP APIs, OpenAPI or Swagger specs, endpoint mapping, API keys, BOLA, mass assignment, and old API versions. |
| `bugbounty-binary` | Finding memory-safety bugs in native programs on authorized targets. Use for C and C++ review, buffer overflows, integer bugs, fuzzing, and crash triage. |
| `bugbounty-business-logic` | Business logic flaws on authorized targets. Use for skipped steps, workflow abuse, trust in client values, limits, and features used in unintended ways. |
| `bugbounty-clickjacking` | Clickjacking and UI redressing on authorized targets. Use for framing checks, X-Frame-Options, frame-ancestors, and frame-busting bypasses. |
| `bugbounty-client-side-sweep` | Browser sweep for authorized targets. Use to list postMessage listeners, prototype pollution, and framing on many pages with a real headless browser before testing by hand. |
| `bugbounty-content-discovery` | Finding hidden pages and inputs on an authorized web app. Use for directory and file brute-forcing, wordlists, virtual hosts, JavaScript analysis, parameter discovery, and sorting responses. |
| `bugbounty-cookie-tossing` | Cookie tossing on authorized targets. Use when you can set a cookie from a subdomain, header injection or XSS, and want to turn it into XSS, login CSRF or a broken security check. |
| `bugbounty-cors` | Cross-origin data theft on authorized targets. Use for CORS misconfiguration, same-origin policy, JSONP, cross-site script inclusion (XSSI), ORB, and data in browser storage. |
| `bugbounty-crlf-redirects` | CRLF injection in redirects on authorized targets. Use for %0d%0a in a path, injected Set-Cookie headers, HTTP/1.1 against HTTP/2 differences, and deciding real impact. |
| `bugbounty-crypto-tls` | Weak TLS and cryptography on authorized targets. Use for TLS configuration, client certificate checks, padding oracles, weak encryption, signatures, and predictable randomness. |
| `bugbounty-cspt` | Client-side path traversal (CSPT) on authorized targets. Use when a route or URL value reaches a fetch path in frontend code, and for CSPT to CSRF or XSS chains. |
| `bugbounty-csrf` | CSRF testing for authorized targets. Use for missing or weak CSRF tokens, SameSite cookies, forged requests, login CSRF, and cross-site WebSocket hijacking. |
| `bugbounty-deserialization` | Insecure deserialization on authorized targets. Use for serialized PHP, Java, Python, Ruby and .NET objects, gadget chains, and signed blobs such as ViewState. |
| `bugbounty-electron` | Electron desktop app testing for authorized targets. Use for app.asar review, nodeIntegration, sandbox, preload scripts, webview, custom protocol handlers, openExternal, and turning XSS into code execution. |
| `bugbounty-exposed-services` | Checking exposed files, panels and services on an authorized target. Use for .git folders, backup files, admin interfaces, open ports, default installs, and risky HTTP methods. |
| `bugbounty-file-upload` | File upload testing for authorized targets. Use for extension, content-type and magic-byte bypasses, SVG and ZIP uploads, web server config files, and upload to XSS or code execution. |
| `bugbounty-graphql` | GraphQL testing for authorized targets. Use for introspection, schema recovery, resolver authorization, batching, aliases, and query depth. |
| `bugbounty-http-headers` | Host header attacks, CRLF injection and response splitting on authorized targets. Also use for HTTP parameter pollution, verb tampering and method override. |
| `bugbounty-http2-probes` | Safe HTTP/2 downgrade smuggling probes for authorized targets. Use for H2.TE, H2.CL and header line breaks over HTTP/2, with a small script and rules for reading the result. |
| `bugbounty-ios` | iOS app testing for authorized targets. Use for IPA and Info.plist review, local storage, Keychain, data leaks, URL schemes, universal links, WebViews, ATS and certificate checks, and proxy setup. |
| `bugbounty-ios-dynamic` | iOS runtime testing for authorized targets. Use for Frida and objection on iOS, certificate pinning bypass, jailbreak detection, client-side login checks, method tracing and repackaging. |
| `bugbounty-iot-firmware` | Router and IoT firmware testing for authorized targets. Use for getting, unpacking, emulating and reversing firmware, and checking update validation. |
| `bugbounty-jwt-sessions` | Token and session testing for authorized targets. Use for JWT signature and claim flaws, session fixation, cookies, logout, and token lifetime. |
| `bugbounty-login-csrf` | Login CSRF and single sign-on ticket testing for authorized targets. Use for reusable login tickets, unsigned social login state, forced account switching, and session planting. |
| `bugbounty-method` | Bug bounty planning. Use when choosing a program, reading its policy, planning or prioritising tests, taking notes, getting unstuck, building bug chains, or finding public write-ups for a bug class. |
| `bugbounty-mobile-oauth` | App login testing for authorized targets. Use for OAuth codes sent to custom URL schemes, deep link callbacks, scheme hijacking, and return addresses taken from mobile or desktop apps. |
| `bugbounty-network-protocols` | Testing apps that do not use normal web traffic, on authorized targets. Use for thick clients, custom TCP or UDP protocols, capture, proxying, decoding, and replay. |
| `bugbounty-nginx-misconfig` | Nginx and Envoy misconfiguration tests for authorized targets. Use for off-by-slash alias traversal, decoded $uri, blocked paths such as /metrics, and path normalization. |
| `bugbounty-oauth-code-leak` | Stealing OAuth codes from the page address on authorized targets. Use for return_url prefix checks, dot-dot paths, codes in the fragment, and landing pages that leak location.href. |
| `bugbounty-oauth-saml` | Single sign-on testing for authorized targets. Use for OAuth, OpenID Connect, redirect_uri, state, SAML assertions, and SCIM provisioning. |
| `bugbounty-open-redirect` | Open redirect testing for authorized targets. Use for redirect parameters, URL validation bypasses, Referer redirects, and chaining a redirect into OAuth or SSRF. |
| `bugbounty-osint-leaks` | Finding leaked data about an authorized target in public places. Use for Google and GitHub dorking, OSINT, secrets in code repositories, and exposed cloud storage buckets. |
| `bugbounty-other-injection` | Less common injection types on authorized targets. Use for LDAP, XPath, XML tag, SSI and ESI, IMAP and SMTP, format string, and LaTeX injection. |
| `bugbounty-parser-waf` | Bypassing checks because two components read input differently, on authorized targets. Use for path normalization, MIME and Unicode confusion, file type detection, and web application firewall (WAF) gaps. |
| `bugbounty-path-traversal` | Path traversal and file inclusion on authorized targets. Use for reading or writing files outside a folder, LFI, RFI, view-folder writes, and symlink races. |
| `bugbounty-payments` | Payment testing for authorized targets. Use for price tampering, currency, rounding, payment callbacks, coupons, gift cards, points, and refunds. |
| `bugbounty-poc-evidence` | Building proof for a bug report on authorized targets. Use for PoC pages and scripts, two-account setups, clean browser profiles, screenshots, redaction, and packing the email with attachments. |
| `bugbounty-postmessage` | postMessage and window bugs on authorized targets. Use for message listeners, origin checks, targetOrigin, window.open names, and iframe messaging. |
| `bugbounty-prototype-pollution` | Prototype pollution on authorized targets, client-side and server-side (Node.js). Also use for DOM clobbering and CSS injection. |
| `bugbounty-proxy-headers` | Forwarded header tests for authorized targets. Use for X-Forwarded-Host redirects, header-based open redirects, method override, Host confusion, and deciding whether a reflected host matters. |
| `bugbounty-race-conditions` | Race condition testing for authorized targets. Use for limit overruns, double spending, single-use codes, parallel requests, and single-packet attacks. |
| `bugbounty-rate-limits` | Missing or weak rate limits on authorized targets. Use for rate limit bypasses, CAPTCHA flaws, and showing impact from unlimited attempts. |
| `bugbounty-rce` | Command injection and code injection on authorized targets. Use for remote code execution (RCE), shell metacharacters, blind command injection, eval, and safe proof of execution. |
| `bugbounty-recon` | Attack surface mapping on an authorized target. Use for scope mapping, subdomains, DNS, live hosts, ports, fingerprinting, known CVE checks, subdomain takeover, and recon automation. |
| `bugbounty-reporting` | Bug bounty reporting. Use when deciding whether a bug is worth reporting, writing or improving a report, rating severity, stating impact, or replying to triage. |
| `bugbounty-request-smuggling` | HTTP request smuggling and desync on authorized targets. Use for CL.TE, TE.CL, TE.TE, HTTP/2 downgrade, Expect: 100-continue, and proxy parsing differences. |
| `bugbounty-session-lifecycle` | Session ending tests for authorized targets. Use for logout, revoked devices, password change, old cookies that work again after a new login, and sessions shared between sites. |
| `bugbounty-source-review` | Finding vulnerabilities by reading source code. Use for secure code review, dangerous functions, framework pitfalls, hardcoded secrets, tracing input to sinks, and suggesting fixes. |
| `bugbounty-sql-injection` | SQL and NoSQL injection testing for authorized targets. Use for error, union, blind, time-based and second-order injection, ORM injection, and sqlmap. |
| `bugbounty-ssrf` | SSRF testing for authorized targets. Use when a server fetches a URL: webhooks, imports, PDF and image fetchers, cloud metadata, blind SSRF, and URL filter bypasses. |
| `bugbounty-ssti` | Server-side template injection (SSTI) on authorized targets. Use for Jinja2, Twig, Freemarker, ERB and other template engines, and format string evaluation in Python or LLM apps. |
| `bugbounty-supply-chain` | Supply chain checks on authorized targets. Use for npx confusion, unclaimed package names, and CI or build agent exposure. |
| `bugbounty-test-controls` | Making test results trustworthy on authorized targets. Use for control requests, incomplete scans, random page versions, 200 responses that changed nothing, and separating "safe" from "not tested". |
| `bugbounty-verbose-errors` | Error message testing for authorized targets. Use for stack traces, internal host names, debug pages, and turning a small information leak into a useful lead or an honest low-severity report. |
| `bugbounty-web-cache` | Web cache poisoning and web cache deception on authorized targets. Use for unkeyed headers, cache keys, CDN behavior, and private pages stored in a cache. |
| `bugbounty-websocket` | WebSocket testing for authorized targets. Use for wss endpoints, cross-site WebSocket hijacking, Origin checks, close codes, and reading another user's data over a socket. |
| `bugbounty-wireless` | Wireless and embedded device testing on equipment you own or are authorized to test. Use for Bluetooth, radio input parsing, and Wi-Fi client isolation. |
| `bugbounty-xss` | Cross-site scripting (XSS) testing for authorized targets. Use for reflected, stored, blind and DOM XSS, client-side template injection, and proving XSS impact. |
| `bugbounty-xss-bypass` | Getting XSS to run when something blocks it, on authorized targets. Use for filter, sanitizer and WAF bypasses, Content Security Policy (CSP) bypass and nonce leaks, web workers, and payloads without parentheses. |
| `bugbounty-xxe` | XXE testing for authorized targets. Use when an app parses XML, SVG, DOCX or SOAP: external entities, blind XXE, XInclude, and XXE to file read or SSRF. |

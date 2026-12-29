---
name: bugbounty-request-smuggling
description: >
  HTTP request smuggling and desync on authorized targets. Use for CL.TE, TE.CL, TE.TE, HTTP/2 downgrade, Expect: 100-continue, and proxy parsing differences.
---

# Bug bounty: request smuggling

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Safety first

Smuggling poisons a connection that the front end may share between users. Any probe that leaves bytes behind can hit a stranger's request.

- Read the program rules. Many ban smuggling tests on production or want notice first `(general knowledge)`.
- Start with timing probes that leave nothing behind. Move to a poisoning probe only when timing is positive, at a quiet hour, a few requests at a time `(general knowledge)`.
- If a probe changes a response but not the one you sent to catch it, another user was hit. Stop there (Desync Notes p.7).
- Never store, reflect or log the next visitor's request, and never poison a shared cache entry. Desync Notes p.9-14 describe these as exploitation; report them as potential impact only.

## Request smuggling

Two servers in a chain disagree about where a request ends. The leftover bytes become the start of the next request on that connection (Desync Notes p.1-2; Smuggling 2020 p.4-8).

| Name | Front end uses | Back end uses |
|---|---|---|
| CL.TE | `Content-Length` | `Transfer-Encoding` |
| TE.CL | `Transfer-Encoding` | `Content-Length` |
| TE.TE | both support it, but one ignores a disguised header | |
| CL.CL | one copy of a repeated length | the other copy |

(Desync Notes p.2; CL.CL in Smuggling 2020 p.5-8 and WSTG p.324)

### What to look for

- Any chain: CDN, load balancer, cache, WAF, then application server. Clues: `Via`, `X-Cache`, mixed `Server` values `(general knowledge)`.
- Hosts and paths that route to different back ends. Test each route, because only one may be affected `(general knowledge)`.
- Static files and redirects, which are good candidates for the CL.0 variant below `(general knowledge)`.

### Detecting with timing

Turn off automatic `Content-Length` updates in your client. Line endings are CRLF and count as two bytes; chunk sizes are hexadecimal and exclude the chunk's trailing CRLF (Desync Notes p.2).

**1. CL.TE first.** The front end forwards four bytes, and a chunk-reading back end waits for the rest:

```
POST / HTTP/1.1
Host: TARGET
Transfer-Encoding: chunked
Content-Length: 4

1
A
0
```

(Desync Notes p.4-5)

**2. TE.CL only if step 1 is negative.** The front end stops at the zero chunk, and a length-reading back end waits for a sixth byte. The body is `0`, a blank line, then `X`:

```
POST / HTTP/1.1
Host: TARGET
Transfer-Encoding: chunked
Content-Length: 6

0

X
```

(Desync Notes p.5-6). The order matters: on a CL.TE chain this second probe leaves `X` on the shared connection and can break someone's request `(general knowledge)`.

**3. Repeat with a control** that has a correct length. You want a consistent gap over several tries `(general knowledge)`. An immediate 400 from a different server than usual is also a hint that the two hops parse differently (Desync Notes p.5).

### Confirming with a differential probe

Send an attack request whose leftover asks for a path that does not exist, then a normal request. A 404 on the normal one confirms it (Desync Notes p.3, p.6). For CL.TE the leftover looks like this, with no trailing newline:

```
0

GET /YOUR-RANDOM-PATH HTTP/1.1
X-Ignore: x
```

`X-Ignore` swallows the next request line. To get a usable result:

- Use separate connections for the attack and the normal request. On one connection the result proves nothing (Desync Notes p.6).
- Keep URL and parameter names the same so both reach the same back end (Desync Notes p.6).
- Send the normal request at once, since you are racing real traffic. A load balancer can also split the pair, so a miss is not a clear negative (Desync Notes p.6).
- Prefer staging, or a local copy of the same versions `(general knowledge)`.

Note: the sample Turbo Intruder scripts in Desync Notes p.15-17 send one attack and 14 follow-ups over several connections. On a busy site the leftover may still land on somebody else.

### Variants worth trying

- **Disguised `Transfer-Encoding`:** `xchunked`, a space before the colon, a tab before the value, a leading space, a second header with a junk value, or a folded line (Desync Notes p.4).
- **Repeated `Content-Length`** with two values (Smuggling 2020 p.5-8).
- **Junk after the header name:** `Content-Length abcde: 3`. One hop ignored it and the other honoured it (Smuggling 2020 p.12).
- **Bare CR before the name:** `[CR]Content-Length: 39` (Smuggling 2020 p.17).
- **Odd length values:** `+1234` or `12 34` (Smuggling 2020 p.38-39). The slides had no working pair for these, so treat them as fingerprinting probes.
- **Hop-by-hop removal:** `Connection: Content-Length` may make a proxy drop that header before forwarding (Desync Notes p.7).
- **WAF gaps:** older OWASP CRS missed smuggling bodies sent as `text/plain`, or with `HTTP/1.2` inside (Smuggling 2020 p.14-16). Both were reported and fixed in CRS 3.3.0 (p.20).
- **Empty header name:** a line that is only `:x` placed before `Content-Length`. HAProxy 2.7.1 dropped the header after it but forwarded the body, so the back end read the body as a new request. Fixed as CVE-2023-25725 (Gudifu p.6, p.10-12). Lab only, or check the version: it needs a real leftover request to confirm.
- **CL.0 and 0.CL:** one hop ignores the body length completely, so no `Transfer-Encoding` is needed. **TE.0** is the chunked equivalent `(general knowledge)`. In CL.0 the front end trusts the length and the back end assumes no body, so the body can become the next request. In 0.CL it is the reverse: the back end waits for a body that never comes, which often deadlocks and needs extra conditions to exploit (Expect 100 p.6).
- **Client-side desync:** the server ignores a POST body on a kept-alive connection, so a victim's own browser can be desynced from another site. You can test it wholly on your own browser and connection, which makes it the safest variant `(general knowledge)`.

### `Expect: 100-continue`

**Normal behaviour.** The client sends headers only and waits. The server answers `100 Continue`, meaning "send the body", or a final status such as 401 or 413. A 100 says nothing about success (Expect 100 p.2-3). This adds a pause in the middle of a request, and each hop must track it the same way. Desync can come from this connection state as well as from length parsing (Expect 100 p.4, p.12).

**Where it breaks:**

- **Early final response.** The server answers before reading the body. It must then read the whole body or close the connection; otherwise the unread bytes can be taken for the next request (Expect 100 p.4, p.11).
- **Only one hop acts on the header.** Reported examples from 2025 research (Expect 100 p.7):

  | Header sent | Result | Where |
  |---|---|---|
  | `Expect: 100-continue` | 0.CL | a T-Mobile test domain |
  | `Expect: y 100-continue` | 0.CL | GitLab |
  | `Expect: 100-continue` | CL.0, then other users' responses returned | Netlify CDN |

  These are past findings, not current bugs (Expect 100 p.7).
- **Folded header plus `OPTIONS` with a body.** Akamai's first server joined a folded `Expect` onto one line but did not act on it, and a second bug mishandled some `OPTIONS` bodies. Together they let a request hide in the body. Fixed across the network as CVE-2025-32094 (Expect 100 p.8).

**Safe testing** `(general knowledge)`:

1. Get permission for desync testing first. On a vulnerable chain even a well-formed `Expect` request with a body can upset a shared connection.
2. Start without a body: send a `GET` with no `Content-Length`, with and without `Expect`. Compare status, `Server` and headers. A 417, or extra headers that the front end normally removes, shows how the hops treat it.
3. Next, send a small, correct body to a harmless endpoint, once each with no `Expect`, the valid value, and one altered value. Keep the length correct and put nothing in the body that looks like a request.
4. Send one at a time, with pauses. A repeatable hang seen only with `Expect` is a lead for 0.CL. An unexpected error on your own next request is a lead for CL.0.
5. Move to a lab copy or staging to confirm. If you ever receive a response that is not yours, stop, do not save its contents, and report it.

Check your client: curl adds `Expect` by itself to large HTTP/1.1 uploads. Remove it with `-H 'Expect:'` to get a clean control `(general knowledge)`.

**Match versions, never trigger.** Two Go bugs reached through `Expect` cause denial of service: CVE-2024-24791, where a final response left the connection unusable for the next request (fixed in 1.21.12 and 1.22.5; Expect 100 p.9), and CVE-2020-15586, a data race that could crash `ReverseProxy` and Cloud Foundry's Gorouter (fixed in 1.13.13 and 1.14.5; Expect 100 p.10).

**Not a bug:**

- The header being accepted. `Expect` alone is not a vulnerability (Expect 100 p.12).
- No 100 at all: a server may skip it if some of the body has already arrived (Expect 100 p.4).
- A client that sends the body after waiting without an answer. The standard allows it (Expect 100 p.4).
- A 100 followed by a final status. That is one response cycle, not two answers (Expect 100 p.3).
- A hang while you withhold a body you declared `(general knowledge)`.

**Fix to suggest:** patch each hop, decide which hop handles `Expect`, close the connection after an early response with an unread body, and use HTTP/2 through to the origin. Converting back to HTTP/1.1 brings the risk back (Expect 100 p.11).

### HTTP/2 downgrade `(general knowledge)`

HTTP/2 carries its own lengths, so it is unambiguous until a front end rewrites it as HTTP/1.1 for the back end.

- **H2.CL:** send a `content-length` that disagrees with the real body.
- **H2.TE:** send `transfer-encoding: chunked`, which HTTP/2 forbids, and see if it is passed on.
- **CRLF in a header value or name:** binary framing permits it, and a careless rewrite turns one header into two, or into a new request. Pseudo-headers such as `:path` can also carry spaces or newlines.
- **Hidden HTTP/2:** some servers speak it without advertising it in ALPN. Force it.
- **Request tunnelling:** if back-end connections are not shared between clients, you can still hide a second request from the front end. It stays on your own connection.
- **h2c upgrade:** a proxy that forwards `Upgrade: h2c` may hand you a raw tunnel past its rules.

For HTTP/2 framing used against WAFs, see `bugbounty-parser-waf`.

- **NGINX before 1.17.7 (CVE-2019-20372).** If `error_page` points to a full URL, the body of a GET may be read as a second request. That can reach a host or path that the front end hides. (WHA pp.401-403)

### Tooling

- Burp's HTTP Request Smuggler extension and `defparam/smuggler` for detection; `t-reqs` fuzzes a local proxy and server pair for new disagreements (Desync Notes p.18).
- Turbo Intruder for tightly timed pairs (Desync Notes p.15-17).
- Scanners may send poisoning probes, so check the settings first `(general knowledge)`.

## Parsing discrepancies beyond body length

Smuggling is one result of two servers reading a request differently. The request line and headers matter too, and those tests leave no bytes behind (Gudifu p.1, p.5-9). The behaviour below was seen in near-default configurations of Apache httpd 2.4.54, NGINX 1.22.1, H2O 2.2.6, ATS 10.0.0, HAProxy 2.7.1 and Envoy 1.24.1 (Gudifu p.4-5). Later versions may differ, so use it as a list of questions, not as facts about a target.

### Which types matter

| Difference | Seen in the lab | Can lead to |
|---|---|---|
| Extra slash, `//admin` | Apache and NGINX collapse it, ATS removes one, others pass it on (p.6) | Rule bypass, the most common type (p.9) |
| Encoded letter, `/%61dmin` | Apache and NGINX decode before forwarding, others do not (p.6) | Rule bypass (p.9) |
| Junk before the path, `@/admin` or `http:/admin` | HAProxy forwards it; ATS or Apache behind it strips the prefix (p.9) | Rule bypass |
| Encoded slash, `/foo%2fbar` | ATS cached it as `/foo/bar`, Apache answered 404 (p.9) | Cached error for a real page |
| Absolute URI with another `Host` | Most use the URI's host, H2O keeps `Host`, HAProxy rejects a mismatch (p.5) | Host confusion |
| Two `Host` lines | H2O uses the second, Envoy joins them with a comma, others refuse (p.6) | Host confusion |
| Line without a colon, or a folded line | Dropped, joined, rejected, or turned into a new header (p.6-7) | Hidden or altered headers |
| Odd chunk sizes, very large lengths, `Expect` with a body | Body dropped, rebuilt or passed on (p.7-8) | Body length mismatch |

(Pages are Gudifu.) The paper demonstrated rule bypass, cache poisoning and smuggling. The host, header and remaining body rows are differences it recorded, not working attacks.

### Testing safely on an authorized target

- **Path rules first.** Find a path the front end blocks, then send single GET requests with one change each: extra slash, one encoded letter, a prefix (method from Gudifu p.9). These carry no body and cannot desync a connection `(general knowledge)`. More variants are in `bugbounty-access-control`.
- **Send the raw target unchanged.** Many clients tidy the path before sending: use `curl --path-as-is`, and `--request-target` for absolute or `@` forms `(general knowledge)`.
- **Compare against controls:** the blocked path itself and a random path. A different error page, `Server` header or status shows which hop answered `(general knowledge)`.
- **A cleaned-up path does not mean the rule saw it that way.** ATS trimmed `//admin` to `/admin` before forwarding, yet its block rule still missed, probably because trimming came after the check (Gudifu p.9-10). Test the rule, not only the echo.
- **Do not test cached errors on a live page.** A cached 404 is a denial of service for everyone. The paper did this in a lab with error caching switched on (Gudifu p.9). On a real target, use only a page and cache key that belong to you, or describe the risk from the versions `(general knowledge)`.
- **Known fixes to match against versions:** CVE-2023-25725 for HAProxy, CVE-2023-33934 for ATS (Gudifu p.11-12).

### Lab only: comparing two servers

Use this on local copies of the target's stack, never on production.

1. Run each proxy in front of a small server that logs the raw request it receives and answers 200 (Gudifu p.2-4).
2. Send the same input to every proxy and list what each one added, changed or removed, across the request line, headers and body (Gudifu p.4).
3. Ignore changes that all of them make. Start with behaviour that only one or two servers show, and skip trivial edits such as added spaces (Gudifu p.4).
4. Compare headers as well as body size. HAProxy and ATS forwarded the same body in the empty-name case; only the missing `Content-Length` gave it away (Gudifu p.10).
5. Note inputs where one server forwards and the other returns a cacheable error such as 404, 405, 414 or 501 (Gudifu p.5, p.8).
6. Chain the promising pair and confirm the effect: blocked content served, wrong response cached, or a follow-up request broken (Gudifu p.9-10).

Gudifu automates this for HTTP/1 with coverage-guided fuzzing, but needs source code to instrument, so closed CDNs are out of its reach (Gudifu p.2, p.10-11). Its fuzzing traffic is for the lab only `(general knowledge)`.

## CRLF in the URL becomes desync

If a front end copies a decoded path into the upstream request, `%0d%0a` adds headers or a whole request. (CRLF Desync pp.60-62)

- **Probe:** `/%20HTTP/1.1%0d%0aContent-Length:%207%0d%0aX:%20x`. A later request on the same connection that breaks (400) suggests the back end waits for the bytes you declared. (CRLF Desync p.59) Use only your own connection.
- **Browser-powered:** a `Content-Length` added this way can be triggered by a plain navigation from another site, turning it into an attack on visitors. (CRLF Desync pp.60-63)
- **Behind a 403:** tunnelling a second request, sometimes with `Expect: 100-continue`, has reached blocked paths and returned headers the front end normally removes. (CRLF Desync pp.56-57)

## Newer triggers and ideas (2026)

- **Request treated as a response:** servers that share parser code may apply response rules to requests. `Content-Type: multipart/byteranges; boundary=x` on a request with `Content-Length` was the most successful new trigger. (HTTP Terminator pp.12, 21)
- Other triggers worth probing on your own connection: `HTTP/1.0` with `Transfer-Encoding`, `Expect :<tab>100-continue`, two `Content-Length` headers, `OPTIONS *?xyz` as an early response. (HTTP Terminator p.12)
- **Clean-request probe:** one unambiguous request that gets two replies suggests a parser another server will disagree with. (HTTP Terminator p.22)
- **Dangling byte:** a smuggled request missing its last byte makes response queue poisoning reliable. (HTTP Terminator p.16) It delivers other users' responses, so do not run it against live traffic unless the program explicitly allows it. (general knowledge)

## Proving impact

Aim for evidence that involves only your own requests:

1. **Timing pair plus one or two clean differential hits**, with raw bytes and timestamps.
2. **Front-end rule bypass.** Smuggle a request for a path the front end blocks (Desync Notes p.7-8). Request only a landing page, catch the response yourself, and take no action there.
3. **Front-end header disclosure.** A smuggled POST to a parameter that is echoed back can show headers the proxy adds to your own follow-up (Desync Notes p.8-9). The next request may not be yours, so do this only on an isolated or tunnelled connection `(general knowledge)`.
4. **Describe the rest.** Request capture, delivering reflected XSS without a click, redirecting script loads and cache poisoning (Desync Notes p.9-14) belong in the impact section as consequences. Offer to demonstrate them on staging.

The flaw lies between components, so owners may question it (WSTG p.324). Name both hops and say which one breaks the rules.

## False positives

- **Pipelining.** Seeing your embedded request answered on the same connection is not a desync unless the front end treated it as body. Retry across separate connections, or over HTTP/2, where an HTTP/1.1 response nested inside a response body is strong evidence `(general knowledge)`.
- **A slow or timed-out response** may be the front end itself waiting for your incomplete body. Compare against the control and check which server produced the error `(general knowledge)`.
- **A 400 or 501 for odd headers** shows strict parsing `(general knowledge)`.

## Chains

- Smuggling plus an on-site redirect built from `Host` gives a redirect to another domain, and with a cache it can become site-wide script control (Desync Notes p.11-14).
- Smuggling plus reflected XSS in a header removes the need for a victim to click (Desync Notes p.10-11).

## Citations

- HTTP Terminator = Can AI do novel security research? Meet the HTTP Terminator (James Kettle)

- CRLF Desync = CRLF-Powered Desync Attacks: Beheading HTTP Streams (slides by t0xodile and mastersplinter)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Desync Notes = HTTP Desync Attack notes (anonymous)
- Smuggling 2020 = HTTP Request Smuggling (Klein, 2020)
- Gudifu = Gudifu paper (lab tests of open-source proxies)
- Expect 100 = HTTP 100 Continue slides (Persian)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-ssrf`, `bugbounty-rce`, `bugbounty-ssti`, `bugbounty-path-traversal`, `bugbounty-file-upload`, `bugbounty-xxe`, `bugbounty-deserialization`, `bugbounty-http-headers`, `bugbounty-parser-waf`, `bugbounty-other-injection`, `bugbounty-http2-probes`

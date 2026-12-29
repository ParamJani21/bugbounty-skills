---
name: bugbounty-http-headers
description: >
  Host header attacks, CRLF injection and response splitting on authorized targets. Also use for HTTP parameter pollution, verb tampering and method override.
---

# Bug bounty: header and parameter tricks

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Response splitting (CRLF)

- **Look for** input copied into response headers, mostly `Location` and `Set-Cookie` (WSTG p.321-322).
- **Test** with a harmless header: `value%0d%0aX-Probe:%20abc`. The probe must appear as its own header in the raw response, not as text inside another `(general knowledge)`.
- **If the path part is encoded,** put the payload after a `?`, since some servers encode the path of `Location` but not the query (WSTG p.322).
- **Try variants:** only `%0a`, only `%0d`, or double encoding `(general knowledge)`.
- **Impact:** a planted cookie, or a second CRLF pair that starts a body and gives XSS. Splitting off a full second response to poison a cache is the classic case, but it takes careful header and boundary control (WSTG p.322-323). Prove with your own browser and never through a shared cache.
- Note: most current frameworks reject newlines in header values, so expect this in custom servers, old code and proxy rewrite rules.
- For the use of CRLF against CSP, see `bugbounty-xss-bypass`.
- **Outbound direction:** newlines in data the server puts into its own request can add headers or a second request to an internal service. Handle it like SSRF, see `bugbounty-ssrf` `(general knowledge)`.

- **Newlines blocked:** try `foo%00%0d%0abar`, `foo%250d%250abar`, `foo%%0d0d%%0a0abar`. (WAHH2 p.569)
- **Check the raw response in the proxy.** Page source and browser add-ons do not show injected headers. (WAHH2 p.569)

### Paid report patterns: CRLF

- **Cookie that stores your input.** Shopify's `last_shop` value went into `Set-Cookie` unfiltered. A first `Content-Length: 0` ended the real response, and a whole second one followed. $500, H1 106427. (Real-World pp.122-124) Look for "last visited", language and currency cookies. `(general knowledge)`
- **Filter that blocks `%0d` and `%0a`.** Send a Unicode character whose last byte is the one you need. If the server drops the high byte, a raw line break remains. Twitter, $3,500, H1 52042. (Real-World pp.124-128)

| You need | Character | Send |
|---|---|---|
| LF | U+560A | `%E5%98%8A` |
| CR | U+560D | `%E5%98%8D` |
| `<` | U+563C | `%E5%98%BC` |
| `>` | U+563E | `%E5%98%BE` |

  First probe: `%E5%98%8A%E5%98%8DX-Probe:%20abc`, then look for `X-Probe` as its own header in the raw response. Note: the order here is LF then CR, as in the report; also try CR then LF.
- **Turn it into XSS:** inject `content-type:text/html`, a blank `location:` and then the markup, so the browser renders the body instead of redirecting. (Real-World pp.127-128)
- The same truncation can beat other character filters, so try the `<` and `>` rows on XSS filters. `(general knowledge)`

## Host header attacks

- **Test:** change `Host` to a name you own and look for it in redirects, links, scripts and emails. The server may instead serve its default virtual host (WSTG p.327).
- **If `Host` is validated,** keep it correct and add `X-Forwarded-Host` (WSTG p.327-328). Also try `Forwarded`, `X-Host`, a second `Host` line, an absolute URL in the request line, and `TARGET:junk` in the port `(general knowledge)`.
- **Impact routes:** poisoned password reset links and poisoned caches (WSTG p.328), or access to an internal virtual host. Steps are in `bugbounty-account-takeover` and `bugbounty-web-cache`. Use your own mailbox and a cache-buster parameter.
- **Routing:** a proxy that connects to whatever `Host` names is an SSRF. See `bugbounty-ssrf` `(general knowledge)`.
- **False positive:** a redirect to your domain when you set your own `Host` header harms nobody. A victim's browser will not send that header, so you need a cache, an email or an internal route `(general knowledge)`.

## HTTP parameter pollution

Send the same name twice and see which copy each layer uses.

| Stack | Typical result for `a=1&a=2` |
|---|---|
| ASP and ASP.NET | `1,2` |
| PHP on Apache | `2` |
| Tomcat, Jetty | `1` |
| Python on mod_wsgi | `1` |

(WSTG p.233). Note: the table dates from 2009 and the framework decides, not the server. Django's `GET['a']` gives the last value, Flask's `args.get` the first, and Express returns an array.

- **Method:** request value A, then value B, then both together. If the third response differs from both, layers disagree and it deserves more work (WSTG p.234).
- **Check and use mismatch:** put your own object ID first and your second account's ID next, then swap them. Blogger once checked the first `blogID` and acted on the second (WSTG p.232-233).
- **Filter bypass:** on stacks that join values, split a blocked string over two copies (WSTG p.232).
- **Injected separator:** send `%26x=y` inside a value. If it decodes into links, forms or a back-end call, you can add parameters there (client-side case in WSTG p.235; back-end calls are `(general knowledge)`). Also try `%23` to cut off what follows `(general knowledge)`.
- **Mixed places:** repeat the name in query, body, JSON and cookie `(general knowledge)`.
- **False positive:** consistently taking the first or last value, with normal validation, is not a bug (WSTG p.234).

### Paid report patterns

- **Signed links.** Changing `uid` broke the signature. Adding a second `uid` in front kept it valid while the action used the other user: `?uid=VICTIM&uid=MINE&sig=...`. Try both orders on every unsubscribe, invite and download link. Twitter, $700. (Real-World pp.77-79)
- **Share buttons.** Add `&u=https://YOUR_HOST` or `&text=...` to a page's own URL, then read the generated share link. HackerOne, $500, H1 105953. (Real-World pp.75-76)
- **Display and action disagree.** With `screen_name=A&screen_name=B`, Twitter's pop-up showed A but followed B. Compare what the page shows with the form's `action`. (Real-World pp.79-82)
- **Unneeded parameters.** Add a parameter from one feature to a sibling feature; the like pop-up accepted `screen_name`. When one endpoint falls, test its whole family. (Real-World p.82)
- **Positional arguments.** If the server appends its own value to a list, an extra parameter may take its place, such as `from` on a transfer. (Constructed example, Real-World pp.71-73)

### Adding parameters to a back-end request

The front end may copy your value into its own request to an internal service. (WAHH2 pp.429-433)

1. Append `%26foo%3dbar`, then `%3bfoo%3dbar`, then `%2526foo%253dbar` to each parameter.
2. Keep those where the app acts as if the value had not changed. The extra part may have become a separate parameter.
3. Inject a name you know with a new value, such as `FromAccount=MINE%26Amount%3d1`. Try it early and late in the request, since the first or the last copy may win.
4. Then try names that the front end sets for itself, such as a "funds cleared" flag.

- **Pretty URLs.** `/pub/user/NAME` may be rewritten to `user.php?mode=view&name=NAME`. Request `/pub/user/NAME%26mode=edit`. (WAHH2 p.432)
- **No error does not mean no bug.** Unknown extra parameters are usually ignored, so names from docs or open source code matter. (WAHH2 p.430)

## Verb tampering and method override

Per-method access checks are covered in `bugbounty-access-control`. In addition:

- **HEAD and made-up verbs:** on a page that redirects to login for GET, try `HEAD` and a nonsense method such as `CATS`. A 200 that is not the login page suggests the rule lists methods (WSTG p.112). Do not send state-changing URLs this way except to your own test data; WSTG p.113 shows how such requests can create an admin.
- **Override headers:** when DELETE or PUT gives 405, repeat as an allowed method with `X-HTTP-Method`, `X-HTTP-Method-Override` or `X-Method-Override` (WSTG p.113-114). Try `_method=DELETE` as a parameter too `(general knowledge)`. This can also slip past a proxy rule.
- **PUT upload:** `PUT /unique-name.html` with harmless text, then GET it (WSTG p.112). Pick a name that cannot overwrite anything, and delete it afterwards.
- **TRACE:** it echoes request headers (WSTG p.113). Note: current browsers refuse to send TRACE from script, so report it only if the echo reveals headers added by a proxy.
- **False positive:** a 200 for a strange verb that returns the public or login page `(general knowledge)`.

## Delimiter injection into internal headers

A `;` or CRLF in a value that lands in an internal `key=value` header can overwrite trusted fields. One case went from a `git push -o` option to code execution by overwriting `rails_env` and hook settings (CVE-2026-3854). (Header Injection article pp.6-9)

- Ask whether you can overwrite a field, not only add one; "last value wins" makes it silent. (Header Injection article p.9)
- Fields to look for: `env`, `mode`, `role`, `admin`, sandbox flags, paths. Trace which decision each drives. (Header Injection article p.9)

## Citations

- Header Injection article = I Was Treating Header Injection as Low-Impact (Abhishek Meena)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-ssrf`, `bugbounty-rce`, `bugbounty-ssti`, `bugbounty-path-traversal`, `bugbounty-file-upload`, `bugbounty-xxe`, `bugbounty-deserialization`, `bugbounty-request-smuggling`, `bugbounty-parser-waf`, `bugbounty-other-injection`, `bugbounty-crlf-redirects`, `bugbounty-proxy-headers`

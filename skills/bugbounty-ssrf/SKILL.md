---
name: bugbounty-ssrf
description: >
  SSRF testing for authorized targets. Use when a server fetches a URL: webhooks, imports, PDF and image fetchers, cloud metadata, blind SSRF, and URL filter bypasses.
---

# Bug bounty: server-side request forgery

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What to look for

- **Features that fetch for you:** webhooks, upload-by-URL, link previews and thumbnails, document and image processors, proxy endpoints (Bootcamp p.242-243). Webhook settings often sit in a developer portal rather than the main UI (Bootcamp p.242). API consoles there are strong candidates, and they often display the response, which makes proof easier (Zseano p.26, p.47).
- **Less obvious fetchers:** URLs inside uploaded XML or PDF files, hidden API endpoints that take a URL, and input placed into HTML that the server later renders (Bootcamp p.242).
- **Page and file parameters:** `?page=about.php` style loaders may accept a full URL or `file://` (WSTG p.171, p.333-334). URLs in headers and cookies count too (WSTG p.334).
- **Delayed fetches:** data submitted now may be fetched later in a report, invoice or order that only staff see (WSTG p.334). Leave the listener running and note the submission time.
- **File processing:** HTML-to-PDF and image rendering, SVG, video playlists handled by ffmpeg, and XML-based office files (Tips image 4).
- **Reverse proxies and load balancers:** routing can be influenced by an absolute or `@host` request target, or by Host, Referer and X-Forwarded-For (Tips image 4).
- **Parameter names:** `url`, `uri`, `link`, `dest`, `redirect`, `next`, `path`, `data`, `site`, `domain`, `callback`, `feed`, `host`, `port`, `to`, `out`, `view` (Tips images 4, 17).
- **Your own traffic history:** search the proxy for `url=` and similar (Playbook 2 p.69). Archived URLs with redirect-style parameters are candidates too (Playbook 1 p.103).
- **JavaScript files:** extract endpoints and parameter names, then test the plausible ones with your callback URL (Tips image 35).
- **Known products:** Adobe AEM has a history of SSRF, and the aem-hacker scanner needs a public callback host (Playbook 1 p.170).
- **Hosting:** note whether the host sits on AWS, Azure or Google Cloud, since that changes possible impact (Playbook 1 p.46, p.121).

## How to test

1. **Set up a listener first.** Use Burp Collaborator, a web host whose logs you can read, or `nc -lp 8080` on a public machine (Bootcamp p.245). A cheap VPS avoids opening ports at home (Playbook 1 p.15). Give each parameter its own hostname or path so you know which one fired `(general knowledge)`.
2. **Submit your callback URL.** Record source IP, method, headers and user agent. Outbound requests can leak internal IPs, headers and software versions (Bootcamp p.254).
3. **Try internal addresses:** `127.0.0.1`, `localhost`, `0.0.0.0`, then common private ranges (Bootcamp p.244). Include the scheme and vary the port.
4. **Read the response for proof of origin:** a service banner, an internal page or a telling error. Pointing an image fetcher at port 22 may return the SSH banner inside the error (Bootcamp p.244-245).
5. **If blind, compare behaviour.** Request one port likely open and one likely closed, and compare status and time (Bootcamp p.245-246). A closed port usually fails fast; a filtered one tends to hang (Bootcamp p.246). Timings vary between networks, so look for consistent differences rather than fixed values (Bootcamp p.254).
6. **Test which schemes work.** `file:` for local files, `dict:`, `gopher:`, `ftp:`, `tftp:`, `ldap:`, and `jar:` or `netdoc:` on Java (Tips image 4). For a file check, read `/etc/hostname`, not secrets. Note: support depends on the client library. Many reject everything except HTTP(S), and `netdoc:` works only on old Java versions.
7. **Rendered HTML.** If the server renders your HTML, an `<img>` or `<iframe>` pointing at your callback shows whether it fetches, and whether output is visible in the PDF or image `(general knowledge)`. If those tags are stripped, try `<base>`, `<script>` or a CSS `url()`. An iframe to a `file://` path tests local reads (WSTG p.334).

SSRFmap can automate parts of this (Bootcamp p.246). Review what it sends first, because some modules attack internal services `(general knowledge)`.

### The web server as a proxy

- Put a full address in the request line: `GET http://YOUR-HOST/ HTTP/1.1`. Try `CONNECT YOUR-HOST:80` too. (WAHH2 p.718)
- **False positive:** many servers ignore the host part and send their own page. Check that the content really comes from your host. (WAHH2 p.718)
- Then, if the rules allow, try one harmless internal address or a port on `127.0.0.1`. (WAHH2 p.718, p.883)
- **Load balancer cookies** can hold a server address. If you can change it, the balancer may connect where you say. (WAHH2 p.663)

## Bypasses

### Blocklists

- **Redirect from a host you control.** The submitted URL looks harmless and your server answers with `Location: http://127.0.0.1/` (Bootcamp p.248). One API console checked only the typed URL, so a redirect reached internal services (Zseano p.66). Try 301, 302, 303, 307 and 308, chained redirects, and a redirect that changes scheme (Tips image 4). 307 and 308 keep the method and body `(general knowledge)`.
- **DNS pointing inside.** Set an A or AAAA record on your domain to an internal address (Bootcamp p.248-249). Public helpers such as `localtest.me` already resolve to loopback (Tips image 4). Note: Tips also lists `xip.io`, which is gone; `nip.io` and `sslip.io` are replacements.
- **DNS rebinding.** The name resolves to a public address during the check and an internal one during the fetch; `1u.ms` helps test this (Tips image 4). It works only if the app resolves twice `(general knowledge)`.
- **Alternate IPv4 forms of loopback** (Bootcamp p.249-250; Tips image 4):

| Form | Example |
|---|---|
| Short | `127.1`, `0` |
| Other loopback address | `127.127.127.127` |
| Hex | `0x7f.0x0.0x0.0x1` |
| Octal | `0177.0.0.01` |
| Octal integer | `017700000001` (WSTG p.334) |
| Integer | `2130706433` |
| Mixed | `0177.0.0.0x1` |

- **IPv6:** `[::1]` and `[::]`, since filters often cover only IPv4 (Bootcamp p.248; Tips image 4). A filter for loopback may also forget the link-local metadata address (Zseano p.20). Put brackets around the address in a URL. Also try IPv4-mapped `[::ffff:127.0.0.1]` `(general knowledge)`.
- **URL-encoded hostname** such as `%6c%6f%63%61%6c%68%6f%73%74` (Bootcamp p.250), and Unicode characters that normalise to ASCII (Tips image 4).

### Allowlists

- **Open redirect on an allowed domain.** Submit the allowed URL and let it bounce to the internal address (Bootcamp p.246-247; Playbook 2 p.130).
- **Loose pattern matching.** Put the allowed name in the userinfo part, `https://allowed.example@127.0.0.1`, or the path, `https://127.0.0.1/allowed.example` (Bootcamp p.247). A fragment also works, `https://127.0.0.1#allowed.example` (WSTG p.334).
- **Parser disagreement.** The validator and the fetcher may read a different host from the same string, for example `http://127.1.1.1:80\@127.2.2.2:80/` (Tips image 4).
  - **Real case.** Dropbox checked a logo-import URL with its own regex parser, then fetched it with a helper built on Python's `urllib.parse`. For `https://ALLOWED-HOST\@127.0.0.1:8080`, the first saw the allowed host and the second saw `127.0.0.1`. The fetched data was saved as the team logo and could be read back. (Web: Dropbox SSRF)
  - **Test.** Where a URL parameter normally holds one fixed company host, put your callback host after `\@`. Then vary `@`, `#`, `?`, extra slashes and encoded backslashes. (general knowledge)
  - **Read-back.** Look for the place that displays the stored file. It can turn a blind fetch into a readable one. (general knowledge)

When stuck, sketch how you would write the filter, then test what that design misses (Bootcamp p.250).

## Behind a service mesh

If the server runs beside an Envoy/Istio proxy, loopback ports 15000, 15020 and 15090 are worth a look; a `server: envoy` header in the reply is a sign you reached it. Port 15000 is the admin interface (`/config_dump`, `/clusters`, `/certs`, `/server_info`). (SSRF 2026 article pp.12-13, 16)

**Never call** `/drain_listeners` or `/quitquitquit`; they take the service down. Report that they are reachable. (p.13)

## Proving impact

- **An outbound request alone is not enough.** Show internal reach, such as a consistent open and closed port difference or internal content (Bootcamp p.245). Playbook 1 makes the same point: proving impact is the hard part, and you need something unreachable without the SSRF (Playbook 1 p.188).
- **Keep probing minimal.** Two or three ports on loopback prove reachability. Sweeping ranges is described in the books (Bootcamp p.250-252), but get approval before scanning internal networks.
- **Internal admin panels.** Loading a panel's landing page proves access (Playbook 1 p.187-188). Do not trigger actions. A GET such as `/delete_user?user=1` really runs (Bootcamp p.255).
- **Cloud metadata.** Check program rules first, then request a harmless value:
  - AWS: `http://169.254.169.254/latest/meta-data/ami-id` or `/hostname` (Tips image 4). The role credentials path sits under `/latest/meta-data/iam/security-credentials/` (Bootcamp p.252). Showing that the path answers is normally enough; do not fetch or use the keys unless the program says so.
  - Google Cloud: needs the header `Metadata-Flavor: Google` (Bootcamp p.253).
  - DigitalOcean: `/metadata/v1/` on the same address. Kubernetes: `https://kubernetes.default` (Bootcamp p.253).
  - Azure: `/metadata/instance?api-version=2021-02-01` with header `Metadata: true` `(general knowledge)`.
- Note: Bootcamp suggests Google's `v1beta1` path to avoid the header (p.253) and says it was being shut down. Treat it as dead.
- Note: AWS IMDSv2 needs a token obtained with a PUT request and a custom header, so a plain GET-only SSRF fails. A 401 from the metadata address still proves the server reached it.
- **Severity.** Rank by what is reachable: callback only, internal port map, internal content, metadata, then credentials or code execution `(general knowledge)`.

## Paid report patterns

- **Image-only check.** `url=http://YOUR_HOST/1.png` passed but HTML did not. `%00` and `///` failed; `http://YOUR_HOST?1.png` worked, because the ending became a query string. Also try `#1.png`. ESEA, $1,000. (Real-World pp.209-213; `#` is `(general knowledge)`)
- **Find old fetchers with a dork:** `site:TARGET ext:php`, then look for `url=`. (Real-World p.210)
- **Pick the stronger proof.** The same bug allowed XSS, but the metadata host name was the better report. They stopped there, without taking credentials. (Real-World pp.212-213)
- **Not only URLs.** Any field that names a server counts: DNS server, SMTP host, proxy, LDAP. Google's DNS tool accepted an internal name server. (Real-World pp.213-220; other field types `(general knowledge)`)
  1. Send `127.0.0.1`. "Did not respond" means it tried; "not permitted" means a filter.
  2. Find an address that answers. This needs permission, because it is a scan.
  3. Ask it for a known internal zone, then compare with public DNS. Records that exist only inside are the proof.
- **Weak feature here, strong one there.** A webhook accepted `127.1` but showed nothing, which was too low to pay. The import feature on the same site returned different errors, and that proved a port map. (Real-World pp.220-222)

| Target | Reply | Meaning |
|---|---|---|
| `127.0.0.1:443`, `:8080` | 500 "Unable to connect" | closed |
| `127.0.0.1:22` | 503 "Could not retrieve all headers" | open, but not HTTP |

(Real-World pp.221-222)

- **Internal Redis.** If `gopher:` works, `gopher://127.0.0.1:6379/_INFO%0D%0Aquit%0D%0A` returns server details. (WHA pp.392-393) Stop there. The book goes on to write a cron job, which changes the server; ask the program first.

## False positives

- **Features meant to make outbound requests.** A webhook calling your public URL is normal. You need an internal destination or another crossed boundary `(general knowledge)`.
- **DNS lookup without HTTP.** This may be a mail filter, link scanner or validator. Check whether an HTTP request follows and from which IP `(general knowledge)`.
- **The browser made the request.** Compare the source IP with your own. If it matches, this is client-side `(general knowledge)`.
- **Isolated fetchers.** A third-party preview service or locked-down egress proxy can reach nothing internal. `localhost` is then the sandbox, so confirm whose network you are in `(general knowledge)`.
- **Same response for every port.** The app may be blocking the attempt (Bootcamp p.254).

## Chains

- **Open redirect to SSRF** turns a low finding into a useful one (Playbook 2 p.130).
- **XXE to SSRF:** an external entity with an HTTP URL makes the parser fetch it (Bootcamp p.281). See `bugbounty-xxe`.
- **Host header to SSRF:** a proxy that routes on `Host` may connect inward. See `bugbounty-http-headers` `(general knowledge)`.
- **SQL injection to SSRF:** SQL Server's `OPENROWSET` can connect to other hosts, and error or timing shows whether a port is open (WSTG p.264). Note: ad hoc use is disabled by default since 2005, so mention it as reach and do not scan.
- **File include to SSRF:** a page parameter that loads remote URLs is also a fetcher (Bootcamp p.313).
- **Leaked internal hostnames or IPs** from other bugs give you accurate targets instead of a scan (Bootcamp p.358).
- **SSRF to code execution** through an internal service with a known flaw, sometimes with a single GET or POST (Bootcamp p.255; Playbook 1 p.188-189). Report the reachable service and version and ask before going further.
- **SSRF to XSS:** if fetched HTML is returned from the target's own origin, script in it runs there (Tips image 4).
- **UNC paths on Windows:** a `\\host\share` path can make the server authenticate outward and leak a NetNTLM hash (Tips image 4). Report the connection attempt; do not crack or relay the hash.

## Web sources

- Dropbox SSRF: "Defending against SSRF attacks (with help from our bug bounty program)", Po-Ning Tseng, Dropbox.Tech, 2022. https://dropbox.tech/security/bug-bounty-program-ssrf-attack

## Citations

- SSRF 2026 article = How I Found SSRF in 6 Known Companies Using One Methodology (Shawkatemad)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-rce`, `bugbounty-ssti`, `bugbounty-path-traversal`, `bugbounty-file-upload`, `bugbounty-xxe`, `bugbounty-deserialization`, `bugbounty-request-smuggling`, `bugbounty-http-headers`, `bugbounty-parser-waf`, `bugbounty-other-injection`

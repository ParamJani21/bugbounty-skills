---
name: bugbounty-recon
description: >
  Attack surface mapping on an authorized target. Use for scope mapping, subdomains, DNS, live hosts, ports, fingerprinting, known CVE checks, subdomain takeover, and recon automation.
---

# Bug bounty: scope and subdomains

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Order of work

- Read scope and exclusions first; excluded hosts get no recon. Confirm that port scans, spidering and brute-forcing are allowed (Bootcamp p.88, p.91).
- Sequence: root domains, subdomains, DNS, IPs, ports, fingerprint, content (Playbook 1 p.45-46).
- On a single app, use every feature by hand first, with an account at each privilege level (Bootcamp p.88).
- Script a quick first pass, start testing, and let deeper recon run in the background (Hackerish p.37-38).
- Turn each stage into a small pipeline: find hosts, keep live ones, collect URLs, then sort by parameter or page type for manual work (Recon FA p.55-56).

## Scope mapping (open-scope programs)

- **Reverse WHOIS** on the registrant org or email finds sibling domains (Bootcamp p.91-92; Playbook 1 p.68-70; Recon Phase 1 p.2). If the current record shows only a privacy or CDN name, search WHOIS history for the earlier owner and reverse that (Recon FA p.63-64).
- **ASN**: `whois -h whois.cymru.com <ip>` gives the ASN (Bootcamp p.93); `whois -h whois.radb.net -- '-i origin AS<n>'` gives its ranges (Playbook 1 p.76; Recon Phase 1 p.5; Recon Notes p.6). Small companies sit on cloud space, where a netblock proves nothing (Playbook 1 p.67); discard results that belong to a hosting provider (Recon FA p.73, p.75).
- **Reverse NS, MX and A lookups** help only when the name or mail server is company-owned (Playbook 1 p.70-73).
- **Ranges to names**: once a range is confirmed as the company's, expand it and resolve each address: `prips 192.0.2.0/24 | hakip2host` (Recon FA p.73-74; Recon Notes p.6). Reading certificates across the range finds more: `echo 192.0.2.0/24 | tlsx -san -cn -silent` (Recon Notes p.16).
- **Shared fingerprints**: sites that share an analytics ID often share an owner. Use BuiltWith's relationship view (Recon FA p.65), or Shodan `http.html:"UA-XXXXX"` and `http.favicon.hash:` (Recon Notes p.37). `Note:` agencies reuse IDs and frameworks reuse icons, so confirm ownership another way.
- **CSP and SPF**: the domains in a `Content-Security-Policy` header and in the SPF record show related hosts and suppliers (Recon Notes p.16). Suppliers are usually out of scope.
- **Certificates**: alternative names list sibling domains (Bootcamp p.93-94). Shodan `ssl:"Org Name"` finds cloud assets that netblocks miss (Playbook 1 p.120-121).
- **Footer text**: search the exact copyright line with `intext:` (Playbook 1 p.73-75).
- **Acquisitions** add new, less-tested root domains (Hackerish p.36). Look in Crunchbase, press releases and financial filings (Recon FA p.62-63; Recon Notes p.39).
- Ownership is not scope: check each asset against the policy.

- **Drop shared front ends before port scanning a range.** `cut-cdn` removes CDN, WAF and cloud addresses (`cut-cdn -ua; cut-cdn -ur` updates its lists, then pipe addresses in). Direct IP testing of a shared host is usually out of scope. (Esoteric p.39)

## Subdomains

- **Passive**: `https://crt.sh/?q=%25.example.com&output=json`, then `jq -r '.[].name_value' | sort -u` (Bootcamp p.94, p.116-117). `amass enum -passive -d example.com` pools many sources (Playbook 1 p.96). Code hosts reveal further names (Playbook 1 p.91). Add your own API keys to subfinder's provider file so it queries more sources (Recon FA p.78-79). `Note:` Recon Notes p.18 claims results improve without keys; the opposite is normally true.
- **Brute force** goes through DNS, not the web servers, and is only as good as the wordlist (Playbook 1 p.92-93). Merge lists with `sort -u` (Bootcamp p.94).
- **Permutations last**: altdns with words such as dev and stage (Playbook 1 p.94). Guess names from the known stack (`jenkins.`) and enumerate again beneath found subdomains (Bootcamp p.95; Recon FA p.81-82). dnsgen goes further than altdns: it moves words around, steps numbers up and down, and reuses long words found in the target's own names (Recon FA p.83-84).
- **Resolve** in bulk with massdns (Playbook 1 p.98-99). Keep dangling CNAMEs for the Subdomain takeover checks. Public resolvers give wrong answers, so validate the list first, and use puredns to split wildcard names into their own file (Recon Notes p.21).
- **Zone transfer**: rarely works, but takes one query per name server: `dig axfr @ns1.example.com example.com` (WSTG p.65; Recon Notes p.20). PTR lookups and reverse-IP services add names; use several, since each is partial (WSTG p.65-66).
- **Try staging signups.** One staging site skipped email verification, so an account made with a staff address reached the admin dashboard (Tips image 21). Prove this with an address you control, and stop before viewing user data.
- `Note:` Rapid7's forward-DNS data (Playbook 1 p.89-91) is no longer openly available, and Amass and gobuster flags have changed. Check `--help`.

## Live hosts

- Probe for HTTP(S), screenshot everything, and look for admin panels, directory listings and dated pages (Hackerish p.70-71; Bootcamp p.97; Playbook 1 p.99-100).
- Try a product's default port. A `kibana.` host was silent on 80 but served an open dashboard on 5601 (Hackerish p.32-33).
- Probe extra web ports such as 81, 3000, 8000, 8080 and 8443 with httprobe (Zseano p.15).
- On large scopes, fetch `/robots.txt` and the index page of every host, and search the responses for words such as "login". This shows which hosts have functions worth testing (Zseano p.56-58).
- Group hosts by status, title and technology with httpx, because each group needs a different next step (Recon FA p.98; Recon Notes p.16). See `bugbounty-content-discovery`.
- **Origin behind a CDN**: the origin may answer directly and skip the CDN's WAF, unless it accepts only CDN addresses (Recon FA p.15). Compare candidate ranges with the public page: `prips RANGE | hakoriginfinder -h https://example.com/` (Recon Notes p.6-7). Search only ranges the company owns, and confirm that origin testing is in scope.
- Use passive port data first. Shodan (`net:`, `org:`) and Censys differ, so combine them (Playbook 1 p.118-122; Bootcamp p.96).
- Nmap gives depth on a few hosts; masscan checks one port across many (Playbook 1 p.123). Check bare IPs for web apps too (Playbook 1 p.125).
- `Note:` the masscan rate of 100,000 on Hackerish p.72 can degrade a target, as can the 100,000 and 200,000 on Recon Notes p.8 and p.31. Scan far slower, within program limits.

## Fingerprinting and CVEs

- Read `Server`, `X-Powered-By`, `X-Generator`, cookie names such as `PHPSESSID`, page source and paths; confirm with `nmap -sV` (Bootcamp p.104-105). Detectors can miss a product named in the footer (Playbook 2 p.14-15).
- **Hidden banner**: compare header order, and send one malformed request line such as `GET / FOO/1.1`; default error pages differ between Apache, nginx and lighttpd (WSTG p.55-56).
- **Cookies** are changed less often than headers: `laravel_session`, `cakephp`, `wp-settings`, `fe_typo_user` (TYPO3), `BITRIX_` (WSTG p.79-80, p.83). `__VIEWSTATE` in the page means ASP.NET (WSTG p.84). Plugin `CHANGELOG` files give exact versions (WSTG p.81).
- Identify any WAF first, so a block is not mistaken for "not vulnerable" (Playbook 1 p.127-129).
- **Known CVEs**: product and version, then web search, Exploit-DB and NVD, then a PoC (Playbook 2 p.16-21). Some public PoCs are fake: read the code and try it in a lab first (Playbook 2 p.21-22).
- **New CVEs**: keep a host, product and version inventory. The useful window is about 24 to 72 hours (Playbook 1 p.54-55). Many programs exclude recent CVEs for a grace period (general knowledge).
- **CMS**: use wpscan, joomscan, droopescan or aem-hacker, and check WordPress for a listing at `/wp-content/uploads/` (Playbook 1 p.167-170). For an unfamiliar CMS, search for its CVEs and a dedicated scanner (Playbook 1 p.171-173).

## Subdomain takeover

- **Cause**: a CNAME points to a deleted third-party resource that anyone can claim (Bootcamp p.334-335). An A record to a hosting provider can dangle too, and so can a CNAME to a domain that has expired (WSTG p.120-121).
- **NS records**: an expired name server domain gives control of the whole zone, so it is the most severe form. `SERVFAIL` or `REFUSED` is the hint; check whether the name server's domain can be registered (WSTG p.120, p.123). Report from that evidence, without buying the domain (general knowledge).
- **Find**: provider error pages, such as "There isn't a GitHub Pages site here", then confirm with `dig` (Playbook 2 p.37-39). subjack automates a first pass (Playbook 1 p.133).
- **Check claimability** in the can-i-take-over-xyz list (Bootcamp p.342-343). A hit is false if the resource name is already registered (Playbook 1 p.134-135).
- **Prove**: if allowed, claim it, host a harmless page, and hold it until fixed (Bootcamp p.343).
- **Raise impact**: visit it with your own logged-in account and see whether parent-domain cookies arrive (Bootcamp p.343-344).
- **Monitor** on a schedule (Bootcamp p.344-345).
- `Note:` provider status in the books is dated; domain verification now blocks many takeovers.

## Automation

- Save runs per target and date (Bootcamp p.109-110). Schedule with cron, diff, and alert on changes only (Bootcamp p.128-129). Keep results private. Watch page links and JavaScript files daily, because code often ships before its feature is switched on (Zseano p.17, p.60, p.62). Watch certificate logs for new hosts and policy pages for new scope (Zseano p.62).
- Run nuclei over live hosts (Tips image 5); treat hits as leads. Write a small template for each bug you find by hand, then run it over the rest of the scope (Recon FA p.90-93).
- Pipe new results through `anew` and `notify` so only first-seen names raise an alert (Recon Notes p.16). Watch platform feeds the same way for new programs and assets (Recon FA p.54, p.61).

- **Alert only on what is new.** Save each crawled URL in a small database and notify yourself when one appears for the first time. (WHA pp.109-111) New pages are the least tested.

### Takeover: paid report patterns

| Sign | What worked | Case |
|---|---|---|
| CNAME to a bucket nobody owns | Register the same bucket name in the region shown in the CNAME | Ubiquiti, $500, H1 109699 (pp.278-280) |
| Bought company, old help desk | Follow acquisitions and check their DNS for months afterwards | scan.me and Zendesk, $1,000, H1 114134 (pp.280-281) |
| CNAME to a normal domain that expired | See whether that domain can be bought | Shopify, $500, H1 150374 (pp.281-282) |
| "Unknown domain" page from a CDN | Prove ownership through the certificate, and prove real users still call the host | Snapchat and Fastly, $3,000, H1 154425 (pp.283-284) |
| Exact name is already claimed | Try the wildcard `*.target.com` on the same provider | Legal Robot and Modulus, $100, H1 148770 (pp.284-286) |
| MX record to a mail service, no web page | Read the provider's docs for inbound mail parsing and whether the domain is unclaimed there | Uber and SendGrid, $10,000, H1 156536 (pp.286-288) |

(Real-World, pages in the table)

- **Check MX as well as CNAME.** Receiving a company's mail can matter more than hosting a page. Stop as soon as your own test mail arrives. (Real-World pp.287-288)
- **Proof page:** plain text with your handle in an HTML comment, nothing embarrassing. (Real-World pp.285-286)
- **Impact:** cookies scoped to the parent domain reach the taken host. (Real-World pp.277-278) Buying a domain or claiming a name costs money and changes state, so check the policy first. `(general knowledge)`

## False positives

- Wildcard DNS resolves every guess: test a random label (general knowledge).
- Version banners can hide backported fixes (WSTG p.91).

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Recon FA = Recon (Persian)
- Recon Notes = recon01 (Persian)
- Recon Phase 1 = Reconnaissance Phase 1
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF
- Esoteric = Enumerating Esoteric Attack Surfaces (Jann Moon)

## Related skills

`bugbounty-content-discovery`, `bugbounty-osint-leaks`, `bugbounty-exposed-services`

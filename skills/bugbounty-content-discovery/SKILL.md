---
name: bugbounty-content-discovery
description: >
  Finding hidden pages and inputs on an authorized web app. Use for directory and file brute-forcing, wordlists, virtual hosts, JavaScript analysis, parameter discovery, and sorting responses.
---

# Bug bounty: hidden content

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Content discovery

- **Archives first**: Wayback and Common Crawl list old URLs. Filter for `.bak`, `.zip`, `.config`, `.env`, `/admin/`, `/api/`, `redirect=` (Playbook 1 p.102-105; Bootcamp p.352-353; BB from Scratch p.137-138). Pull old `robots.txt` files and home pages as well, then check which listed paths and scripts still respond (Zseano p.16-17, p.58).
- **Crawl** about two levels deep (Playbook 1 p.101).
- **Brute-force** with SecLists lists that match the stack (Playbook 1 p.80-83).
- **Second pass**: append `bak`, `old`, `src`, `inc`, `txt` to found resources (Hackerish p.85).
- **Guess by pattern**: from `/getThing`, try add and delete variants. Learn the "missing" response from a path that cannot exist (Hackerish p.84).
- **Reuse what you know**: try parameters from one endpoint on a similarly named one. An archived sign-in path accepted the user ID parameter of a known endpoint and logged the tester in to that account (Zseano p.66).
- `Note:` Bootcamp p.97 reads 403 as "exists but protected". Blanket rules and WAFs also return 403, so compare with a random path.

## JavaScript, parameters, API files

- Build the parameter wordlist from the target itself: `fallparams -url https://example.com -crawl -output params.txt` collects names from the pages and their source. Feed it to x8 or Arjun. (Esoteric p.168)
- Extract endpoints with LinkFinder and grep for keys, bucket URLs and internal hosts (Playbook 1 p.107-109). Run minified files through a beautifier first (BB from Scratch p.112). Look for `TODO` and "test this function" comments (Hackerish p.84).
- Try script variable names as GET parameters (Tips image 29), then brute-force names with Param Miner (Hackerish p.78). Form field names and IDs work as candidates too. Send the collected set to every endpoint, by GET and by POST (Zseano p.17, p.59). arjun and x8 guess hidden parameters on one URL; ParamSpider pulls old ones from archives (Recon FA p.104-105; Recon Notes p.24, p.29-30). Sort collected URLs by likely bug class with `gf` patterns that you extend yourself (Recon FA p.96-97).
- Search proxy history for `url=`, `callback=` and `Access-Control-Allow-Origin` (Playbook 2 p.68-69).
- Check for published source maps: add `.map` to each script URL. They restore readable source and can show internal paths (WSTG p.70-71).
- Regexes miss URLs built from pieces. jsluice parses the script: `cat urls.txt | jsluice urls`, or `jsluice secrets` (Recon Notes p.27). Brute-force script folders with `.js` added to each word (Recon Notes p.29).
- Check whether each page loads its own script. Those files can hold comments, extra endpoints and code for unreleased features (Zseano p.60).
- **API descriptions**: try `/swagger/index.html`, `/swagger-ui.html`, `/swagger/v1/swagger.json`, `/swagger-resources` (Playbook 2 p.176), `?wsdl` and `.wadl` (Playbook 2 p.182-184). Import the file and look for hidden admin or reset calls (Playbook 2 p.176-181). Dork for the rest: `site:example.com inurl:api` (BB from Scratch p.112).

## Fuzzing

1. List inputs and give each a likely bug class (Bootcamp p.397-398).
2. Pick a matching payload list, plus long strings and odd encodings (Bootcamp p.398).
3. Throttle: fuzzing can take down a small site (Bootcamp p.400).
4. Compare status, length, time and reflection (Bootcamp p.400, p.403-404).

`wfuzz -w words.txt --hc 404 https://example.com/FUZZ` (Bootcamp p.400-401). Fuzzers miss logic flaws, and every hit needs manual confirmation (Bootcamp p.405).

### Reading fuzzing results

- **Compare against a harmless value first.** If the "error" word is already in the normal page, it is not a hit. (WAHH2 p.658)
- **Look at more than the status:** length, body text, `Location`, `Set-Cookie` and time. (WAHH2 p.610-612) Length alone often shows the one odd reply. (WAHH2 p.633-634)
- **Search the raw response.** An error may sit in a comment or hidden field that the browser does not show. (WAHH2 p.658)
- **Keep the session alive.** If the app logs you out on bad input or changes a token on each page, use session rules and macros in Burp, and check with the session tracer. (WAHH2 p.639-645) Otherwise every result is the login page.
- **Server behind a load balancer?** Repeat the same request a few times, because the servers can differ. (WAHH2 p.830)

### Four Host values

Request `/` with the right Host, a made-up one, the server's IP address, and none (HTTP/1.0). Different content means another site or a directory listing: map it again under that name. (WAHH2 p.719, p.883-884)

## Hidden applications

One host can serve several unrelated applications. Check three places:

- **Another base path.** `/` may be empty while `/webmail` or a management console works. Try product names and paths found in search results (WSTG p.63).
- **Another port.** Scan the full TCP range with service detection on the few hosts that matter, where the program allows it: `nmap -Pn -sT -sV -p0-65535 HOST` (WSTG p.64).
- **Another virtual host.** An IP that answers "no site configured" may serve real sites under other names (WSTG p.62-63). Send candidate names to the same IP and compare length and title with a random name:

  `ffuf -u https://IP/ -H "Host: FUZZ.example.com" -w names.txt -fs BASELINE` (general knowledge)

  Names that have no public DNS record are the interesting ones. Confirm that they are in scope.

**Layers in front.** A `BIGipServer` cookie, or `Date` values that drift between requests, suggests a load balancer. A different error page for attack-like requests suggests a proxy or WAF (WSTG p.88). Behind a balancer, repeat each check several times, because one server may be configured differently (WSTG p.73, p.99).

## Files that describe the site

- `/robots.txt`: disallowed paths are a list of places to look, not a control (WSTG p.58-59; BB from Scratch p.136).
- `/sitemap.xml`: follow nested sitemaps, which can list sections the menus omit (WSTG p.60).
- `/.well-known/`: start with `security.txt`, which may name the disclosure policy and contact, then build a list from the registered names (WSTG p.60-61). `openid-configuration`, `assetlinks.json` and `apple-app-site-association` reveal login endpoints and mobile apps (general knowledge).
- `/humans.txt`: sometimes names staff, tools or job pages (WSTG p.61).

## Wordlist strategy

- **Match the stack.** Find the extensions in use, then add them to each word. Run the list against every directory you discover, not only the root (WSTG p.105).
- **Copy the target's naming.** `viewuser` suggests `edituser`, `adduser` and `deleteuser`; `/app/user` suggests `/app/admin` and `/app/manager` (WSTG p.104).
- **Use the source tree.** For open source products, turn the public repository's file list into a wordlist, for example with `repolist` (Recon Notes p.29), or install a copy to see which files a deployment leaves behind (WSTG p.82).
- **Grow your own lists.** Save each parameter and path that a write-up names. These come from real bugs, unlike most generic lists (Recon FA p.56). A short list typed by hand can be the one you use most (Wordlist Talk p.8).
- **Control recursion.** feroxbuster descends four levels by default. Use `--no-recursion` for a first pass over many hosts (Recon FA p.95), and keep the rate within the program's limit.
- Archives find names that no wordlist would contain (Recon FA p.96).
- **Fit the list to the job.** Paths, parameters, headers, API methods and subdomains each need their own list (Wordlist Talk p.4, p.7). Public lists are large, generic and used by everyone, so run a small target list first (Wordlist Talk p.6-7).

### Build a list from the target

1. **Collect URLs** from the proxy site map, archives (`gau`), sitemaps and dorks, for all of the target's domains. A dull path on one host can be interesting on another (Wordlist Talk p.10). Send requests only to in-scope hosts (general knowledge).
2. **Split them.** Whole paths are quick to try but miss combinations, so break them into parts, then recombine the parts level by level under each directory you find (Wordlist Talk p.13):

   ```
   gau example.com | unfurl -u paths > paths.txt
   sed 's#/#\n#g' paths.txt | sort -u > parts.txt
   gau example.com | unfurl -u keys > params.txt
   ```

   (Wordlist Talk p.12-14)
3. **Mine responses.** Save pages, extract the `script src` values, fetch those files and split them into words. JavaScript is a good source of path and API method names (Wordlist Talk p.19).
4. **Subtract ordinary words.** Tokenize a page of plain HTML vocabulary, such as the HTML RFC, in the same way, then keep only what is unique to the target (Wordlist Talk p.16-18):

   ```
   tr -cs '[:alnum:]_-' '\n' < target.txt | tr '[:upper:]' '[:lower:]' | sort -u > target-words
   comm -13 common-words target-words
   ```

   `comm` needs both files sorted the same way (Wordlist Talk p.17-18). The `tr` split stands in for the author's `tok` tool. Keep a copy with the original case, because many servers treat paths as case-sensitive (general knowledge).
5. **Clean by hand.** Remove hashes, image names and encoding debris before spending requests (Wordlist Talk p.18, p.28).

- **Drop near-duplicates:** `cat gau.txt | sort -u | uro`. (WHA p.100)
- **Parameter names from archives:** `echo example.com | gau --subs | grep '=' | unfurl keys | sort -u`. (WHA p.105)

### Build a list for one bug or product

Public code shows which names people really use. Collect many copies of one common file, then extract the field you need (Wordlist Talk p.20, p.23-27). `robots.txt`, `.gitignore` and `Makefile` work the same way (Wordlist Talk p.29).

- **Example: nginx "off-by-slash".** With `location /static { alias /home/app/static/; }`, a request for `/static../settings.py` leaves the folder, because the location has no trailing slash (Wordlist Talk p.24). To get likely location names, gather public nginx configs, keep `location` lines near an `alias` that do not end in a slash, and remove duplicates. Results include `/static`, `/media`, `/assets`, `/img`, `/content` and `/lib` (Wordlist Talk p.27-28).
- **Harmless check:** if `/static/app.css` exists, request `/static../static/app.css` with a client that does not tidy the path. The same file coming back suggests traversal, provided the folder on disk is also called `static`. Compare with `/staticx/static/app.css` to rule out a catch-all. Do not fetch settings or credentials (general knowledge).
- **Sources and cost.** The talk queries GitHub data in BigQuery. Searching paths is much cheaper than searching file contents: one content query scanned 2.5 TB (Wordlist Talk p.21-23). Set a billing limit first (Wordlist Talk p.30), and rate-limit downloads from GitHub (Wordlist Talk p.26).
- `Note:` the talk builds raw file links with `/master/`; many repositories now use `main`. GitHub code search with `path:` is a free alternative for small lists.

## When the URL does not name the function

Some apps send everything to one address: `POST /bank` with `action=confirmTransfer`. Path wordlists find nothing there. (WAHH2 pp.130-132)

1. Send an invalid action, then a valid one with bad parameters. Note how the replies differ. (WAHH2 p.132)
2. Brute-force the action value instead of the path. If there are two parts, such as class and method, find the first, then the second. (WAHH2 p.132)
3. Draw the map by action, with the order the steps should follow. The gaps are your logic tests. (WAHH2 pp.130-132)

- **Path parts may be parameters.** `/pub/media/117/view` probably means schema, type, ID and action. Swap one part at a time: `/pub/users/1/view`, `/pub/media/117/edit`. Use an unused high ID with `add`. (WAHH2 p.144)
- **Odd separators.** Values may hide in `;a=b`, `$`, `param=a:b`, or XML inside a value. Put the payload inside the inner format, or you test nothing. (WAHH2 p.135)
- **Debug switches.** Try `debug`, `test`, `hide`, `source` with `true`, `yes`, `on`, `1`, in the query and in the body. Start with login, search, upload and download. (WAHH2 pp.132-133)
- **Another user agent.** A phone's `User-Agent` may bring up a different, less tested interface. (WAHH2 p.136)
- **Bolted-on parts.** Pages whose look, parameter names or navigation differ from the rest often sit outside the shared security code. Test those first. (WAHH2 p.146)
- **Use one page to read another.** If a value is filtered or encoded out of sight, find a page that echoes it after the same treatment. (WAHH2 pp.145-146)
- **Crawler safety.** An automatic crawl can press "delete" or edit pages. Browse by hand first, then exclude dangerous links. (WAHH2 pp.113, 116)

## Sort by response

Keep separate files per status code, because each needs different work (Recon FA p.98):

| Response | Next step |
|---|---|
| 401, 403, 404 on the root | Brute-force content beneath it (Recon FA p.98) |
| 200 with a blank page | Content discovery, ports, archives and dorks before giving up (Recon FA p.98-99) |
| 200 with only a login page | Decide whether it is a staff tool or a third-party product; look up the product's public bugs; find hidden parameters (Recon FA p.104) |
| 200 with a known CMS | Run checks made for that CMS, since general scanners cover fewer of its bugs (Recon FA p.105-106) |
| 200 with sign-up | Register and map each function by hand (Recon FA p.106-107) |
| 301, 302, 500 | The resource may exist; inspect it (WSTG p.105) |

## Hints in page source

- Embedded JSON configuration can list staging APIs, back-office URLs and admin paths (WSTG p.70).
- Look for menu links drawn only when a flag such as `adminUser` is true, links that are commented out, and forms whose submit button was removed. The endpoint behind them may still work (WSTG p.104).
- Comments may contain queries, internal addresses or test credentials (WSTG p.68-69). One forgotten site had a username, a password and the login URL in its page source (BB from Scratch p.196).

## False positives

- Catch-all routes return 200 for anything: filter by length (general knowledge).

## More false positives

- Pages that return 200 with custom "not found" text (WSTG p.105): filter on the length or words of a known-missing path.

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
- Wordlist Talk = Who, What, Where, When, Wordlist (TomNomNom)
- BB from Scratch = Bug Bounty from Scratch (Santiago Vázquez)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF
- Esoteric = Enumerating Esoteric Attack Surfaces (Jann Moon)

## Related skills

`bugbounty-recon`, `bugbounty-osint-leaks`, `bugbounty-exposed-services`

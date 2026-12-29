---
name: bugbounty-path-traversal
description: >
  Path traversal and file inclusion on authorized targets. Use for reading or writing files outside a folder, LFI, RFI, view-folder writes, and symlink races.
---

# Bug bounty: path traversal and file inclusion

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Rules for safe proof

- Most programs do not want you exploring after code execution. Stop at one harmless command (Bootcamp p.317).
- Good proofs: `id`, `whoami`, `hostname`, or a 5 second sleep (Bootcamp p.315-316). `/etc/passwd` is world-readable and widely accepted as a file-read proof (Bootcamp p.317); `/etc/hostname` exposes less `(general knowledge)`.
- The books suggest creating a named marker file with `touch` (Bootcamp p.299, p.317). That changes the target, so use it only when output, timing and callbacks all fail, and tell the program the path.
- No reverse shells (often against program rules, Bootcamp p.317), web shells, persistence or privilege escalation.

## File inclusion

### What to look for

Parameters that choose a page, language, theme or module, such as `?page=about.php` (Bootcamp p.312). In PHP, `include` and `require` execute what they load (Bootcamp p.364).

### How to test

- **Local:** include a known file by relative path, `?page=../../../../etc/hostname`, plus encoded slashes (`..%2f`) (Bootcamp p.313, p.316).
- **Remote:** point it at a file you host that only prints a computed value, `<?php echo 41*271;`. Try variants such as `http:host/file` (Bootcamp p.316). Serve it as plain text so your own server does not run it `(general knowledge)`.
- **Source reading in PHP:** `php://filter/convert.base64-encode/resource=index.php` returns source instead of running it (WSTG p.306).
- **Extension added for you** (`include($x.".php")`): name a PHP file without its ending, or put a harmless `code.php` in a ZIP, upload it under an image name and include `zip://uploads/a.jpg%23code` (WSTG p.306-307). Note: `%00` and long-path truncation (WSTG p.306) died with PHP 5.3.
- **`data://text/plain;base64,...`** runs inline code but needs `allow_url_include`; `expect://` needs an extra extension (WSTG p.307).
- Note: remote inclusion needs `allow_url_include`, off by default and deprecated since PHP 7.4, so expect it only on old or misconfigured hosts.

Inclusion runs code; traversal only reads. Show which one you have `(general knowledge)`.

### From local inclusion to code

- **Session file.** PHP stores session values in a readable file such as `/var/lib/php5/sess_TOKEN`. If your nickname is stored there, put a harmless `<?php echo 41*271;` in it and include the file. (WAHH2 p.689-690) `Note:` the folder depends on the PHP version, and the `%00` ending used in the book only works on very old PHP.
- **Files of another component.** Reading files as the web user can reach the database's own data files on the same machine. (WAHH2 p.686-688) Prove the read with a harmless file instead.

- **Log files.** If you can include the web log or the SSH log, text you sent in the `User-Agent` or as an SSH username may run as PHP. (WHA pp.266-269) Broken PHP in a log can spoil the include for good, so ask first and use one harmless `echo`.
- **PHP filter chain.** `php_filter_chain_generator` builds code out of filters, with no file to upload. (WHA p.270)
  Note: the book ties this to `allow_url_include`; `php://filter` normally does not need it `(general knowledge)`.
- **Temporary upload.** With a `phpinfo()` page, a race can include the uploaded temporary file. (WHA pp.270-273) It takes many requests, so ask first.
- **Read the reader.** Ask a download page for its own source, then for the settings file it names. Report the credentials; do not use them. (WHA pp.273-275)
- **Copy as a feature.** An endpoint that copies a local file into a public folder is a file read too. (WHA pp.263-264)

## Path traversal

### What to look for

Parameters holding a filename or path in downloads, image loaders, page loaders and API endpoints (Bootcamp p.351, p.392-393; Playbook 2 p.127). Also cookies that pick a theme or template (WSTG p.171), and paths saved in a profile and used later (WSTG p.173).

### How to test

- Go up with `../`, adding levels until it works; extra levels are harmless at the root (Bootcamp p.351-352).
- First confirm with a file inside the web root (`/images/../index.html`), then `/etc/hostname` or `/etc/passwd` (Bootcamp p.352; Playbook 2 p.128). Use `C:\Windows\win.ini` on Windows (Tips image 4 lists it as a read target).
- **Encodings:** `%2e%2e%2f`, `..%2f`, and double-encoded `%252e%252e%252f` (Bootcamp p.352). Note: Bootcamp prints the last as `%255f`, which decodes to an underscore. The slash is `%252f`.
- **Filter tricks:** `....//` when `../` is stripped once, an absolute path, `..\` on Windows, or a required prefix followed by `../` `(general knowledge)`. If `/` becomes `\` before stripping, `....//` still works (WSTG p.174).
- **Windows endings:** trailing dots and spaces are dropped, so `file.txt...` can pass an extension check (WSTG p.172-173).
- Browsers and some clients collapse `../` in the URL path. Use `curl --path-as-is` `(general knowledge)`.
- **Nginx alias off-by-slash.** A static folder mapped without its trailing slash can allow one step up, as in `/static../`. See `bugbounty-content-discovery`.
- **Test every method on the same object.** Upload, read and delete may have separate path checks. In Yamcs, POST with `../` was refused while GET and DELETE accepted it (Spacecraft p.201-204).
- **Delete.** Create your own uniquely named file outside the storage folder on a local copy, delete it through the traversal, and confirm it is gone. The book does this with a file in `/tmp` (Spacecraft p.199, p.203-204). On a live target, ask the program first `(general knowledge)`.

- **Safest first test.** Change `foo/file1.txt` to `foo/bar/../file1.txt`. The same file back means `../` is processed, and you never left the folder. (WAHH2 p.408)
- **Find out which filter stops you.** Stay inside the folder: get `foo/../a.jpg` working first, then test the file-type check with `a.jpg%00.jpg`, then combine. (WAHH2 p.413)
- **More encodings:** `%u2215` and `%u2216` for slashes, `%c0%af`, and `..../\` or `....\/` when stripping runs once. Encode every dot and slash. (WAHH2 p.411) These mostly work on old decoders. (general knowledge)
- **Blind write.** Compare a path anyone can write, such as `/tmp/NAME.txt`, with one that must fail, such as `/tmp` itself. Different replies suggest that the path is used. (WAHH2 p.409)
- **Scrambled file names.** If the download link encodes the name you uploaded, let the app encode a path for you. Upload as `../../etc/passwd/../../tmp/foo`, then cut the encoded link after the part you want. For base64-like schemes, cut at a multiple of 4 characters. (WAHH2 pp.413-414)
- **Read the page's own source:** `GetImage.aspx?file=GetImage.aspx`. (WAHH2 p.415)
- **Inclusion around access rules.** An included page may skip the path rule that protects `/admin`. (WAHH2 p.418)

### Proving impact

Config files and source raise severity (Playbook 2 p.129). Name one, read as little as needed, and redact. Skip `/etc/shadow`, which the books use as an example. A Laravel `storage/logs/laravel.log` can hold database credentials (Attacking PHP p.31-32); show one redacted line and never log in. Note: its CVE-2024-29291 is disputed, since exposure is a hosting mistake. An upload path that accepts traversal could overwrite files (Playbook 2 p.129); test only with a new, uniquely named file.

**Deletion can beat reading.** Removing a security configuration file can switch authentication off, turning a low-privilege user into an administrator; in the example this took effect only after a restart (Spacecraft p.204-205). Show it only on your own local install. For a live target, describe the consequence and name the file, but never delete it or force a restart `(general knowledge)`.

## Newer research

### Traversal write into a view folder
- **When:** you can create files, but executable extensions are not served.
- **Test:** find a route whose view file is missing or is searched for in several places. Create a template there that prints a computed value, then request the route.
- **Why:** the framework loads views from disk, so web-server extension filters never see the file. IIS blocks a request for `.cshtml`, yet `/Controller/Action` still renders it. (CTBB: ASP.NET views)

| Framework | Where it executes |
|---|---|
| ASP.NET MVC | `Views/{Controller}/{Action}.cshtml` |
| Rails | `app/views/{controller}/{action}.html.erb` |
| Laravel | `resources/views/{name}.blade.php` |
| Express | `views/{name}.ejs` |
| Django, Flask | a package's `__init__.py`, on import or restart |

(CTBB: Write traversal)
- **Impact:** remote code execution. Never overwrite an existing view. `(general knowledge)`
- **Related, no write needed:** `res.render(view, req.query)` in Express with EJS may let query values set engine options such as `outputFunctionName` (CVE-2022-29078). Rails `*action` routes had the same traversal problem (CVE-2014-0130). (CTBB: Write traversal)

### Symlink swap during a path check
- **When:** a feature checks a path and later opens it, and you can change a symlink. Git checkouts can do this.
- **Test:** on a local copy, switch a link between an allowed and a blocked folder while requesting a harmless file.
- **Why:** each step resolves the link again. `O_NOFOLLOW` protects only the last path component, so a linked parent folder still works.
- **Impact:** in n8n, reading the config and database (plus its `-wal` file) allowed forged session tokens and owner takeover by a user who could edit workflows. Fixed in 1.123.18 and 2.5.0, after a first fix failed. (CTBB: n8n TOCTOU) See `bugbounty-race-conditions`.

## Chains

- **Upload plus local inclusion:** a script stored where it cannot run directly may run when included (Bootcamp p.313).
- **Traversal to source to injection:** source reveals further bugs and credentials (Playbook 2 p.129).

## Research sources

- ASP.NET views: "ASP.NET MVC View Engine Search Patterns", Diyan Apostolov. https://lab.ctbb.show/research/asp-net-mvc-view-engine-search-patterns
- Write traversal: "Write Path Traversal to a RCE Art Department", Diyan Apostolov. https://lab.ctbb.show/research/write-path-traversal-to-RCE-art-department
- n8n TOCTOU: "Authenticated Arbitrary File Read via Race Condition leads to 0-Click Account Take Over on n8n", Théo Lelasseux. https://lab.ctbb.show/writeups/toctou-leads-to-ato-on-n8n

Products named are examples, not targets. Fix status is as each article gave it.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Tips (screenshots, by image number)
- Spacecraft = Spacecraft Hacker's Handbook (Olchawa and Starcik)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Attacking PHP
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-ssrf`, `bugbounty-rce`, `bugbounty-ssti`, `bugbounty-file-upload`, `bugbounty-xxe`, `bugbounty-deserialization`, `bugbounty-request-smuggling`, `bugbounty-http-headers`, `bugbounty-parser-waf`, `bugbounty-other-injection`, `bugbounty-nginx-misconfig`

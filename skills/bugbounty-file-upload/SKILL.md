---
name: bugbounty-file-upload
description: >
  File upload testing for authorized targets. Use for extension, content-type and magic-byte bypasses, SVG and ZIP uploads, web server config files, and upload to XSS or code execution.
---

# Bug bounty: file upload

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Rules for safe proof

- Most programs do not want you exploring after code execution. Stop at one harmless command (Bootcamp p.317).
- Good proofs: `id`, `whoami`, `hostname`, or a 5 second sleep (Bootcamp p.315-316). `/etc/passwd` is world-readable and widely accepted as a file-read proof (Bootcamp p.317); `/etc/hostname` exposes less `(general knowledge)`.
- The books suggest creating a named marker file with `touch` (Bootcamp p.299, p.317). That changes the target, so use it only when output, timing and callbacks all fail, and tell the program the path.
- No reverse shells (often against program rules, Bootcamp p.317), web shells, persistence or privilege escalation.

## File upload

### What to look for

Profile pictures, document uploads, imports, and API upload endpoints, which are often less protected than the web UI (Bootcamp p.392-393). Then find where the file is served from: same origin or a separate storage domain, and with which Content-Type `(general knowledge)`.

### What each type can lead to

| Type | Try for |
|---|---|
| Server script (PHP, ASPX) | code execution |
| SVG | stored XSS, SSRF, XXE |
| XML, DOCX, PPTX, PDF | XXE or SSRF |
| HTML | stored XSS |
| CSV | formula injection |
| AVI | file read or SSRF through the converter |
| ZIP | code execution through file inclusion |

(Tips image 12; SVG and office XXE also in Bootcamp p.279). Tips also lists oversized-pixel images; that is denial of service, so do not test it.

### How to test

1. Upload a normal file and note its final URL, name and headers. Send a PNG, GIF and JPG: if all come back in one format, the server re-encodes them. Then send `.txt`, `.svg` and `.xml` to see how strict the filter is (Zseano p.27).
2. Upload a harmless script that prints a computed value, such as `<?php echo 41*271;`. `11111` means code ran. The books use command shells here (Playbook 2 p.121-124), but a live shell leaves a hole others can use.
3. Upload an SVG with an inline script as `image/svg+xml` and open it directly (Playbook 1 p.183-185).
4. Delete your files afterwards, or list them in the report.

### Bypasses

- **Content-Type check:** keep the file and change the part's header to `image/jpeg` (Playbook 2 p.124-125).
- **Extension blocklist:** try `phtml` and `phpt` (Playbook 2 p.125-126), or `php5` and `php3` (Tips image 12), `pht`, `phar`, `shtml`, `aspx`, `cer`, `jspx` (Upload Sheet p.3; WSTG p.376). Whether they execute depends on server config `(general knowledge)`.
- **Which value decides the type?** Send mismatches: `.jpg` name with `text/html`, `.html` name with `image/png`, no extension, and an empty name (Zseano p.28).
- **Name tricks:** mixed case, double extensions, `../` in the filename (Tips image 58). Also `name.php/.jpg` and `name.html%0d%0a.jpg`, where the check and the file writer may disagree on the ending (Zseano p.27-28). Note: the `%00` trick on the same image was fixed in PHP 5.3.4.
- **`.htaccess` upload** (Tips image 58) can change how Apache treats a whole directory and break the site. Ask first.
- **Content checks:** put the script after valid image magic bytes (Zseano p.29).
- **Trailing characters:** `file.asp...`, `file.php%20`, `file.php;jpg`. If the request carries the name twice, make the copies differ (WSTG p.376; Upload Sheet p.3).
- **Path info:** badly configured nginx may run `test.jpg/x.php` as PHP (WSTG p.376).
- **The filename as input:** it may reach SQL, a shell or HTML, so try a quote, `;sleep 5;` or a tag in it (Upload Sheet p.3-4).
- **Archives:** an entry named with `../` may be written outside the target folder (WSTG p.374, p.377). Use one uniquely named text file. Never send a decompression bomb (WSTG p.377).

- **`.htaccess` with your own extension:** if every PHP extension is blocked, `AddType application/x-httpd-php .abc` makes `.abc` files run. Apache only, and only where overrides are allowed. See the warning above. (WHA pp.283-284)
- **Magic bytes:** keep a real image and put the code in its EXIF comment, or append it after the image data. The file must still be served with an extension that runs. (WHA pp.286-288)
- **Code runs but commands do not:** `disable_functions` may block some functions only. For proof, print a harmless value instead of hunting for a shell. (WHA pp.277-279)
- **The image library itself:** old ImageMagick could put a server file's content inside the converted PNG (CVE-2022-44268). Upload, download the result, and read its metadata. Use a harmless file such as `/etc/hostname`. (WHA pp.288-290)

### Files that run script when opened

Both ran when opened directly in Chrome 159. Upload, then open the stored URL itself.

```xml
<svg xmlns="http://www.w3.org/2000/svg"><image href="1" onerror="alert(document.domain)"/></svg>
```

```xml
<xml><text><img src="1" onerror="alert(document.domain)" xmlns="http://www.w3.org/1999/xhtml"/></text></xml>
```

- The first needs `image/svg+xml`, and every attribute must be quoted. Without `xmlns` nothing runs. (JS Hackers p.73)
- The second works for `text/xml` uploads, and for API responses in XML that contain your text. (JS Hackers pp.72-73)
- `Content-Disposition: attachment` stops it. (JS Hackers p.73) Check which domain serves the file before claiming impact. `(general knowledge)`

### False positives

- **No virus scanning:** the harmless EICAR test file shows whether uploads are scanned (BB from Scratch p.113). Often rated low or informational `(general knowledge)`.
- The file is downloaded or served as plain text: no execution `(general knowledge)`.
- SVG script on an isolated storage domain usually has little impact `(general knowledge)`. Check whether the main site's CSP trusts that domain, since the file may then help a CSP bypass (Zseano p.46).
- An SVG inside an `<img>` tag does not run scripts, so open it directly. Note: Playbook 1 p.184 implies otherwise.

## Chains

- **Stored but not executed:** look for a local inclusion bug that can load the file. See `bugbounty-path-traversal`.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Upload Sheet = File Upload Cheatsheet
- BB from Scratch = Bug Bounty from Scratch (Santiago Vázquez)
- JS Hackers = JavaScript for Hackers (Gareth Heyes, 2022)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-ssrf`, `bugbounty-rce`, `bugbounty-ssti`, `bugbounty-path-traversal`, `bugbounty-xxe`, `bugbounty-deserialization`, `bugbounty-request-smuggling`, `bugbounty-http-headers`, `bugbounty-parser-waf`, `bugbounty-other-injection`

---
name: bugbounty-exposed-services
description: >
  Checking exposed files, panels and services on an authorized target. Use for .git folders, backup files, admin interfaces, open ports, default installs, and risky HTTP methods.
---

# Bug bounty: exposed files and services

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Exposed services and .git

| Service | Low-impact check | Citation |
|---|---|---|
| Elasticsearch 9200 | `/`, `/_cat/indices?v`, `/INDEX/_mapping` | Playbook 1 p.148-151 |
| MongoDB 27017 | connect; "unauthorized" means auth is on | Playbook 2 p.54-55 |
| CouchDB 6984, Cassandra 9042/9160 | answers without login? | Playbook 2 p.56 |
| Docker API 2375 | `/version` | Playbook 1 p.153-155 |
| Kubelet 10250 | `/pods` | Playbook 1 p.157-158 |

- **Self-hosted GitLab**: a login page does not mean everything needs a login. Look for projects readable without an account (BB from Scratch p.195), for example at `/explore` (general knowledge). Some are public on purpose.
- Index and field names are enough proof. Do not dump records or run commands in containers.
- `Note:` CouchDB's plain port is 5984; Playbook 2 p.56 prints 5985. Port 10250 is the kubelet, not the main Kubernetes API. Elasticsearch 8 and later enables security by default.
- **.git**: a 403 on `/.git/` may only block listing. If `/.git/config` and `/.git/HEAD` load, the source can be rebuilt (Bootcamp p.354-357), for example with GitTools; `.svn` is similar (Playbook 1 p.162-164).

## Backup and leftover files

- **Why it works.** `login.asp` runs, but `login.asp.old` is usually sent as plain text, so its source is exposed (WSTG p.102).
- **Generate per file.** For each known file, put `~`, `bak`, `old`, `orig`, `copy`, `tmp`, `swp`, `inc`, `src`, `dev` and `txt` after the name, before the extension, and in place of the extension (WSTG p.105).
- **Archives.** Try `.zip`, `.tar.gz`, `.tgz` and `.rar` versions of folders and of the host name. One archive can contain the entire application (WSTG p.100, p.103).
- **Never served normally.** `.inc`, `.config` and `.asa` should not be readable; an include file may hold database credentials (WSTG p.99-100).
- **Old copies still run.** `view.old.jsp`, or a copy under `/.snapshot/`, may keep a bug that was fixed in the live file (WSTG p.103).
- **Logs.** Web-readable logs can hold session IDs, tokens in URLs and internal paths (WSTG p.95, p.103). Read a few lines only, and redact them.
- **Windows short names.** On IIS, `LONGNA~1.ASP` can stand for a longer file name, which may slip past name filters (WSTG p.100, p.105-106). Some IIS versions also respond differently to valid and invalid short names, which reveals the first six characters (general knowledge).

## Admin interfaces

- **Find.** Common paths, source hints, product documentation and other ports, such as Tomcat on 8080 (WSTG p.108). Starting points: `/phpmyadmin/`, `/dbadmin`, `/wp-admin/`, `/admin/` (WSTG p.109-110).
- **Switches.** A hidden `admin=no` field or a `useradmin=0` cookie may turn on the interface. Change it on your own session (WSTG p.108-109).
- **Default credentials.** Check the vendor's documented pair only if the rules allow login attempts. Try it once, watch for lockout, and log out as soon as it works (general knowledge). Do not brute-force.
- **Outsourced parts.** Content or hosting run by another company often has an internet-facing admin panel (WSTG p.92). It may be outside the program's scope.

## HTTP methods

- **List them.** `OPTIONS` is only a claim, so confirm by sending each method (WSTG p.111).
- **Access control.** Pick a page that redirects to login, then send `HEAD`, `POST`, `PUT` and an invented method such as `FOOBAR`. A 200 that is not the login page suggests that the rule covers named methods only (WSTG p.112). Show a real effect: a 200 with no body proves little (general knowledge).
- **Override headers.** When `DELETE` or `PUT` returns 405, repeat with `X-HTTP-Method`, `X-HTTP-Method-Override` or `X-Method-Override` (WSTG p.113-114). Send them on a POST, and try a `_method` parameter as well (general knowledge). Use an object you own.
- **PUT upload.** Where write tests are allowed, put a harmless, uniquely named text file, fetch it, then delete it (WSTG p.112). Do not upload a shell.
- `Note:` WSTG p.113 describes stealing cookies through `TRACE`. Current browsers block script from sending it, so an enabled `TRACE` alone is informational.

### WebDAV

- **Test each folder**, since write access can differ. (WAHH2 p.716) A listed method may fail and an unlisted one may work. (WAHH2 p.717)
- **Rename after upload.** If script files are refused, PUT a text file and then MOVE it to the other extension. (WAHH2 p.716-717) Use harmless text and delete it afterwards.
- `Note:` do this only where the program allows writing to the server.

## Platform defaults

- **Sample content.** Example apps, test pages and documentation left after installation have had their own bugs (WSTG p.93).
- **Status pages.** Apache `/server-status` can show other visitors' URLs (WSTG p.95). Similar cases are Spring `/actuator`, `/debug/pprof/` and framework debug consoles (general knowledge). Do not fetch a heap dump: it contains other users' data.
- **`phpinfo()`** shows versions, paths and settings (Recon FA p.26). Look for secrets in its environment section (general knowledge).
- **Error pages.** Default pages and stack traces give product names and file paths (WSTG p.82-83, p.94).

### Consoles and sample pages

- **Blocked for GET and POST, open for HEAD.** The rule on an old JBoss console named only two methods, so the same action still ran with HEAD. (WAHH2 p.711-712) `Note:` HEAD can change data here. Pick a read-only action.
- **Request dumps.** Jetty's `/test/jsp/dump.jsp` and Tomcat's Sessions Example show or change request and session data. (WAHH2 p.708-709)
- **Products with a server inside.** Appliances often ship an old Apache or Jetty and patch it late. (WAHH2 p.730)

### What an error message gives you

- **Type mismatch after a quote** means that variable is a number, so test another parameter for injection. (WAHH2 p.652)
- **Send several bad values at once.** The one that fails first shows the order of the checks. (WAHH2 p.652-653)
- **Debug pages** may print session variables, connection strings and keys. (WAHH2 p.654-655)
- **Search the exact error and library names** on the web. The code or documentation may be public. (WAHH2 p.659)
- **Masked is not hidden.** Look in the page source for the complete password or card number. (WAHH2 p.661)

## Service ports

Add these to the exposed services table above:

| Port | Service | Low-impact check |
|---|---|---|
| 2375, 2376 | Docker API | `/version` without credentials (Recon FA p.89) |
| 6379 | Redis | `PING`; `NOAUTH` means a password is set (Recon FA p.89 for the port) |
| 9000 | Sentry and other web consoles | open the page and identify the product (Recon FA p.89) |

`Note:` 2376 is Docker's TLS port and normally asks for a client certificate. Many products use 9000, and self-hosted Sentry has no fixed default password, whatever the book suggests. Do not write keys to Redis.

## Low-value checks

- **`crossdomain.xml` and `clientaccesspolicy.xml`** with `*` (WSTG p.117-118). `Note:` Flash and Silverlight are gone from browsers, so treat the file only as a list of related hosts.
- **Missing HSTS** (WSTG p.115). Most programs exclude it.
- **Version banners** without a working, relevant bug.

## Jira

Fingerprint the version, then check known issues only if it is affected: CVE-2022-26135 (SSRF, mobile plugin), CVE-2019-8451 (SSRF), CVE-2020-36287 (dashboard gadgets without authorization). (Jira checklist pp.1-3)

## Proving impact

- Name what the file or panel gives an attacker: a live credential, source for a private function, or an action without login (general knowledge).
- For a backup, download only as much as identifies it. A file listing or the first bytes are often enough (general knowledge).
- For leaked source, find one bug in it and confirm that on the live site (general knowledge).

### Paid report patterns

- **Unusual high port on a staging host.** A full port scan of `stage.` found Memcache on 60893 with no login. `stats` and `version` were enough proof. PornHub, $2,500. (Real-World pp.353-355)
- **`phpinfo.php` across the company's address range.** It also prints HttpOnly cookies, so together with XSS on the same host it lets script read them. (Real-World pp.347-350) Scan ranges only if the policy covers them. `(general knowledge)`
- **Many hosts:** take screenshots first (EyeWitness), then look for old or unknown software. (Real-World pp.257, 353)

## False positives

- A scanner match on version alone. Distributions backport fixes without changing the version (WSTG p.91).
- A 403 on `/wp-admin/` or `/wp-includes/` identifies WordPress (WSTG p.80-81); it is not a finding.
- Open documentation or sample files that contain nothing private (general knowledge).

## Citations

- Jira checklist = Jira Vulnerability Checklist (PDF)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Recon FA = Recon (Persian)
- BB from Scratch = Bug Bounty from Scratch (Santiago Vázquez)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-recon`, `bugbounty-content-discovery`, `bugbounty-osint-leaks`, `bugbounty-verbose-errors`

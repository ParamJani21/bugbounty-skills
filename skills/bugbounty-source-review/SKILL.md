---
name: bugbounty-source-review
description: >
  Finding vulnerabilities by reading source code. Use for secure code review, dangerous functions, framework pitfalls, hardcoded secrets, tracing input to sinks, and suggesting fixes.
---

# Bug bounty: source code review

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Getting the code

- **Legitimate sources.** Open source components, client JavaScript, decompiled mobile apps, and files found during recon turn a black-box target into a grey- or white-box one. (Bootcamp p.361-362)
- **Exposed `.git`.** Request `/.git/HEAD` and `/.git/config`. A 403 on `/.git/` only means no directory listing; individual files may still be served. (Bootcamp p.354-355) Tools such as GitTools' dumper rebuild the repository. (Playbook 1 p.161-163)
  - Manual route: `HEAD` names a ref, the ref names a commit, the commit names a tree, the tree names blobs. Loose objects live at `.git/objects/aa/bbbb...` and are zlib-compressed; read with `git cat-file -p HASH`. (Bootcamp p.355-357)
  - Note: a server that answers 200 to everything fakes this. Confirm that `HEAD` contains `ref: refs/...`. Packed repositories also need the pack files. Report the exposure once confirmed, and check the program's rules before downloading everything.
- **Exposed `.svn`.** Same idea; svn-extractor rebuilds the tree. (Playbook 1 p.163-164)
- **Public repositories.** Find the organization's and its contributors' repositories. Read issues, commits, blame and history as well as current files. (Bootcamp p.102)

## Fast pass

Use this when time is short. It finds severe, obvious bugs and misses subtle ones. (Bootcamp p.362)

1. Search for dangerous functions, then ask whether a user controls the argument.
2. Search for secrets and weak crypto.
3. Read recent commits and security fixes. New code is less tested, and a fix shows you a check to bypass. (Bootcamp p.102, 366)
4. List dependencies and versions and compare them to known CVEs; OWASP Dependency-Check automates this. (Bootcamp p.366) Then confirm that the vulnerable function is reachable `(general knowledge)`.
5. Search comments for `todo`, `fix`, `config`, `setup`, `removed`. Developers write down missing controls. (Bootcamp p.366)
6. Search for debug switches, internal hosts and old endpoints: `http`, `dev`, `debug`, `admin`, `?`, and file extensions. (Bootcamp p.366-367)
7. Note config paths: `.env`, `.conf`, `.cnf`, `.cfg`, `.ini`, `.plist`. (Bootcamp p.367)

Starter search `(general knowledge)`:

`rg -n --hidden -g '!node_modules' -g '!vendor' '(eval|exec|system|unserialize|pickle\.loads|innerHTML|readObject)\s*[(=]'`

## Dangerous functions

A hit is a lead, not a bug. (Bootcamp p.364)

| Language | Search for | Possible bug | Citation |
|---|---|---|---|
| PHP | `eval`, `assert`, `system`, `exec`, `shell_exec`, `passthru`, `popen`, backticks | code or command execution | Bootcamp p.364 |
| PHP | `include`, `require` with variables | file inclusion | Bootcamp p.364 |
| PHP | `unserialize` | object injection | Bootcamp p.364 |
| Python | `eval`, `exec`, `os.system` | code or command execution | Bootcamp p.364 |
| Python | `pickle.loads`, `yaml.load` | unsafe deserialization | Bootcamp p.364; `yaml.load` also Secure Coding p.173 |
| Ruby | `system`, `exec`, `%x()`, backticks | command execution | Bootcamp p.364 |
| Ruby | `Marshal.load`, `YAML.load` | unsafe deserialization | Bootcamp p.364 |
| Java | `readObject` | unsafe deserialization | Bootcamp p.270 |
| JavaScript | `document.write`, `document.writeln` | DOM XSS | Bootcamp p.364 |
| JavaScript | `eval` | DOM XSS | Playbook 2 p.113 |
| JavaScript | assignments to `location` | open redirect | Bootcamp p.364 |
| C/C++ | `strcpy`, `strcat`, `sprintf` | buffer overflow | Diary p.19, 94-95 |
| PHP | `fopen`, `file_get_contents`, `fsockopen`, `imagecreatefrom*`, `unlink` | SSRF, file read or delete | Secure Coding p.195 |
| JavaScript | `new Function`; strings passed to `setTimeout`, `setInterval` | code execution, DOM XSS | Secure Coding p.166-167 |
| SQL | `EXEC`, `EXECUTE`, `sp_executesql`, `xp_*` | injection inside a stored procedure | Secure Coding p.176 |

Note: version matters. PHP 8 `assert()` no longer evaluates strings; remote `include` needs `allow_url_include`, off by default; PyYAML 6 requires an explicit loader, so look for `UnsafeLoader`; Psych 4 (Ruby 3.1+) made `YAML.load` safe by default. `location.href` is a property, not a function, and also takes `javascript:` URLs, so it can be XSS.

More sinks `(general knowledge)`:
- JavaScript: `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `dangerouslySetInnerHTML`, `v-html`; Node `child_process.exec`, `vm.runIn*`, recursive merges (prototype pollution). Secure Coding also covers the raw-HTML helpers (p.164) and recursive merges (p.167).
- Java: `Runtime.exec`, `ProcessBuilder`, SpEL and OGNL evaluation, XML parsers with external entities enabled, `Statement` with string concatenation.
- Python: `subprocess` with `shell=True`, `render_template_string`, `tarfile.extractall`. Secure Coding also warns about `shell=True` (p.173).
- Go: `exec.Command("sh","-c",...)`, `text/template` used for HTML, `filepath.Join` with user input.
- .NET: `BinaryFormatter`, `TypeNameHandling` other than `None`, `Process.Start`. Secure Coding also warns about `BinaryFormatter` (p.217).
- Any language: raw SQL helpers inside an ORM, server-side URL fetchers, path joins, archive extraction.

### Inputs that are easy to miss

- **Java:** `getRequestedSessionId`, `getServerName` (the Host header), and `getRemoteUser` where users choose their own name. (WAHH2 p.748)
- **ASP.NET:** `Request.Params` mixes query, body, cookies and server variables. (WAHH2 p.754)
- **PHP:** any header `Foo:` arrives as `$_SERVER['HTTP_FOO']`. `query[a]=x` turns text into an array, which can break a check. (WAHH2 p.762-763)

### More signatures

- **SQL pieces in quotes,** ignoring case: `"SELECT `, `" WHERE `, `" AND `, `" ORDER BY `. Check what is joined to them. (WAHH2 p.742) In Oracle, also `EXECUTE IMMEDIATE`; its procedures run as their owner by default. (WAHH2 p.777-778)
- **Redirects built by hand:** `setStatus` or `addHeader` with `Location`, not only `sendRedirect`. (WAHH2 p.752)
- **Function name from input** in PHP, `$var();`. (WAHH2 p.767)
- **Perl `open`** runs a command if the file name starts or ends with a pipe. (WAHH2 p.773)
- **Extra words in comments:** `bug`, `problem`, `bad`, `hope`, `overflow`, `crash`, `inject`, `xss`, `trust`. (WAHH2 p.747)
- **A second password** compared to a fixed string in the login code. (WAHH2 p.744)

### Not always a bug

- **Java `Runtime.exec`** with one string does not read `|` or `&`. Look for extra options, or for a missing space: `"notepad" + input` accepts a path. (WAHH2 p.751-752)
- **`Server.Transfer`** stays on the server, so it is not an open redirect. (WAHH2 p.759)

## Framework pitfalls

Frameworks are safe until someone steps outside the default. Search for the step outside.

- **React.** User URLs in `href`, user-controlled props passed to `createElement`, strings joined to server-rendered markup, and `JSON.stringify(state)` inside a script tag without escaping `<`. (Secure Coding p.203-204)
- **Angular.** `bypassSecurityTrust*`, `ElementRef`, and templates built from user input. (Secure Coding p.206-208) Route guards run in the browser, so test the API behind them `(general knowledge)`.
- **Vue.** User content used as a component template; with server-side rendering this can run code on the server. (Secure Coding p.211) `v-show` only hides an element; it stays in the page. (Secure Coding p.212)
- **Express and Node.** `cookie-session` data is readable by the client. (Secure Coding p.201) Some frameworks generate API routes automatically, so list routes at runtime. (Secure Coding p.179)
- **Rails.** SQL fragments in `where("...")`, `find_by_sql`, `order`, `joins`; `html_safe` and `raw`; `render` or `Kernel#open` with user data; state changes on GET, which get no CSRF check. (Secure Coding p.219-222) `^` and `$` match per line, so validation needs `\A` and `\z`. (Secure Coding p.219) Read `config/routes.rb` first. (Secure Coding p.221)
- **ASP.NET.** `Html.Raw`, `[AllowHtml]`, and model binding without a list of allowed fields. (Secure Coding p.217) Razor `@` encodes for HTML only, not inside a script block. (Secure Coding p.189)
- **Spring.** `csrf().disable()`, `@PermitAll`, and handlers missing the `@PreAuthorize` their siblings have. (Secure Coding p.224-225) Note: disabling CSRF is fine for an API that uses only bearer tokens.
- **Flask and Jinja2.** `|safe` and `Markup`. (Secure Coding p.228) Autoescaping does not protect an unquoted attribute. (Secure Coding p.226)
- **PHP.** `==` where `===` is needed (p.194), `display_errors` on in production (p.193), and `session.use_strict_mode` off, which permits session fixation (p.191). (Secure Coding)
- **Source maps.** Published `.map` files return the original TypeScript. (Secure Coding p.186)

## Secrets

- **Keywords.** `key`, `secret`, `password`, `encrypt`, `api`, `login`, `token`. (Bootcamp p.364) In GitHub search, combine the target's domain with such a word and expect many useless hits. (Playbook 2 p.33-34) Organization-scoped searches for cloud names also work: `org:TARGET "aws_secret_key"`, `"S3_BUCKET"`, `"bucket_name"`. (Tips image 071)
- **Formats.** Match a known shape, for example 40 hex characters: `[a-f0-9]{40}`. (Bootcamp p.364)
  Note: that also matches every Git SHA-1. Current GitHub tokens carry prefixes such as `ghp_` and `github_pat_`; AWS key IDs start with `AKIA` or `ASIA`.
- **Entropy.** Random-looking strings catch secrets with no known format. TruffleHog combines regex and entropy. (Bootcamp p.365)
- **History.** Scan all commits, since deleting a secret later does not remove it: `gitleaks git REPO`, `trufflehog git file://REPO` `(general knowledge)`.
- **Weak crypto.** Search for `ECB`, `MD4`, `MD5` and functions or variables named after them. Impact depends on use: password hashing matters, a cache key does not. (Bootcamp p.365-366)
- **Disabled TLS checks.** `verify=False` appears in Bootcamp's sample code without comment (p.365). Search for it and for `rejectUnauthorized: false`, `InsecureSkipVerify`, `CURLOPT_SSL_VERIFYPEER` `(general knowledge)`.

## Detailed pass

- **Start with functions that matter.** Authentication, password reset, state changes and sensitive reads. Then see how other components call them. (Bootcamp p.367)
- **Object access.** For every lookup by ID, check that ownership or role is enforced. Code review is the most reliable way to find IDOR. (Bootcamp p.204) List all routes with their guards side by side; the odd one out is your first test `(general knowledge)`.
- **Learn the frameworks.** Separate library code from first-party code early, and search distinctive strings to recognize copied code. (Malware Handbook p.117, 131-132, 144)
- **Dispatchers.** A long `if/else` or `switch` on a command name lists every supported action, including ones the UI never shows. (Malware Handbook p.162-163, 208-212)
- **Neighbouring code.** Related constants, endpoints and keys often sit together. When a search hits, read the whole file. (Malware Handbook p.207-208)
- **Tools.** SAST suits large codebases. (Bootcamp p.372) Write a Semgrep or CodeQL rule once you find a bug, to find its siblings `(general knowledge)`.
- **Static limits.** Reading code does not show live behaviour or configuration. Confirm on a running instance. (Bootcamp p.404)

## From running app to code

For open source targets, use a local copy to link each request to the code that handles it.

1. **Build the exact version.** Install the release you want to study, with its matching runtime, and confirm the version it reports. (Spacecraft p.193-195)
2. **Set up unequal roles.** Turn authentication on and create a low-privilege and an administrator account. (Spacecraft p.195-197)
3. **Attach a debugger.** Start the app in debug mode and connect the editor to its debug port. (Spacecraft p.197-199) If you cannot, add log lines to your build. (Spacecraft p.65)
4. **Tie a request to a method.** Set a breakpoint in the suspected handler, perform the action through a proxy, and step from there. (Spacecraft p.199-201) To find the handler, search for a fixed part of the route `(general knowledge)`.
5. **Change the request and watch the check.** Replay it with a hostile value and see which line rejects it. (Spacecraft p.201-202)
6. **Compare sibling methods.** Read every other operation in the same class. In Yamcs 5.8.6, the upload method blocked `../`, but the read and delete methods resolved the same kind of name with no check. (Spacecraft p.201-203) A guard in one method shows what the others should have.
7. **Confirm the code ran.** Step through the vulnerable line, then check the real effect in the response or on disk. (Spacecraft p.202-204)

## Tracing input

- **Forward, source to sink.** Start where users supply data: parameters, headers, paths, uploads, file reads and stored database values. Follow each value through every variable and call until it is used. (Bootcamp p.368; Playbook 2 p.113; Diary p.18)
- **Backward, sink to source.** Start at a dangerous call and walk up the callers until you reach an entry point or a constant. (Diary p.19)
- **Second use.** A value that is safe where it is saved may be unsafe where another component reads it later. (Bootcamp p.368)
- **Backward slicing.** In messy code, keep only the lines that affect the variable you care about and ignore the rest. (Malware Handbook p.137-138)
- **At each step ask** `(general knowledge)`: is there a check, does it fit this sink, does it run on every path, and is the value changed (decoded, normalized, truncated) after the check?

## Weak checks

- **Substring or unanchored regex.** Testing that a redirect contains `example.com` accepts `attacker.example/example.com` and `example.com.attacker.example`. (Bootcamp p.369) Unescaped dots and multi-line `^`/`$` fail in similar ways `(general knowledge)`.
- **Check only if present.** A CSRF token validated only when supplied is bypassed by leaving it out or blank. (Bootcamp p.371-372)
- **Presence instead of value.** A Referer check that passes for any non-empty value proves nothing. (Bootcamp p.371)
- **Parsing mistaken for sanitizing.** `parse_url` extracts a path; it does not make it safe for a shell. (Bootcamp p.369-370)
- **Failure not reported.** A helper that signals errors both by return value and by an output variable can return early with no error set, and the caller carries on. (Diary p.47)
- **Swallowed exceptions.** `except: pass` around a security step means failure continues silently. The pattern appears in Bootcamp's exercise (p.371); flagging it as a bug class is `(general knowledge)`.
- **Validate, then decode.** Input must be reduced to one encoding before the check, not after. (Secure Coding p.240)
- **Fail open.** An error or half-finished transaction should be refused and rolled back. (Secure Coding p.96, 246-247)
- **Incomplete fix.** Re-read the patched code with edge values. One vendor's first patch still allowed a negative size. (Diary p.33)

## Worked patterns

- **SQL injection:** a query built by joining strings with request values. Test `admin'-- -` or a boolean pair on your own account. (Bootcamp p.367)
- **Command injection plus XSS from one input:** a URL path joined into a shell string and echoed back unescaped. Follow every use of a variable, not just the first. (Bootcamp p.369-370)
- **PHP object injection:** a cookie reaches `unserialize`, and a loaded class has a magic method such as `__wakeup` that evaluates a property. (Bootcamp p.363) If no single class is useful, look for chains across classes. (Bootcamp p.263-264)
- **Trusted internal data:** values from the database, a partner API or a serverless function are used without checks. (Secure Coding p.50)
- **Secrets in URLs:** a password change over GET leaks through history, extensions and analytics. (Bootcamp p.371)

## What a correct fix looks like

Use this for the remediation part of a report, and to judge whether a patch is complete.

| Bug | Sound fix | Citation |
|---|---|---|
| SQL injection | Bound parameters; an allowlist for column names and sort order `(general knowledge)` | Secure Coding p.185, 220 |
| Command injection | No shell; choose the value from a server-side allowlist, or pass arguments as a list | Secure Coding p.125, 214 |
| XSS | Framework escaping for the exact context; `textContent` instead of `innerHTML` | Secure Coding p.51, 164 |
| IDOR | Scope the lookup to the user, as in `current_user.projects.find(id)` | Secure Coding p.219 |
| Mass assignment | Name the fields that may be bound | Secure Coding p.217 |
| Prototype pollution | `Map` or `Object.create(null)`; no recursive merge | Secure Coding p.167 |
| Deserialization | Do not accept untrusted objects; otherwise verify a signature first and filter classes | Secure Coding p.89-90, 184, 215 |
| XXE | Prohibit DTDs in the parser | Secure Coding p.181, 189 |
| File upload | Check content and size, choose the name and path on the server, store where nothing executes | Secure Coding p.84 |
| SSRF | Allowlist of destinations, plus network limits | Secure Coding p.151 |
| Race | Lock or atomic update, with a uniqueness constraint | Secure Coding p.257-258 |

Note: two of the book's fixes are weak. Stored procedures that join strings are still injectable, and `srand` seeded with the time is predictable; use the system's secure random source.

## Proving impact

- Reproduce against a running instance you may test: a local build first, then the in-scope target with a harmless payload `(general knowledge)`.
- Report file, line, commit, the source-to-sink path and the exact request `(general knowledge)`.
- Check that a leaked credential is current before calling it a finding. (Bootcamp p.358) KeyHacks lists a check for many services. (Bootcamp p.102) Use one identity-type call, then stop; do not browse the data `(general knowledge)`.

## False positives

- Dangerous functions with constant or server-only arguments; test fixtures, sample keys and dead code `(general knowledge)`.
- Expired credentials. (Bootcamp p.358)
- Public repository code that differs from what is deployed. Match versions first `(general knowledge)`.
- Escaping done elsewhere, by a framework default or middleware. Check before reporting `(general knowledge)`.

## Chains

- Exposed repository to hardcoded key to internal service. (Bootcamp p.354, 358)
- Leaked internal addresses to a targeted SSRF; exact version to a known CVE. (Bootcamp p.358)
- Debug endpoint found in code to privilege escalation. (Bootcamp p.366)

## White-box habits for web apps

- Turn on the database's query log (PostgreSQL `log_statement = 'all'`) so you see the SQL each request builds. (WEB-300 p.140)
- **PHP type juggling:** loose `==` comparisons can convert strings to numbers and let a check pass without the secret. (WEB-300 p.116)
- **Java tokens:** `java.util.Random` with a known seed gives the same sequence; security tokens need `SecureRandom`. (WEB-300 pp.308-309)

## Citations

- WEB-300 = OffSec Advanced Web Attacks and Exploitation (OSWE course book)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Tips (screenshots, by image number)
- Malware Handbook = Android Malware Handbook
- Diary = A Bug Hunter's Diary
- Spacecraft = Spacecraft Hacker's Handbook (Olchawa and Starcik)
- Secure Coding = Alice and Bob Learn Secure Coding (Tanya Janca)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-binary`, `bugbounty-network-protocols`, `bugbounty-crypto-tls`, `bugbounty-supply-chain`

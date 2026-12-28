---
name: bugbounty-other-injection
description: >
  Less common injection types on authorized targets. Use for LDAP, XPath, XML tag, SSI and ESI, IMAP and SMTP, format string, and LaTeX injection.
---

# Bug bounty: less common injection

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## LDAP injection

**Look for** company logins, staff directories, people search and group pickers, where input lands in a filter such as `(cn=INPUT)` (WSTG p.283-284).

**How to test**

1. Send `(`, `)`, `&`, `|` and `*` one at a time and watch for errors or changed results (WSTG p.284).
2. Search for part of a known name plus `*`. If `ali*` acts as a wildcard, the input is not escaped (adapted from WSTG p.284). A bare `*` can return the whole directory, so use a narrow prefix of your own account `(general knowledge)`.
3. Get a true and false pair. Inside an AND filter, compare `YOURNAME)(objectClass=*` with `YOURNAME)(objectClass=nosuch`. The first should match and the second should not `(general knowledge)`.
4. Login bypass works by closing the filter early so that the password test falls into a separate part, for example a username of `*)(uid=*))(|(uid=*` (WSTG p.284). It can log you in as the first directory entry, a real person. Use your own username in place of `*`.

Note: that payload leaves two filters side by side. Some servers use the first and others reject the string, so adjust the brackets to the real filter.

**Impact:** login bypass, or attributes the page does not normally show. Read one attribute of your own entry with the pair from step 3 and stop `(general knowledge)`.

**False positive:** many search boxes support `*` on purpose. You need control of the filter structure `(general knowledge)`.

- **`*` alone** works as a wildcard in LDAP but not in SQL, which tells the two apart. (WAHH2 p.389) Keep the narrow prefix advice from step 2 on live directories.
- **AND filter, two routes.** Add a second filter, `*))(&(givenName=NAME`, on servers that accept several. Or cut off the rest with a null byte, `*))%00`. (WAHH2 pp.388-389)
- **Attribute unknown?** Use `cn`, for example `)(cn=*`. (WAHH2 p.390)

## XPath injection

**Look for** logins and lookups backed by an XML file or XML database. The feel is that of SQL injection, but there are no user permissions inside the document, so a query can reach all of it (WSTG p.296).

**How to test**

1. Send `'` and look for an XPath or XML error (WSTG p.297).
2. Compare `YOURNAME' and '1'='1` with `YOURNAME' and '1'='2` `(general knowledge)`.
3. `' or '1'='1` in both login fields makes the condition always true (WSTG p.297). It returns whichever account comes first, so prefer the pair above.
4. If nothing is shown, ask one yes or no question per request (WSTG p.297), such as `string-length(name(/*))=5` or `substring(name(/*),1,1)='u'`. Naming the root element is enough proof `(general knowledge)`.

XPath 1.0 has no comment syntax and no sleep function, so SQL payloads that rely on either will fail `(general knowledge)`.

### XPath: more detail

- **Is it XPath and not SQL?** If SQL tests look promising but never quite work, compare `' or count(parent::*[position()=1])=0 or 'a'='b` with the same line using `>0`. A difference points to XPath. For numbers, drop the quotes. (WAHH2 p.385)
- **Names are case-sensitive**, unlike SQL. (WAHH2 p.382)
- **No names needed.** `name(parent::*[position()=1])` gives the parent's name. `count()` and `string-length()` tell you when to stop. (WAHH2 pp.383-384)

### LDAP: the filter decides

- **OR filter**, such as `(|(department=London INPUT)(department=Reading INPUT))`: `)(department=*` adds a match for everyone. (WAHH2 p.387)
- **AND filter:** there is no simple `or 1=1`, because the operator comes before your input. (WAHH2 p.386)

## XML tag injection

**Look for** features that build XML from your input, such as sign-up data, SOAP back ends, SAML and exports `(general knowledge)`.

- **Detect:** send `'`, `"`, `<`, `>`, `&`, `<!--` and `]]>` one by one. An error that appears only for these shows your value reaches the document unescaped (WSTG p.287-289).
- **Add a node:** close the current tag and insert another, such as `me@x.test</mail><role>admin</role><mail>me@x.test`. Many readers take the last copy of a repeated element (WSTG p.291).
- **Beat a schema that allows one copy:** with two fields around the target node, open a comment in the first and close it in the second, so the original node disappears (WSTG p.292).
- **CDATA stripping:** if markers are removed when a page is built, `<![CDATA[<]]>script<![CDATA[>]]>` becomes a real tag. That is XSS (WSTG p.289-290).
- Test on a new account you own, and choose a harmless field before trying a role or ID `(general knowledge)`.

### SOAP and other hidden XML

1. Send `</foo>`. An error suggests XML. Then send `<foo></foo>`. If the error goes away, your tags are being parsed. (WAHH2 p.425)
2. Send `test<foo/>` and `test<foo></foo>`. If one comes back as the other, or as plain `test`, the value passed through an XML parser. (WAHH2 p.425)
3. Put `<!--` in one field and `-->` in a later one, then swap them. (WAHH2 p.425)
4. A status element set by the server, such as `<ClearedFunds>False`, is the target. Add your own copy before or after it, depending on which one is read. (WAHH2 pp.423-424) Use test accounts and the smallest amount. (general knowledge)

## Server-side includes (SSI) and ESI

- **Look for** `.shtml` pages, though SSI can be active without that extension, and input that ends up inside a served page, including `Referer` and `User-Agent` (WSTG p.294-295).
- **Test:** `<!--#echo var="DATE_LOCAL" -->`. A printed date means the directive ran. The `echo` form is on WSTG p.295; the variable is `(general knowledge)`.
- **Impact:** `include virtual` pulls in files, and `exec cmd` runs commands (WSTG p.295). `exec` is disabled by default on most servers (WSTG p.294). If the program allows it, one `id` is enough.
- **ESI:** caches and CDNs may process `<esi:include src="https://YOUR-HOST/x"/>` in a page body. A callback from the cache's address shows server-side fetching `(general knowledge)`.
- **False positive:** the raw comment is still visible in the source, so nothing processed it `(general knowledge)`.

## IMAP and SMTP injection

- **Look for** webmail and any page that passes a mailbox, message ID, sender, recipient or subject to a mail server (WSTG p.298-299).
- **Detect:** try an empty value, an unknown one, an extra word, a `"`, or letters where a number belongs. Errors may quote the command, for example `SELECT "INBOX""` or `FETCH test:test` (WSTG p.299-300).
- **Inject:** end the expected command with `%0d%0a`, add your own tagged command, then start a valid one so the reply still parses (WSTG p.301-302). Use `NOOP` or `CAPABILITY`, which change nothing: `4791 BODY[HEADER]%0d%0aV100 CAPABILITY%0d%0aV101 FETCH 4791`.
- **Before login** you can reach only a few commands, including `CAPABILITY`, `NOOP` and `LOGIN` (WSTG p.301).
- **SMTP side:** `%0d%0aCc:` in a contact form can add recipients. Send one message, only to mailboxes you own `(general knowledge)`. The password-reset version is in `bugbounty-account-takeover`.
- Note: WSTG counts a silent failure as a successful injection. It is only a hint until your own command runs.

- **Test every field of a mail form**, with both `%0a` and `%0d%0a`, for `Cc:` and `Bcc:`. Then try ending the message with a line holding one dot, followed by a second message to yourself. (WAHH2 p.437)
- **Recipient in the form.** Look for a hidden or disabled `To` field. (WAHH2 p.437)
- The page may show nothing, so check the mailbox. (WAHH2 p.437)

## Format strings

- **Cause:** user input is used as the format itself, not as an argument (WSTG p.315).
- **Test:** send `%s`, `%x` and `{0}` and look for a 500, hex values or a missing-argument error. Java reports `MissingFormatArgumentException` (WSTG p.316). A gentle first probe is `%%`: turning into `%` shows formatting took place `(general knowledge)`.
- **Python:** `str.format` on user input allows attribute access, so `{event.__init__.__globals__[CONFIG][SECRET_KEY]}` can reach globals (WSTG p.317). You need the name of a real argument. Prove with `{name.__class__}` rather than a secret `(general knowledge)`.
- **C and C++:** `%n` writes to memory (WSTG p.315) and long `%s` runs can crash the process. Do not send either to a live host; use a local build `(general knowledge)`. See `bugbounty-binary`.
- **Impact:** a caught Java or PHP error by itself is rarely a finding. A memory or variable leak is `(general knowledge)`.

## LaTeX injection

RCE Checklist p.2 points to this as a route to command execution. The steps are `(general knowledge)`.

- **Look for** features that render formulas or build PDFs from LaTeX.
- **Test:** `\number\numexpr 41*271\relax` prints `11111` if evaluated. `\input{/etc/hostname}` checks file reads.
- **Commands:** `\immediate\write18{id}` runs only when shell escape is on, which is not the default. Ask first.
- Never send looping macros; they hang the renderer.

## Client-side database injection

Offline apps may keep messages or contacts in a local SQL database in the browser. A mail subject or status text with a quote can break the query on the *recipient's* device. (WAHH2 pp.583-584)

- Look for `executeSql` with joined strings. (WAHH2 pp.583-584)
- Note: the book's `openDatabase` (Web SQL) has been removed from browsers. The idea still fits SQLite inside mobile apps, Electron apps and WebAssembly builds. `(general knowledge)`

## SMTP smuggling

Mail servers that disagree on where a message's data ends can let one message carry a second, spoofed one past sender checks. Test only between mail servers in scope, to your own mailbox. (Top 10 2023 summary pp.28)

## Citations

- Top 10 2023 summary = Top 10 web hacking techniques 2023 (HADESS summary; read by text recognition)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- RCE Checklist = RCE Vulnerability Checklist
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-ssrf`, `bugbounty-rce`, `bugbounty-ssti`, `bugbounty-path-traversal`, `bugbounty-file-upload`, `bugbounty-xxe`, `bugbounty-deserialization`, `bugbounty-request-smuggling`, `bugbounty-http-headers`, `bugbounty-parser-waf`

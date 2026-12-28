---
name: bugbounty-rce
description: >
  Command injection and code injection on authorized targets. Use for remote code execution (RCE), shell metacharacters, blind command injection, eval, and safe proof of execution.
---

# Bug bounty: command and code injection

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Rules for safe proof

- Most programs do not want you exploring after code execution. Stop at one harmless command (Bootcamp p.317).
- Good proofs: `id`, `whoami`, `hostname`, or a 5 second sleep (Bootcamp p.315-316). `/etc/passwd` is world-readable and widely accepted as a file-read proof (Bootcamp p.317); `/etc/hostname` exposes less `(general knowledge)`.
- The books suggest creating a named marker file with `touch` (Bootcamp p.299, p.317). That changes the target, so use it only when output, timing and callbacks all fail, and tell the program the path.
- No reverse shells (often against program rules, Bootcamp p.317), web shells, persistence or privilege escalation.

## Command and code injection

### What to look for

- Features that wrap a system tool, such as downloads by URL, and embedded device admin pages (Bootcamp p.311). Ping tools and file converters too `(general knowledge)`. Email-sending features are another candidate (Hackerish p.82).
- Features that evaluate expressions, such as calculators or formula fields built on `eval()` (Bootcamp p.310).
- Built-in script runners, job schedulers and plugin editors. Check whether the code runs in a sandbox by printing the output of `id` (Spacecraft p.185). Running code there may be intended for that role; the bug is a lower role, or another site, being able to trigger it `(general knowledge)`.
- Editable site templates with their own tag syntax. In ZZZPHP, `{if:...}` in a saved template reached `eval()` (Attacking PHP p.7-8).
- Parameter names such as `cmd`, `exec`, `command`, `ping`, `query`, `code`, `func`, `arg`, `option`, `load`, `process`, `run` (Tips image 16).
- In source: PHP `system`, `exec`, `shell_exec`, `passthru`, `popen`, `eval`, `assert` and backticks; Python `os.system`, `eval`, `exec`; Ruby `system`, `exec`, `%x()` (Bootcamp p.364). Partial validation is common: a URL parsed for its path and then joined to a `wget` command is still injectable (Bootcamp p.369).

### How to test

Fingerprint the OS and language first, because payloads depend on both (Bootcamp p.315).

| Separator | Behaviour | OS |
|---|---|---|
| `;` | runs both | Linux |
| `&` | runs both | both |
| `&&` | second runs if the first succeeds | both |
| `\|\|` | second runs if the first fails | both |
| `\|` | pipes the first into the second | both |
| `` `cmd` `` or `$(cmd)` | substitutes output | Linux |

(Playbook 1 p.200-201). URL-encode `&` as `%26`, and try closing a quote first `(general knowledge)`.

1. **Visible output:** `;id` or `$(whoami)`. An echoed marker is a strong sign (Playbook 1 p.203), but use a computed one such as `$((41*271))` so plain reflection cannot fool you `(general knowledge)`.
2. **Blind, by time:** `$(sleep 5)`, `| sleep 5` (Bootcamp p.315-316). Repeat with a different value and check the delay follows.
3. **Blind, by callback:** a DNS lookup or HTTP request to your listener (Playbook 1 p.203-204). Most real cases are blind (Playbook 1 p.203).
4. **Code contexts:** Python `__import__('os').system('sleep 5')`; PHP `phpinfo();` (Bootcamp p.315-316). `phpinfo()` prints environment secrets, so prefer `echo 41*271;` `(general knowledge)`.

- **Command input inside XML.** If quotes or `&` are filtered in a SOAP field, write them as `&quot;` and `&amp;`. The parser turns them back before the shell sees them. (WHA p.442)
- **Serverless functions.** Uploads, queue messages and database changes also start functions, so test those values too. (WHA p.465) A function's environment may hold cloud keys. (WHA p.467) Prove execution with `id`, not by printing keys.
- **Debug switch on a function URL.** `?debug=true` on one function returned its keys. (WHA p.464)

### Bypasses

- **Spaces blocked:** `cat${IFS}/etc/hostname`. **Dots blocked:** write your callback IP as a decimal integer (Tips image 76).
- **Keywords blocked:** insert quotes, wildcards or empty substitutions, such as `c''at`, `/etc/host*me`, `who$()ami` (Bootcamp p.318). Note: Bootcamp also lists an empty `${}`, which is a "bad substitution" error in bash.
- **PHP and Python names blocked:** join strings, `('sys'.'tem')('id')` or `__import__('o'+'s')`, or use hex escapes (Bootcamp p.318).
- **Duplicate parameters:** if the server joins repeated names, split the payload across them (Bootcamp p.318-319).
- **Encodings:** URL, double URL, newline (`%0a`), mixed case (Bootcamp p.319).
- **Unfiltered sources:** a filter may clean GET and POST but skip cookies and headers (Attacking PHP p.8). Move the payload there.
- **Old Perl CGI:** a trailing `|` on a filename makes `open` run it as a command (WSTG p.310).

### When you cannot start a second command

- **Extra options.** Add a space and a flag for the wrapped tool. If a "fetch URL" feature calls `wget`, `-O` chooses where the file is written. (WAHH2 p.402) Prove it with a harmless option, such as one that sends a marked user agent to your own server. (general knowledge)
- **Redirection left open.** `<` and `>` may pass when `;` and `|` do not. (WAHH2 p.402) In one app, `nslookup "CODE" > file` saved an error message that quoted the input, so the input became a script on the server. (WAHH2 p.401) Do not write to a live web root without approval. (general knowledge)
- **One delay string for both systems:** `|| ping -i 30 127.0.0.1 ; x || ping -n 30 127.0.0.1 &`. Then try each separator alone, including `%0a` and backticks. (WAHH2 p.400) `Note:` on Linux, `-i 30` waits between pings and normally never ends; add `-c 2` and use a shorter wait.
- **Do not trust the banner.** The command may run on another machine with another system, so try both syntaxes. (WAHH2 p.399)
- **Code injection by stored value.** Names and values of cookies, and profile fields, may reach `eval` later. (WAHH2 p.403)
- **Mail and feedback forms** often call a system command and get little testing. (WAHH2 p.437)

## Paid report patterns

- **Function name in a parameter.** `?action=view&id=1` may call `view(1)`. Try a harmless function that takes one argument, such as `action=strtoupper&id=abc`, before any file read. (Pattern: Real-World pp.245-246; harmless example `(general knowledge)`)
- **Escaped, but flags still pass.** `escapeshellcmd` stops `;` but not options. Try a value that starts with `-`. (Real-World pp.244-245)
- **Library bug behind an upload.** ImageMagick picked the format from the content, so an `.mvg` renamed to `.jpg` reached its unsafe handler. Polyvore, $2,000. (Real-World pp.249-253) Repeat the method for any new library CVE:
  1. Build the vulnerable version locally and get the payload working there.
  2. Find target features that use the library.
  3. Send a callback-only payload first, then `id`.
  4. Check whether the policy excludes recent patches. (Real-World p.253)
- **File write to login.** An old open-source CMS had default credentials, ran as root and let the `path` parameter leave its folder. Code files did not run, but writing an SSH key did. (Real-World pp.256-259) Note: on a live program, write one harmless file in `/tmp`, report, and ask before touching `authorized_keys`: an overwrite can lock out the owner.
- **Several small bugs in one old app** suggest a bigger one. Get the source and read it. (Real-World pp.257-258)

### False positives

- Slow responses caused by load or by the wrapped tool timing out `(general knowledge)`.
- A callback from a URL scanner or link preview rather than your command. Put command output, such as `$(whoami)`, in the DNS label to tell them apart `(general knowledge)`.

## Newer research

### Denylist in front of `new Function`
- **When:** a property path or filter string is compiled as code after a regex check.
- **Test:** compare `['x']`, `['x']||1337` and `[]`. A returned `1337` or a syntax error suggests evaluation.
- **Why:** the check reads raw text, while the compiler decodes `\x28`. Tagged templates call functions without parentheses, and `'req'+'uire'` avoids word matches.
- **Impact:** code execution in Total.js 4 and 5 where user input reaches `U.get`, `U.set` or `.rule()`. The article gives no fixed version. (CTBB: Total.js)

## Chains

- **Web bug to code execution.** Work it out in links (Spacecraft p.185-193):
  1. Find a legitimate feature that runs code, and which role may use it.
  2. Record its requests in the proxy and reduce them to the minimum sequence, such as create, lock, run.
  3. Replay them outside the UI with a harmless command such as `id`.
  4. Check what authorizes them. A token in `localStorage` can be used by XSS on the same origin even when CSP blocks sending it out.
  5. Join the links on a local install with two of your own accounts, and stop at the output of `id` `(general knowledge)`.
- **Version leak to known CVE:** exact versions let you check for published code execution flaws (Bootcamp p.358; Playbook 1 p.46).
- **SQL injection, deserialization and SSRF** can each lead to code execution (Bootcamp p.255, p.309). See their skills.

## Research sources

- Total.js: "Total.js RCE gadgets all around", Diyan Apostolov. https://lab.ctbb.show/research/totaljs-rce-gadgets

Products named are examples, not targets. Fix status is as each article gave it.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Hackerish
- Tips (screenshots, by image number)
- Spacecraft = Spacecraft Hacker's Handbook (Olchawa and Starcik)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Attacking PHP
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-ssrf`, `bugbounty-ssti`, `bugbounty-path-traversal`, `bugbounty-file-upload`, `bugbounty-xxe`, `bugbounty-deserialization`, `bugbounty-request-smuggling`, `bugbounty-http-headers`, `bugbounty-parser-waf`, `bugbounty-other-injection`

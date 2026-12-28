# Chapter 18: Attacking the Application Server

## Core Idea
Server defaults, methods, proxies and parsing differences can give up the app without any bug in its code (pp.705-735).

## Frameworks Introduced
- **Configuration review**: default credentials, default content, directory listings, methods, proxy use, virtual hosts (pp.706-719).
- **Encoding and canonicalization**: a front component checks one form and a back component acts on another (pp.725-729).
- **Padding oracle**: change the previous block, watch for the padding error, recover one byte at a time (pp.721-723).
- **WAF test**: detect it with an invented parameter, map what it blocks, then move or reshape the input (p.734).

## Reference Tables
| Filter on a blocked name | Bypass |
|---|---|
| starts with `SYS.` | `%0ASYS.` |
| exact letters | `S%FFS.` |
| no quotes expected | `"SYS".` |
| starts with the name | `<<FOO>>SYS.` |
(p.729, Oracle PL/SQL gateway)

## Anti-patterns
- **Trusting the OPTIONS answer**: listed methods may fail and unlisted ones may work (p.717).
- **Famous test strings against a WAF**: ask for `/var/log/syslog`, not `/etc/passwd` (pp.733-734).

## Worked Example
A restricted JBoss console blocked GET and POST for the public. The same request with HEAD still ran (pp.711-712).

## Key Takeaways
1. PUT blocked for scripts? Upload as text, then MOVE it (pp.716-717).
2. Compare four Host values: right, random, IP, none (p.719).
3. Full URL in the request line: check that the content is really from the other host (p.718).
4. Bundled servers inside products are patched late (p.730).

## Connects To
- **Ch 7**: CBC manipulation.
- **Ch 8**: HEAD and method rules.
- **Ch 10**: path traversal.

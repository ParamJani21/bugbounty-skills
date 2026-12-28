# Chapter 3: Introduction to Server-Side Injection Attacks

## Core Idea
User input that reaches a query, template or command is read as code (pp.124-182).

## Frameworks Introduced
- **UNION extraction**: count columns, find the visible ones, fingerprint, then list databases, tables and columns (pp.128-137).
- **Blind extraction**: true and false replies, or a delay (pp.144-153).
- **Template injection**: detect, find the context, identify the engine, then exploit (pp.170-177).

## Reference Tables
| sqlmap option | Use |
|---|---|
| `--level`, `--risk` | more tests; more noise |
| `-p`, `*` | choose the place |
| `--technique`, `--dbms` | fewer requests |
| `--prefix`, `--suffix` | close brackets around the input |
| `--string` | text that marks a true reply |
| `--second-url` | page where a stored payload runs |
| `--tamper` | your own transformation |
| `-v 3` | show payloads |
(pp.131-132, 138, 142-144, 147-148, 160-164)

## Anti-patterns
- **Blaming the sleep for all delay**: a large result is slow too (p.153).

## Worked Example
Joomla CVE-2018-6376: `admin_style` was saved in the profile and used in a query when the dashboard loaded. Sending it as an array put the payload in the first element (pp.154-160).

## Key Takeaways
1. A claim inside a signed JWT can reach SQL; sign each payload in a tamper script (pp.161-164).
2. MongoDB operators such as `[$gt]`, `[$ne]` and `[$exists]` turn a check true (pp.178-182).
3. `{{7*'7'}}` gives 49 in Twig and 7777777 in Jinja2 (p.173).
4. Mako: `${"z".join("ab")}` gives `azb` (p.176).

## Connects To
- **Ch 7**: getting a JWT secret.

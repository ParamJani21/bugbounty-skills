# Chapter 13: Evading Web Application Firewalls (WAFs)

## Core Idea
Learn the filter one question at a time, then use what it lets through (pp.503-539).

## Frameworks Introduced
- **Name the WAF**: cookies, status codes, block page, dropped connection (pp.506-510).
- **Reverse the rule**: harmless tag, script tag, attributes, link, event handler, made-up handler (pp.511-520).
- **Move the payload**: hash or `window.name` (pp.534-537).

## Reference Tables
| Blocked | Try |
|---|---|
| parentheses | `throw` or template strings (p.524) |
| words | escapes, joined strings, bracket notation (pp.525-526) |
| `eval` | `setTimeout`, `setInterval`, a constructor (p.528) |
| space before `=` in a handler | form feed `%0C` (pp.522-523) |
| text turned to upper case | entities, or a script by address (pp.531-532) |
| a stripped word | nest the word in itself (p.531) |
| quotes get a backslash | send your own backslash first (pp.532-533) |

## Anti-patterns
- **`data:` in an object or link**: runs in a null origin, so it proves nothing about the site (p.516).

## Worked Example
A Laravel filter decoded entities once before checking. Double encoding passed the check and left a working link (pp.529-531).

## Key Takeaways
1. A fictitious handler tells you if all of `on...` is blocked or only a list (p.520).
2. The same parameter sent twice may be joined after the check (pp.538-539).

## Connects To
- **Ch 4**: payload context.

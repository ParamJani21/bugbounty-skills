# Chapter 5: Cross-Site Request Forgery Attacks

## Core Idea
Three conditions: a live session, an action that matters, and parameters that can be guessed (pp.231-233).

## Frameworks Introduced
- **JSON by form**: `text/plain` form with the JSON in the field name; a dummy field absorbs the `=` (pp.237-239).
- **Several steps**: two forms, one hidden frame, a delay between them (pp.241-244).

## Reference Tables
| Defence | Way around |
|---|---|
| token | leave it out (p.246-247) |
| Referer needed only if present | tell the browser not to send it (p.248-249) |
| loose name match | `example.com.evil.com` (p.249) |
| SameSite Strict | redirect inside the site, or a sibling subdomain (pp.254-256) |
| SameSite Lax | GET accepted in place of POST (p.256) |

## Anti-patterns
- **Asking for a password again** is the defence that still holds after XSS (p.250).

## Key Takeaways
1. XSS reads the token first and then sends the real request (pp.250-252).
2. A script inside the site's own page makes the request same-site (p.255).

## Connects To
- **Ch 4**: XSS. **Ch 12**: CORS.

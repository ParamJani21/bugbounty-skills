# Chapter 20: A Web Application Hacker's Toolkit

## Core Idea
The proxy is the one tool you cannot do without. Scanners find bugs with a clear signature and miss the ones that need understanding (pp.783-826).

## Frameworks Introduced
- **User-directed testing**: browse by hand through the proxy, then send chosen requests to the repeater, fuzzer, token analyser or scanner (pp.805-807).
- **Proxying a client that has no proxy setting** (pp.790-791)
  - How: point the host name at 127.0.0.1, listen on the same port in invisible mode, and set the real address inside the proxy. Without that last step it loops.

## Reference Tables
| Scanners find | Scanners miss |
|---|---|
| reflected XSS, some SQL injection, some traversal and command injection, directory listings, backup files | access control, changed values with a meaning, logic flaws, weak design, token patterns, leaked data |
(pp.810-811)

## Anti-patterns
- **An unguided scan**: it may press delete or reset on an admin page, or log itself out (pp.797, 815).
- **Trusting a clean scan** (p.812).

## Key Takeaways
1. Give the scanner a session and check that it stays logged in (pp.814-815).
2. Some bugs need one parameter to cause an error and another to carry the payload (p.813).
3. Blocked images or scripts may be a certificate problem from the proxy; install its CA (pp.793-794).
4. Write a small script when tokens change on every page (p.822).

## Connects To
- **Ch 14**: automation. **Ch 21**: the order of work.

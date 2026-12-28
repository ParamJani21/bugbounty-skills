# Chapter 19: Finding Vulnerabilities in Source Code

## Core Idea
You do not need to be an expert programmer. Follow input, search for known patterns, and read the risky parts closely (pp.737-782).

## Frameworks Introduced
- **Threefold approach** (p.739)
  - How: trace user data from its entry; search for signatures; read security code, external interfaces and native code line by line.
  - Why it works: quick finds come first, which leaves time for the hard ones.
- **Black box and white box together**: confirm a code finding on the running app, and explain odd behaviour in the code (pp.738-739).

## Reference Tables
| Looking for | Search |
|---|---|
| SQL injection | quoted pieces such as `"SELECT`, `" WHERE`, `" ORDER BY`, ignoring case |
| Dynamic SQL in the database | `EXEC`, `EXECUTE IMMEDIATE` |
| Commands | `Runtime.exec`, `Process.Start`, `system`, `passthru`, backticks |
| Redirects | `sendRedirect`, `Response.Redirect`, `header("Location` |
| Doubt in comments | bug, problem, bad, hope, todo, fix, overflow, crash, inject, xss, trust |
(pp.741-742, 744, 747, 751-759, 767-768, 777)

## Anti-patterns
- **Decoding after the check** (pp.743-744).
- **A safe function used wrongly**: `strncpy` with the source length as its limit (p.745).
- **Trusting prepared statements** when the stored procedure joins strings itself (p.777).

## Worked Example
A redirect script removes any `//host` part, then decodes once more. The value `http:%25252f%25252fwahh-attacker.com` has no `//` when checked and becomes a full address afterwards (pp.743-744).

## Key Takeaways
1. XSS may need another parameter to have a set value, so scanners miss it (p.741).
2. Check wrappers and custom classes before you start (p.740).
3. Java `exec` does not read shell characters, but options and path steps can still matter (pp.751-752).
4. PHP turns `query[a]=x` into an array, which surprises code that expects text (p.763).
5. Oracle procedures run as their owner by default (p.778).

## Connects To
- **Ch 9, 10, 12, 16**: the bugs behind each signature.

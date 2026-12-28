# Chapter 14: Automating Customized Attacks

## Core Idea
Combine your own understanding with automation: find one request that shows a clear difference, then repeat it with changes (pp.607-650).

## Frameworks Introduced
- **Three uses**: enumerating identifiers, harvesting data, and fuzzing (pp.608-609).
- **Request and response pair**: one parameter holds the target value, and the reply changes in a steady way (p.610).
- **Session-handling rules**: a scope plus actions, using a cookie jar and macros to renew sessions and tokens (pp.639-645).

## Reference Tables
| Sign of a hit | Example |
|---|---|
| Status code | 200 against 500 |
| Length | an empty template is shorter |
| Body text | "Invalid document ID" |
| `Location` | `/download.jsp` against `/error.jsp` |
| `Set-Cookie` | only on a good login |
| Time | extra work for a valid name |
(pp.610-612)

## Anti-patterns
- **Trusting only the main sign**: also read the length column; two longer pages were administrators' pages (pp.633-634).
- **Changing many parameters together** while fuzzing (p.628).

## Worked Example
Six logins gave tokens where the second part was ignored by the app and the last part rose. A run over the last three hex digits found valid sessions by status 200 (pp.630-633).

## Key Takeaways
1. CAPTCHA: look for the answer in the image URL, a hidden field or a comment (p.646).
2. Try one solved answer many times, and try leaving the parameter out (p.647).
3. Step through page numbers and collect the titles (p.634).
4. Use a macro to fetch a fresh CSRF token before each request (p.644).

## Connects To
- **Ch 7**: token analysis.
- **Ch 8**: harvesting through broken access control.

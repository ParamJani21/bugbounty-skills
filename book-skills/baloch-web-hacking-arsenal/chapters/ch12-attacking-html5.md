# Chapter 12: Attacking HTML5

## Core Idea
Newer browser features move data without the server seeing it. Most of the resulting bugs are DOM XSS (pp.469-502).

## Frameworks Introduced
- **Stored in the browser, shown later**: address to local storage or IndexedDB, then to `innerHTML` (pp.476-482).
- **Message listeners**: check the origin test, then the sink (pp.482-486).
- **Socket hijack conditions**: no origin check, cookie login, no token, no SameSite (p.494).

## Reference Tables
| Feature | Test |
|---|---|
| Origin header used as login | send it with curl (pp.471-472) |
| page loads an address from the hash | host HTML with an open CORS header (pp.472-473) |
| allowed hosts for that load | open redirect on one of them (p.474) |
| chat over WebSocket | markup in a message (pp.493-495) |
| framing | overlay with an invisible frame (pp.497-501) |

## Anti-patterns
- **Correct origin check, unsafe sink**: the message still becomes HTML (pp.484-485).
- **Session in web storage**: no HttpOnly protection (p.476).

## Worked Example
A help site saved the last address in local storage and later built a breadcrumb with it. A payload after `#` ran on the next page (pp.477-478).

## Key Takeaways
1. The WebSocket key does not stop hijacking (p.496).
2. A worker has no DOM, but what it sends back may reach a sink (pp.487-489).

## Connects To
- **Ch 4**: DOM XSS. **Ch 5**: CSRF.

---
name: bugbounty-websocket
description: >
  WebSocket testing for authorized targets. Use for wss endpoints, cross-site WebSocket hijacking, Origin checks, close codes, and reading another user's data over a socket.
---

# Bug bounty: WebSockets

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Find the sockets

Search saved JavaScript for `wss://`, `new WebSocket(` and host variables near them. Then list the message types: look for `.send("name"`, `.call("name"` and the `switch` in the message handler. (Field)

## Test cases

### 1. Is a foreign website refused?
1. Connect with your own session cookie and `Origin: https://attacker.example`.
2. Send one harmless read request, such as "list my channels". **Do not stop at the handshake.**
3. Repeat with the site's own origin (control) and with no cookie (control).

| Result | Meaning |
|---|---|
| Foreign origin gets your data | Bug: cross-site WebSocket hijacking |
| `101`, then the socket closes when you ask for data | Safe. The check runs after the handshake (Field) |
| Your own origin is closed too | Your message is wrong. Fix it before you judge |

A `101 Switching Protocols` for any origin looks like a bug and often is not. (Field)

### 2. Is the origin check loose?
Try `https://target.com.attacker.example`, `https://xtarget.com`, `http://` instead of `https://`, `null`, and no `Origin`. Bug if any of them returns data. (Field)

Note: a missing `Origin` helps no attacker in a browser. Only a value that a web page can really send counts.

### 3. Does it work in a real browser?
Open the socket from a page on another site while logged in. If the cookie is `SameSite=Lax` or `Strict`, the browser leaves it out and there is no attack. `(general knowledge)`

### 4. Can you ask for another user?
Many messages carry a user ID. Use two accounts that you own. (Field)
- Send account B's ID on account A's socket.
- Send A's ID first, then B's on the same connection. The check may run only once.
- Send the ID as text and as a list.

Bug if B's data arrives. An error close is safe.

### 5. Are actions checked like reads?
Repeat test 4 with one harmless write on your second account, such as marking your own test notification as read. `(general knowledge)`

### 6. What happens after logout?
Keep the socket open, log out elsewhere, then send a read. Bug if private data keeps coming long after the logout. `(general knowledge)`

## Read the close codes

Codes 4000-4999 belong to the application. Build a small table from your controls: no login, foreign origin, wrong user, broken message. Different codes tell you which check you reached. (Field) `1011` means that the server failed on your input. `(general knowledge)`

## False positives

- Accepted handshake with no data.
- Messages that are the same for every visitor.
- A result from a script only. Browsers add cookie rules of their own.

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-csrf`, `bugbounty-cors`, `bugbounty-postmessage`, `bugbounty-access-control`, `bugbounty-test-controls`

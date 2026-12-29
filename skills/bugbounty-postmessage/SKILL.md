---
name: bugbounty-postmessage
description: >
  postMessage and window bugs on authorized targets. Use for message listeners, origin checks, targetOrigin, window.open names, and iframe messaging.
---

# Bug bounty: postMessage and windows

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## postMessage

- **Receiver does not check the sender.** Read each `message` handler. If `event.origin` is not compared, any window can send commands. (Bootcamp pp.325-326)
  - Frame the page, or open it with `window.open` if framing is blocked, and send the message the handler expects: (Bootcamp pp.330-331)

```js
const w = window.open("https://TARGET/page");
setTimeout(() => w.postMessage({action: "test"}, "*"), 3000);
```

  - Follow `event.data` to its use: a state change, `innerHTML`, `eval` or a `location` assignment. The last three can become XSS. `(general knowledge)`
- **Weak checks:** `indexOf`, `includes`, `startsWith`, `endsWith` or a loose regex on the origin. Reuse the CORS lookalike hosts. The safe form is exact equality. (Exact check: Bootcamp p.326; `indexOf` example: WSTG p.416; the rest `(general knowledge)`)
- **A correct origin check is not the end.** If the handler writes `event.data` to `innerHTML`, XSS on the trusted sender becomes XSS here. (WSTG pp.416-417)
  Note: the guide's examples compare the origin with a bare host name. Real `event.origin` values include the scheme, so such a check never passes.
- **Quick frame test:** `<iframe src="https://TARGET/page" onload="frames[0].postMessage('TEST','*')"></iframe>`. (Brute XSS p.34)
- **Sender uses `"*"` as the target.** Whichever page holds the window gets the data. Open or frame the page, trigger the message and log what arrives. (Bootcamp pp.325, 331; WSTG p.416)

```js
window.addEventListener("message", e => console.log(e.origin, e.data));
```

  Look for tokens, profile data or one-time codes. A message with no sensitive content is not a finding. `(general knowledge)`

- **Find listeners faster.** The Chrome extension `postMessage-tracker` lists every listener on the page. (WHA p.486)

## Newer research

### Predictable `window.open` name
- **When:** an OAuth popup opens with a fixed target name.
- **Test:** on your page, add an iframe with that name, pointing at any frameable resource on the opener's origin. Static `.js` files may lack `frame-ancestors`. Open the app, start the flow and see whether the popup loads in your frame.
- **Why:** the browser reuses an existing window of that name. The app's `event.source` check still passes, and you can navigate the frame to a callback holding your own code.
- **Impact:** the attacker's integration is linked to the victim's workspace. Fix: a random name per session. (CTBB: window.open target) See `bugbounty-oauth-saml`.

### `targetOrigin` confusion with numeric hosts
- **When:** a page checks a user-supplied origin by regex, then passes it to `postMessage`.
- **Test:** against `https?://[^.]+[.]target[.]com`, send `http://2130706433/.target.com`.
- **Why:** the regex reads raw text. The URL parser turns the integer into `127.0.0.1` and ignores the path. Hex, octal and short forms work too.
- **Impact:** message data goes to an origin you control. This is specified browser behaviour, so the check is at fault. (CTBB: targetOrigin IP) Other origin checks are listed above.

## Research sources

- window.open target: "Can a Predicted `window.open` Target Really Be That Impactful?", Achbani Ismail. https://lab.ctbb.show/research/can-a-predicted-window-open-target-really-be-that-impactful
- targetOrigin IP: "postMessage targetOrigin bypass via IP normalization", Mathias Karlsson. https://lab.ctbb.show/research/postmessage-targetorigin-bypass-via-ip-normalization

Products named are examples, not targets. Fix status is as each article gave it.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Brute XSS = Brute XSS Cheat Sheet
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-xss`, `bugbounty-xss-bypass`, `bugbounty-csrf`, `bugbounty-clickjacking`, `bugbounty-cors`, `bugbounty-open-redirect`, `bugbounty-prototype-pollution`, `bugbounty-cspt`, `bugbounty-client-side-sweep`, `bugbounty-oauth-code-leak`

---
name: bugbounty-csrf
description: >
  CSRF testing for authorized targets. Use for missing or weak CSRF tokens, SameSite cookies, forged requests, login CSRF, and cross-site WebSocket hijacking.
---

# Bug bounty: cross-site request forgery

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What to look for

The request must change state, be authenticated by something the browser attaches automatically (usually a cookie), and contain nothing the attacker cannot predict. The attacker cannot read the response, so target actions, not data. (Bootcamp pp.181-184; Playbook 1 pp.189-191)

- List every state-changing request with its method and parameters while using the app. (Bootcamp p.187)
- Start with email change, password set or change, 2FA disable, linked accounts, payment and permission changes. (Bootcamp pp.198-199; Playbook 1 pp.190-192; Tips image 14)
- Look for tokens in the body, URL, headers and cookies, not just a field called `csrf`. (Bootcamp p.188)
- In source code, look for a token or Referer check that runs only when the value is present, and for unfinished checks marked with TODO. (Bootcamp pp.371-372)
- If the target builds its own framework, expect uneven protection and check each feature separately. (Hackerish pp.52, 57-58)
- When features use different token names or styles, find the weaker one and search for it elsewhere. (Zseano p.22)
- Browser-managed logins count as well: HTTP Basic credentials are attached automatically, like cookies. (WSTG p.204)
- Internal admin panels can be targets even if you cannot reach them, because the victim's browser can. (WSTG p.205) Browsers are adding limits on requests from public sites to private addresses, so test it. `(general knowledge)`

## Check the cookie first

- `SameSite=Strict`: cookie not sent on cross-site requests. `Lax`: sent only on top-level navigation with a safe method, so not on cross-site POST, iframes, images or AJAX. `None`: sent everywhere. (Bootcamp pp.185-186)
- Classic CSRF remains possible when a GET changes state, when the cookie is `SameSite=None`, or in a browser that does not default to Lax. (Bootcamp p.186)
- Note: browser defaults and third-party cookie blocking have changed since the book. Reproduce in a current, named browser and version, and quote the actual `Set-Cookie` line.
- Chrome sends a cookie that has *no* SameSite attribute on top-level cross-site POSTs for about two minutes after it is set. An explicit `Lax` gets no such window. `(general knowledge)`
- SameSite works on *site*, not origin. An XSS or takeover on a sibling subdomain can send same-site requests. `(general knowledge)`

## How to test

1. Replay the request with the token removed to see whether it is enforced at all.
2. Build a page on a different site and open it in a browser logged in to your test account: (Bootcamp pp.188-189; Playbook 1 p.191)

```html
<form id="f" method="POST" action="https://TARGET/email/change">
  <input name="email" value="mytest+csrf@example.com">
</form>
<script>document.getElementById("f").submit()</script>
```

3. Confirm the change in the account itself, not from the status code. (Bootcamp p.189)
4. For a GET action, use a link or top-level navigation. An `<img>` works only if the cookie is sent on subresource requests. (Bootcamp pp.186, 190-191)

Replaying from a proxy proves missing validation, not CSRF. The browser test also covers cookies, Referer and CORS. (Bootcamp p.189)

## Bypasses

Try these in order, one change at a time.

- **Drop the token**, or send it empty. Many apps validate only when it exists. (Bootcamp pp.191-192, 371-372)
- **Use your own token.** Take a fresh one from a second account. Works when the server checks that a token is valid but not whose it is. (Bootcamp pp.192-193)
- **Change the method.** Move POST parameters to GET, or the reverse; protection may cover only one. (Bootcamp pp.190-191) Also try `_method=POST` style overrides. `(general knowledge)`
- **Double-submit cookie.** The server only compares cookie and parameter, so any matching pair passes. You need a way to set the victim's cookie, such as a cookie-injection bug or a controlled subdomain. (Bootcamp pp.193-194)
- **Referer check, missing header:** add `<meta name="referrer" content="no-referrer">`. Passes if the check is skipped when the header is absent. (Bootcamp pp.194-195)
- **Referer check, substring match:** host the page at `target.com.attacker.com` or `attacker.com/target.com`. (Bootcamp pp.195-196)
  Note: browsers now send only the origin cross-site by default, so the path variant needs `<meta name="referrer" content="unsafe-url">`.
- **Predictable value used as a token:** a user ID or UUID in place of a token is no protection if it leaks in URLs or search results. (Tips image 28)
- **Custom header required:** a plain form cannot add one. Remove headers one by one to find which matters, then check whether CORS lets another origin send it with credentials. If so, script can make the request. (Hackerish pp.56-58) See `bugbounty-cors`.
- **JSON body:** test whether the server accepts `text/plain` or form encoding. A true `application/json` request triggers a CORS preflight. `(general knowledge)`
  - A plain form can produce valid JSON with `enctype="text/plain"`. The browser sends `name=value`, so put most of the JSON in the field name and let a dummy key absorb the `=`. It works only if the server ignores the content type and the extra key. (WSTG p.206)

```html
<form method="POST" action="https://TARGET/api/email" enctype="text/plain">
  <input name='{"email":"mytest@example.com","x":"' value='"}'>
</form>
```
- **Token intact but page frameable:** use clickjacking, since the real page supplies the token. (Bootcamp pp.189-190)
- **Error page that refills the form:** a blank token may return "please resubmit" with the attacker's values already filled in and a valid token. If that page can be framed, one click completes the change. (Zseano p.65)
- **XSS anywhere on the origin:** read the token and send the request. (Bootcamp p.196)

### Actions with two steps

One page can send both requests. Aim both forms at a hidden iframe, submit the first, then submit the second after a short delay (the book uses 3 seconds). It works if step two needs nothing secret from step one. (WHA pp.241-244)

### SameSite is not the end

- **Strict:** look for a page on the target that redirects by script to a path you control. The second request starts inside the site, so the cookie goes with it. (WHA pp.254-255)
- **Lax:** replay the POST as a GET. If the server accepts it, a plain link or redirect is enough. (WHA pp.256-257)

## Related attacks

- **Cross-site WebSocket hijacking.** The handshake is an HTTP request that carries cookies. If the server checks neither `Origin` nor an unpredictable token, a hostile page can open an authenticated socket. (Playbook 1 pp.204-211)
  - Test: log in, then from another site run `new WebSocket("wss://TARGET/path")`. See whether it connects as you and what messages you can send and receive. (Playbook 1 pp.208-210)
  - Unlike CSRF, the attacker can also read replies, so check for private data. SameSite rules apply to the handshake too. `(general knowledge)`
  - Quick check outside the browser: connect with a WebSocket client using your cookie and a foreign `Origin`, then replay captured messages. (WSTG pp.412-413) This shows only that the server ignores `Origin`; confirm in a real browser. `(general knowledge)`
  - The protocol has no login or permission model of its own. Swap IDs in messages, send actions meant for a higher role, and fuzz message fields for injection and XSS as you would HTTP parameters. (WSTG p.413)
  - Check that the socket uses `wss://`. (WSTG pp.412-413) Also log out and see whether an open socket keeps working. `(general knowledge)`
- **On-site request forgery.** Input lands in a URL the page itself loads, such as an image path. With quotes encoded, `../` may still redirect the request to another same-site endpoint, sent with cookies and a same-site Referer. (Playbook 2 pp.218-222)
  - Encode `&` as `%26` to pass several parameters, and absorb a forced suffix such as `.jpg` with a dummy last parameter. (Playbook 2 p.221)
  - It needs a GET endpoint that changes state. Use a harmless one for proof. `(general knowledge)`

- **Image path that takes a value.** `type=question` becomes `<img src="/images/question.gif">`. End the forced suffix with `#`, or absorb it with `&`. HTML encoding does not stop this. (WAHH2 pp.538-539)
- **Client-side parameter pollution.** The page copies its URL parameters into its own action links. Send `start=1%26action=delete`: the "reply" link then holds two `action` values and a valid token. It depends on which copy the server uses. (WAHH2 pp.584-585)

- **`Sec-WebSocket-Key` is not a defence.** It only shows that the server speaks WebSocket. (WHA p.496)

### Token designs that fail

- **Only the last step has a token.** If step one redirects to a URL that holds the token, the victim's browser follows it and completes the action. (WAHH2 p.545)
- **Reflected XSS and tokens.** XSS on a page that itself needs a token does not help. Look for XSS on an unprotected page, then read the token from there. (WAHH2 p.546)
- **Token tied to the user, not the session.** Get one for your own account, log the victim in as you, then use it. (WAHH2 p.547)
- **Off-site image checked once.** The site verifies that your image URL returns an image, then you change it to a redirect to an action. (WAHH2 p.541) Prove it with your own accounts only.

## Paid report patterns

- **State change over GET.** Search proxy history for GET requests with verbs in the path (`disconnect`, `delete`, `link`). The proof is a single `<img src>`. Shopify Twitter disconnect, $500, H1 111216. (Real-World pp.96-98) Check SameSite first: with `Lax`, an image does not carry the cookie but a top-level link does. `(general knowledge)`
- **API routes used by the mobile app or an admin host.** They often lack the token that web forms have. Instacart zones, $100, H1 157993. (Real-World pp.98-100)
- **Token leaked in a script file.** (Real-World pp.100-104)
  1. Search all proxy history for your own token's value, not its name.
  2. A JSON response is unreadable cross-origin, but a `.js` file is not: load it with `<script src>` and read the variable.
  3. Use the token in the most valuable request. In Badoo this linked the attacker's Google account to the victim's profile, a full takeover. $852, H1 127703.
- **Token smells:** very short, sent in a URL, or repeated across many responses. (Real-World p.103)
- **JSON endpoint:** resend the same body as `text/plain` or form-encoded, which needs no preflight. (Real-World pp.93, 95)
- **Raise the severity:** a form that submits itself inside a hidden frame shows that no click is needed. (Real-World pp.91-92, 99) Note: framed third-party cookies are now often blocked, so confirm in a current browser.

## Proving impact

- **Account takeover by email change:** change to an address you own, then run the password reset. Test accounts only. (Playbook 1 p.190)
  - If the change needs confirmation, check whether an address you previously confirmed and removed can be added again, and what happens when the victim opens the confirmation link. (Tips image 55)
- **Password set without the old one:** accounts created by social login may have a "set password" request that needs no current password. (Bootcamp pp.198-199)
- **Optional old password:** remove the old-password field. If the change still works and there is no CSRF token, a finding dismissed as needing device access becomes remote takeover. (Tips image 28)
- **Setting change that leaks data:** redirecting where statements or notifications are sent. (Bootcamp pp.196-197)
- **Stored payload:** plant self-XSS in the victim's account. (Bootcamp pp.197-198)
- Delivery can be a link, an image for GET actions, or stored content. Describe it; do not post it where real users will load it. (Bootcamp pp.199-200)

- **Bugs "only an admin can reach".** SQL injection or command injection in an admin page without a token can be fired through the admin's browser. Rate the pair, not the parts. (WAHH2 pp.542-543)

## False positives

- Token is constant across requests but is tied to the session and unpredictable. One such report was closed as informative. Show a working cross-site request instead. (Hackerish pp.20-21)
- Login, logout, language or cart actions: usually low or excluded unless chained. A forged cart change is an annoyance, not account compromise. (Bootcamp p.184)
- Authentication by an `Authorization` header set by script. Browsers do not attach it cross-site. `(general knowledge)`
- The form was accepted but the cookie was missing, so nothing changed. `(general knowledge)`

## Newer research

### SameSite=Strict and the DevTools refetch
- **When:** the target has any service worker, and the victim opens DevTools on the result of a cross-site POST.
- **Test:** repeat with the worker unregistered; the request should stop.
- **Why:** Chrome's refetch reached the service worker, which resent the POST from the target's own context with Strict cookies.
- **Impact:** CSRF, but with unlikely interaction; Chrome rated it S3. Patched; no version given. (CTBB: SameSite Strict)
- **Lesson:** ask which component re-issues a request and whose context it uses.

## Research sources

- SameSite Strict: "Breaking SameSite=Strict in Chrome", Mian. https://lab.ctbb.show/writeups/breaking-samesite-strict-in-chrome

Products named are examples, not targets. Fix status is as each article gave it.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-xss`, `bugbounty-xss-bypass`, `bugbounty-clickjacking`, `bugbounty-cors`, `bugbounty-postmessage`, `bugbounty-open-redirect`, `bugbounty-prototype-pollution`, `bugbounty-cspt`, `bugbounty-websocket`, `bugbounty-login-csrf`, `bugbounty-cookie-tossing`

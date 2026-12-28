---
name: bugbounty-clickjacking
description: >
  Clickjacking and UI redressing on authorized targets. Use for framing checks, X-Frame-Options, frame-ancestors, and frame-busting bypasses.
---

# Bug bounty: clickjacking

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What to look for

- Both conditions must hold: the page can be framed by another site, and it has a state-changing action. (Bootcamp pp.175-176)
- The action must be possible with clicks alone. URL parameters that prefill a form help; required typing usually rules it out. (Bootcamp pp.172, 176-177)
- Read the scope first. Many programs exclude clickjacking or accept it only with demonstrated impact. (Bootcamp p.169)

## How to test

1. Check the page's own response for `X-Frame-Options: DENY` or `SAMEORIGIN`, or CSP `frame-ancestors`. (Bootcamp pp.175, 177; Playbook 2 pp.238, 240)
2. Check the session cookie. With `Lax` or `Strict` the framed page loads logged out on another site. (Bootcamp pp.176-177)
3. Frame it from a different site, while logged in: `<iframe src="https://TARGET/settings" width="800" height="600"></iframe>`. A blank frame means it is blocked. (Bootcamp p.177)
4. Overlay a decoy and complete the action on your test account. The frame sits on top, nearly transparent: (Bootcamp pp.172-174, 177)

```html
<style>
  iframe { position:absolute; top:0; left:0; width:800px; height:600px; opacity:.3; z-index:2 }
  button { position:absolute; top:300px; left:120px; z-index:1 }
</style>
<button>Continue</button>
<iframe src="https://TARGET/settings"></iframe>
```

Keep the opacity visible while aligning, then lower it for the demonstration.

## Bypasses

- **`ALLOW-FROM`:** obsolete and ignored by major browsers. With no `frame-ancestors` alongside it, the page is unprotected. (Bootcamp p.179)
- **JavaScript frame-busting:** find what it compares. If it checks only the top window, place your page inside a target page that embeds outside content, so top and innermost frames are both the target. (Bootcamp pp.177-178)
- **`<iframe sandbox="allow-forms">`:** stops the frame-busting script while leaving forms working. Fails if the action itself needs JavaScript. (`sandbox` against frame-busting: WSTG p.405; the rest `(general knowledge)`)
- **Uneven headers:** check each sensitive page, including mobile, legacy and error variants. `(general knowledge)`
  Mobile versions are a common gap, and a proxy may strip the header on the way. (WSTG pp.404, 408)
- **Double framing:** a script that sets `parent.location` fails when the target sits two frames deep, because it may not navigate that parent. (WSTG pp.404-405)
  Note: the guide also lists tricks for IE, old Safari and the browser XSS filters (pp.405-407). Those are obsolete.

- **Step one by CSRF, step two by click.** Load the confirm page in the frame with a cross-site request; the page supplies its own token. (WAHH2 pp.548-549)
- **Typing and dragging.** The original research also passed chosen keystrokes to the frame and had users drag text between frames. (WAHH2 p.549) Note: browsers have limited cross-origin dragging, so prove it before you claim it.

## Proving impact

- Choose the most damaging click-only action available: transfers, deactivation, permission grants. A theme change will not count. (Bootcamp p.179)
- Two clicks can chain: change the billing address for statements, then trigger sending one. State the number of clicks. (Bootcamp pp.179-180)
- **Confirmation page as the target.** In a multi-step action, check whether the confirm page accepts its values in the URL. Frame that page with your values filled in: it supplies a valid CSRF token and needs one click. (WSTG pp.408-409, 411)
- A cookie-consent banner is a believable decoy. (Bootcamp p.180)

## False positives

- A missing header on a static or logged-out page. No sensitive action means no vulnerability. (Bootcamp p.179)
- The page frames, but the user is logged out because of SameSite or third-party cookie blocking. `(general knowledge)`
- The test was framed from the same site. Host it on an unrelated domain. `(general knowledge)`

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-xss`, `bugbounty-xss-bypass`, `bugbounty-csrf`, `bugbounty-cors`, `bugbounty-postmessage`, `bugbounty-open-redirect`, `bugbounty-prototype-pollution`, `bugbounty-cspt`

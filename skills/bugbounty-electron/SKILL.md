---
name: bugbounty-electron
description: >
  Electron desktop app testing for authorized targets. Use for app.asar review, nodeIntegration, sandbox, preload scripts, webview, custom protocol handlers, openExternal, and turning XSS into code execution.
---

# Bug bounty: Electron desktop apps

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Run tests on your own machine and accounts, and prove code execution with a harmless
command.

## Get the code

The app's JavaScript is usually in `resources/app.asar`; unpack it with `npx asar extract app.asar out`. (general knowledge)

## What to check

| Check | Why it matters |
|---|---|
| `nodeIntegration` / `nodeIntegrationInWorker` set to true or 1 | script in the page can use Node, so XSS becomes code execution (Electron checklist pp.7-8) |
| `sandbox` off for remote content | framework APIs stay reachable even without Node (pp.9) |
| `preload` scripts | they have Node access even with nodeIntegration off and sandbox on; read what they expose to the page (pp.11-12) |
| `<webview>` creation | attributes and preload path should be stripped and the URL checked in `will-attach-webview` (p.8) |
| `shell.openExternal` with page data | can open dangerous links or programs (p.18; general knowledge) |
| custom protocol handlers | a web page can send them input (checklist list, p.2; general knowledge) |
| `allowRunningInsecureContent`, experimental features | weaken web protections (p.14, p.16) |

Note: the source is from 2017. Defaults have changed; newer versions turn `nodeIntegration` off and
`contextIsolation` on. Check `contextIsolation: false`, and the app's Electron version. (general knowledge)

## Proving impact

Show the path from input another person controls (message, file name, link, profile field) to a command or a
local file read. A weak setting with no way to inject is usually low. (general knowledge)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.

- Electron checklist = Electronegativity: A Study of Electron Security (Carettoni, Black Hat USA 2017)

## Related skills

`bugbounty-xss`, `bugbounty-source-review`, `bugbounty-postmessage`

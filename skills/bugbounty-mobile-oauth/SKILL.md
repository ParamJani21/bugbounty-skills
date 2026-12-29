---
name: bugbounty-mobile-oauth
description: >
  App login testing for authorized targets. Use for OAuth codes sent to custom URL schemes, deep link callbacks, scheme hijacking, and return addresses taken from mobile or desktop apps.
---

# Bug bounty: app login and custom schemes

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Why apps differ

An app cannot keep a client secret, and its callback is often a custom scheme such as `exampleapp://`. Any other app on the phone can claim the same scheme. `(general knowledge)`

## Test cases

### 1. Collect the app's login settings
Decompile the app and read it without running it. Search for `client_id`, `redirect_uri`, `oauth`, `code_challenge` and `://`. Search web scripts too, because account pages may list the client IDs of every app. (Field)

### 2. Is the whole callback checked, or only the scheme?
Ask for a login with `exampleapp://anything-else`. Bug if the server accepts any host or path behind the scheme. (Field)

### 3. Does the web login send codes to that scheme?
Run the login in a normal desktop browser with the app's client ID.
- Is there a permission screen that names the app?
- Does the browser ask before it opens the app?
- Is the code in the link?

Bug candidate if a plain web link leads to a code for the app's scheme with no permission screen. (Field)

### 4. Can another app receive it?
On your own test phone, install a small app of your own that registers the scheme. Android shows a chooser or uses the default app. `(general knowledge)` If you have no phone, say that this step is untested.

### 5. Is PKCE required?
Leave out `code_challenge`. If a code is still issued, note it. (Field) It matters because a stolen code then needs no extra secret. `(general knowledge)`

### 6. What may the token do?
Ask for a made-up scope and see whether the server refuses it. An issued code does not prove that the scope was granted. (Field)

### 7. Are verified links used?
Check `/.well-known/assetlinks.json` and `/.well-known/apple-app-site-association`. Verified links have an owner, custom schemes do not. `(general knowledge)`

## Proving impact

- Show the code arriving at the scheme with your own account.
- State what the attacker needs: a malicious app, or a user who opens a link.
- Do not exchange the code without permission.

## Fix to suggest

Verified app links, an exact callback, required PKCE, and a permission screen when the login starts outside the app.

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-oauth-saml`, `bugbounty-oauth-code-leak`, `bugbounty-android`, `bugbounty-ios`, `bugbounty-test-controls`

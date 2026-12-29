---
name: bugbounty-oauth-saml
description: >
  Single sign-on testing for authorized targets. Use for OAuth, OpenID Connect, redirect_uri, state, SAML assertions, and SCIM provisioning.
---

# Bug bounty: OAuth, SAML and SSO

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What to look for

- **Identify the SSO type first.** A cookie with a parent `Domain` means cookie sharing. XML or a base64 blob near the word `saml` means SAML. `client_id`, `redirect_uri` and `state` mean OAuth. (Bootcamp p.334, p.339, p.345-346)

## OAuth and OIDC

- **Baseline.** Record `client_id`, `response_type`, `redirect_uri`, `scope` and `state`, then the code exchange and what the app does with the returned email. (Bootcamp p.339-340)
- **Token theft through an open redirect.** An allowlist may accept a callback that redirects onward. A token in the URL fragment survives cross-domain redirects. Test:
  - a redirect parameter on the callback: `redirect_uri=https://app/callback?next=https://YOUR-HOST`
  - a callback that redirects by Referer, with the flow started from your page
  - a chain: callback → another in-domain open redirect, such as logout → your host

  (Bootcamp p.340-342, p.346)

  Note: the book's examples use `response_type=code` but show `#access_token`. Fragment tokens belong to the implicit flow (`response_type=token`), now discouraged. In the code flow the code is a query parameter, so you need a different leak (Referer, a script on the landing page, a redirect that copies the query), and PKCE or the client secret may still block its use.
- **`redirect_uri` matching.** Vary path, subdomain, port, encoding, `@` and duplicate parameters. A loose match matters only when a code or token reaches a place you control. (general knowledge)
  - Test leftover development entries as well: `localhost`, the bare company domain and shared cloud hosts such as `amazonaws.com`. (Zseano p.49) `localhost` affects only users running something there. (Zseano p.49)
- **`state`.** It acts as the CSRF token for the flow. (Bootcamp p.339) Remove it, reuse it, and swap it between sessions; look for forced login or linking. (general knowledge)
- **PKCE and codes.** Drop the verifier, send a wrong one, reuse a code, and redeem it from another client. (general knowledge)
- **Consent and scope.** Press Cancel and check whether a token was still issued and what it can do. Compare the scopes shown with the calls the token can make. Disconnect the app and replay the token. (Zseano p.47-49)
- **Email as identity.** Some apps log the user into whichever local account has the provider's email. (Bootcamp p.340) Test whether an unverified provider email, or a local account pre-registered with that email, merges with the victim's. (general knowledge)
- **Long-lived tokens.** Replay the same access token after logout and after a password reset. (Bootcamp p.342)

- **Lookalike host in `redirect_uri`.** If the server accepts non-Latin letters, an IDN host that looks like the real one may pass. It becomes an `xn--` name in the browser. (WHA pp.335-336)

## SAML

Capture the response sent from the browser to the service provider, decode it, edit it, re-encode it the same way and send it. SAML Raider handles the editing. (Bootcamp p.345-346) Use two accounts you own as attacker and victim.

1. **No verification.** Change the identity field (`NameID`, username, email) and leave the rest. (Bootcamp p.345; Playbook 2 p.161)
2. **Signature removal.** First empty `SignatureValue`, then delete the whole signature element. Some code verifies only when one is present. (Bootcamp p.337, p.345-346; Playbook 2 p.162-166)
3. **Predictable signature.** Check whether the value is just an encoding of the user data. (Bootcamp p.337)
4. **Encrypted but unsigned.** Encryption hides content but does not protect integrity. (Bootcamp p.338)
5. **Comment injection.** Put an XML comment inside the identity value. (Playbook 2 p.166) Note: the book says the comment simply disappears. The exploitable case is a parser that returns only the text *before* the comment while canonicalization keeps the signature valid. Register `victim@corp.example<!---->.yourdomain.example` at the provider and see whether the service provider reads only `victim@corp.example`.
6. **Signature wrapping (XSW).** The verifier checks the element the signature references; the application may read another. Keep the signed original and add a forged copy. (Playbook 2 p.167-168) The variants differ in placement:
   - XSW 1-2: forged *response* wrapping the original, with an enveloping or a detached signature. (Playbook 2 p.169-171)
   - XSW 3-4: forged assertion before the original, or containing it. (Playbook 2 p.171)
   - XSW 5-6: original signature moved into the forged assertion; in 6 the original assertion sits inside that signature. (Playbook 2 p.172-173)
   - XSW 7-8: a loosely validated `Extensions` or `Object` element, with matching IDs. (Playbook 2 p.174-175)

   Note: no error does not prove success. Confirm that the session belongs to the forged identity.
7. **SAML fields as input.** Values may reach SQL, HTML or an XML parser; test for SQLi, XSS and XXE. (Bootcamp p.338)
8. **Replay and audience.** `AudienceRestriction` names the one service provider an assertion is meant for; every other provider should reject it. Slack's `/sso/saml` endpoint accepted an expired assertion issued for GitHub and logged the researcher in under the username inside it. (Web: Slack SAML)
   - Test the two checks separately: a fresh assertion for the wrong audience, then an expired one for the right audience. (general knowledge)
   - Use an identity provider and two service providers you control, with test users only. The Slack test used another person's username; do not repeat that. (general knowledge)
   - Note: the post does not explain why Slack trusted the signature. A wrong-audience assertion normally works only if the target already trusts that signer.

## SCIM provisioning

SCIM lets a customer's identity provider create and edit accounts in the app, so its admin is a possible attacker. (general knowledge)

- **Existing account captured by email change.** On HackerOne, an organization admin imported existing members into Okta, kept the victim's `username`, and changed only `email` to an address on the admin's verified domain. The sync changed the victim's login email with no notice to them, and a password reset completed the takeover. (Web: HackerOne SCIM)
- **Test each field alone.** Changing `username` and `email` together only created a new user, and an unverified domain was rejected. The gap was in one combination. (Web: HackerOne SCIM)
- **Also check:** linking by `externalId`, reactivating a removed user, role or group changes, and whether existing sessions survive. (general knowledge)
- **Proof.** Use a sandbox organization and a second account of your own as the victim. The impact is that the account also exists outside that organization; control of accounts the organization owns may be intended. (general knowledge)

## Dynamic client registration SSRF

Look for a registration endpoint such as `/register` or `/connect/register`. The server may later fetch URLs you supply: `logo_uri`, `jwks_uri`, `request_uris`, `sector_identifier_uri`. (CEH14 p.270) Point each at a host you control and watch for a request. Register only test clients, then continue with `bugbounty-ssrf`.

## Stealing codes on a broken sign-in ("dirty dancing")

Make the provider issue a valid code or token that the site fails to use, so it stays in the URL, then find something on that page that leaks the URL. (Dirty Dancing pp.6, 11)

- **Break the flow:** wrong `state`; change `response_type` or `response_mode` (for example `code id_token` moves values into the fragment); change the case of the `redirect_uri` path where the provider allows it. (Dirty Dancing pp.6-8)
- **Leak the URL:** a `postMessage` listener with a weak origin check, such as an analytics SDK that replies with `location.href`. (Dirty Dancing p.11)
- Use your own account in both roles.

## OAuth on MCP servers

Remote MCP servers often run two OAuth layers (client to server, server to upstream). Check each: PKCE enforced on one layer but missing on the upstream request; a `redirect_uri` carried inside `state` and accepted without checks; open registration that takes any redirect domain. (MCP auth study pp.11, 13)

## Proving impact

- Log in as your own second account, show its identity page, and stop. (general knowledge)
- State the victim interaction needed and the token lifetime. (general knowledge)
- For SSO flaws, name the other services that accept the same identity, without entering them. (Bootcamp p.347) Note: the book also suggests automating mass takeover. Never do that on a live target.

## Paid report patterns

- **Prefix check on `redirect_uri`.** `https://www.example.com.YOUR_HOST` was accepted. Slack, $100, H1 2575. (Real-World pp.323-325)
- **Double-encoded slash with `@`.** Microsoft login accepted `https%3a%2f%2foutlook.office.com%252f@YOUR_HOST`. The check decoded fully and saw a path; the redirect decoded once and saw a user name before `@`. $13,000. (Real-World pp.327-330)
  Method: change one thing at a time and compare the error texts. A different error means that you reached a different check. (Real-World p.330)
- **Extra step after login.** The app created a local account by POST with `"password":"not-provided"`. Logging in with the email address and that password worked. Flurry. (Real-World pp.325-327)
  1. Capture the full first sign-up through the provider.
  2. Look for any request that is not part of the standard flow.
  3. Log out and try normal login with each fixed value you saw. Use your own account only.
- **Forgotten trusted app.** A pre-approved Facebook app still listed a redirect domain that nobody owned. Registering it would catch tokens with no consent screen. (Real-World pp.330-333)
  1. List the provider's first-party client IDs and their redirect hosts.
  2. Check each host for an expired domain or a dangling record.
  3. Rate the impact by the scopes, and by whether consent is skipped.

## False positives

- A public `client_id`, or a forged JWT the server rejects. (general knowledge)

## Chains

- Open redirect → OAuth token → account takeover. (Bootcamp p.340-342)
- Subdomain takeover → shared cookie → every service in the SSO group. (Bootcamp p.335)

## Web sources

- Slack SAML: "Slack SAML authentication bypass", Antonio Sanso, 2017. https://blog.intothesymmetry.com/2017/10/slack-saml-authentication-bypass.html
- HackerOne SCIM: "Account takeover of existing HackerOne accounts through SCIM provisioning", HackerOne report 3178999, disclosed 2025. https://hackerone.com/reports/3178999

## Citations

- MCP auth study = A First Measurement Study on Authentication Security in Real-World Remote MCP Servers (arXiv 2605.22333)

- Dirty Dancing = Account hijacking using "dirty dancing" in sign-in OAuth-flows (Frans Rosen, Detectify)

- CEH14 = CEHv13 Module 14, Hacking Web Applications (read by text recognition)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Zseano = Zseano's methodology
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-access-control`, `bugbounty-jwt-sessions`, `bugbounty-account-takeover`, `bugbounty-rate-limits`, `bugbounty-business-logic`, `bugbounty-payments`, `bugbounty-race-conditions`, `bugbounty-web-cache`, `bugbounty-oauth-code-leak`, `bugbounty-mobile-oauth`, `bugbounty-login-csrf`

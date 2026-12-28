---
name: bugbounty-access-control
description: >
  Broken access control on authorized targets. Use for IDOR, BOLA, privilege escalation, 403 bypasses, forced browsing, and information disclosure.
---

# Bug bounty: access control and IDOR

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## What to look for

- **Four failure types.** Horizontal (a peer's data), vertical (a higher role's function), object-level (an ID accepted without an ownership check), and function-level (some routes check the role, others do not). Name the type in your notes; it decides which accounts you need. (Decoded p.40)
- **Any client-supplied reference.** User IDs, usernames, emails, message or receipt IDs, group names and filenames, wherever they travel: query, body, path, headers, cookies. (Bootcamp p.205; Playbook 2 p.131)
- **Predictable filenames.** A pattern such as `USERID-NN.jpeg` lets you derive another account's file URL. (Bootcamp p.202)
- **Writes as well as reads.** Changing an email or password, deleting messages, adding an admin and removing permissions all belong on the list. (Bootcamp p.202, p.205; Playbook 2 p.131-132)
- **Unlinked admin pages.** An obscure path or port is not a control. Look for panels through search engines, wordlists and framework defaults such as `/wp-admin/admin.php`. (Bootcamp p.304, p.306)
- **Internal dashboards on non-default ports.** One example: a `kibana` subdomain looked empty on port 80, but its default port 5601 served internal data without a login. (Hackerish p.32-33)
- **Areas that differ from the rest of the app.** Odd parameter names or endpoint conventions, and paid-plan features, often got less review. (Hackerish p.32, p.82)
- **References to functions, not only records.** A parameter such as `menuitem=12` may choose the feature to open. Map the values your role is given, then try the others. (WSTG p.184)
- **Choices filtered by the page.** If a dropdown lists only your projects, submit the ID of one it leaves out. (WSTG p.361)
- **Files behind the app.** Uploaded documents may sit in a storage bucket with its own rules. Request your second account's file at its storage URL. (WSTG p.178)
- **Account provisioning.** Check who can create or remove users, whether they can grant more than they hold, and who receives a removed user's files. (WSTG p.132)

## How to test

1. **Build the account matrix.** Two accounts per role: one attacker, one victim. Include group members and non-members, and repeat every test with no session. Programs sometimes grant extra or premium accounts on request. (Bootcamp p.204)
2. **Map with the highest role you own.** Walk every feature as that role and save each request that returns user data or changes state. (Bootcamp p.204-205)
3. **Swap one thing at a time.** Keep the attacker's session and put in the victim's ID. Watch the victim account in a second browser to confirm the effect. (Bootcamp p.205-206)
   - Also replay the victim's exact request with only the session changed; this catches endpoints that carry no visible ID. (general knowledge)
   - Repeat with the session you have just logged out of. (WSTG p.175)
   - Some references are split across parameters, such as `groupID` with `orderID`. Change each alone, then both. (WSTG pp.180, 184)
   - Test parent and child IDs separately, and mismatch tenant IDs between path, body and token. (general knowledge)
4. **Browse past the gate.** If login leads from `admin.php` to `dashboard.php`, request the second page directly without a session. (Bootcamp p.304-305)
5. **Tamper with client-held role flags.** Add or edit values such as `admin=1` in cookies, parameters or hidden fields. (Bootcamp p.304; Decoded p.53)
   - Permission fields in ordinary requests count too: a moderator whose request carried `"canEdit":"false"` could still edit an admin. (Zseano p.67-68) Test the action itself, whatever the flag says. (general knowledge)
   - Try extra body fields too (`role`, `owner_id`, `plan`), then re-read the object to see whether they stuck. (general knowledge)
   - Send the admin's own request (create user, delete event) with a normal session. If a user is created, check whether the requested role really works. (WSTG pp.177-178)
   - Look for hidden role fields in pages returned straight after login. (WSTG p.181)
   - In a wizard, change the user reference at every step. The first may be checked and the last not. (WSTG p.184) The per-step advice is (general knowledge).
6. **Automate the comparison.** Autorize replays traffic with a lower-privileged session; AutoRepeater and AuthMatrix swap cookies, headers and parameters. Review the hits by hand. (Bootcamp p.211)
7. **Recheck after a state change.** Toggle an object private → public → private, and retest after removal from a team, downgrade or link revocation. In one write-up, toggling a profile's visibility re-opened a fixed leak. (Tips img.7) Team and link cases are (general knowledge).

### More places where the check is missing

- **Compare two site maps.** Browse everything as the higher role, then let Burp's "compare site maps" repeat it with the lower role's session. Exclude logout. Equal replies on an admin page are the lead; differences elsewhere may be harmless. (WAHH2 pp.304-305)
- **Test each request of a wizard.** Include the final confirmation and every redirect. The menu may be protected and the last step not. Swap in the low role's cookie one request at a time. (WAHH2 pp.299, 307-308)
- **Data checked early, trusted late.** A transfer may check the source account in step 1 and take it from a hidden field in the last step. Change it only there. (WAHH2 p.299)
- **Method names in the URL.** From `getCurrentUserRoles`, try `getAllUserRoles`, `getAllUsers` and `listInterfaces`. Those without arguments are easiest. (WAHH2 pp.297, 313)
- **Files served directly.** Buy or open one item, then request its file URL from an account that did not. Look for a pattern in the names, such as an ISBN. (WAHH2 pp.299-300, 313)
- **Another method.** For a privileged action, try GET, HEAD and an invented verb as the admin first. For each one that works, repeat as the low role. HEAD may run the GET code. (WAHH2 pp.300-301, 314)
- **Your own page with a flag.** Add `admin=true` to the query and body of the home or settings page and look for new links. (WAHH2 p.310)
- **Referer as the check.** Remove it from an action that you are allowed to do. If the action now fails, the server relies on it. (WAHH2 p.310)
- **Country limits** based on IP address or on a location that the client sends can be changed by the user. (WAHH2 p.302)

### Shared platforms and tenants

- **Text you control in shared logs or admin screens** may be shown to the provider's staff. Test for stored XSS with a harmless marker. (WAHH2 p.698)
- **Shared parts:** customisation, reporting and stored procedures used by all customers may not check whose data they touch. (WAHH2 p.695-699)
- **Internal tools moved online** may have weak roles and long-lived tokens. (WAHH2 p.700-701)
- Prove it only between two tenants that you own `(general knowledge)`.

## Bypasses

### When the ID looks random
- **Decode it.** Try base64, base64url, hex and URL encoding. `MTIzNQ` is only `1235`. (Bootcamp p.207)
- **Check for a bare hash.** A 32-hex ID may be the MD5 of a small integer. Hash your own numeric ID, compare, then compute the ID of your second account. (Playbook 2 p.132-134)
- **Sample the generator.** Create a few accounts and compare IDs for time, counter or low-entropy patterns. (Bootcamp p.208)
- **Find where it leaks.** Another endpoint may list the private IDs. In one case a public user ID returned that user's conversation IDs, and each of those returned messages. (Bootcamp p.208)
  - Also check public profile source, image paths and search engine results. One photo's GUID was part of its public file URL. (Zseano p.29-30)
- **Try a plain integer anyway.** The server may accept the raw ID in place of the encoded one. (Zseano p.30; IDOR Notes p.1)

### When the endpoint seems safe
- **Offer an ID nobody asked for.** If `/api_v1/messages` relies on the cookie, append `user_id=OTHER` to the query or body. (Bootcamp p.208-209) JSON bodies and PUT requests are good places to add an `id`. (Zseano p.31)
- **Send the parameter twice or as an array.** The check and the lookup may read different copies. Try both orders: `user_id=ME&user_id=OTHER`, then reversed, then `user_id[]=OTHER&user_id[]=ME`. (Tips img.24; IDOR Notes p.2)
- **Change the JSON shape.** Repeat the key in one object, wrap the ID in an array (`{"userid":[123]}`), or nest it (`{"userid":{"userid":123}}`). A check that expects a number may skip or misread it. (IDOR Notes pp.2-3)
- **Rename the parameter.** Where the endpoint takes `album_id`, try `account_id` or another name seen elsewhere in the app. (IDOR Notes p.1) Arjun or Param Miner can find accepted names. (IDOR Notes p.2)
- **Traverse from your own ID.** Try `/users/delete/MYID/../OTHERID`: the check may read the first ID and the router the second. (IDOR Notes p.1) Use a raw request, because clients collapse `../`. (general knowledge)
- **Change the content type.** Send the same data as XML instead of JSON, or the reverse; another parser may skip the check. (IDOR Notes p.1)
- **Wildcard.** Send `*` in place of the ID on a read. (IDOR Notes p.2) Never do this on an update or delete, and stop if it returns other people's data. (general knowledge)
- **Change the method.** GET may be checked while PUT, PATCH or DELETE is not. Also move a POST body into a GET query. Use only your own second account's objects for destructive verbs. (Bootcamp p.209-210) An unexpected method may also trigger an error that leaks a secret needed for access. (Zseano p.64)
- **Change the representation.** Append `.json`, or request alternate outputs. WordPress `/feed/`, `/feed/atom/` and plugin REST routes have exposed profiles marked private. (Bootcamp p.210; Tips img.7, img.66)
- **Watch for blind results.** The response may look unchanged while the data arrives later by email, export, SMS or monthly report. Check the attacker's inbox and exports. (Bootcamp p.209)

### 401/403 on a path
These work when a proxy and the application parse the request differently.
- **Path variants:** `/admin/`, `/admin?x`, `/admin;/`, `/./admin/./`, `/.;/admin`, `/%2e/admin`, `/allowed/..;/admin`. (Tips img.66, img.72)
- **Letter case:** `/Admin/profile`, `/ADMIN/profile`. (IDOR Notes pp.1-2) Works when the rule is case-sensitive and the router is not. (general knowledge)
- **Partial matching:** rules built on `startsWith`, `endsWith` or `contains` can be passed with encoding or an allowed string elsewhere in the path. (WSTG p.182) The second form is (general knowledge).
- **Suffix and sub-resource variants:** `/users/ID/email`, `/users/ID&detail`, `/users/MYID&OTHERID`. (Tips img.66)
- **URL-override headers:** request an allowed path and add `X-Original-URL: /admin` or `X-Rewrite-URL: /admin`. (Tips img.67, img.72; WSTG pp.178-179)
  - Detect support first: request `/` with the header set to a path that does not exist. A "not found" reply means the header is honoured. (WSTG pp.178-179)
- **Referer trust:** set `Referer` to the protected URL. (Tips img.67)
- **Trusted-IP headers:** `X-Forwarded-For`, `X-Real-IP`, `X-Client-IP`, `True-Client-IP`, `X-Originating-IP` or `X-Remote-Addr` with `127.0.0.1`. (Tips img.53, img.72; WSTG p.179)
  - Also try `localhost`, private ranges such as `10.0.0.1`, and an address with a port (`127.0.0.4:80`). (WSTG p.179)
- **Direct origin or another virtual host:** the block may exist only at the edge. Confirm the origin is in scope. (Tips img.72)

Note: `/admin#` appears in such lists, but clients strip fragments before sending. It tests something only if a raw request carries the `#`. Older or newer API versions are covered in `bugbounty-api`.

### Path traversal in file parameters
- **Probe:** where a parameter names a file (`?page=index.html`, `?file=`, `?url=/images/1.png`), first step up to a harmless known file, then add `../` until you reach the root. (Bootcamp p.351-352; Playbook 2 p.127-128)
- **Encodings:** `%2e%2e%2f`, `..%2f`, and double encoding `%252e%252e%252f`. (Bootcamp p.352) Note: the book prints the last triplet as `%255f`, which decodes to an underscore; `%252f` is the slash.
- **Proof:** `/etc/passwd` is enough. (Playbook 2 p.128) Note: some examples use `/etc/shadow`. It normally needs root and holds password hashes, so avoid it.

## Information disclosure

- **Exposed `.git`.** Request `/.git/config` and `/.git/HEAD`, not only the directory. A 403 on the directory can still leave individual files readable. (Bootcamp p.354-355) Note: a blanket 403 rule looks the same, so a readable file is the real test.
  - With listing on, download recursively. With it off, walk `HEAD` → branch ref → commit → tree → blobs; objects live at `.git/objects/<2 hex>/<38 hex>` and are zlib-compressed. (Bootcamp p.355-357)
  - GitTools' dumper automates this. (Playbook 1 p.162)
  - If the branch ref returns 404, try `/.git/packed-refs` and `/.git/logs/HEAD`. (general knowledge)
- **Exposed `.svn`.** The same risk; svn-extractor rebuilds the tree. (Playbook 1 p.163-164)
- **Archived URLs.** List `web.archive.org/web/*/TARGET/*` and filter for `/admin`, `.conf`, `.env`, `.js` and `.php`. Check archived copies for credentials and endpoints that still work. (Bootcamp p.352-353)
- **Paste sites and gists.** Search the organization's name, domains and emails. (Bootcamp p.353-354)
- **Page source and JavaScript.** Search for `password`, `api_key`, internal IPs, comments and "TODO"; extract endpoints with LinkFinder. (Bootcamp p.350, p.357; Hackerish p.84)
- **Published documents.** Metadata can carry names, internal IPs and software versions. Follow links inside PDFs: a linked shared document may allow public comments and show its edit history. (Hackerish p.36; Tips img.65)
- **Backup and source suffixes.** Retry known files with `.bak`, `.old`, `.inc`, `.src` and `.txt`. (Hackerish p.85)
- **Errors and headers.** Verbose errors and `X-Powered-By` give versions to match against known CVEs. (Bootcamp p.350, p.358)

## IDs of a second object

Check permission on every ID in a request, not only the main one. In one case, a right to *view* a report was treated as a right to *use* it as `original_report_id` when closing a duplicate. (Duplicate report article p.4)

## ASP.NET cookieless paths

IIS with ASP.NET Framework has had authentication bypasses using a double cookieless path segment ("DuoDrop"). Check the version before testing. (Top 10 2023 summary p.49)

## Proving impact

- **Choose the function carefully.** Among writes, target password reset, password change and recovery before preferences. Among reads, target messages, personal data and private content. (Bootcamp p.210-211)
- **Show it is reachable.** If the ID is unguessable, include the leak or pattern that supplies it. Random IDs lower the likelihood but do not replace the missing check. (Bootcamp p.204, p.208)
- **Stop at your own data.** Use two accounts you own. Show that IDs are enumerable from your own samples, not by collecting other users' records. (general knowledge)
- **Leaked secrets must be live.** An expired credential is not a finding. (Bootcamp p.358) Note: validate with one read-only identity call, only if the program allows it, and go no further.

## Paid report patterns

- **ID inside a frame.** The page looked fine, but an `<iframe>` called another host with a counting `pin`. Swapping it exposed another account's cashier. Check proxy history for every host a page loads. Binary.com, $300, H1 98247. (Real-World pp.305-307)
- **Create in your own organisation, then swap the owner.** A limited member made an app in a second organisation where they were admin, and changed `administration_id` to the first one. That gave full API access. Moneybird, $100, H1 135989. (Real-World pp.307-309)
- **Hidden button, open endpoint.** (Real-World pp.336-338)
  1. As a user with the permission, do the action and save the request.
  2. Remove the permission.
  3. Replay it with the same session. Shopify, $500, H1 100938.
- **Features not released yet.** Change `false` to `true` in responses, or search scripts for `POST` and `DELETE` calls, then try those routes. H1 137503. (Real-World pp.350-352)
- **"The ID is unguessable" is not the end.** A report was closed as informative. Two days later the same ID turned up in an order search that a low-privilege user could run, and the new report paid $3,000. (Real-World pp.312-315)

| Where random IDs leak | Source |
|---|---|
| Response to inviting a user, search results, page source | Real-World pp.304-305 |
| URL that an invited member is sent to | Real-World p.308 |
| Public share pages, found with a `site:` dork | Real-World p.311 |
| JSON of a feature the low role may use | Real-World pp.314-315 |

- **Follow each leaked value to its use.** A leaked `build_secret` looked like plain disclosure until it turned out to work in a login URL, which meant account takeover. $5,040, H1 95552. (Real-World pp.309-312) Search your proxy history for the value before you report.

## False positives

- A 200 may hold an error, an empty object or your own data. Compare bodies, not status codes. (general knowledge)
- Confirm writes from the victim's session, not from the API's success message. (Bootcamp p.205-206)
- Version banners, username enumeration and generic metadata alone are usually closed as informative. (Hackerish p.36)
- Client-side keys meant to be public are not leaks unless they grant unintended access. (general knowledge)

## Chains

- Write IDOR + self-XSS → stored XSS in the victim's account; see `bugbounty-xss`. (Bootcamp p.211)
- Reset-endpoint IDOR + username enumeration → account takeover at scale. Demonstrate on your own pair only. (Bootcamp p.211)
- Admin panel that trusts internal IPs + SSRF → admin access; see `bugbounty-ssrf`. (Bootcamp p.304)
- Leaked internal IPs → SSRF targets; an exact version → a known CVE. (Bootcamp p.358)
- Admin panel with a console or deploy feature → code execution. Report the access and ask before going further. (Bootcamp p.307)
- Recovered source → secrets and code-level bugs. (Playbook 1 p.163, p.165)

## Citations

- Top 10 2023 summary = Top 10 web hacking techniques 2023 (HADESS summary; read by text recognition)

- Duplicate report article = "duplicate report trick" write-up (gitbook_s collection)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Decoded (Curtis)
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- IDOR Notes = IDOR notes
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-oauth-saml`, `bugbounty-jwt-sessions`, `bugbounty-account-takeover`, `bugbounty-rate-limits`, `bugbounty-business-logic`, `bugbounty-payments`, `bugbounty-race-conditions`, `bugbounty-web-cache`

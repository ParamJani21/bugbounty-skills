---
name: bugbounty-api
description: >
  API testing for authorized targets. Use for REST and SOAP APIs, OpenAPI or Swagger specs, endpoint mapping, API keys, BOLA, mass assignment, and old API versions.
---

# Bug bounty: REST and SOAP APIs

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Identify the API

| Type | Signs |
|---|---|
| REST | JSON bodies and responses, resource paths, PUT/PATCH/DELETE in use (Playbook 2 p.138-141) |
| XML-RPC / JSON-RPC | One endpoint such as `xmlrpc.php`, a `methodCall`/`methodName` body or its JSON form, only GET and POST (Playbook 2 p.142-143) |
| SOAP | An XML `Envelope` with `Body` and an optional `Header` (Playbook 2 p.144-145; Bootcamp p.384) |
| GraphQL | One endpoint, a query language in the body, only the requested fields returned (Bootcamp p.384-385). See `bugbounty-graphql` |

Mobile apps and single-page front ends are often thin clients over these APIs, so proxy both. The API may expose more than the interface shows. (Bootcamp p.387-388)

## Map the endpoints

- **Documentation first.** Search for the company name with "API" or "developer docs". Public docs rarely list private endpoints. (Bootcamp p.389)
- **Swagger/OpenAPI.** Try `/swagger/index.html`, `/swagger-ui.html`, `/swagger/v1/swagger.json`, `/swagger-resources` and `/api`. The spec lists every path and parameter. (Playbook 2 p.176-177; Bootcamp p.389) Also try `/openapi.json`, `/v2/api-docs` and `/v3/api-docs`. (general knowledge) Search engines find them too: `site:example.com intitle:"index of" "api.yaml"`, `ext:wadl`, `ext:wsdl`. (API Checklist p.1) So do `inurl:/swagger.json` and `intitle:"API Documentation"`. (API White Hat p.233)
- **Import the definition.** Postman reads Swagger and WADL files; SoapUI reads WSDL and builds request templates. (Playbook 2 p.180, p.183, p.185)
- **Read for design flaws.** Before fuzzing, look in the docs for a reset that takes a user ID, hidden admin actions, missing authentication and redirect parameters. (Playbook 2 p.176, p.178)
- **Traffic.** Use every workflow through a proxy and list the calls missing from the docs. (Bootcamp p.389)
- **Build a spec from traffic.** Browse the app through mitmproxy, save the flows and convert them with mitmproxy2swagger. Import the result into Postman. (API White Hat p.244-245) Note: review the draft before replaying it; it can contain your live tokens and destructive calls.
- **Infer from patterns.** If `/posts/ID/read` and `/posts/ID/delete` exist, try `/edit`. If `/getThing` exists, try `add`, `delete` and `remove`. (Bootcamp p.389; Hackerish p.84)
- **JavaScript and public repositories.** Extract paths and parameter names. (Bootcamp p.389) On GitHub, search `filename:swagger.yml` or `filename:openapi.json` with the target's name, and read issues and pull requests too. (API White Hat p.234, p.236)
- **Provoke errors.** Send the wrong type or broken JSON; messages may name fields, frameworks or paths. (Bootcamp p.389; Secure Coding p.152)
- **Wordlists.** Use API-specific lists at a rate the program accepts. (Bootcamp p.389) Kiterunner sends whole routes with methods, and `swagroutes` lists the routes in a spec. (API Fuzzing p.1; API White Hat p.240) Arjun guesses hidden parameters. (API White Hat p.93)
- **Other versions.** For every `/v2/` route, try `/v1/`, and the reverse. Old versions may lack later fixes, and a denied route may be open in another version. (Bootcamp p.389; Tips img.66; API Checklist p.1; API Fuzzing p.3) Old app builds show which versions once existed. (API Checklist p.1) Retired versions often stay online unwatched, sometimes on the same production database. (API White Hat p.85-86; Secure Coding p.153)
- **Internal-looking paths.** Try `/internal/`, `/beta/` and `/mobile/` beside known prefixes. (general knowledge) Beta and test deployments often lack the controls of production. (API White Hat p.85) Test the mobile, web and developer APIs separately, because their checks can differ. (API Checklist p.1; API Fuzzing p.2)
- **Quiet endpoints.** If a call returns nothing or 401, add `X-Requested-With: XMLHttpRequest`, or a parameter the front end would send, such as `user_id`. (API Fuzzing p.2)
- **Sibling actions.** For `/receipt`, try `/download_receipt` and `/export_receipt`. For `GET /users/ID`, try other methods on your own object. Rarely used endpoints get less review. (API Fuzzing p.3)
- **Follow links in responses.** A reply may hand you the next endpoint. In a lab app, a returned `report_link` with a numeric ID led to an IDOR. (API White Hat p.167-168)
- **Misleading 404s.** Compare body length and content, not status alone. One lab API answered 404 on real routes, with a distinctive longer body. (API White Hat p.140)
- **Allowed methods.** Send `OPTIONS` and compare the reply with the documented methods. In a lab this revealed a PUT that rewrote a product description, giving stored XSS. (API White Hat p.214-216) Try writes only on objects you own.

## Read a spec for design flaws

A specification shows design errors before you send a request. Confirm each one by hand, since a spec may not match the running code. (OpenAPI Deep Dive p.100)

- **Missing security.** A root `security` block covers every operation, unless an operation sets its own. An empty requirement (`{}`) makes authentication optional. List the operations that have neither, or that override the global rule. (OpenAPI Deep Dive p.15, p.74) An entry under `securitySchemes` only defines a method; it protects nothing. (OpenAPI Deep Dive p.74)
- **Indirect access.** Pick a schema with sensitive fields. Follow every `$ref` that contains it, then list every path returning any of those parents. A protected `Person` may also sit inside a public book, review or author response. (OpenAPI Deep Dive p.25-26, p.92)
- **Protected and public twins.** Compare pairs such as `/org` and `/orgs`. In one scanned spec the first was restricted, while the second accepted writes to the same private-profile object without security. (OpenAPI Deep Dive p.90-91)
- **Description against schema.** If the text promises an author's name but the response type is the full person object, check for excess fields. (OpenAPI Deep Dive p.28-29)
- **Where IDs leak.** List operations that need a UUID, then find other responses that contain that UUID. `links` entries show how one response feeds the next call. An unguessable ID is not a permission check. (OpenAPI Deep Dive p.30-31, p.97-98)
- **Several routes to one field.** A rate limit on one route may not cover the others that return the same field. (OpenAPI Deep Dive p.95-96) Prove it with a few requests for your own data.
- **Large specs.** Load paths, operations and schemas into a graph and search for paths from an endpoint to a field. (OpenAPI Deep Dive p.36, p.69-71) A short `jq` script is enough for small ones. (general knowledge)

## Authentication

For each endpoint, note which token it needs, how the token is issued and when it dies. (Bootcamp p.390)

- **Is the token checked at all?** Remove it, send garbage, and send an expired one. (Bootcamp p.390-391)
- **Is it predictable?** Compare several tokens issued to your accounts. (Bootcamp p.390)
- **Can it be obtained without logging in?** Look for open token-issuing or guest endpoints. (Bootcamp p.390) An app may also send a fixed service credential before login. In one report that single header opened the API documentation and then every read method. (API Bug Bounty p.48-49) Stop after one harmless read.
- **Several login routes.** Compare `/api/v3/login`, `/api/mobile/login` and `/api/magic_link`. (API Checklist p.1) In one case the web login limited 2FA guesses, but the mobile endpoint did not. (API Bug Bounty p.32)
- **Does it survive a password change?** Method in `bugbounty-jwt-sessions`. (Bootcamp p.390)
- **Does it survive being disabled?** Create a token as a member, have the owner disable that member, then use the token. (API Bug Bounty p.10-11)
- **Unused authorization codes.** Authorize your test app twice and keep the second code unspent. Disconnect the app, then exchange that code. If it returns a working token, revocation is incomplete. (API Bug Bounty p.6-8, p.35)
- **Code and refresh races.** Exchange one code, or one refresh token, in a few parallel requests. If several token pairs come back, revoke access and see whether any survive. The extra tokens matter only if they outlive revocation. (API Bug Bounty p.25-28)
- **Scope and audience.** Use a read-only key for a write, and one app's token on another app's API. (general knowledge) Request scopes that the documentation does not list; an app was once granted some that should not have been available. (API Bug Bounty p.21)
- **Changes without re-authentication.** Try to change the email or password without supplying the current password. (API White Hat p.70)
- **Credentials in the URL.** A cache can hand a key in the URL to the next visitor. (API White Hat p.69, p.193-194) Also check logs and the Referer header. (general knowledge)
- **API key as the only identity.** If a key authorizes payments or account actions, send your second account's key from your first account's session. Nothing may tie the two together. (API White Hat p.193-195)
- **Login differences.** Compare status, wording and timing for a known and an unknown account. (API White Hat p.83, p.157-158, p.183)

## Authorization and data exposure

- **Role matrix.** List the restricted endpoints and call each with an allowed and a disallowed account. Then vary the method and add role parameters. (Bootcamp p.391) Capture an admin-only delete and replay it with a member's token and cookie; hiding the button is not a check. (API Bug Bounty p.16-17)
- **Valid token, wrong owner.** Keep your token and change only the user ID in the path or body. In a lab, the server checked the token but never compared its owner with the ID, so another account's email could be changed. (API White Hat p.187-192)
- **"Needs a token" is not a role check.** A route that rejects anonymous calls may accept any logged-in user. Repeat admin-style reads with a basic account. (API White Hat p.196-197)
- **ID shapes.** If `{"id":111}` is refused, try `{"id":[111]}`, `{"id":{"id":111}}`, duplicate JSON keys in both orders, a number where a UUID is expected, and `*` or `%`. The check and the lookup may read different values. (API Checklist p.1; API Fuzzing p.3) A wildcard can return other people's records: stop at the first response and do not page through it.
- **Self routes.** Where the app calls `/me/orders`, try `/users/ID/orders` with your second account. (API Fuzzing p.3)
- **Organization IDs.** Swap the organization ID between two of your own organizations, and look for keys and build secrets in the reply. In one report such a secret opened a linked service. (API Bug Bounty p.13-14)
- **Two routes to one action.** `POST /posts/ID/delete` and `DELETE /posts/ID` may be guarded differently. Test each route. (Bootcamp p.390)
- **API against web app.** A block on the website says nothing about the API behind it. (Bootcamp p.390)
- **Excessive data in responses.** Read the raw JSON, not the page. One profile endpoint returned the profile owner's private API token to any visitor. (Bootcamp p.390-391) Look in nested activity and history objects as well: adding a user to a report exposed their private email through the API, though not on the page. (API Bug Bounty p.22-23)
- **Combine small leaks.** One endpoint returned a user's ID and their friends' IDs, which was enough to open private messages between them. (Bootcamp p.391)
- **Mass assignment.** Take fields seen in responses (`isAdmin`, `verified`, `balance`, `orgId`) and add them to create or update requests. Re-read the object to confirm. (API White Hat p.72)
- **Bulk and list routes.** Check `?limit=`, filters, exports, search and `include=`/`expand=`. Object-level checks are often missing there. (general knowledge) One lookup for a single item returned every app on the platform with its key. (API Bug Bounty p.18-19)

## SOAP and RPC

- **Find the WSDL.** Append `?wsdl` or `.wsdl` to the endpoint, or search for URLs containing `wsdl`. It lists the operations. (Bootcamp p.384; Playbook 2 p.182)
- **WADL.** The REST counterpart, usually a file ending in `.wadl`. (Playbook 2 p.183-184)
- **List RPC methods.** Send `system.listMethods` with no arguments and review what comes back. (Playbook 2 p.143) An exposed `xmlrpc.php` alone is not a finding; show a method that causes harm. (general knowledge)
- **Call unlisted operations.** Send WSDL operations the interface never uses, from a low-privileged account. (general knowledge)
- **XML input.** Any XML body is a candidate for XXE; see `bugbounty-xxe`. (Bootcamp p.393) A lab SOAP service expanded an entity placed in its username field. (API White Hat p.217-219)
- **SOAPAction mismatch.** Name one operation in the header and another in the body; the check may read only one. (general knowledge)

## Input bugs

APIs share the usual web flaws; deliver the payload in the API's format. (Bootcamp p.392-393; Playbook 2 p.185-186)

- **URL-taking fields** → SSRF; see `bugbounty-ssrf`. (Bootcamp p.392; API White Hat p.80-81)
- **File paths and names** → traversal; see `bugbounty-access-control`. (Bootcamp p.392-393)
- **Uploads** → check whether the API skips the type checks that the web form applies. (Bootcamp p.392-393)
- **REST path segments** → SQL injection. A name in `/api/accounts/NAME` may reach a query just like a parameter. (Hackerish p.81)
- **Reflected URL parameters** → XSS, if the response is served as HTML. (Bootcamp p.393) A JSON content type normally blocks it. (general knowledge)
- **Content-type switching.** Send XML or form data to a JSON endpoint; another parser may have weaker checks. (API Checklist p.1-2; API Fuzzing p.3) If XML is parsed, test for XXE. (API Checklist p.2)
- **Type confusion.** Replace a string with `true`, `null`, a number, an array and an object, and compare errors. (API Checklist p.2) For NoSQL, send an operator object such as `{"username":{"$ne":"x"}}`. Note: the source prints `$neq`; MongoDB's operator is `$ne`. In a lab, `{"$ne":null}` in a coupon field returned a valid coupon. (API White Hat p.148-149)
- **SQL inside JSON strings.** A value like `"56456"` may still be placed in a query. Compare `AND 1=1` with `AND 1=2`, then use one short delay. (API Fuzzing p.2)
- **sqlmap on JSON.** Put `*` inside the value to test in a saved request and run with `-r`. (API White Hat p.146-148) Note: the book's level 5, risk 3 settings are noisy and can alter data. Start at the lowest, with a rate limit.
- **Repeated parameters.** Send `?id=1&id=2`: the gateway may check one value while the service uses the other. (API White Hat p.310-311)
- **Encoded separators.** Put `%26role%3Dadmin` or `%23` inside a value. If the server copies it into an internal request, you add or cut parameters there. (general knowledge; encoded input: API White Hat p.313-314)
- **Data from other services.** An API may trust what a partner API or webhook sends. Connect an integration you control, and return a harmless marker or a redirect to your callback host. (API White Hat p.87)
- **Export to PDF.** User text rendered on the server may allow HTML injection, local file reads or SSRF. (API Checklist p.1; API Fuzzing p.3) Point it at your own callback host first.
- **.NET file parameters.** `Path.Combine` drops the first part when the second is absolute, so try a full path in `filename`. (API Fuzzing p.3) A UNC path to your own host can also trigger an outbound connection. (API Fuzzing p.3)
- **Ruby URL parameters.** Code that passes a URL to `Kernel#open` runs a command when the value starts with `|`. (API Checklist p.1; API Fuzzing p.2) Note: this works only with `Kernel#open`, not with ordinary HTTP clients. Use a harmless command such as `id`.
- **Old Swagger UI.** Some versions had XSS through the `url` parameter, either directly or by loading an attacker-hosted spec. (Playbook 2 p.178) Note: these are old, version-specific bugs. Check the version, and expect low impact on a docs-only host with no session.

## Stateful fuzzing

Run these only where the program allows automation, on a test instance or your own objects.

- **Values.** Try empty, null, very long, negative and boundary numbers, then unexpected encodings and structures. (API White Hat p.279, p.281-282) Fuzz methods and headers as well as bodies. (API White Hat p.278)
- **Sequences.** Call steps out of order, or use an object after changing or deleting it. (API White Hat p.280)
- **RESTler.** `compile --api_spec FILE`, then `test`, then a short `fuzz`. Its checkers try deleted and guessed objects, and logs let you replay a hit. (API White Hat p.141-143) Note: it creates and deletes real data. A 500 is a lead, not a finding.
- **Limits.** Read `X-RateLimit-Remaining` and `X-RateLimit-Reset`, and back off. (API White Hat p.274) Look for missing caps on page size, upload size and operations per request. (API White Hat p.75) Show it with a few requests, never by exhausting the service.

## Getting past login limits

- **Password spraying:** many users, a few likely passwords, so no single account locks. Build the user list from recon. Get permission first, since it touches real accounts. (Hacking APIs pp.211-212)

## Proving impact

- Give the raw request and response with the calling account's role, and point to the field that should not be there. (general knowledge)
- Name what a leaked token or ID opens, and test it only with your own second account. (Bootcamp p.391)
- Report missing rate limits with a concrete consequence; see `bugbounty-rate-limits`. (Bootcamp p.391-392)

## False positives

- Public documentation, or introspection on a public API, is often intended. Report what it lets you reach. (general knowledge)
- An old API version that applies the same checks is not a bug. (general knowledge)

## Chains

- Exposed spec → hidden reset or admin action → takeover. (Playbook 2 p.178)
- ID leak in one endpoint + missing ownership check in another → private data. (Bootcamp p.391)
- Token in an over-full response → act as that user. (Bootcamp p.390-391)
- API route + race-prone feature → the limit is bypassed where the web form is safe. (Bootcamp p.392)

## Citations

- Hacking APIs = Hacking APIs (Corey Ball)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Tips (screenshots, by image number)
- OpenAPI Deep Dive = OpenAPI Security (Agape)
- API Checklist = API Security checklist
- API Fuzzing = APIs Fuzzing for Bug Bounty
- API Bug Bounty (old disclosed reports)
- Secure Coding = Alice and Bob Learn Secure Coding (Tanya Janca)
- API White Hat = API Security for White Hat Hackers (Staveley)

## Related skills

`bugbounty-graphql`, `bugbounty-ai-llm`

---
name: bugbounty-graphql
description: >
  GraphQL testing for authorized targets. Use for introspection, schema recovery, resolver authorization, batching, aliases, and query depth.
---

# Bug bounty: GraphQL

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Find and map

- **Paths:** `/graphql`, `/gql`, `/g`, `/graphiql`, `/graphql.php`, `/graphql/console`. (Bootcamp p.384-385; Playbook 2 p.146) Also `/api/graphql` and `/v1/graphql`. (general knowledge)
- **Fingerprint:** `{__typename}` should return a root type name. (general knowledge)
- **Introspection.** Start small:

  ```graphql
  {__schema{types{name,fields{name}}}}
  ```

  Then use `__type(name:"User"){fields{name}}` for one type. Skip types that start with `__`. (Bootcamp p.386-387; Playbook 2 p.147) Add `mutationType`, `subscriptionType` and field arguments for a full map, and set `includeDeprecated: true`, because old fields may still work. (WSTG p.428-429)
- **Introspection disabled.** Clairvoyance helps recover the schema. (Bootcamp p.388) Detailed error messages can be enough to build valid queries. (API Fuzzing p.6) It uses "did you mean" suggestions, so check whether those are on. Also collect operations from the JavaScript bundles. (general knowledge)
- **Weak introspection block.** A filter may match the text `__schema{` only. Try whitespace or a newline after `__schema`, GET instead of POST, a form body, or `__type(name:"User")` alone. (general knowledge)
- **Several schemas.** Compare the public, mobile, admin and staging endpoints; introspection or extra fields may be open on only one. (general knowledge)
- **Persisted queries.** If requests carry only a hash or an operation ID, send a full `query` instead. If it is accepted, the allowlist is not enforced. (general knowledge)
- **Tools:** GraphQL Playground, ZAP's GraphQL add-on, InQL and GraphQL Raider. (Bootcamp p.388; Tips img.68; API White Hat p.113) graphw00f fingerprints the engine, and `graphql-path-enum` lists the routes to a type. (API Fuzzing p.5) Voyager draws the schema but does not show mutations, so read those separately. (WSTG p.431)

## Test

- **No authentication by default.** The developer must add it, so send each query without a session first. (Playbook 2 p.146; WSTG p.433)
- **Sensitive types.** Look for fields such as `password`, `token` and `email`. Request them for your own object. (Playbook 2 p.147-148)
- **Separate authorization.** GraphQL may not share the REST API's rules. Retest anything REST blocked. (Bootcamp p.390)
- **Mutations across roles.** Capture a mutation from a privileged account and replay it from a low one. (Bootcamp p.391)
- **Extra input fields.** Read each mutation's input type and set fields the interface never sends, such as `role` or `ownerId`, on your own object. (general knowledge)
- **Data returned by a mutation.** Ask for more fields in its result. A refused or harmless mutation may still return a protected object. (general knowledge)
- **Null and partial results.** One request can fail on some fields and succeed on others. Check `data` as well as `errors`, then confirm whether a "failed" mutation took effect. (general knowledge)
- **IDs in arguments.** Treat them as IDOR candidates. (Playbook 2 p.148; API Fuzzing p.5)
- **Token and ID mismatch.** When a query takes both a token and an object ID, send your token with your second account's ID. Some resolvers check only that the token is valid. (WSTG p.433-434)
- **Injection in arguments.** Filters and search prefixes may reach SQL or NoSQL: test `namePrefix: "a'"` as you would a normal parameter. (WSTG p.434; API Fuzzing p.5) Custom scalars such as `DateTime` have no built-in validation. (WSTG p.434)
- **The API behind it.** Resolvers may build a REST path from an argument. Try `id: "1/delete"` or `"../"` on your own object, and see whether the inner call runs with the gateway's rights instead of yours. (WSTG p.438)
- **Every path to an object.** A type guarded at `user(id:)` may be reachable through `node(id:)`, a list, or nesting such as `post{author{email}}`. Test each resolver. (general knowledge)
- **Interfaces and unions.** Use inline fragments such as `... on AdminUser { email }` to reach fields of a more sensitive type through `search` or `node`. (general knowledge)
- **Relay global IDs.** They are often base64 of `Type:number`; decode, change and re-encode. (general knowledge)
- **Aliases and batching.** Several aliased calls in one request may count once against a rate limit; so may a JSON array of queries. This matters most for login, OTP and ID lookups. (WSTG p.437; API Fuzzing p.6; API White Hat p.70) Show it with a handful of attempts on your own account.

  ```graphql
  query { a: user(id:"1"){name} b: user(id:"2"){name} }
  ```
- **CSRF.** Check whether queries run over GET, or as `application/x-www-form-urlencoded`, with cookie authentication. (general knowledge) Then see `bugbounty-csrf`.
- **Subscriptions.** Check authorization on the WebSocket as well. (general knowledge) Also check the `Origin` rule on the handshake, whether the socket survives logout, and whether you can subscribe to another account's ID. (general knowledge)
- **Debug output.** Look in `errors[].extensions` for stack traces, SQL, internal hosts or tracing data. (general knowledge)
- **Uploads.** Multipart GraphQL uploads may skip the checks used by the normal upload form. (general knowledge)

Do not send deeply nested or very large queries; that is denial of service. If no depth limit is visible, describe it from the schema, where two types that contain each other form a loop. (WSTG p.436)

## Query cost and other sinks

Cost bugs are denial of service. Send one small query to show the server accepts the shape, compare times, and stop. Many programs exclude DoS.

- **Circular query:** two types that point to each other, such as `pastes { owner { pastes { owner ... } } }`. (BHGQL pp.165-168) InQL finds these cycles from the schema. (BHGQL pp.172-174)
- **Field duplication:** the same field repeated many times in one query. (BHGQL p.180) **Directive overloading:** many directives repeated. (BHGQL p.188)
- **SSRF through a mutation:** look for arguments such as `host`, `port`, `path`, `scheme`, as in an `importPaste` mutation. (BHGQL p.345)
- **Subscriptions:** they run over WebSocket; check the `Origin` test, or another site can read them with the user's cookies. (BHGQL p.348)
- **CSRF:** `graphql-cop` and BatchQL flag servers that may accept cross-site requests. (BHGQL p.336)

## Fields worth asking for

The client decides which fields come back, so request ones the app never shows: `isAdmin`, `internalNotes`, `passwordResetToken`, `apiKey`, `debug`. Batch-test `login`, `verifyOtp` and `resetPassword` only within the program's rate rules. In update mutations, try extra input fields that map to role or ownership. (Hunting on GraphQL pp.3, 6)

## Proving impact

- Send the smallest query that shows the problem, with the caller's role and the one field that role should not see. Use two accounts you own. (general knowledge)
- For batching, show that the limit blocks separate requests but not the same few attempts inside one request. (general knowledge)
- For a bypass through a second path, put the refused query and the accepted query side by side. (general knowledge)

## False positives

- GraphQL usually returns HTTP 200 with an `errors` array. Read the body. (general knowledge)
- A field in the schema is not proof of exposure. Show that it returns data to the wrong role. (general knowledge)
- Introspection or field suggestions alone are usually informational. Report what they lead to. (general knowledge)
- Aliases that return the right data for your own role are normal. The bug is a limit or check they avoid. (general knowledge)

## Chains

- Schema leak → unlisted mutation → missing role check → privilege change. (general knowledge)
- Object ID from a list query + unchecked nested resolver → another user's private fields. (general knowledge)
- Aliased OTP or login attempts → account takeover, shown on your own account. (general knowledge)

## Citations

- Hunting on GraphQL = Hunting on GraphQL (article PDF)

- BHGQL = Black Hat GraphQL (Aleks, Farhi)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Tips (screenshots, by image number)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- API Fuzzing = APIs Fuzzing for Bug Bounty
- API White Hat = API Security for White Hat Hackers (Staveley)

## Related skills

`bugbounty-api`, `bugbounty-ai-llm`

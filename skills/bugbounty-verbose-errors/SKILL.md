---
name: bugbounty-verbose-errors
description: >
  Error message testing for authorized targets. Use for stack traces, internal host names, debug pages, and turning a small information leak into a useful lead or an honest low-severity report.
---

# Bug bounty: error pages that say too much

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Test cases

One change per request, a few requests per endpoint. This is not fuzzing.

| # | Send | Often shows |
|---|---|---|
| 1 | A missing required parameter | Field names, framework |
| 2 | Wrong type: text for a number, a list for text | Class names, validation rules |
| 3 | Broken JSON | Parser and version |
| 4 | An ID that does not exist | Database or internal service name |
| 5 | A method that is not allowed | Allowed methods, server |
| 6 | An empty or unknown login parameter | Internal address, client name |
| 7 | The same request while logged in | More detail than when logged out |

Look in the whole response: headers, comments, hidden fields and JSON inside the page.

## What is worth reporting?

| Leak | Value |
|---|---|
| Secret, token, another user's data | High. Stop and report now |
| Internal host names, addresses, file paths, stack trace | Low on its own, better as part of a chain (Field) |
| Version number | Informative, unless a known bug fits |
| Your own input printed back | Test for XSS, otherwise nothing |

Check the program's exclusions first. Many list error messages.

## Use the lead

- **Internal host names:** compare with public DNS. Do not send them to a server-side fetcher unless the rules allow internal tests.
- **Field names:** try them on your own object, see `bugbounty-api`.
- **Error text that differs:** it shows which check you reached. This helps with login and return address checks. (Field)

## Report it honestly

- Quote the exact lines and explain what each one tells an attacker.
- Do not add an imagined attack. A clear Low is accepted more easily than a weak High.
- Remove your own IP address from screenshots, because error pages often print it. (Field)

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-exposed-services`, `bugbounty-api`, `bugbounty-ssrf`, `bugbounty-reporting`, `bugbounty-test-controls`

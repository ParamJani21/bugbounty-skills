---
name: bugbounty-test-controls
description: >
  Making test results trustworthy on authorized targets. Use for control requests, incomplete scans, random page versions, 200 responses that changed nothing, and separating "safe" from "not tested".
---

# Bug bounty: controls and trustworthy results

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## The rule

Every result needs a control. Without one, "no bug" may only mean that the test did not run. (Field)

## Test cases for your own tests

### 1. Did the scan finish?
Print a last line such as `checked 135 of 135`. No last line means incomplete, not clean. If a time limit stopped it, split the list in halves and run the rest. (Field)

### 2. Can the test find a bug at all?
Run it once against something that must give a hit: a known vulnerable host in scope, or a local page. (general knowledge)

### 3. Is the good case good?
Send a correct request first. If your own origin, account or method fails too, the message is wrong. (Field)

### 4. Is the difference real?
Sites return different versions of the same page: A/B tests, consent pages, bot checks. Take three plain samples and note the lengths before you compare. (Field)

### 5. Did anything change?
`200 ok` is not proof. Read the object back, from the other account if you tested access. GraphQL returns 200 with the refusal inside `errors`. (Field) After an image upload, compare the image content, since the address may stay the same. (Field)

### 6. Which host answered?
Print the final address after redirects. Ten hosts that redirect to one login page are one test, not ten. (Field)

### 7. Does the browser agree?
curl sends cookies and headers that a browser would not. Repeat every cross-site result in a clean browser profile. (Field)

### 8. Same account by mistake?
Print a short hash of each session before a two-account test. Two equal hashes mean that you tested one account against itself. (Field)

## Write down three states

| State | Meaning |
|---|---|
| Bug | Shown, repeated, control passed |
| Safe | Control passed, attack refused |
| **Not tested** | Error, timeout, login missing, wrong protocol |

Keep "not tested" in your notes and in your summary. It is the list for the next session.

## Pace

- Keep the total rate under the program's limit, counted over all scripts that run together.
- Split a long check into independent parts of about a minute.
- Check scope ranges before a scan. A range that is written wrongly in a policy can include another company. Look the addresses up in the registry first. (Field)

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-method`, `bugbounty-recon`, `bugbounty-reporting`, `bugbounty-poc-evidence`

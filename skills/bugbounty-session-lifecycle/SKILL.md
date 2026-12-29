---
name: bugbounty-session-lifecycle
description: >
  Session ending tests for authorized targets. Use for logout, revoked devices, password change, old cookies that work again after a new login, and sessions shared between sites.
---

# Bug bounty: session lifecycle

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Set up

Save the session cookie in a file with mode 600 and pass it to tools through standard input. Never put it on a command line or in a screenshot. Delete it after the test.

## Test cases

For each one, save the old cookie, do the action, then replay the old cookie against an endpoint that returns your own profile.

| # | Action | Bug if |
|---|---|---|
| 1 | Log out | The old cookie still works |
| 2 | End the session from the device list | It still works |
| 3 | End the session, confirm that the cookie is dead, then **log in again** and replay the first cookie | The dead cookie is alive again (Field) |
| 4 | Change the password | Other sessions stay alive with no notice |
| 5 | Log out on one site of a group | The cookie still opens the sister sites |
| 6 | Remove a linked app or social login | Its token still works |

(Tests 1, 2, 4, 5 and 6: `(general knowledge)`)

**Test 3 is the one people miss.** They check once, see a refusal and stop. If the session record belongs to the account or device and not to the cookie, a new login can switch it on again for an old cookie. (Field)

### Also check
- **Two device entries.** Can account A end or rename a session of account B? Use your own accounts. (Field)
- **Several endpoints.** One host may refuse the old cookie while another accepts it. (Field)
- **A fresh cookie in the reply.** If the old cookie gets a new `Set-Cookie`, record it. It can extend the attack.

## Proving impact

1. Show the cookie working, then dead, then alive, with times.
2. Compare a hash of the cookie, so that the report proves it is the same one without showing it.
3. Explain the real case: a user suspects theft, ends all sessions, logs in again, and the thief is back.

## False positives

- Your browser replaced the cookie between the steps. Compare hashes.
- The endpoint answers 200 for everyone. Send no cookie as a control.
- Sensitive actions may ask for the password again even with a good session. A 401 there does not mean that the session is dead. (Field)

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-jwt-sessions`, `bugbounty-account-takeover`, `bugbounty-login-csrf`, `bugbounty-test-controls`, `bugbounty-poc-evidence`

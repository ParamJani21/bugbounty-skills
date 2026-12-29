---
name: bugbounty-poc-evidence
description: >
  Building proof for a bug report on authorized targets. Use for PoC pages and scripts, two-account setups, clean browser profiles, screenshots, redaction, and packing the email with attachments.
---

# Bug bounty: proof and evidence

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

Text, severity and impact are covered in `bugbounty-reporting`. This skill is about the proof.

## Before the proof

- [ ] Two accounts of your own, in separate browser profiles.
- [ ] A clean temporary profile for the victim side.
- [ ] The state before the attack is recorded.

## Build the PoC

1. **One file, one command.** The reader should not need to edit it.
2. **Print what happened, not what you expect.** Never hard-code a result such as "permission screen: no". (Field)
3. **Harmless values.** A test cookie that expires in 10 minutes, a marker name, your own object.
4. **Keep secrets out of it.** Read cookies from a file or standard input. A command line shows up in history and process lists.
5. **Run the attacker page on another site.** `http://127.0.0.1:8000` is enough and is a different origin.
6. **Stop before the damaging step.** Do not redeem a stolen code, open someone's data or delete anything. Write "not tested".

## Take the screenshots

| Shot | Must show |
|---|---|
| Before | Normal state, address bar |
| Action | The real site, so the reader sees that it is not a fake page |
| Result | **The attacker's page with its own address** and the received value |

- A popup can cover the page that matters. Look at every image before you attach it. (Field)
- Use real clicks. A scripted `click()` may behave differently from a user. (Field)
- For terminal proof, show the command and the complete output.

## Hide the right things

- Hide other people, session cookies, passwords and your IP address.
- Keep the values that prove the bug readable for the security team. Too much blur makes a proof useless. (Field)
- Mark the report as "do not publish" if it shows an account or a code.

## Pack the email

- One bug per email.
- Name the image files in the text and attach them. Keep a second version with the images inside for reading.
- Mail services block scripts such as `.sh` and `.mjs`. Attach a `.txt` copy and say how to rename it. (Field)
- Open the finished file once and compare each attachment with the original.

## After sending

- Delete saved cookies and temporary profiles.
- List what you changed in the test accounts.
- Keep the sent files unchanged. Put follow-ups in new files.

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-reporting`, `bugbounty-test-controls`, `bugbounty-session-lifecycle`, `bugbounty-oauth-code-leak`

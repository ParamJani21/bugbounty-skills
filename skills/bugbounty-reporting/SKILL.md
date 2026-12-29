---
name: bugbounty-reporting
description: >
  Bug bounty reporting. Use when deciding whether a bug is worth reporting, writing or improving a report, rating severity, stating impact, or replying to triage.
---

# Bug bounty: writing reports

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Decide whether to report

Report when all of these hold:

- The asset and the bug class are both in scope (Bootcamp p.52).
- It reproduces repeatedly, in isolation, and not only in one odd configuration (Decoded p.62).
- It is not intended or documented behaviour. One early report claimed a CSRF token had to change on every request, but the standard guidance also accepts one per session (Hackerish p.20-22).
- You can name who is harmed and how. Reports with a debatable effect tend to close as informative (Hackerish p.27).
- Known issues and disclosed reports do not already cover it (Field Manual p.19; Decoded p.62).

Usually rejected without a demonstrated effect: missing headers, self-XSS, clickjacking on static pages, outdated libraries with no working exploit, raw scanner output (Bootcamp p.36). Username enumeration and banner grabbing are similar (Hackerish p.36).

A weak finding may become a strong one: see "Building chains" in `bugbounty-method`. For a serious issue you came across out of scope, stop testing and consider telling the company anyway, without expecting payment (Bootcamp p.52).

## Structure

1. **Title**: bug class, location and result in one line. "IDOR on `/change_password` allows takeover of any account" beats "IDOR on critical endpoint" (Bootcamp p.42).
2. **Summary**: which endpoint and parameter, what check is missing, and what an attacker gains (Bootcamp p.42).
3. **Severity**: one line with a short reason (Bootcamp p.42-43).
4. **Prerequisites**: accounts, roles, plan level, browser or app version (Bootcamp p.44; Decoded p.57), and any setting that affects the result (BB from Scratch p.204, p.206).
5. **Steps to reproduce**: numbered (Bootcamp p.44).
6. **Proof of concept**: raw requests and responses, files, screenshots or a short video (Bootcamp p.44-45; Decoded p.56).
7. **Impact**: a realistic attack, limited to what you showed (Bootcamp p.45).
8. **Fix**: only if you understand the root cause. Give direction rather than guessing at their code (Bootcamp p.45-46). Say whether the cause is design, code or configuration, and how to check that the fix works (WSTG p.27, p.36).

Use the program's own template if it has one (Decoded p.57). File one root cause per report unless the program asks otherwise (general knowledge). `Note:` Decoded p.59-60 suggests putting findings together in one report; on most platforms separate bugs should be separate reports. If one flaw affects many endpoints, ask or check the policy: some teams pay per feature, as in Hackerish p.58, and others treat it as a single issue.

### Skeleton

```
Title: <class> in <location> lets <attacker> <result>
Summary: 2-3 sentences
Severity: <level>, because <access needed, interaction, data or action affected>
Prerequisites: account A (role), account B (role)
Steps: 1. ... 2. ... 3. ...
Expected result / Actual result
Evidence: request, response, screenshot, timestamp
Impact: what was demonstrated; what was not tested
Suggested fix
```

## Reproduction steps and evidence

- Write for someone who has never used the feature. The reader may be a developer or support engineer, not a security specialist (Bootcamp p.44, p.46).
- State every setup action: "create accounts A and B", which button, which parameter, whose ID goes where, and how to see that it worked (Bootcamp p.44).
- Supply ready-to-run material: an HTML page for CSRF, the XML file for XXE, the exact URL for a reflected bug (Bootcamp p.45). Use video for long flows, alongside written steps. Label each attachment and say what it shows, because the reader may not interpret it as you do (BB from Scratch p.207).
- Point out exactly what you changed in a request, and why (Decoded p.57).
- Keep the PoC minimal and list tool versions or settings it depends on (Decoded p.58-59).
- Use your own accounts. Collect only what proves the point, do not take real users' data out of the system, store evidence securely, and delete it afterwards (Decoded p.87).
- List test accounts, files or settings you left behind, so the team can remove them (Pentest Checklist p.3).
- Trim tool output to the lines that matter (WSTG p.442).
- Redact tokens and personal data in screenshots (general knowledge).

### If the client wants a full assessment report

Bug bounty reports do not need this. For a paid test, add:

- scope, dates and limits, such as broken features, missing access or lack of time (WSTG p.440)
- a one-page summary in business terms, without jargon (WSTG p.441)
- a findings table with ID, title and risk, and the scale explained in an appendix (WSTG p.441-442)
- the list of tests performed. Cite WSTG tests with the version, as in `WSTG-v42-INFO-02`, because the numbers change (WSTG p.16, p.442)
- a statement that the result reflects one point in time (WSTG p.441)
- retest results, with the status of each earlier finding (WSTG p.441; Pentest Checklist p.4), and any new flaw the fix introduced (BB from Scratch p.110)

Encrypt the report (WSTG p.440). For layout ideas, the `public-pentesting-reports` repository on GitHub collects published reports from many firms (BB from Scratch p.170-171).

## Impact

- Severity says how bad it is; the impact section describes what the attack looks like (Bootcamp p.45).
- Cover who can attack, what they need, how they obtain it, what they get, and how many users are exposed. If an ID is required, explain where it leaks or why it can be guessed (Bootcamp p.45).
- Include mitigating factors. Do not overstate or add hypotheticals (Bootcamp p.45).
- Tie it to this business. A leaked birth date may be trivial on a dating site and serious on a job site (Bootcamp p.43).
- For leaked secrets, show that the credential works and what it opens. Expired ones are not a vulnerability (Bootcamp p.358).
- For a stolen token, show what it unlocks. One hunter could leak a token but had no use for it until the target's developer docs explained which header carried it (Zseano p.49, p.63).
- For paid features reached without paying, some programs see only lost revenue. Look for a security effect behind the paywall as well (Zseano p.52).
- `Note:` Decoded p.55 suggests demonstrating cookie theft or data changes. Do that only against your own accounts, and stop at the smallest proof.
- `Note:` BB from Scratch p.208 suggests covering long-term, reputational and financial effects. In a bounty report, include these only where your evidence supports them; an invented cost estimate weakens the report. If availability is at risk, explain it without testing it.

## Severity

| Level | Rough meaning | Example |
|---|---|---|
| Low | little damage possible | redirect useful only for phishing |
| Medium | moderate effect, or severe but hard to exploit | CSRF on a sensitive action |
| High | many users seriously affected | redirect that leaks OAuth tokens |
| Critical | most users or core infrastructure | SQL injection leading to code execution |

(Bootcamp p.43)

- Score with the program's own scale: CVSS, or a platform taxonomy such as Bugcrowd's (Bootcamp p.43). Check which CVSS version it uses.
- Set the metrics honestly: privileges needed, user interaction, and data actually reached. An inflated score costs trust. One wrong finding can weaken the valid ones beside it (WSTG p.18).
- Access conditions lower the score. Code execution that is reachable only through the company VPN may drop from critical to high (BB from Scratch p.196).
- CVSS 3.1 bands: low 0.1-3.9, medium 4.0-6.9, high 7.0-8.9, critical 9.0-10.0 (BB from Scratch p.194).
- The same bug is worth less on a sandboxed or marketing host than on the main product (Field Manual p.15-16).
- For a chain, score the demonstrated end result and list each link's own severity (general knowledge).
- `Note:` the bounty figures in Field Manual p.14 are several years old. Use the program's current table.

## How program teams judge reports

What the owner's side is told to do, and what it means for you:

- **Triage is one task among many**, often a weekly rotation (Field Manual p.12). Make the first three lines enough to route the report.
- **The first reader may work for the platform, not the company.** They check scope and try to reproduce the bug before the company sees it (BB from Scratch p.39-40), so do not assume inside knowledge of the product.
- **They must persuade a developer to stop other work.** The question to answer is why this deserves time now, so exploitability and impact decide how fast it moves (Field Manual p.42).
- **They must find an owner for the code** (Field Manual p.40-41). Name the host, endpoint, parameter and feature precisely.
- **Payment follows severity and a bounty table** (Field Manual p.14). Clever or well-written reports can earn a bonus (Field Manual p.16).
- **Best-practice claims get refused** without security impact. The manual's own example is a missing framing header on a static marketing page (Field Manual p.48).
- **Withholding details to demand payment reads as extortion** and is treated as a bluff (Field Manual p.47). Always send the full details.
- **Guideline response times**: about two business days to triage, and one to three weeks from triage to bounty (Field Manual p.17). Suggested fix times run from a day for critical to around three months for low (Field Manual p.18). Use them to judge when a follow-up is reasonable, but the program's own policy comes first.
- **Unknown assets do turn up.** Teams sometimes learn of a host from a report (Field Manual p.30, p.32). Explain how you know it is theirs.
- **Past record is visible** to the team, including reputation and signal (Field Manual p.56). Invalid reports lower it (Hackerish p.27).

## Report states

| State | Meaning | Do |
|---|---|---|
| Needs more info | could not understand or reproduce it | answer quickly with exact missing steps; if you will be late, say so (BB from Scratch p.211) |
| Triaged | confirmed | help, answer questions, wait |
| Informative | true, but not worth fixing | keep it as chain material; learn the threshold |
| Duplicate | someone was first | move on, unless you have a materially greater impact |
| Not applicable | invalid, intended or out of scope | re-read the policy |
| Resolved | fixed | retest if asked |
| Accepted, not fixed | valid and sometimes paid, but the company accepts the risk or the cost of a fix is too high (BB from Scratch p.40) | do not treat it as permission to publish (general knowledge) |

(Bootcamp p.48-49)

A fix is a fresh test target: check whether it covers variants and sibling endpoints, within the rules, and report a bypass separately (general knowledge). Some teams fix only the endpoint named in the report (Zseano p.64-65). In one case, fixing individual redirects left the token-leaking login flow open to the next redirect (Zseano p.63). Name the shared root cause in your report. Take paid retests when offered (Bootcamp p.50).

## Disagreements and follow-up

1. Check your own report first. A wrong URL or missing step is a common reason for rejection (Bootcamp p.49). If the reply annoys you, wait until the next day and use the time to improve the proof (BB from Scratch p.193).
2. If the report is right, reply once with new evidence or a clearer attack scenario. Repeating the claim does not help (Bootcamp p.49). If the report was simply unclear, ask what a better one would have contained (BB from Scratch p.212).
3. For severity or bounty, ask how they decided, then address that reasoning. Never ask for more without a reason (Bootcamp p.49). Comparable public payouts can support the case (Decoded p.105).
4. If still stuck, request platform mediation, then accept the final decision (Bootcamp p.49; Field Manual p.49).
5. Weigh the time cost. Some borderline closures are cheaper to drop than to argue (Hackerish p.25-26).
6. A closed report can come back when the impact changes. One closed as not applicable was raised to critical after the hunter proved a full chain (Tips image 28).

For silence: wait a reasonable time, follow up politely through an official channel, avoid repeated messages, and keep a record (Decoded p.64-65).

Tone: short, factual and courteous. No slang, jokes or pressure (Bootcamp p.47). Study a team's disclosed reports to learn how much detail it likes (Bootcamp p.50).

## Disclosure

- Do not publish or share details until the program permits it. Follow the policy's disclosure terms (Decoded p.27, p.44).
- For a vendor with no program that does not answer, a vulnerability coordination centre can act as intermediary (Decoded p.98).
- Never use the threat of publication to obtain payment (Decoded p.93).
- If a company has not offered rewards, report the bug without demanding money (Zseano p.5).

### From Web Hacking Arsenal

- **Say why this data matters.** The author reports a doubled reward after explaining the real harm of leaked patient data. (WHA p.554)
- **Check the parts against each other.** Title, host, request and screenshot should all describe the same bug. (WHA p.560)
- **AI help:** remove names, tokens and private data first, and check every line it writes. (WHA p.556)

## Final check

- [ ] Follow your own steps from a clean session, and open every attachment (Bootcamp p.46).
- [ ] Scope and exclusions re-read today.
- [ ] Title states class, place and result.
- [ ] Every impact sentence is backed by evidence; untested parts are labelled.
- [ ] Secrets and other people's data redacted.
- [ ] No filler, greeting or unexplained jargon (Bootcamp p.47).

### Last checks from Real-World

- **Try it on a second, fully updated machine.** Mathias Karlsson nearly reported a browser bug that his own old operating system caused. (Real-World p.382)
- **No CSRF token in the body?** Look in the headers too. (Real-World p.381)
- **Re-read the exclusions.** The author's first Shopify report was closed as invalid because the policy already listed the bug. (Real-World p.380)
- **Follow up** after about five working days, politely. Once it is triaged, ask for the expected fix date. (Real-World p.384)
- **Bounty lower than expected:** thank them, ask how it was decided, name the impact you had in mind, and link only to that company's own disclosed reports. (Real-World pp.387-388)
- **Closed, but you still believe it:** find the missing piece and send a new report. (Case: Real-World pp.313-315)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Hackerish
- Decoded (Curtis)
- Field Manual = Bug Bounty Field Manual (Adam Bacchus)
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Pentest Checklist = Penetration Testing Guide & Checklist
- BB from Scratch = Bug Bounty from Scratch (Santiago Vázquez)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-method`, `bugbounty-poc-evidence`

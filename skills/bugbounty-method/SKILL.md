---
name: bugbounty-method
description: >
  Bug bounty planning. Use when choosing a program, reading its policy, planning or prioritising tests, taking notes, getting unstuck, building bug chains, or finding public write-ups for a bug class.
---

# Bug bounty: hunting method

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

Public write-ups by bug class are in `references/write-ups.md`. Open it only when asked for examples.

## Choosing a program

- **Match assets to skills.** Social-style apps with many roles and user interactions suit access-control and account bugs, but are crowded. Apps without user-to-user features lean towards server-side and stack-specific bugs (Bootcamp p.31-32). Mobile, source code and hardware have a higher entry cost and less competition (Bootcamp p.32-34).
- **Prefer wide scope.** More assets means more overlooked ones and fewer hunters on each (Bootcamp p.36, p.38). Older companies tend to have more legacy systems (Playbook 1 p.41).
- **Judge the program by its first few reports.** Does the team answer directly, is the scope updated, and do chained bugs earn more than their parts? If three to five reports are still unanswered after three months, go elsewhere (Zseano p.36).
- **Find programs outside the platforms** by searching "vulnerability disclosure program" and similar, including on country-specific search domains (Zseano p.12-13). Large vendors such as Apple, Google, Meta and Microsoft also run their own (BB from Scratch p.60-61).
- **Check responsiveness.** Slow programs delay feedback (Bootcamp p.37), and long fix times leave bugs open for others to hit, which raises duplicate risk (Hackerish p.42).
- **Example filter for invitations**: minimum bounty of $100, resolution under a month, broad scope, and at least 80% of response targets met in the last three months (Hackerish p.42-43). Set your own numbers.
- **Read disclosed reports** to see how the team treats researchers, and avoid programs with low averages and long delays (Bootcamp p.38-39, p.51).
- **Starting out**: unpaid disclosure programs have less competition and build the record that brings private invitations (Bootcamp p.38). CTF points can also earn invitations on some platforms (Hackerish p.49).
- **New or newly expanded scope is the best timing.** Programs commonly launch small and private, then widen scope, invite more people and raise bounties as reports slow down (Field Manual p.28-29, p.32-33, p.36). A private invitation usually means fewer duplicates than a public program (BB from Scratch p.57). Watch for scope changes and time-limited promotions (Field Manual p.38).

## Reading the policy

Extract these before sending traffic:

- Assets in and out of scope, and accepted and excluded bug classes. These are two separate lists (Bootcamp p.35-36).
- Assets marked in scope but ineligible for bounty: a valid report earns recognition only. Also check whether the entry is the bare domain or `*.domain` (BB from Scratch p.56).
- What the reward is. Some programs give only points (BB from Scratch p.31). Being paid can require proof of age and signed paperwork, and tax is your own responsibility (BB from Scratch p.39).
- Bounty table, response targets, eligibility rules and any known-issues section (Field Manual p.18-19).
- Asset tiers. Some programs pay far more for the same bug on a core property than elsewhere (Field Manual p.15-16).
- Rules on automation, data handling, test accounts and disclosure (Decoded p.27, p.44).
- If wording is unclear, ask, take the cautious reading meanwhile, and work on areas that are clear (Decoded p.63-64).
- Re-read it during long engagements: rules change (Decoded p.28).

A report outside the rules can cost reputation. One SMS-flooding report was closed as not applicable because the policy named that exact issue (Hackerish p.26-27).

## Before testing

- Have a public callback host ready for blind bugs; do not open ports at home (Playbook 1 p.15). Keep tooling in a separate virtual machine (Playbook 1 p.17).
- Learn the business: what data it protects and which functions matter most. That decides what the team will treat as serious (Bootcamp p.52-53, p.130).
- Create two or more test accounts for each role (Bootcamp p.44, p.88).
- Keep a list of everything you create: accounts, files, webhooks, API keys. Remove it when you finish, and say in the report what you could not remove (Pentest Checklist p.3).
- Search for past write-ups and disclosed reports on the target. They show recurring bug types, and an old fix may be incomplete (Zseano p.38-39).

## Working plan

1. **List features, not pages.** Use the product as a customer would, with the proxy running, and learn its URL and parameter conventions (Hackerish p.19-20).
2. **Map** each function with its inputs, outputs, roles and tokens. Rank by sensitivity and by the worst plausible bug (Hackerish p.84).
3. **Start with cross-cutting controls** (sessions, CSRF, CORS), then access control per endpoint, then injection per input (Hackerish p.52). A flaw in a shared control tends to repeat across the app (Hackerish p.56-58).
4. **Go where data is sensitive**: payments, credentials, identity (Bootcamp p.130).
5. **Look for deviations.** An endpoint whose naming, parameters or interface differs from the rest may lack the usual protection (Hackerish p.82).
6. **Mix workflows.** Recon-driven checks (known CVEs, takeovers, exposed storage, leaked secrets) give quick results; manual testing finds the logic and authorization bugs scanners miss (Playbook 1 p.60, p.62).
7. **Keep a checklist**, so you can see what was skipped (Playbook 1 p.19-21).
8. **Use filters as leads.** A filter shows that a developer saw a risk. Work out its rule by trying harmless, incomplete and encoded input, then look for the same filter in other features (Zseano p.18, p.20-21).
9. **Do a second full pass.** Later passes find page-specific scripts, one-time requests and features missed at first (Zseano p.60, p.64).
10. **Split large systems, then test the joins.** Review each component with its interfaces, then test the assembled system for issues that isolated tests miss (Spacecraft p.55-56). Look for checks that differ between components (Spacecraft p.64). The same applies to servers behind a load balancer (WSTG p.99).
11. **Use public standards as recon.** When a closed system implements a published protocol, the specification tells you what to expect (Spacecraft p.56).
12. **Measure coverage.** Keep one row per request: page, parameters, method, login needed or not, step in a flow, WebSocket use, and what was tried (WSTG p.72). Add the decision points you found, so untested branches are visible (WSTG p.76).
13. **Write misuse cases.** For each normal step ("user confirms the order"), write how an attacker would repeat, skip, reorder or alter it. This finds the flaws scanners cannot (WSTG p.29, p.18). Two examples: going from the delivery form straight to order confirmation without paying, and a bank transfer of a negative amount that pulled money from the recipient (BB from Scratch p.155-156).
14. **Turn write-ups into steps.** File each lesson as recon, a checklist item for a page type, or a step in your flow (Recon FA p.54-56).

### First-look questions by feature

| Feature | Ask |
|---|---|
| Sign-up | Where does each field reappear, including in the mobile app? Which characters survive? What happens if a logged-in user returns to the page? (Zseano p.40-42) |
| Login and reset | Is there a return parameter, even an unlisted one? Do mobile, social and regional flows differ? Is the Host header trusted? (Zseano p.43-44) |
| Profile | Is there a CSRF check, and a second confirmation for email or password? Can a URL field hold `javascript:`? (Zseano p.45-46) |
| Developer portal | Does a token honour the permissions shown? Is it revoked on disconnect? Is upload filtering different here? (Zseano p.47-49) |
| Core feature | Does it differ by app, country or account level? Is "private" really private? (Zseano p.50-51) |
| Payment | Can a free account reach paid functions? Are sandbox cards accepted? (Zseano p.51-52) |

Also ask which features are oldest and which are about to launch: old code often holds bugs, and new code rewards whoever tests it first (Zseano p.51).

If source is available, start with a fast grep for dangerous functions, secrets, debug paths and outdated dependencies. Then read authentication, reset, state-changing and input-handling code closely (Bootcamp p.362-368). Code that the interface never reaches may still be callable by a direct request (Hackerish p.52-53).

## Behaviour-to-bug map

| You see | Test for |
|---|---|
| ID, email or username in a request | IDOR |
| POST that changes state | CSRF, stored XSS |
| `url=`, `next=`, off-site fetch or redirect | SSRF, open redirect |
| Reflected input | XSS, HTML or template injection |
| Multi-step flow | skipped or reordered steps, logic flaws |
| File upload or download | path traversal, XXE, code execution |
| Error detail | information disclosure |
| Client-side validation | missing server-side check |
| Different output when headers change | reverse proxy or Host header issues |
| Recognised third-party component | known CVEs, default configuration |

(Hackerish p.81-83; Playbook 2 p.67-69; Bootcamp p.397)

## Results you can trust

- **Repeat with harmless input.** If the same sign appears, it is probably not a bug. (WAHH2 p.830)
- **Repeat in a new session.** Earlier requests change what the app does. (WAHH2 p.830)
- **Look at the final request in the proxy.** Encoded text typed into a form is encoded again: `%00` becomes `%2500`. (WAHH2 p.829-830)
- **Encode characters with a meaning:** `&` %26, `=` %3d, `?` %3f, `+` %2b, `;` %3b, `#` %23, `%` %25. (WAHH2 p.829)

### What a scanner leaves for you

- **It can find:** reflected XSS, errors, delays, directory listings and backup files. (WAHH2 p.810)
- **It misses:** access control, prices and other values with a meaning, logic flaws and patterns in tokens. (WAHH2 p.811) Spend your own time there.
- **It misses combinations,** such as one parameter that causes an error and another that carries the payload. (WAHH2 p.813)
- **It can do damage** on delete or reset pages. Choose the requests yourself. (WAHH2 p.815)

## Notes

- Record per target: scope, inventory, daily log, tool output, to-do list, and tested versus untested (Playbook 1 p.24-25).
- Write enough to repeat the work. Let the proxy project file hold the full request detail (Playbook 1 p.24, p.27).
- For a lead you cannot exploit yet, write what you tried and what you suspect, then return with fresh eyes (Zseano p.37).
- Build target-specific lists of endpoints and parameters from day one, and try them on the target's other in-scope hosts (Zseano p.38, p.40).
- End each session with the next lead. Without notes you remember only that the last session failed, which makes returning harder (Hackerish p.49).
- Keep a separate list of odd behaviours and low-severity issues as chain material (Bootcamp p.48, p.55).
- Note how the team rated each past report, and use that to choose future targets (Bootcamp p.53).

## Depth, width and duplicates

- Pick a way to stand out: go deep on one complex function, or wide across lesser-known assets. Neither works in a day (Bootcamp p.51).
- Places others skip: paid-plan features, test environments, internal support tools exposed on subdomains (Hackerish p.32), and alternative output formats. One XSS worked only on the CSV version of a well-encoded search page (Hackerish p.28, p.31). Abandoned pre-production sites belong here too (BB from Scratch p.196).
- Obvious bugs on old public programs were probably reported during the private phase (Bootcamp p.51).
- With a narrow scope, study the exact stack, look at third-party components and hidden endpoints, and spend time on logic (Decoded p.45).
- Pairing with someone of different strengths helps: one explores while the other reviews, and each confirms the other's findings (Decoded p.76-77). Check that the program allows collaboration.

## Getting unstuck

1. **Rest first** if tired: attention to detail goes early (Bootcamp p.54).
2. **Change the question.** Ask how you would build the protection, then look for what that design forgets (Bootcamp p.250).
3. **Hunt oddities instead of vulnerabilities**, and collect them for chaining (Bootcamp p.55).
4. **Bring one new technique** and apply it across known targets, rather than repeating the same checks (Bootcamp p.54-55).
5. **Timebox a strange lead.** Give it, say, an hour, varying one header or parameter at a time against the working request. One such check of an unexplained 403 exposed a CORS and CSRF flaw across most of an app (Hackerish p.56-58).
6. **Vary the environment**: scripts off, cookies off, another client or role (Hackerish p.84).
7. **Rotate** between two or three targets (Bootcamp p.55).
8. **Re-run recon and diff it.** Changed code is less tested (Bootcamp p.129-130, p.366).
9. **Study how your reported bugs were fixed.** A patch shows how the developers think. Test whether it covers other methods and sibling endpoints. One IDOR fix added a secret hash, which a POST request then leaked in an error (Zseano p.64).

## When to move on

Move on when:

- The checklist is complete for the features that matter and no open lead remains (general knowledge; Hackerish p.53 also finishes one target before starting the next).
- A known-product check finds no CVE, scanner hit or misconfiguration, and you are not doing original research on it (Playbook 1 p.173).
- The program repeatedly ignores reports or follow-ups (Decoded p.65).

Do not move on because of one quiet day, a new invitation or boredom: constant switching throws away what you learned about the app (Bootcamp p.51; Hackerish p.40). One experienced hunter plans for months on a single program, and rotates among five or six only once each is mapped (Zseano p.38, p.61-62). Leave notes and set a date or trigger, such as a release, to return.

## Building chains

- Hold a minor bug before reporting it, and ask what it gives you: an identifier, a redirect, a session, or a request made from inside (Bootcamp p.53). A little more work on a medium finding can show that the same flaw is high (BB from Scratch p.196). `Note:` weigh this against duplicate risk, and never sit on something serious.
- State the missing piece in one line ("I can change any account if I know its UUID"), then search for that piece.

| Piece | Combine with | Result | Citation |
|---|---|---|---|
| Open redirect | allowlisted URL fetcher | SSRF filter bypass | Bootcamp p.167 |
| Open redirect | OAuth callback | token theft | Bootcamp p.341-342 |
| Subdomain takeover | cookies scoped to the parent domain | session theft | Bootcamp p.335 |
| Leaked user ID | CSRF and a skippable old-password check | account takeover | Tips image 28 |
| Permissive CORS | CSRF defence based on a custom header | state change as the victim | Hackerish p.56-58 |
| Internal IP disclosure | SSRF | aimed internal requests | Bootcamp p.358 |
| Exact version leak | matching CVE | up to code execution | Bootcamp p.358 |
| Clickjacked setting | second clickjacked action | data sent to the attacker | Bootcamp p.179 |

- The account-takeover example had first been closed as not applicable. The complete chain was then rated critical (Tips image 28).
- Prove every link with your own accounts, in one continuous run. If a link is assumed, say so and rate the finding without it (general knowledge).

## Sustaining the work

- Set output goals you can control, such as sessions or features covered. A learning goal holds up better than a money goal (Hackerish p.45-46). Do not count a bounty before it is paid, or rely on it as steady income (BB from Scratch p.193, p.196).
- Limit hours. One hunter's nights-and-weekends routine ended in burnout and a long break (Hackerish p.40-41).
- Read write-ups for the method, not to compare earnings (Hackerish p.44).
- Follow CVE and research feeds daily if you use the new-CVE workflow (Playbook 1 p.32).

## First pass on a new app

From Real-World chapter 19, in the author's order.

1. **Use it like a customer** with the proxy on. Create users, teams and content. (pp.367, 370)
2. **Put one harmless marker in every field:** `<s>000'")};--//`. It holds the characters that break HTML, scripts and SQL, and struck-through text is easy to spot. (pp.370-371)
3. **Use a blind XSS payload** in fields that staff will read, such as name and address. (p.371)
4. **Add the template probe** for the stack you saw, for example `{{8*8}}[[5*5]]`. (p.371)
5. **Read the proxy history** with this table. (pp.371-372)

| You see | Test |
|---|---|
| Request that changes data | CSRF token, Origin check |
| Any ID | swap between two accounts |
| XML, or `.docx`, `.xlsx`, `.gpx` | XXE |
| URL parameter echoed back | XSS, CRLF, open redirect |
| Quote, bracket or `;` changes the reply | SQL injection |
| Upload or image change | code execution, XSS |
| "Processing", queued work | race condition |
| Webhook or import by URL | SSRF |
| Version number | known CVE |

(Real-World pp.371-372; `.gpx` from p.238)

**When it goes quiet:**

- **Pick one goal**, such as "steal a token", and ignore everything else. (Real-World pp.333, 369)
- **Pay for the plan** that others skip. Paid features get less testing. (Real-World p.376)
- **Watch for change:** script files, engineering blogs, new subdomains. (Real-World pp.374-376)
- **Look for the odd one out:** one PHP app among Rails apps, or one host on a different network. (Real-World pp.361-362)
- **Retest every disclosed fix.** (Real-World pp.365-366)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Decoded (Curtis)
- Field Manual = Bug Bounty Field Manual (Adam Bacchus)
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- Spacecraft = Spacecraft Hacker's Handbook (Olchawa and Starcik)
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Recon FA = Recon (Persian)
- Pentest Checklist = Penetration Testing Guide & Checklist
- BB from Scratch = Bug Bounty from Scratch (Santiago Vázquez)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-reporting`, `bugbounty-test-controls`

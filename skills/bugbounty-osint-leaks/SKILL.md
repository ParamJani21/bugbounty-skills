---
name: bugbounty-osint-leaks
description: >
  Finding leaked data about an authorized target in public places. Use for Google and GitHub dorking, OSINT, secrets in code repositories, and exposed cloud storage buckets.
---

# Bug bounty: public leaks

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Dorking and OSINT

- Combine `site:`, `inurl:`, `intitle:`, `ext:`, quotes, `|` and `-`. Starts: `site:*.example.com`, `intitle:"index of" site:example.com`, `site:example.com ext:log` (Bootcamp p.89-91). Repeat on other engines (Playbook 1 p.110).
- **Third-party leaks**: `site:trello.com "Company"`, and the same for Pastebin, Atlassian, Codepen, Repl and Bitbucket (Playbook 1 p.111-114). Add `site:docs.google.com/spreadsheets` and `site:groups.google.com` (Recon Notes p.9).
- **Exposed files**: `intitle:"index of"` with `intext:` and a name such as `config.yml`, `settings.py`, `dump.sql` or `swagger.json` (Recon Notes p.9).
- **Partner sites** may link to functions the target never links itself, such as a merchant payment page (WSTG p.105).
- **Find functionality**: combine `site:` with login, register, upload, contact, developer, affiliate or careers. Show the omitted results, exclude noise with `-word`, and repeat with a mobile user agent (Zseano p.54-55).
- **Find the stack**: search for `ext:php`, `aspx`, `jsp` or `bak`, then choose the wordlist to match (Zseano p.56).
- **Documents**: metadata reveals names, software and internal addresses (Hackerish p.36, p.64-65); read it with `exiftool FILE` (BB from Scratch p.145-146). Follow links inside: one PDF led to an openly editable shared document (Tips image 65).
- **Stack hints**: job adverts, engineering blogs and staff forum questions (Bootcamp p.103).
- `Note:` Google has retired `link:` (Bootcamp p.89) and `cache:` (WSTG p.52), though BB from Scratch p.140 still lists both; use the Wayback Machine for old copies. Leaked-password databases are usually out of scope (Playbook 1 p.51-53); do not use them.

## Code repositories

- Search the company or domain with `password`, `secret`, `.env`, `.npmrc`, `.git-credentials`, `.bash_history`, `id_rsa` (Playbook 1 p.136-138; Playbook 2 p.33; Tips image 33). Expect hours of sorting (Playbook 2 p.34).
- Think in groups, not one long dork list. Combine the organization with one item from a group:
  - **Deploy and editor files**: `sftp-config.json`, `.vscode/sftp.json`, `filezilla.xml`, `dbeaver-data-sources.xml`, `WebServers.xml` (GitHub Dorks p.18-19)
  - **Tool credentials**: `.dockercfg`, `config.json auths`, `.pgpass`, `.netrc`, `.s3cfg`, `.htpasswd` (GitHub Dorks p.17-18)
  - **Framework secrets**: `master.key` under `config`, `settings.py SECRET_KEY`, `secrets.yml`, `prod.secret.exs` (GitHub Dorks p.19)
  - **Secrets on command lines** in CI files: `--password=`, `--token=`, `-Dgpg.passphrase=`, `-Dsonar.login=` (GitHub Dorks p.5)
  - **Fixed formats**: `AKIA[0-9A-Z]{16}`, `-----BEGIN OPENSSH PRIVATE KEY-----`, `"type": "service_account"` (GitHub Dorks p.5-6)
- Remove sample files with `NOT`, as in `DB_USERNAME NOT homestead` (GitHub Dorks p.17).
- Include members' personal repositories (Playbook 1 p.138-140; Bootcamp p.102).
- Read commits, issues and blame as well as current files (Bootcamp p.102). Committed log files can hold access tokens (BB from Scratch p.143). TruffleHog automates secret scanning (Bootcamp p.103).
- `Note:` GitHub code search now uses `path:`, not `filename:`. New tokens have prefixes such as `ghp_`, so the 40-hex pattern on Bootcamp p.364 finds only old ones.
- **Prove a key**: dead credentials are not a finding (Bootcamp p.358). Make one harmless identity call and stop. KeyHacks lists a check for many key types (Recon Notes p.28; WSTG p.71). For a Google Maps key, see whether it is limited by referrer, IP and API (WSTG p.70). Many client-side keys are public by design (general knowledge).

## Exposed storage

- **Find**: `site:s3.amazonaws.com COMPANY`, page source, GrayhatWarfare, name permutations (Bootcamp p.100-101; Playbook 1 p.142-143, p.147). Check Google Cloud Storage and DigitalOcean Spaces. Azure needs account and container names, so dork for it (Playbook 1 p.144-146). S3 names appear as `BUCKET.s3.REGION.amazonaws.com` or `s3.REGION.amazonaws.com/BUCKET`, often in image tags (WSTG p.124-125).
- `Note:` Recon Notes p.31 scans a provider's whole address range for certificates. That touches thousands of strangers' hosts. Use certificate logs or published datasets instead.
- **Test**: `aws s3 ls s3://BUCKET/`. Where rules allow a write test, upload and delete only your own uniquely named file (Bootcamp p.101).
- **Firebase**: JSON from `https://PROJECT.firebaseio.com/.json` means open reads (Playbook 2 p.45-46). Add `?shallow=true` to get only top-level keys (general knowledge).

- **"Access denied" is not the last word.** Some S3 buckets allow any AWS account. Repeat the listing with your own account's keys instead of `--no-sign-request`. (WHA pp.121-123) List only; do not download other people's data.

## Paid report pattern: writable bucket

1. Learn the naming style from a bucket the site already uses, such as `target-profile-photos`. (Real-World p.342)
2. Build names from it: `target.files`, `target-backup`, `target.attachments`. (Real-World p.343)
3. Test reading and writing separately. Many tools only test reading. (Real-World p.343)
4. For writing, copy one harmless, clearly named text file, then delete it: `aws s3 cp test.txt s3://NAME/`, `aws s3 rm s3://NAME/test.txt`. The author used `mv`, which removes your local copy. (Real-World pp.343-344)
5. Anyone can register a bucket name, so look for proof of ownership, and say so if you have none. (Real-World p.344)

HackerOne, $2,500, H1 128088. (Real-World pp.341-344)

## False positives

- Results, buckets and repos may only mention the company (Playbook 1 p.114, p.144).

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Playbook 1 = Bug Bounty Playbook 1 (Ghostlulz)
- Playbook 2 = Bug Bounty Playbook 2 (Ghostlulz)
- Hackerish
- Tips (screenshots, by image number)
- Zseano = Zseano's methodology
- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Recon Notes = recon01 (Persian)
- GitHub Dorks = GitHub Dorking
- BB from Scratch = Bug Bounty from Scratch (Santiago Vázquez)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-recon`, `bugbounty-content-discovery`, `bugbounty-exposed-services`

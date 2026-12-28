# Bug bounty skills

Agent skills for authorized bug bounty, web, API, Android and iOS testing. One small skill per topic,
written from books and write-ups with page citations. Lines marked `Note:` or `(general knowledge)`
do not come from a source. The payloads have not been tested, so verify them.

Use them only on targets you own or are authorized to test.

## Install

```bash
git clone https://github.com/ParamJani21/bugbounty-skills.git
cd bugbounty-skills
./install.sh              # link into Claude Code, Codex, Pi, Gemini and the shared ~/.agents folder
./install.sh --uninstall  # remove the links
```

An agent's skills folder must already exist. Restart any open agent afterwards.
The folders hold links, so keep the clone where it is.

## Layout

| Path | What it is |
|---|---|
| `skills/` | The skills that get installed |
| `book-skills/` | Per-book working notes, not installed |
| `BOOKS.md` | Sources and how to add a book |
| `checklist.txt` | Which books have been screened |
| `extract_book.py`, `check_duplicates.py` | Helpers for adding books |

The books themselves are not included. New books are turned into notes with
[book-to-skill](https://github.com/virgiliojr94/book-to-skill), which is cloned separately.

## Skills

| Skill | Use for |
|---|---|
| `bugbounty-access-control` | > |
| `bugbounty-account-takeover` | > |
| `bugbounty-ai-llm` | > |
| `bugbounty-android-dynamic` | > |
| `bugbounty-android` | > |
| `bugbounty-api` | > |
| `bugbounty-binary` | > |
| `bugbounty-business-logic` | > |
| `bugbounty-clickjacking` | > |
| `bugbounty-content-discovery` | > |
| `bugbounty-cors` | > |
| `bugbounty-crypto-tls` | > |
| `bugbounty-cspt` | > |
| `bugbounty-csrf` | > |
| `bugbounty-deserialization` | > |
| `bugbounty-electron` | > |
| `bugbounty-exposed-services` | > |
| `bugbounty-file-upload` | > |
| `bugbounty-graphql` | > |
| `bugbounty-http-headers` | > |
| `bugbounty-ios-dynamic` | > |
| `bugbounty-ios` | > |
| `bugbounty-iot-firmware` | > |
| `bugbounty-jwt-sessions` | > |
| `bugbounty-method` | > |
| `bugbounty-network-protocols` | > |
| `bugbounty-oauth-saml` | > |
| `bugbounty-open-redirect` | > |
| `bugbounty-osint-leaks` | > |
| `bugbounty-other-injection` | > |
| `bugbounty-parser-waf` | > |
| `bugbounty-path-traversal` | > |
| `bugbounty-payments` | > |
| `bugbounty-postmessage` | > |
| `bugbounty-prototype-pollution` | > |
| `bugbounty-race-conditions` | > |
| `bugbounty-rate-limits` | > |
| `bugbounty-rce` | > |
| `bugbounty-recon` | > |
| `bugbounty-reporting` | > |
| `bugbounty-request-smuggling` | > |
| `bugbounty-source-review` | > |
| `bugbounty-sql-injection` | > |
| `bugbounty-ssrf` | > |
| `bugbounty-ssti` | > |
| `bugbounty-supply-chain` | > |
| `bugbounty-web-cache` | > |
| `bugbounty-wireless` | > |
| `bugbounty-xss-bypass` | > |
| `bugbounty-xss` | > |
| `bugbounty-xxe` | > |

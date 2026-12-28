# Chapter 2: Intelligence Gathering and Enumeration

## Core Idea
Good enumeration wins easy and hard bugs. Collect from many sources, merge, remove duplicates, check what is alive, then look by eye (pp.68-123).

## Frameworks Introduced
- **Active and passive**: probe the target, or use data others collected (p.68).
- **Fast then deep**: Masscan for ports, httpx for web servers, Nmap only on open ports (pp.73-75).
- **Consolidate**: sort, httpx, then screenshots with EyeWitness (pp.92-93).

## Reference Tables
| Source of subdomains | Page |
|---|---|
| DNS wordlists with checked resolvers | 76-78 |
| CSP header | 79-80 |
| favicon hash in Shodan | 80-82 |
| certificate SAN | 86 |
| archives with `gau` and `unfurl` | 86-88 |
| JavaScript files | 100-101 |

## Anti-patterns
- **Trusting reverse IP lists**: they contain other owners' domains (p.72).
- **Trusting Subjack without a manual check** (p.95).
- **Treating a version as a proven CVE** (p.115).

## Worked Example
A script crawls every 24 hours, saves URLs in SQLite and sends only new ones to a Discord webhook (pp.109-111).

## Key Takeaways
1. Add names you find elsewhere to your own wordlist (p.76).
2. Build a parameter list for one target from archived URLs (pp.104-105).
3. Crawl again with a session cookie (pp.107-108).
4. An S3 bucket that refuses anonymous users may accept any AWS account (pp.121-123).

## Connects To
- **Ch 3**: injection in the inputs found here.

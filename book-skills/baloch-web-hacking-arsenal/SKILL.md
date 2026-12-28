---
name: baloch-web-hacking-arsenal
description: Private study notes from Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025). Use to look up what the book says on a web testing topic, by chapter and PDF page. Not for sharing.
---

# Web Hacking Arsenal

## How to Use
Find the topic below and open one chapter file. Pages are PDF pages. The tested, combined advice lives in the `bugbounty-*` skills. This folder is only the record of one book.

## Core Frameworks
- Context first, then payload (Ch 4).
- Compare two answers (Ch 3, 7, 9).
- Harmless callback first (Ch 9, 10).
- Learn the filter one question at a time (Ch 13).

## Chapter Index
| Ch | Title | File |
|---|---|---|
| 2 | Intelligence Gathering and Enumeration | `chapters/ch02-intelligence-gathering-and-enumeration.md` |
| 3 | Introduction to Server-Side Injection Attacks | `chapters/ch03-introduction-to-server-side-injection-attacks.md` |
| 4 | Client-Side Injection Attacks | `chapters/ch04-client-side-injection-attacks.md` |
| 5 | Cross-Site Request Forgery Attacks | `chapters/ch05-cross-site-request-forgery-attacks.md` |
| 6 | Webapp File System Attack | `chapters/ch06-webapp-file-system-attack.md` |
| 7 | Authentication, Authorization, and SSO Attacks | `chapters/ch07-authentication-authorization-and-sso-attacks.md` |
| 8 | Business Logic Flaws | `chapters/ch08-business-logic-flaws.md` |
| 9 | Exploring XXE, SSRF, and Request Smuggling Techniques | `chapters/ch09-exploring-xxe-ssrf-and-request-smuggling-techniques.md` |
| 10 | Attacking Serialization | `chapters/ch10-attacking-serialization.md` |
| 11 | Pentesting Web Services and Cloud Services | `chapters/ch11-pentesting-web-services-and-cloud-services.md` |
| 12 | Attacking HTML5 | `chapters/ch12-attacking-html5.md` |
| 13 | Evading Web Application Firewalls (WAFs) | `chapters/ch13-evading-web-application-firewalls-wafs.md` |
| 14 | Report Writing | `chapters/ch14-report-writing.md` |

## Topic Index
- Access control, 7, 11
- CORS, 12
- CSRF, 5
- Deserialization, 10
- File upload and inclusion, 6
- GraphQL, 11
- JWT, OAuth, SAML, 7
- Logic flaws and races, 8
- Recon, 2
- Reports, 14
- Request smuggling, 9
- SQL, NoSQL and template injection, 3
- SSRF and XXE, 9
- WAF bypass, 13
- WebSocket and postMessage, 12
- XSS, 4, 12, 13

## Supporting Files
- `glossary.md`, `patterns.md`, `cheatsheet.md`

## Scope & Limits
- Chapter 1 (PDF pp.32-67, an introduction to the web and browsers) was not read or summarised.
- 465 images were not read. Text inside screenshots is missing.
- Payloads are the book's own. Some depend on old software or browsers.
- Use only on systems you are allowed to test.

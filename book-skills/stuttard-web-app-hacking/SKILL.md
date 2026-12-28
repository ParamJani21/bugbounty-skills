---
name: stuttard-web-app-hacking
description: Private study notes on The Web Application Hacker's Handbook, 2nd edition (Stuttard and Pinto, Wiley, 2011), chapters 4 to 21. Use to look up what the book says before dividing it into the bugbounty skills.
---

# The Web Application Hacker's Handbook, 2nd edition

Intermediate output of book-to-skill. Page numbers are PDF pages (printed page + 36).

## How to Use
Find the topic in the index, open that chapter only, and check the page in the book before quoting it.

## Core Frameworks
- **Map, analyse, then test** by area, going back when you learn something (Ch 4, 21).
- **Core security mechanisms**: login, sessions and access control fail as a chain (Ch 6-8).
- **Assumption hunting** for logic flaws: ask what the developer took for granted, then break it (Ch 11).
- **Threefold code review**: trace input, search signatures, read risky code (Ch 19).
- **Undercut the tier below** when one component trusts another (Ch 17).

## Chapter Index
- [Chapter 4: Mapping the Application](chapters/ch04-mapping-the-application.md)
- [Chapter 5: Bypassing Client-Side Controls](chapters/ch05-bypassing-client-side-controls.md)
- [Chapter 6: Attacking Authentication](chapters/ch06-attacking-authentication.md)
- [Chapter 7: Attacking Session Management](chapters/ch07-attacking-session-management.md)
- [Chapter 8: Attacking Access Controls](chapters/ch08-attacking-access-controls.md)
- [Chapter 9: Attacking Data Stores](chapters/ch09-attacking-data-stores.md)
- [Chapter 10: Attacking Back-End Components](chapters/ch10-attacking-back-end-components.md)
- [Chapter 11: Attacking Application Logic](chapters/ch11-attacking-application-logic.md)
- [Chapter 12: Attacking Users: Cross-Site Scripting](chapters/ch12-attacking-users-cross-site-scripting.md)
- [Chapter 13: Attacking Users: Other Techniques](chapters/ch13-attacking-users-other-techniques.md)
- [Chapter 14: Automating Customized Attacks](chapters/ch14-automating-customized-attacks.md)
- [Chapter 15: Exploiting Information Disclosure](chapters/ch15-exploiting-information-disclosure.md)
- [Chapter 16: Attacking Native Compiled Applications](chapters/ch16-attacking-native-compiled-applications.md)
- [Chapter 17: Attacking Application Architecture](chapters/ch17-attacking-application-architecture.md)
- [Chapter 18: Attacking the Application Server](chapters/ch18-attacking-the-application-server.md)
- [Chapter 19: Finding Vulnerabilities in Source Code](chapters/ch19-finding-vulnerabilities-in-source-code.md)
- [Chapter 21: A Web Application Hacker's Methodology](chapters/ch21-a-web-application-hackers-methodology.md)

## Topic Index
- access control: Ch 8, 17, 21
- automation, CAPTCHA: Ch 14
- code injection, traversal, XML, mail: Ch 10
- code review: Ch 19
- CSRF, clickjacking, redirects, headers, fixation: Ch 13
- error messages, timing: Ch 15
- login: Ch 6; sessions: Ch 7
- logic flaws: Ch 11
- server configuration, WAF: Ch 18
- SQL, NoSQL, XPath, LDAP: Ch 9
- XSS: Ch 12

## Supporting Files
- [glossary.md](glossary.md), [patterns.md](patterns.md), [cheatsheet.md](cheatsheet.md)

## Scope & Limits
- Chapters 1 to 3 are not summarised here: they are introductions.
- 122 images were dropped by the text extraction and were not read.
- The book is from 2011. The cheatsheet lists what is dated.

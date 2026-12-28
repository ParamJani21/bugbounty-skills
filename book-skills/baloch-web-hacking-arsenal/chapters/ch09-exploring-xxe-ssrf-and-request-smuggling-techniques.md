# Chapter 9: Exploring XXE, SSRF, and Request Smuggling Techniques

## Core Idea
Three bugs in how a server reads requests and data: XML parsers, fetchers, and chained HTTP servers (pp.366-403).

## Frameworks Introduced
- **XXE ladder**: file in the reply, PHP wrapper for awkward files, outside callback, parameter entity with a hosted DTD, error text (pp.371-384).
- **SSRF ladder**: compare open and closed ports, try other schemes, talk to an internal service (pp.385-394).
- **DNS rebinding**: one name, two addresses, short lifetime (pp.394-396).

## Reference Tables
| Entry point | XXE test |
|---|---|
| JSON endpoint | change the type to XML and convert the body (p.376) |
| SVG | entity shown as text (pp.377-378) |
| DOCX, XLSX | edit the XML inside the ZIP (pp.378-379) |

## Worked Example
CL.TE: a six-byte body ending in an extra letter made the back end answer 405, which showed that the letter began a new request (pp.398-399).

## Anti-patterns
- **Blocking only some schemes** leaves gopher and dict (p.390).

## Key Takeaways
1. Old NGINX (before 1.17.7) with an absolute `error_page` address treated the body as a new request (pp.401-403).
2. The book calls HTTP/2 smuggling largely infeasible (p.403), yet lists downgrade attacks as further study.

## Connects To
- **Ch 6**: PHP wrappers.

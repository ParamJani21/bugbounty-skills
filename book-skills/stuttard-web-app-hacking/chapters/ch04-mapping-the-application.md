# Chapter 4: Mapping the Application

## Core Idea
Find all content, inputs and technologies before attacking. What the menu does not show is usually the least tested part (pp.109-152).

## Frameworks Introduced
- **User-directed spidering**: browse by hand through a proxy, then let the tool fill gaps.
  - When to use: always; automatic crawling can trigger delete or edit functions (pp.113, 116).
- **Functional paths**: map by action, not by URL, when one address serves everything, such as `method=confirmTransfer`.
  - How: find how an invalid action differs from a valid one, brute-force the action, draw the order of steps (pp.130-132).
- **Mapping the attack surface**: turn each behaviour into a likely bug class (p.147).

## Key Concepts
- **Discovered by inference**: guess names from the style of known names (pp.121-124).
- **Out-of-band input**: mail, fetched content or API data that later appears in the app (p.137).
- **Bolted-on function**: a part that looks or is named differently, often outside the shared security code (p.146).

## Reference Tables
| Seen in a request | First idea |
|---|---|
| `OrderBy` | SQL injection |
| `isExpired=0`, `edit=false` | flip the value |
| `template=`, `loc=` | path traversal |
| `Referer`, `X-Forwarded-For` | stored or trusted input |
(pp.136-137, 143-144)

## Anti-patterns
- **Trusting the crawler alone**: it misses hidden, scripted and multi-step content.
- **Attacking the outer value**: in nonstandard formats the payload belongs in the inner field (p.135).

## Key Takeaways
1. Record how the app answers a missing page before brute-forcing.
2. Copy the target's own naming style.
3. Try debug parameters in both the query and the body (pp.132-133).
4. Use one page's echo or error to understand another page (pp.145-146).

## Connects To
- **Ch 8**: hidden functions become access control tests.
- **Ch 11**: functional paths become logic tests.

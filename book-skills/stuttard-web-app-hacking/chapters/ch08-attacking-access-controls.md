# Chapter 8: Attacking Access Controls

## Core Idea
Each request needs its own check of who may do what. Developers often check only the menu, the first step or one HTTP method (pp.293-321).

## Frameworks Introduced
- **Vertical, horizontal and business logic**: higher role, other user, or wrong state (pp.293-295).
- **Compare site maps**: replay a high-role map with a low-role session, then judge by meaning (pp.304-305).
  - Failure mode: equal pages may be harmless, and different pages may both leak.

## Key Concepts
- **Identifier-based function**: the ID in the request is the only gate (pp.297-298).
- **Platform-level rule**: a server rule on path, method and role that may forget HEAD or unknown verbs (pp.300-301).
- **Referer-Based Access Control**: trusting where the request says it came from (p.302).

## Anti-patterns
- **Secret URL as protection** (p.296).
- **Checking only step one of a process** (pp.298-299).

## Key Takeaways
1. Test every request of a multi-step action, including redirects (p.307).
2. From `getCurrentUserRoles`, guess related methods (p.297).
3. Ask for static files directly from another account (pp.299, 313).
4. Lowest account numbers are often administrators (p.312).

## Connects To
- **Ch 4**: hidden content.
- **Ch 6**: impersonation pages.

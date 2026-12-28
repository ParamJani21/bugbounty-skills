# Chapter 21: A Web Application Hacker's Methodology

## Core Idea
A numbered checklist for the entire book: map, analyse, then test client controls, login, sessions, access, input, functions, logic, hosting, server and leftovers. It guards against oversights, but it is not a fixed route (pp.827-888).

## Frameworks Introduced
- **Order of work** (p.828): map and analyse first; the other areas feed each other, so go back when you learn something.
- **Benign control**: repeat with harmless input. If the same sign appears, the finding is probably false (p.830).
- **Fresh state**: repeat in a new session to remove effects of earlier requests (p.830).

## Reference Tables
| Character | Send as | Why |
|---|---|---|
| `&` `=` `?` | `%26` `%3d` `%3f` | separate or start parameters |
| space `+` | `%20` `%2b` | end of URL; encoded space |
| `;` `#` `%` | `%3b` `%23` `%25` | cookies; fragment; encoding prefix |
(pp.829-830)

## Anti-patterns
- **Typing encoded text into a form**: the browser encodes it again, `%00` becomes `%2500` (pp.829-830).
- **Trusting one reply behind a load balancer**: servers can differ (p.830).
- **Guessing many passwords for one user**: go breadth-first (p.849).

## Key Takeaways
1. Remove suspected token parts one at a time to find what really identifies you (p.851).
2. Test every step of a process separately for access (p.858).
3. For each parameter: empty, missing, very long, wrong type, sent twice (p.847).
4. Check whether an activation link works twice or predicts the next one (p.847).
5. Two accounts with the same user name may collide (p.845).

## Connects To
- **Every other chapter**: this is the index of actions.

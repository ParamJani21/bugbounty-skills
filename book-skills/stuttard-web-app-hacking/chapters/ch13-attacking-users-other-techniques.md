# Chapter 13: Attacking Users: Other Techniques

## Core Idea
Even without XSS, an app can let one user act as, trick, or read data from another user (pp.537-605).

## Frameworks Introduced
- **Inducing actions**: on-site request forgery, CSRF, and UI redress, each working where the one before is blocked (pp.537-551).
- **Capturing data cross-domain**: injected HTML, injected CSS, and script includes (pp.551-560).
- **Chain for self-only stored XSS** (pp.543-544, 547, 573)
  - How: log the victim in to the attacker's account by login CSRF or a planted cookie, let the payload run, then have the victim log in again.
  - Failure mode: login is protected and no cookie can be set.

## Key Concepts
- **Cookie injection**: setting a victim's cookie through a feature, a header bug, a related domain, or the network (pp.572-573).
- **Client-side parameter pollution**: an encoded `&` in a page's URL adds parameters to its own links, which carry valid tokens (pp.584-585).
- **DNS rebinding**: the attacker's name later points at another host, so script can read it without its cookies (pp.599-600).

## Anti-patterns
- **Token on step two only, reached by redirect**: the browser follows and submits it (p.545).
- **Tokens tied to the user but not the session**, or not tied at all (pp.544, 547).
- **HTML-encoding as a defence for on-site forgery** (p.539).
- **Framebusting script**: all versions in the cited study could be bypassed (p.550).

## Worked Example
A message board puts `type` into `<img src="/images/TYPE.gif">` and encodes quotes and brackets. The value `../admin/newUser.php?username=daf2&password=0wned&role=admin#` makes every viewer request that address. When an administrator views the message, the account is created. The `#` drops the `.gif` (pp.538-539).

## Key Takeaways
1. CSRF raises the value of bugs in admin-only pages, such as SQL injection (pp.542-543).
2. Check the mobile version for missing frame protection (p.551).
3. For newline filters try `foo%00%0d%0abar`, `foo%250d%250abar`, `foo%%0d0d%%0a0abar` (p.569).
4. If a redirect adds your text to a host with no slash, send `.yourdomain` (p.581).
5. Fixation also matters without login, when a guest enters personal data (pp.574-576).

## Connects To
- **Ch 7**: session tokens.
- **Ch 12**: delivery of XSS.

# Chapter 7: Authentication, Authorization, and SSO Attacks

## Core Idea
Login proves who you are, access control decides what you may do. Each part has its own bypasses (pp.291-346).

## Frameworks Introduced
- **Enumerate, then guess**: messages, cookies and timing reveal real users (pp.292-294).
- **CAPTCHA tests**: replay, empty value, other method, other body type, then OCR (pp.302-309).
- **JWT order**: weak key, then the "none" algorithm (pp.323-329).
- **SAML order**: tamper the response, then remove the signature (pp.337-341).

## Reference Tables
| Area | Test |
|---|---|
| login | try PUT, HEAD or DELETE on the protected page (pp.296-298) |
| rate limit | client IP headers, path case and encodings, another endpoint (pp.300-301) |
| reset link | decode the token; change the Host header (pp.310-315) |
| OAuth | change `redirect_uri`; lookalike IDN host (pp.332-336) |
| OTP | short, no expiry, older codes still valid (pp.342-344) |
| cache | add a fake `.css` file to a private page (pp.345-346) |

## Anti-patterns
- **Trusting the client's view of the answer**: changing `false` to `true` in a response opened the 2FA settings (pp.321-322).
- **Harsh lockout**: six bad tries every five minutes keeps a user out (p.298).

## Worked Example
A reset token decoded from base64 to hex to the username, so a token for any user could be built (pp.310-312).

## Key Takeaways
1. A folder can ask for a password while a file inside it does not (pp.316-317).
2. Reset codes that overlap make guessing easier (p.344).

## Connects To
- **Ch 8**: logic flaws.

---
name: bugbounty-nginx-misconfig
description: >
  Nginx and Envoy misconfiguration tests for authorized targets. Use for off-by-slash alias traversal, decoded $uri, blocked paths such as /metrics, and path normalization.
---

# Bug bounty: nginx and proxy mistakes

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Test cases

Always send the raw path: `curl -g --path-as-is`.

### 1. Alias without a slash
1. Find a real static file, for example `/static/app.css`.
2. Request `/static../static/app.css`.
3. Request `/staticx/static/app.css` as a control.

Bug if step 2 returns the **same file** and step 3 does not. A 200 alone proves nothing, because many sites return their start page for any path. Compare the content. (Field)

Repeat for each static folder: `/img`, `/js`, `/css`, `/media`, `/assets`. Do not fetch settings or keys.

### 2. Decoded path in a redirect
See `bugbounty-crlf-redirects`.

### 3. Blocked path
Find a path that answers 401 or 403 while a random path answers 404. `/metrics`, `/status`, `/internal`, `/debug` and `/actuator` are common. Then try one form at a time:

`//metrics`, `/./metrics`, `/x/..%2fmetrics`, `/x%2f..%2fmetrics`, `/%6detrics`, `/metrics/`, `/metrics;x`

Bug only if the protected **content** appears. For metrics, look for lines that start with `# HELP` or `# TYPE`. (Field)

### 4. The false 200
A site may answer some requests with a small shell or consent page and status 200. It looks like a bypass. Request the same form with a path that does not exist, several times, and compare the lengths. (Field)

### 5. Path override headers
Send `X-Original-URL: /path-that-does-not-exist` and `X-Rewrite-URL` on `/`. A 404 means that the header is used. Send a junk header as a control. (Field)

### 6. Encoded slashes in Envoy
Older Envoy versions did not treat `%2F` as a slash when matching rules, so `/x%2F..%2Fadmin` could pass a rule for `/admin` (CVE-2021-29492). It matters when the back end decodes the path. Only test a path that you may open, or stop at the first line of proof.

### 7. Slash merging
Compare `/a//b` with `/a/b`. A different result shows that a rule and the back end may disagree. `(general knowledge)`

## Reporting

Name the wrong rule and the fix: a slash at the end of `location`, `$request_uri`, or a rule that also matches the normalized path.

## Citations

- Field = the author's own authorized testing. Targets are not named.
- CVE-2021-29492 = [NVD entry](https://nvd.nist.gov/vuln/detail/CVE-2021-29492)
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-path-traversal`, `bugbounty-crlf-redirects`, `bugbounty-access-control`, `bugbounty-parser-waf`, `bugbounty-test-controls`

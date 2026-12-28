# Chapter 12: Attacking Users: Cross-Site Scripting

## Core Idea
XSS is easy to find but often hard to finish. Work out the exact context, learn what the defence does to the input, then solve delivery (pp.467-534).

## Frameworks Introduced
- **Three varieties**: reflected, stored and DOM-based. Each needs its own search method, because DOM bugs may never appear in a response (pp.523-527 for DOM).
- **Three answers to a length limit** (pp.507-509)
  - How: shorten the payload; span it over several reflected fields; or turn it into a DOM bug by evaluating the URL fragment.
  - Why it works: the filter sees each field alone, while the browser sees the whole page.
- **Beating sanitization**: find which characters change, then test for one-time removal, nested strings, several steps in order, and unescaped backslashes (pp.504-507).

## Key Concepts
- **Superfluous decode**: the app decodes again after its filter ran (p.499).
- **Hybrid file**: one file valid in two formats, such as GIFAR (pp.521-522); that Java case is closed.
- **Out-of-band stored XSS**: mail, logs or feeds bring the payload in (pp.518-520, 527).

## Code Examples
```html
?page_id="><script>/*&seed=*/alert(document.cookie);/*&mode=*/</script>
<script>eval(unescape(location))</script>#%0Aalert(1)
<form enctype="text/plain" ...>
```
- **What it demonstrates**: spanning three fields (p.508), running the whole URL as script (p.509), sending XML or JSON from a form (p.513).

## Anti-patterns
- **"It needs POST, so it is not exploitable"**: a third-party page can post (p.510).
- **"It is before login, so it is harmless"**: script can stay in the page until the victim logs in (pp.509-510).
- **HTML encoding inside event handlers**: the browser decodes it first (pp.506-507, 529-530).

## Worked Example
Client script looks for `message=` and takes everything after it. The server filters only the `message` parameter. Putting the payload in an invented parameter after it, or behind `#`, passes the filter. If the script stops at `&`, use `foomessage=PAYLOAD&message=ok`, because the first match wins (pp.525-527).

## Key Takeaways
1. Use a different marker per field, made from the field name, for stored tests (p.519).
2. Complete multi-step flows, and look at every place the value appears (p.518).
3. For XSS through a cookie, try the same name as a parameter, or a feature that sets the cookie (p.511).
4. For non-HTML requests, first check whether `text/plain` is accepted (p.514).
5. Send raw mail to webmail targets so no client cleans it (pp.519-520).

## Connects To
- **Ch 13**: other attacks on users, and login CSRF for self-only XSS.
- **Ch 9**: repeated parameters.

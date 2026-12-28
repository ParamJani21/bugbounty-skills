# Chapter 4: Client-Side Injection Attacks

## Core Idea
Where the input lands decides the payload. Encoding that is right for one context fails in another (pp.183-230).

## Frameworks Introduced
- **Context first**: HTML, attribute, script or link (pp.185-187).
- **Source to sink with a breakpoint**: put `debugger` in the payload and read the call stack (pp.197-199).
- **CSP review**: look for inline, eval with a public CDN, `data:`, and same-origin uploads (pp.212-217).
- **DOM clobbering**: an element's `id` or `name` replaces a global variable (pp.220-225).
- **Mutation XSS**: the sanitizer and the browser build different trees (pp.225-229).

## Reference Tables
| Encoder in place | Still works when |
|---|---|
| `htmlspecialchars` without `ENT_QUOTES` | the attribute uses single quotes (old PHP default) |
| with `ENT_QUOTES` | input is a whole `href`, or sits in `<svg><script>` |
(pp.188-191)

## Anti-patterns
- **Trusting React to clean a link**: `href` can hold a script address (p.204).
- **Trusting the image type**: a page that copies the request's content type can serve the file as HTML (pp.206-207).

## Worked Example
CSP allowed only the same origin. The profile picture upload accepted any file, so a script was uploaded first and an HTML file that loads it second (pp.215-217).

## Key Takeaways
1. An anchor clobbers best, because it turns into its `href` as text (pp.221-223).
2. `srcdoc` with a `data:` script runs in the page's origin when CSP allows `data:` (pp.214-215).

## Connects To
- **Ch 6**: uploads.
- **Ch 12**: more DOM XSS.

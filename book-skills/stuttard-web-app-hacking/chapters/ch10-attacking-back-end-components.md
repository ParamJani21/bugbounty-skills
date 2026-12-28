# Chapter 10: Attacking Back-End Components

## Core Idea
Data that is safe in the web app can be dangerous in the shell, file system, XML parser, inner HTTP request or mail server behind it (pp.393-440).

## Frameworks Introduced
- **Stay-inside traversal test**: `foo/bar/../file1.txt` shows whether `../` is processed without leaving the folder (p.408).
- **HTTP parameter injection and pollution**: add, or repeat, a parameter in the back-end request (pp.429-431).
- **SOAP injection steps**: closing tag, tag pair, normalised tag, split comment (p.425).

## Key Concepts
- **Server-side HTTP redirection**: the book's name for what is now called SSRF (pp.426-428).
- **Dynamic execution**: `eval` on input (p.398).
- **SMTP injection**: newlines that add headers or a second message (pp.434-437).

## Anti-patterns
- **Guessing the shell from the web server**: the command may run elsewhere (p.399).
- **Breaking all filters at once**: solve traversal and file type separately (p.413).

## Worked Example
A site scrambled file names in download links. The authors uploaded a file whose name held `/etc/passwd` followed by steps back to `/tmp/foo`, then cut the scrambled link just after the first part. The app had encoded the path for them (pp.413-414).

## Key Takeaways
1. A space can be enough: add options to the wrapped tool (p.402).
2. `nslookup` with `>` wrote attacker text into a script file (p.401).
3. Encode `&` as `%26` to reach the inner request; the example adds `clearedfunds=true` (p.429).
4. Pretty URLs from a `RewriteRule` can take extra parameters (p.432).
5. Mail forms are weakly tested; check them for command injection too (p.437).

## Connects To
- **Ch 9**: the same idea for data stores.
- **Ch 12**: proxied content can become XSS.

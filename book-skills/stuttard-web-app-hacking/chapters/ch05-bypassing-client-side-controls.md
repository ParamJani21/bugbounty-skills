# Chapter 5: Bypassing Client-Side Controls

## Core Idea
Anything sent through or checked in the browser can be changed. The finding is what the server then accepts (pp.153-193).

## Frameworks Introduced
- **Four attacks on opaque data** (p.160)
  - When to use: a value is encrypted or scrambled, such as `pricing_token`.
  - How: work out the scheme if you know the plain value; find a function that encodes for you; replay the value from another context; send broken versions to the decoder.

## Key Concepts
- **ViewState**: ASP.NET page state in a hidden field, signed unless `EnableViewStateMac` is off; check page by page (pp.161-163).
- **Disabled element**: shown but not sent, so it appears only in responses (pp.167-169).

## Anti-patterns
- **Several bad fields at once**: the server stops at the first (p.167).
- **Reporting browser validation as a bug**: it is normal unless the server skips it (pp.167, 191).

## Worked Example
A shop's script passes the quantity to an applet, which checks it is 1 to 50 and scrambles it. The authors decompile the applet, remove the check, run it from the command line for 999, and put the result in the intercepted request (pp.182-186). The applet technology is obsolete; the method still fits signing code in scripts and apps.

## Key Takeaways
1. A cookie such as `DiscountAgreed` is only a request from the server.
2. Remove `If-None-Match` to get the full script and edit it (pp.164-165).
3. Never edit serialized data raw; unpack, change, repack (p.172).
4. Try a negative price (p.156).

## Connects To
- **Ch 7**: tokens are opaque data too.
- **Ch 11**: replayed values are a logic flaw.

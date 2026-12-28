# Cheatsheet

| You see | Do next | Chapter |
|---|---|---|
| Quote causes an error, two quotes do not | test SQL injection with an equal expression | 9, 21 |
| `1+1` gives the result of `2` | numeric injection | 9 |
| Delay follows your number | command or SQL injection | 9, 10 |
| Input comes back in a header | newline injection, redirect | 13 |
| Input comes back in the page | find the context, then XSS | 12 |
| Same page with and without a cookie | page needs no session | 20 |
| Token is not renewed at login | session fixation | 13 |
| Old token works after logout | weak session ending | 7 |
| 500 only for very long input | possible native bug; stop and ask | 16 |
| Different content for the IP as Host | map that site again | 18 |
| GET and POST refused | try HEAD | 8, 18 |
| Only a strange test string is blocked | a WAF; move or reshape the input | 18 |
| `<foo>` breaks, `<foo></foo>` works | input lands in XML | 10, 21 |

**Encode in requests**: `&` %26, `=` %3d, `?` %3f, `;` %3b, `#` %23, `%` %25, `+` %2b, space %20 (Ch 21).

**Dated in this book**: ActiveX, Flash, Silverlight, Java applets, IE filters and VBScript, old IIS and Apache overflows, PHP `register_globals` and magic quotes.

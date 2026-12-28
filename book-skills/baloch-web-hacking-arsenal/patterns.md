# Patterns: Web Hacking Arsenal

## Read the source, then the settings
**When to use**: a download or include feature accepts a path (Ch 6).
**How**: read the page itself, find the settings file it names, stop at the first proof.
**Trade-offs**: settings hold secrets. Report them, do not use them.

## Compare two answers
**When to use**: user lists, SSRF ports, blind SQL injection (Ch 3, 7, 9).
**How**: send a known good and a known bad value, then compare text, status and time.
**Trade-offs**: timing is noisy, so repeat it.

## Harmless callback before anything else
**When to use**: Java objects, blind XXE, ViewState (Ch 9, 10).
**How**: use a DNS or HTTP lookup to a host you control.
**Trade-offs**: a lookup alone may come from a scanner or a mail filter.

## One question per payload
**When to use**: a filter blocks you (Ch 13).
**How**: test tag, attribute, word and symbol separately.
**Trade-offs**: more requests, but you learn the rule.

## Break the order
**When to use**: payments and other steps (Ch 8).
**How**: cancel, then send the approve step with the same ID.
**Trade-offs**: may move real money. Use your own accounts and small amounts.

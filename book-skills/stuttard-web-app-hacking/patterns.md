# Patterns

## Benign control
**When to use**: any sign of a bug.
**How**: send harmless input to the same place; retest in a fresh session (Ch 21).
**Trade-offs**: a few more requests, far fewer false findings.

## Two accounts, one site map
**When to use**: access control.
**How**: map as the strong user, replay as the weak one, step by step (Ch 8, 21).
**Trade-offs**: public pages look like hits, so compare content.

## Stay inside, then step out
**When to use**: a file parameter.
**How**: `foo/bar/../file` first, then filters one at a time, then files outside (Ch 10).
**Trade-offs**: slow, but it shows which filter stops you.

## Split the filter from the bug
**When to use**: a payload is blocked.
**How**: find the exact character or word that is stopped; look at the order of strip, decode and cut (Ch 11, 12).
**Trade-offs**: needs many small requests.

## Swap encrypted values
**When to use**: opaque values in several parameters.
**How**: put one in the place of another and look for a plain or decrypted reply (Ch 5, 11, 15).
**Trade-offs**: only works when the key is shared.

## Break the sequence
**When to use**: multi-step functions.
**How**: skip, repeat, reorder, remove a parameter, or send a parameter at the wrong stage (Ch 11, 21).
**Trade-offs**: must be finished to the end to see the effect.

## Upload, then rename
**When to use**: WebDAV with write access.
**How**: PUT text, then MOVE to another name (Ch 18).
**Trade-offs**: changes the server; needs permission.

## One item at a time for timing
**When to use**: time may reveal validity.
**How**: a known valid list and an invalid list, single thread (Ch 15).
**Trade-offs**: slow and sensitive to noise.

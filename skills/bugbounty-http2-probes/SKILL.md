---
name: bugbounty-http2-probes
description: >
  Safe HTTP/2 downgrade smuggling probes for authorized targets. Use for H2.TE, H2.CL and header line breaks over HTTP/2, with a small script and rules for reading the result.
---

# Bug bounty: HTTP/2 downgrade probes

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Before you start

Check that the rules allow request smuggling tests. These probes are single requests with a missing end, so a weak back end waits. They carry no second request. They still open a real connection, so send few and stop at the first clear sign. Theory and confirmation are in `bugbounty-request-smuggling`.

## Script

```bash
python3 -I scripts/h2probe.py HOST [HOST ...]          # test hosts
python3 -I scripts/h2probe.py --insecure localhost:8443 # local lab with its own certificate
```

It writes the HTTP/2 frames itself, because normal clients refuse to send these headers. (Field)

## Test cases

| Probe | What is sent | Suspicious |
|---|---|---|
| control | Correct length | Must answer normally, or skip the host |
| H2.TE | `transfer-encoding: chunked`, last chunk missing | `WAIT` |
| H2.CL | `content-length` larger than the body | `WAIT` |
| TE-CRLF | Line break in a value that adds `transfer-encoding` | `WAIT` |
| CRLF | Line break in a value, harmless header | Accepted like the control: a lead only |
| LF | Line feed only | Accepted like the control: a lead only |

## Read the result

- `closed`, `reset` or `400` at once: the front end refuses it. Safe. (Field)
- `WAIT` on one probe while the control is fast: repeat three times. If it stays, it is a lead, not a proof.
- `no h2`: the host uses HTTP/1.1 only. Use the older tests. (Field)
- `SSLError`: **not tested**. Do not count it as safe. (Field)
- H2.TE answered like the control: the header may simply be dropped.

## Next step

Stop and ask the program before a test that leaves bytes behind. It can hit another visitor's request.

## Citations

- Field = the author's own authorized testing. Targets are not named.
Lines marked `Note:` or `(general knowledge)` do not come from a source or from that testing. Verify them.

## Related skills

`bugbounty-request-smuggling`, `bugbounty-parser-waf`, `bugbounty-test-controls`

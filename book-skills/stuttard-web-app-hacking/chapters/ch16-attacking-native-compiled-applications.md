# Chapter 16: Attacking Native Compiled Applications

## Core Idea
Devices, legacy parts and native libraries behind a web app can still have memory bugs. Testing for them can crash the target, so get agreement first (pp.669-682).

## Frameworks Introduced
- **Three classes**: buffer overflows, integer vulnerabilities, and format string bugs (p.670).

## Reference Tables
| Class | Test values |
|---|---|
| Overflow | lengths just above common sizes: 1100, 4200, 33000 |
| Integer | 127/128, 255/256, 32767/32768, 65535/65536, 2147483647/2147483648, 4294967295/0 |
| Format string | many `%n`, many `%s`; `%1!n!%2!n!` for `FormatMessage`; send `%` as `%25` |
(pp.675, 678-680)

## Anti-patterns
- **Failing a character check**: extend a normal value with its own characters (p.676).
- **Ignoring a crash that comes later**: heap damage may show after other requests (p.675).

## Worked Example
A device page echoed posted fields into a form. With 4,096 bytes or more, the reply also held the fields of the previous request, including another user's password. The copy was length-checked but lost its ending null byte (pp.673-674).

## Key Takeaways
1. Likely places: names with `dll` or `exe`, devices, logging parts (p.669).
2. Signs: status 500 only for long input, cut responses, closed connection (p.675).
3. Send little-endian and big-endian forms in binary fields (p.679).

## Connects To
- **Ch 5**: binary data passed through the client.
- **Ch 18**: server memory bugs.

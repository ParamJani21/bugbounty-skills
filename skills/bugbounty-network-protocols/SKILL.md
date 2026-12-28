---
name: bugbounty-network-protocols
description: >
  Testing apps that do not use normal web traffic, on authorized targets. Use for thick clients, custom TCP or UDP protocols, capture, proxying, decoding, and replay.
---

# Bug bounty: custom network protocols

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

For a thick client, mobile app or device that talks something other than plain HTTP.

## Before you start

- **Scope** `(general knowledge)`: custom ports and backend hosts often belong to a third party. Confirm that the host, not just the app, is in scope.
- **Keep interception on your own network.** Redirect only devices and accounts you own, and bind test proxies to loopback unless a second device needs them. (Network Protocols p.45-46)
- **Order of work.** Watch passively to learn hosts and ports, then switch to an active proxy, which lets you change traffic and turn features off. (Network Protocols p.43-44, 46)

## Passive capture

- **Wireshark or tshark.** Limit the capture to the target host or port, then use Statistics > Conversations to list sessions and Follow Stream to read one. (Network Protocols p.106, 108-109)
- **One process only, no packet sniffer.** On Linux, trace the socket calls. (Network Protocols p.39)
  `strace -f -s 4096 -e trace=network,read,write ./client`
  Note: `-f` (follow threads) and `-s` (do not truncate) are additions; without them most real clients show little.
- **Windows.** Process Monitor shows connections and the call stack that made them, but not the data. (Network Protocols p.42-43)
- **Phones.** See `bugbounty-android`.

## Getting traffic into a proxy

Pick the first that works:

1. **SOCKS**, the easiest choice when available. It covers every TCP connection and keeps the original destination. (Network Protocols p.52, 59) Look in the app's settings, then the system proxy. For Java, pass `-DsocksProxyHost=127.0.0.1 -DsocksProxyPort=1080`. Wrappers such as Proxifier add support to apps with none. (Network Protocols p.50-51)
2. **Port forward plus name redirection.** Point the hostname at your proxy using the hosts file or your own DNS server, and forward each port. You need one listener per port, and it suits UDP. (Network Protocols p.46-47, 58)
3. **Gateway plus DNAT**, for hard-coded addresses and locked devices. Make your machine the device's router, enable forwarding, then rewrite the destination. (Network Protocols p.89-94)
   ```
   sysctl net.ipv4.conf.all.forwarding=1
   iptables -t nat -A PREROUTING -p tcp -d ORIG_IP --dport 1234 -j DNAT --to-destination PROXY_IP:8888
   iptables -t nat -A POSTROUTING -o OUT_IF -j MASQUERADE
   ```
   Seeing only one direction usually means a missing return route; the masquerade rule fixes it. (Network Protocols p.91-93)
4. **DHCP or ARP redirection**, when you cannot configure the device. Both are unauthenticated, so your machine can present itself as the gateway. (Network Protocols p.95, 98-99) Do this only on an isolated lab network. A spare access point is simpler `(general knowledge)`.

- **Brokered protocols.** RPC systems may contact a directory service first, then a second port chosen at run time. Use every feature while capturing. (Network Protocols p.46)
- **Tools.** Note: instead of the book's Canape Core, use mitmproxy's reverse mode (`mitmproxy --mode reverse:tcp://HOST:PORT`), `socat`, or a short Python proxy.

## Recognising structures

| Sign in the bytes | Likely meaning |
|---|---|
| Same bytes at the start of every session | Magic value or version (Network Protocols p.113) |
| Small integer that matches the bytes that follow | Length prefix (Network Protocols p.72, 113-114) |
| One low number that changes with the action | Tag or command; with a length, this is tag-length-value (Network Protocols p.74-75, 118-119) |
| Number that changes with every byte of content | Checksum (Network Protocols p.117-118) |
| Bytes with the top bit set, ended by one without | Variable-length integer (Network Protocols p.62-63) |
| Text ended by zero, a quote or a line break | Terminated or delimited data (Network Protocols p.70-71, 80) |
| Channel number plus chunks of several streams | Multiplexing; split the channels first (Network Protocols p.75-76) |
| `30 82` and nested lengths | ASN.1 DER, typically certificates; try `openssl asn1parse` (Network Protocols p.78; the byte hint is general knowledge) |
| Small tag bytes such as `0a`, `12`, `1a` | Protocol Buffers; try `protoc --decode_raw < msg.bin` `(general knowledge)` |
| Even randomness, lengths in multiples of 8 or 16 | Block encryption; see `bugbounty-crypto-tls` |

Network order is big-endian, but custom protocols often send the CPU's own order, so try both. (Network Protocols p.65)

## Working out an unknown protocol

1. **Generate varied traffic.** Use every command, from two accounts and over several sessions, and note what you did and when. (Network Protocols p.106-107, 119)
2. **Study one direction at a time** as a hex dump. Packet breaks hint at separate writes, but TCP does not preserve message boundaries. (Network Protocols p.111-113)
3. **Guess the framing, then test it in code.** Export the raw stream and write a parser that stops on any short read. If it consumes the whole file cleanly, the framing is probably right. (Network Protocols p.114-116)
4. **Check whether a length counts itself** or the header. (Network Protocols p.114)
5. **Identify checksums by small changes.** Send `A`, then `B`, then `C`. A plain sum rises by one each time. (Network Protocols p.117-118)
6. **Build a command table:** number, direction, meaning, fields. (Network Protocols p.119) Gaps in the numbers are worth probing for hidden or admin commands `(general knowledge)`.
7. **Move the parser into Wireshark.** A small Lua dissector makes fields filterable, for example `chat.command == 3`. UDP is easier because each packet is normally complete. (Network Protocols p.120-127) Load it with `wireshark -X lua_script:proto.lua`. (Network Protocols p.122)

Parser skeleton:

```python
import struct, sys
f = open(sys.argv[1], "rb")
def need(n):
    b = f.read(n)
    if len(b) != n: raise SystemExit(f"short read at {f.tell()}")
    return b
while f.peek(1):
    size, tag = struct.unpack("!IB", need(5))   # adjust order and header
    print(tag, size, need(size).hex())
```

## Removing obstacles

- **Negotiated features.** Encryption or compression that is optional is announced in the first messages. Compare a session with it on and one with it off, then have the proxy clear that flag so both sides fall back. (Network Protocols p.133-134) If the server accepts the downgrade, an attacker on the path could do the same; that is a finding of its own when nothing authenticates the negotiation `(general knowledge)`.
- **TLS around a custom protocol.** Terminate TLS in the proxy, then parse: the TLS layer must come before the parser. The client must trust your CA, and the certificate name must match the host the client expects. (Network Protocols p.234-235, 240-241) Some clients also check the TLS version. (Network Protocols p.236) Remove the test CA afterwards. (Network Protocols p.239)
- **No proxy possible** `(general knowledge)`: hook the plaintext side with Frida (`SSL_read`, `SSL_write`), or set `SSLKEYLOGFILE` where the TLS library supports it.
- **Let the proxy fix lengths and checksums.** Strip them on read and recompute on write, so that you edit only content. (Network Protocols p.131-133)

## Reversing the application

Reverse only what the wire cannot tell you: encryption, compression, checksums and hidden commands. (Network Protocols p.136)

- **Start at the network calls.** Find imports of `send`, `recv` and crypto libraries, follow cross-references back, and set breakpoints there and on key setup. (Network Protocols p.158-159, 166)
- **Strings and symbols.** Debug messages can name functions and source files; version strings reveal static libraries such as zlib. Check whether symbols were left in. (Network Protocols p.156-160)
- **Known constants** reveal algorithms, such as `0x67452301` in both MD5 and SHA-1. (Network Protocols p.160-161) Note: use capa or FindCrypt, not the book's PEiD.
- **.NET and Java first.** Bytecode keeps class and method names and decompiles well. Search for `System.Net`, `System.Security.Cryptography`, `java.net` and `javax.crypto`, then trace callers. (Network Protocols p.166-172) Note: ILSpy is still current; for Java use jadx, CFR or Vineflower rather than JD-GUI.
- **Obfuscated code.** Platform API calls cannot be renamed, so search for sockets. Load the app in a small harness and call its own string decryption routine. (Network Protocols p.173-174)

## Reimplementing a client

1. **Replay.** Export one direction and send it back. (Network Protocols p.215-216)
   ```
   tshark -r cap.pcap -T fields -e data 'tcp.srcport==CLIENT_PORT' | xxd -r -p > out.bin
   nc HOST PORT < out.bin > in.bin
   ```
   For UDP, send packet by packet from a script, because boundaries matter. (Network Protocols p.216-217) If the data field is empty, a dissector claimed the traffic: disable it. (Network Protocols p.215, 217)
2. **Edit and replay.** Change a username or ID, and its length prefix. (Network Protocols p.220)
3. **Reuse the vendor's code.** Call internal .NET methods by reflection, Java package-private classes from a bridge class in the same package, and native libraries through Python `ctypes`. (Network Protocols p.222-233)
4. **Fake server.** Answer a real client with captured or altered replies. (Network Protocols p.220-222)

## Security checks

Measure the design against four needs: confidentiality, integrity, server authentication and client authentication. (Network Protocols p.175) Then test, using two of your own accounts:

- **Authorization per command.** Send privileged commands from a low-privilege or unauthenticated session, and swap object or user IDs. The server may trust fields that only the official client sets. (class from Network Protocols p.243-244; tests are general knowledge)
- **State order** `(general knowledge)`: skip login, repeat it, or send later-stage commands first.
- **Hard-coded or debug logins** in the client or server binary. (Network Protocols p.252-253)
- **User enumeration** from different login errors. (Network Protocols p.253-254)
- **Resource names.** Try traversal in every file or path field, with both slash types. (Network Protocols p.254-257)
- **Injection.** Fields reach shells and SQL here as in web apps. (Network Protocols p.263-265) See `bugbounty-rce` and `bugbounty-sql-injection`.
- **Encoding conversion.** A filter checks Unicode text, then a best-fit conversion to ASCII turns a look-alike into a real quote. (Network Protocols p.265-266)
- **Message integrity.** A checksum or CRC stops accidents, not attackers. (Network Protocols p.197) See `bugbounty-crypto-tls` for keys, MACs and certificates.
- **Resource use.** Client-supplied sizes, decompressed lengths and hash iteration counts with no limit are denial-of-service risks. (Network Protocols p.251, 258, 261-262) Establish these by reading code or on a local copy; never load a live service.

## Fuzzing

Only against a client or server you run yourself.

- **Mutate captured messages.** Flipping one bit at a time keeps the effect local. (Network Protocols p.268-269)
- **Repair the message afterwards.** Recompute lengths and checksums, or everything dies in the first check. (Network Protocols p.269)
- **Generate from your command table** to reach rare fields that never appear in captures, with edge values for lengths. (Network Protocols p.269)
- For crash handling and root causes, see `bugbounty-binary`.

## Proving impact

`(general knowledge)`

- Give a small standalone script, the decoded message before and after the change, and the server's reply.
- Show the effect between two accounts you own.
- State the attacker's position: any internet user, a logged-in user, or someone on the network path.

## False positives

`(general knowledge)`

- The client shows a changed value but the server never accepted it. Check from the second account.
- Readable traffic inside your own TLS interception.

## Chains

`(general knowledge)`

- Hard-coded key or credential + custom protocol = access as any client.
- Malicious server reply + client parser bug = client compromise, if an attacker can become the server.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Network Protocols = Attacking Network Protocols (James Forshaw)

## Related skills

`bugbounty-source-review`, `bugbounty-binary`, `bugbounty-crypto-tls`, `bugbounty-supply-chain`

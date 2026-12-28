---
name: bugbounty-crypto-tls
description: >
  Weak TLS and cryptography on authorized targets. Use for TLS configuration, client certificate checks, padding oracles, weak encryption, signatures, and predictable randomness.
---

# Bug bounty: TLS and cryptography

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Where the bounty is

`(general knowledge)` Follow the program's own exclusions first. Typical outcomes:

| Finding | Usual result |
|---|---|
| Weak cipher or old TLS scanner output, missing HSTS, MD5 seen with no attack | Rejected or informational |
| Login or token really sent over HTTP | Often accepted; depends on the attacker position |
| App accepts any certificate | Often accepted, especially on mobile |
| Padding oracle on a token, with one of your own values decrypted | Accepted |
| Forged or predicted token that gives access | Accepted, often high |

Spend time on data the application encrypts itself: tokens, cookies and links.

## TLS configuration

- **Scan once.** `testssl.sh HOST` or `sslscan HOST`, or check by hand with `openssl s_client`. (WSTG p.343)
- **What counts as weak.** SSLv2, SSLv3, TLS 1.0, and export, NULL, anonymous and RC4 suites; TLS compression; small DH keys. (WSTG p.341) Certificates need an RSA key of at least 2048 bits and a SHA-256 or better signature. (WSTG p.342)
- **Be honest about severity.** Most named attacks need an active position on the network and large resources, and are not considered practical. (WSTG p.341)

Note: the 398-day certificate limit (WSTG p.342) is outdated; public certificates issued from March 2026 are limited to 200 days. Network Protocols checks names on the CN field (p.208); clients now use the SAN.

## Certificate checks in clients

A client must verify every signature and date in the chain, a trusted root, the CA flag, key usage and revocation, and match the name. (Network Protocols p.204, 208-209)

Test with your own proxy, one fault at a time `(general knowledge)`:

1. Self-signed certificate, with your CA not installed.
2. A valid public certificate for a different domain you own.

If the app accepts 1 or 2 and sends data, anyone on the network path can read it. Missing pinning alone is different: it is an optional extra. (Network Protocols p.212)

## Unencrypted channels

- **Look for credentials, session IDs and personal data over HTTP:** Basic auth, forms with an `http://` action, and session cookies without `Secure`. (WSTG p.347-349)

## Padding oracle

The server decrypts a value you control in CBC mode and reveals whether the padding was valid. That is enough to decrypt it, and sometimes to encrypt your own, without the key. (WSTG p.344; Network Protocols p.187-190)

**Candidates.** Random-looking cookies, tokens and URL parameters whose decoded length is always a multiple of 8 or 16. (WSTG p.344-345)

**Test.** (WSTG p.345)

1. Send the original value and record the response.
2. Flip the last bit of the second-to-last block. This breaks the padding of the final block.
3. Flip the last bit of the block before that. The padding stays valid but the content is garbled.
4. Compare status, body, length and time. Three distinct behaviours (good, bad content, bad padding) strongly suggest an oracle. A padding exception is direct evidence.

- **Short values.** If the IV is not sent, prepend a block and vary its last byte through all 256 values. (WSTG p.345)
- **Confirm** with PadBuster or python-paddingoracle. (WSTG p.346) Each byte can take up to 256 requests, so limit the rate and decrypt one block of your own token `(general knowledge)`.
- **Safe design.** The ciphertext is authenticated first (HMAC or GCM), and all failures look the same. (WSTG p.345)

### Let the app decrypt it for you

Several parameters may be encrypted with the same key. Put the value of one into another and read the reply: an error or page may show it in plain text. In one case a swap showed an internal address and a folder path, which then made a file upload attack possible. (WAHH2 p.656-657)

## Weak encryption

- **ECB.** Equal plaintext blocks give equal ciphertext blocks, and blocks can be moved around. (Network Protocols p.183-184) Submit long repeated characters and look for repeated blocks `(general knowledge)`.
- **CBC bit flipping.** Changing a bit in one block changes the same bit in the next, while garbling the block you edited. (WSTG p.344) Without an integrity check this may alter a role or ID.
- **Fixed IV.** The same message always encrypts identically. (Network Protocols p.185-186) Nonce reuse in GCM or CTR is far worse `(general knowledge)`.
- **XOR "encryption".** Known plaintext reveals the key; a single-byte key has only 256 options. (Network Protocols p.177-178)
- **In source code.** Search for the lines below, then check whether keys are hard-coded and IVs random. (WSTG p.350-351, adapted)

```
grep -rnE 'DES|RC4|MD5|SHA-?1|/ECB/|IvParameterSpec|SecretKeySpec|createCipher\(|Math\.random|java\.util\.Random' src/
```

Note: in Java, `RSA/ECB/OAEP...` is normal; the "ECB" there has no effect. WSTG's 10,000 PBKDF2 iterations (p.350) is far below current OWASP advice (600,000 for HMAC-SHA256).

## Integrity and signatures

- **Encryption is not integrity.** An encrypted message can still be modified. (Network Protocols p.196)
- **CRC or plain hash as a "signature".** Anyone can recompute it. (Network Protocols p.197; the plain hash case is general knowledge)
- **Hash of key + message.** With MD5 or SHA-1, and also SHA-256 `(general knowledge)`, data can be appended and the hash extended without the key. HMAC prevents this. (Network Protocols p.198-202) Look for signed URLs or API parameters with a `sig` field, and test with `hash_extender` or `hashpump` `(general knowledge)`.
- **Check that it is checked** `(general knowledge)`: remove the signature, empty it, or change one byte. For JWT, see `bugbounty-jwt-sessions`.

## Randomness

- **Weak generators.** `java.util.Random` (WSTG p.350) and C `rand()` (Network Protocols p.179) are unsuitable for secrets; so is `Math.random()` `(general knowledge)`.
- **Test** `(general knowledge)`: request a series of reset tokens or invite codes for your own accounts, a few at the same second. Look for counters, timestamps and version 1 UUIDs. Predict the next one for a second account you own.

## Proving impact

`(general knowledge)` Show what was read or forged, using only your accounts, and the attacker's position.

## False positives

- An internal application's certificate that only your machine distrusts, or a warning because you connected by IP address. (WSTG p.342)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- WSTG = OWASP Web Security Testing Guide 4.2 (CC BY-SA)
- Network Protocols = Attacking Network Protocols (James Forshaw)
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-source-review`, `bugbounty-binary`, `bugbounty-network-protocols`, `bugbounty-supply-chain`

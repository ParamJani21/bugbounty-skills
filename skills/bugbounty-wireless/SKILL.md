---
name: bugbounty-wireless
description: >
  Wireless and embedded device testing on equipment you own or are authorized to test. Use for Bluetooth, radio input parsing, and Wi-Fi client isolation.
---

# Bug bounty: Bluetooth and Wi-Fi

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

For images and binaries see `bugbounty-iot-firmware`; for message formats see `bugbounty-network-protocols`.

## Rules for radio testing

`(general knowledge)`

- Radio does not stop at your wall. Use equipment you own, in a shielded box or at low power, away from others.
- Do not jam, and do not disconnect or capture other people's devices. Jamming is illegal in most countries.
- Never test a vehicle on a road, or any function that affects braking, steering, access or starting outside a controlled setup. Use a bench.
- Check that the program covers hardware, and which models count.

## Finding the attack surface

- **Map each component by what it listens to and what it can do.** The researchers listed one controller's features (phone key, NFC, tire sensors) beside its links (Bluetooth LE, ultra-wideband, the vehicle bus). (Tesla TPMS p.5)
- **Prefer a small input with a powerful owner.** Tire sensors looked minor, but the same controller managed access to the car. (Tesla TPMS p.5, 43)
- **Shared parsers.** One message definition served both the sensors and the phone app, so public work on the app also helped with the sensors. (Tesla TPMS p.8)
- **Standalone controllers may be softer.** The team found this target easier than the sandboxed main computer. (Tesla TPMS p.42)
- **Code for products not yet sold.** The bug was in handling for a sensor type not in production. (Tesla TPMS p.20)

## From radio input to bug

1. **Draw the conversation.** Separate normal messages from those used only while pairing or adopting a device. (Tesla TPMS p.13)
2. **Recover the message format** from the companion app and firmware, not only from the air. (Tesla TPMS p.8, 19)
3. **Read the rare states.** Enrollment, certificate exchange, updates and recovery parse complex data and see little traffic. (Tesla TPMS p.20-21 for this case; the rest is general knowledge)
4. **Inspect anything sent in parts.** The receiver rebuilt a certificate from an offset, a total size and a data chunk. The check added offset and size, and the sum could wrap, so a write could land before the buffer. (Tesla TPMS p.21-22) See the pattern in `bugbounty-binary`.
5. **Ask what puts the device into that state.** At first the bug needed a service action. The team then found an automatic feature that reached it without user action, which raised the severity. (Tesla TPMS p.27-28)
6. **Ask what proves identity.** Here the only check on a sensor was its address, which can be imitated. (Tesla TPMS p.29)

Questions to ask of Bluetooth LE devices you own `(general knowledge)`:

- Which characteristics can be read or written without pairing? List them with nRF Connect or `bluetoothctl`.
- Is pairing "Just Works", and can the device be put in pairing mode remotely?
- Does replaying a captured command from your own phone work again?

## Nearby file transfer (AirDrop, Quick Share)

These services can be reached by anyone in radio range with no pairing, and they parse complex data in privileged processes (Protocol Prying p.1). Test only your own devices.

- Map the handshake, then send later-stage messages before it finishes. Samsung Quick Share processed some frames right after `ConnectionRequest`, without waiting for the key exchange. (Protocol Prying pp.8-9)
- After the handshake, send each message type without the encryption wrapper. Three of seven types were accepted that way. (Protocol Prying pp.2, 9)
- AirDrop: request an unknown HTTP path, and send deeply nested XML plists. Both crashed the daemon. (Protocol Prying pp.2, 7)
- Note: a crash alone is usually rated low. Show what an unauthenticated peer can actually change or read.

## Wi-Fi: queues and client isolation

**Power-save queues.** An access point holds frames for a sleeping client. The bit that announces sleep is not authenticated, so someone in range can falsely mark a client as asleep. (Framing Frames p.3, 8) Frames wait in plaintext in the kernel queue. (Framing Frames p.4)

- **Leak.** If the client's key is removed while frames wait, some systems send them in plaintext, under the shared group key, or under an all-zero key. (Framing Frames p.5-7) Linux 5.6 and later drops such frames in the software path, but hardware races were seen on 5.8. (Framing Frames p.7)
- **Disruption.** Holding back handshake messages can disconnect clients, even with WPA3. (Framing Frames p.8-10) This is denial of service: assess by version and code, not on a live network `(general knowledge)`.
- **Root cause.** The standard does not say what happens to queued frames when the key changes. The queue should be sent or purged before the key is deleted. (Framing Frames p.5, 7)

**Client isolation.** Hotspots and enterprise networks block client-to-client traffic because users do not trust each other. (Framing Frames p.10) The access point picks the encryption key by MAC address, but the login identity is not tied to that address. An insider with valid credentials who takes over a victim's address may receive replies meant for the victim. (Framing Frames p.10-11)

- All tested access points were affected by the basic form, under WPA2 and WPA3. (Framing Frames p.11)
- It affects traffic toward the client. TLS still protects content, but destination addresses leak. (Framing Frames p.11)
- Fixes: delay reconnection of a recently used address unless the user proves to be the same one, by cached key or login identity, across all access points. (Framing Frames p.12-13)

**General lesson.** Look for state that outlives the identity it belongs to: queues, caches and sessions that are kept when a key, user or address changes.

## Testing Wi-Fi equipment you own

- **Lab** `(general knowledge)`: one access point and two of your own clients.
- **Isolation basics** `(general knowledge)`: with isolation on, try to reach client B from client A directly, by broadcast and through the gateway.
- **Security context tests.** The Framing Frames authors keep a public repository (Framing Frames p.3), and the MacStealer tool from one of them checks an access point using two sets of your own credentials `(general knowledge)`.
- **Code review.** In open drivers, follow key deletion and ask whether the queue is purged first. Where hardware encrypts, confirm by capturing your own traffic. (approach from Framing Frames p.6-7)

## Proving impact

- State the required position: radio range, valid network credentials, physical access, or a user action. The Wi-Fi paper separates insider and outsider attacks. (Framing Frames p.14)
- Show one harmless effect. The team's proof was a recognizable message on the vehicle bus, not control of a function. (Tesla TPMS p.41)

## False positives

- **Wrong revision.** The first firmware analysed was for different hardware, and the bug was absent from other images. (Tesla TPMS p.16) Confirm on the exact hardware.
- Isolation that is simply switched off `(general knowledge)`.

## Disclosure

- **Ask the vendor early** which hardware and version are valid. The team did, and got help. (Tesla TPMS p.16)
- **Several vendors.** A flaw in a standard needs coordinated disclosure to each one. The Wi-Fi authors published code only after that process. (Framing Frames p.3, 14)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Tesla TPMS = Tesla TPMS slides (Hexacon 2024)
- Framing Frames (USENIX 2023)
- Protocol Prying = Protocol Prying: AirDrop and Quick Share vulnerability research (Ale Ebrahim and Tippenhauer, 2026)

## Related skills

`bugbounty-android`, `bugbounty-android-dynamic`, `bugbounty-iot-firmware`

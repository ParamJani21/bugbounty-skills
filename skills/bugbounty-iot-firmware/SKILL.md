---
name: bugbounty-iot-firmware
description: >
  Router and IoT firmware testing for authorized targets. Use for getting, unpacking, emulating and reversing firmware, and checking update validation.
---

# Bug bounty: router and IoT firmware

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

Worked example: an emulated modem. The steps suit any embedded Linux device.

## Before you start

- Confirm that the program covers the device, its firmware and its cloud side. Test only hardware you own `(general knowledge)`.
- Do active testing on a lab unit or a representative copy, not a system in operation. (Spacecraft p.64, 277)
- Do not probe the vendor's live update or management servers unless they are in scope `(general knowledge)`.

## Getting the firmware

1. **Vendor download.** Support portals may publish update packages that unpack with ordinary tools. (Spacecraft p.258)
2. **Your own device's update traffic.** Proxy an update check and note the image URL `(general knowledge)`.
3. **Debug access.** A UART boot console may give a shell or bootloader that can copy the flash `(general knowledge)`.
4. **Reading the flash chip.** Often the only reliable route for devices locked by a provider. Clip onto the chip, or desolder it and use a socket. (Spacecraft p.258)
   - Find the SPI flash by its package (often SOIC-8 or SOIC-16), maker's marking and capacity code. Pin 1 has a dot or notch. (Spacecraft p.260)
   - Match pin 1 on the clip and chip, then wire the clip to a programmer such as the CH341A. (Spacecraft p.259, 261)
   - Read it: `flashrom -p ch341a_spi -r dump1.bin`. The tool should name the chip and report the right capacity. (Spacecraft p.261-262)
   - Read twice and compare hashes to catch a loose clip. Disconnect device power, and check the chip's voltage, since some CH341A boards put 5 V on the data lines `(general knowledge)`.

5. **Another component's filesystem.** In products with several controllers, the main computer often stores and distributes images for the small ones. One vehicle's infotainment filesystem held unencrypted firmware for many revisions of its access controller. (Tesla TPMS p.7, 17)

**Match the image to your hardware first.** The researchers picked the highest-numbered image, found a bug absent from the others, and only then learned that the number was a hardware revision; getting the right unit working took half their research time. Read the metadata that maps hardware IDs to files. (Tesla TPMS p.16-17)

## Identifying and unpacking

- **Know the layout.** A raw image usually holds a bootloader, its environment, a kernel, one or more root filesystems and perhaps configuration data, back to back, with no partition table; offsets are fixed in the bootloader or device tree. (Spacecraft p.265)
- **Scan for signatures:** `binwalk image.bin` lists known components and their offsets. (Spacecraft p.265)
- **Extract** in a disposable VM: `binwalk -e image.bin`, then look for a tree with `bin`, `etc` and `usr`. (Spacecraft p.265-267)
- **Manual route** when extraction fails: carve at the reported offset with `dd`, then use `unsquashfs` for SquashFS. (Spacecraft p.265)
  `dd if=image.bin of=root.sqfs iflag=skip_bytes skip=OFFSET bs=1M`
- **Nothing recognized?** Uniformly high entropy (`binwalk -E`) suggests encryption; an older release may contain the decryption routine `(general knowledge)`.

## Inspecting the filesystem

- **Boot sequence first.** Read `/etc/inittab`, then the scripts in `/etc/init.d/`. (Spacecraft p.267-268)
- **Pick by name and purpose.** In the example, the init script `fw_update_agent` pointed to the binary worth reversing. (Spacecraft p.268-269) Prefer update daemons and management services, such as TR-069/CWMP clients. (Spacecraft p.262)
- **Separate stock from custom.** Compare with the upstream distribution; vendor-added code deserves the time `(general knowledge)`.
- **Hard-coded passwords and excess privilege** are common weaknesses, as are debug shells left reachable. (Spacecraft p.57) Check `/etc/passwd`, `/etc/shadow`, startup scripts and web files for credentials and for services running as root `(general knowledge)`.
- **Starter searches** `(general knowledge)`:

```
grep -rnIiE 'passw|secret|api_?key|token|BEGIN .*PRIVATE KEY' etc www usr
grep -rlE 'system|popen|wget|curl|telnetd' bin sbin usr www
find . -name '*.pem' -o -name '*.key' -o -name '*.cgi' -o -name '*.lua'
```

- **Known components.** Compare web server, SSH, BusyBox and TLS library versions with CVEs, and confirm reachability. Review CGI, PHP and Lua handlers as in `bugbounty-source-review` `(general knowledge)`.

## Emulating

Emulation lets you probe services safely and repeatedly without the hardware. (Spacecraft p.262-263)

- **Full system.** The example boots a raw x86-64 disk image with `qemu-system-x86_64`, a console in the terminal, and one guest port forwarded to the host. (Spacecraft p.264)
  Note: the book forwards on `0.0.0.0`, which exposes a vulnerable service to your network. Use `hostfwd=tcp:127.0.0.1:9000-:9000`.
- **Single binary** `(general knowledge)`: most devices are ARM or MIPS. Copy the matching static QEMU user emulator into the root filesystem and run the program inside a VM: `chroot . ./qemu-mipsel-static /usr/sbin/httpd`.
- **First contact.** Connect to the open port, send something simple such as `help`, and record the exact error. It is a search string for the binary. (Spacecraft p.265, 271)

## Triage of a binary

1. `file BIN`: architecture, endianness, static or dynamic linking, stripped or not. (Spacecraft p.269)
2. `readelf -h BIN` for the header, `-l` for segments, `-s` for symbols. (Spacecraft p.270)
3. `strings BIN`: command words, error messages, paths and format strings. (Spacecraft p.271)
4. A download command and `chmod +x` with no mention of a signature is a strong lead `(general knowledge)`; the example binary showed both. (Spacecraft p.271)

## Reversing a service

- **Start with questions.** How are clients authenticated? What does each command do? Where is state read and written? (Spacecraft p.271)
- **Jump in through a string.** In Ghidra, find the command word in Defined Strings, follow the reference to its handler, and read the decompiled code. (Spacecraft p.271-273)
- **Anchor on input and output.** `recv` marks where attacker data enters and `send` shows each outcome. (Spacecraft p.274)
- **Rename the input buffer** so that every later use stands out. (Spacecraft p.274)
- **Use comparisons as a grammar.** Command words, compared lengths and offsets show the message format and expected parameters. (Spacecraft p.275)
- **Follow the input to its sinks.** In the example, a URL from the network goes into a `wget` string passed to `system`. (Spacecraft p.275) A quote in that URL may also give command injection, a second bug `(general knowledge)`.
- **Write the protocol down:** port, framing, command, parameter, action, response. (Spacecraft p.276)
- **Microcontroller firmware (no Linux, no symbols).** Identify the chip, then use its vendor SDK and the public source of the RTOS and bundled libraries to recognize known code and drivers. Check early whether your disassembler and emulator support the CPU mode; QEMU did not in this case. (Tesla TPMS p.6-7)
- **Protobuf in firmware.** nanopb keeps message descriptors in the binary, and a decompiler plugin can rebuild the `.proto`, including maximum field sizes. The companion app may hold the same definitions with real names. (Tesla TPMS p.8, 19)
- **Unknown protocol without a binary.** Capture traffic, repeat one action several times to see what changes, and work out delimiters and field boundaries before fuzzing. (Spacecraft p.61) Fuzz only your lab unit `(general knowledge)`.

## Update validation

Does the device prove who made an image, and that it is unchanged, before using it?

| Check | Weak sign |
|---|---|
| Is there a cryptographic signature check? | File is fetched, made executable and run with none (Spacecraft p.275-277) |
| Is the source restricted? | Any URL in the request is accepted (Spacecraft p.276-277) |
| Who can trigger an update? | Anyone who reaches the management port (Spacecraft p.276-277) |
| Is it only a hash or checksum? | Delivered beside the image, it detects corruption, not tampering `(general knowledge)` |
| Does failure stop the install? | Result ignored, or the check is skipped when the field is absent `(general knowledge)` |
| Are old versions refused? | No version or rollback check `(general knowledge)` |

- **Search terms** `(general knowledge)`: `verify`, `signature`, `RSA_verify`, `EVP_DigestVerify`, `ed25519`, `usign`, `openssl dgst`, `--no-check-certificate`. Confirm that the function runs on every path and its result is used.
- **Management channel.** If devices trust everything arriving on it, control of the server means control of every device. (Spacecraft p.262-263)
- **Confirming.** Check statically that no verification call sits between download and use, then watch the same path in your emulator `(general knowledge)`. The book confirms its finding with a script that only requests a named URL from the tester's own host. (Spacecraft p.278) Stop there.

## Proving impact (general knowledge unless cited)

- For radio and accessory inputs, see `bugbounty-wireless`.
- State the position required: internet, same network, management network, or physical access.
- State the privilege gained and whether one unit or all units are affected.
- For small controllers, list the protections that are absent. The example had no ASLR or control-flow checks, and all memory was writable and executable. (Tesla TPMS p.24)
- Physical extraction is a method; the finding is what the image contains.

## False positives (general knowledge)

- Default credentials that are disabled or replaced at first boot; upstream sample keys; emulator faults.
- Library versions with a backported fix.
- Signature checks done elsewhere, such as in the bootloader. Trace the whole path.

## What to report (general knowledge)

- Model, hardware revision, firmware version and image hash.
- How you got the image, the file path, and the function or offset at fault.
- The path from input to effect, the message format, and a harmless proof.
- Who can reach it, other affected models, and a fix: signed images, authenticated commands, rollback protection.
- Redact live keys.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Spacecraft = Spacecraft Hacker's Handbook (Olchawa and Starcik)
- Tesla TPMS = Tesla TPMS slides (Hexacon 2024)

## Related skills

`bugbounty-android`, `bugbounty-android-dynamic`, `bugbounty-wireless`

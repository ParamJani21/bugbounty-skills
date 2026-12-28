---
name: bugbounty-binary
description: >
  Finding memory-safety bugs in native programs on authorized targets. Use for C and C++ review, buffer overflows, integer bugs, fuzzing, and crash triage.
---

# Bug bounty: binary bugs and fuzzing

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

This file covers finding, confirming and reporting. It deliberately leaves out exploit development.

## Method

The same three steps found most of the book's bugs. (Diary p.24, 40, 66, 128)

1. List every handler that accepts outside data.
2. Learn how each handler refers to that data: which struct field, argument or read function.
3. Follow the data through each handler, looking for coding errors.

Start from input (network, files, environment) rather than reading everything. Add debugging when reading does not show where input arrives. (Diary p.18)

Choose the approach by what you have:

- **Source and a test build.** The most effective setting for new bugs. (Spacecraft p.64)
- **Taint direction.** Go source to sink to survey what input can reach. Go sink to source when you already have a crash or a suspicious call and need to know whether outside data gets there. (Spacecraft p.65)
- **Static, then debugger.** Static tools catch common patterns but give false positives and miss runtime faults, so use their hits as breakpoints to check. (limits from Spacecraft p.65; the breakpoint advice is general knowledge)
- **No source.** Send crafted input to the running program and watch its behaviour. This finds runtime and configuration faults but covers only the features you exercise. (Spacecraft p.65) Fill the gaps by decompiling: Ghidra, IDA Pro or Binary Ninja for native code, JD-GUI for Java, dnSpy for C#. (Spacecraft p.66)
- For device images, see `bugbounty-iot-firmware`.

## Picking a target

- **Parsers.** Software that supports many formats does a lot of parsing, and rare formats are good places to look. (Diary p.23-24)
- **Shared libraries.** One bug in a media library affects every product that embeds it. (Diary p.65)
- **Privileged code open to normal users.** Kernel interfaces and third-party drivers, including security products. (Diary p.39-40, 101)
- **Ranking.** Order candidates by parsing work and exposure. (Diary p.147)
- **Scope check** `(general knowledge)`: confirm that the program accepts native bugs and which versions count. Test the latest release and the development branch.

## Attack surface

- **File formats.** List demuxers or decoders; projects often keep one per source file. (Diary p.24, 66) Do not dismiss an obscure format: many players choose the parser from content, so a renamed file still reaches it. (Diary p.37)
- **Kernel interfaces.** IOCTLs, system calls, filesystems, network stack, third-party driver hooks. (Diary p.40) List IOCTLs from source, then find each handler by searching for its name. (Diary p.40-41, 128)
  `grep -rnw -e _IOR -e _IOW -e _IOWR *`
- **Drivers without source (Windows).** List loaded third-party drivers, find the device objects they create, and check who may open them. A device open to Everyone is reachable by any local user. (Diary p.102-105)
- **Scriptable objects.** List methods a web page can call and the argument types they accept. (Diary p.86-87) Today, ask the same of browser extensions, native messaging hosts, URL handlers and JavaScript bridges `(general knowledge)`.
- **Other surfaces** `(general knowledge)`: IPC sockets, Binder services, JNI functions taking app data, update and archive handling, image and font parsing.

## Tracing input

- **Find the read functions.** Every call to helpers such as `stream_Read` or `get_le32` is a source. (Diary p.25-26, 67)
- **Mark attacker-controlled values.** Follow sizes, counts, indexes, offsets and pointers, and note type and signedness at each assignment. (Diary p.26, 68)
- **Ask of each use:** (Diary p.26, 68, 116, 132)
  - Is this size compared with the destination's real size?
  - Can this index be negative or too large?
  - Is an allocation skipped on some path, yet used later?
  - Does a pointer or destination address come from the input?
- **Trace backward from risky calls.** `strcpy`, `strcat`, `sprintf`, `memcpy`; in x86 disassembly, `movsx` marks sign extension. (Diary p.19, 95)
- **Record the path conditions.** Note every magic value, length and flag needed to reach the bug; you need them for the test case. (Diary p.28-29, 114-115)

## Bug patterns

- **Unchecked length into a fixed buffer.** A 32-byte stack buffer was refilled using a size taken from the file. (Diary p.26)
- **Correct limit, wrong total.** Input was capped at 256 bytes, but `sprintf` added a prefix and suffix, exceeding a 260-byte buffer. Add up every part of a formatted string. (Diary p.94-95)
- **Signed/unsigned confusion.** A large unsigned value stored in a signed int becomes negative and passes an upper-bound check. (Diary p.68, 131-132, 168-171) Test `0x7fffffff`, `0x80000000` and `0xffffffff` in every size and index field `(general knowledge)`.
- **Missing lower bound.** `if (t >= max) reject` does not stop negatives. The fix is `t < 0 ||`, or an unsigned comparison. (Diary p.131-132, 143-144)
- **NULL plus a controlled offset.** Skipping an allocation leaves a pointer at NULL. Indexed by input, it becomes a write to a chosen address, not just a crash. (Diary p.68-70)
- **Two error channels.** A function returning NULL and also setting an error variable lets one path forget the second. The caller sees success and uses NULL. (Diary p.47-49)
- **User-supplied destination pointer.** A driver took a copy's target address from request data. Checking magic values is not validation. (Diary p.115-116, 124)
- **Other classes.** Uninitialized memory and double free. (Diary p.20) Also use-after-free, integer overflow in `count * size`, off-by-one, type confusion, and double fetch of user memory in kernels `(general knowledge)`.
- **Count times size wraps.** A 32-bit element count is multiplied for the allocation and wraps to a small number, while the copy loop still uses the original count. (Network Protocols p.248-250)
- **Offset plus size wraps.** `offset + size <= max` passes when the sum overflows, giving a write before the buffer. Common where data is reassembled from parts. Safe form: `size <= max && offset <= max - size`. (bug from Tesla TPMS p.21-22; the fix is general knowledge)
- **Terminator off by one.** The loop stops correctly at the buffer size, then a zero is written one byte past the end. (Network Protocols p.247-248)
- **Unchecked index.** An input byte indexes a table with no bound. Reads leak memory, writes corrupt it, and a table of command handlers is the most serious case. (Network Protocols p.250-251)
- **Declared output size.** The buffer is sized from a length in the message, but decompression, decryption or text conversion produces more. (Network Protocols p.251-252)
- **Allocation results.** Look for an ignored failure, and for a zero-byte request, which may return NULL or a usable pointer depending on the platform. (Network Protocols p.250, 252)
- **Input as format string.** `printf(input)` can disclose the stack, and `%n` can write memory. (Network Protocols p.262-263)
- **Integer edge cases.** Negating the smallest signed value gives the same negative value. (Network Protocols p.62) A variable-length integer with too many bytes may be truncated silently. (Network Protocols p.63)
- **Old bugs return.** A flaw fixed in related BSD code years earlier remained in another vendor's fork. Compare forks and vendored copies with upstream fixes. (Diary p.144)

## Closed-source binaries

- **Locate the handler with a debugger.** Break on the generic dispatcher and print the target it calls, then convert to an offset: runtime address minus module base, plus the disassembler's image base. (Diary p.90, 92)
- **Confirm which argument is yours.** Send a recognizable value, break at the function, and inspect the arguments before reading further. (Diary p.92)
- **Drivers.** Find the control dispatch routine, list the codes it compares, decode the transfer method from the low two bits, then audit one code at a time. (Diary p.106-113)

## Fuzzing

- **Two uses.** Finding bugs, and finding where input is handled: even a harmless crash shows an entry point to read from. (Diary p.19)
- **Simple mutation works.** Changing one byte at a time in a valid sample found a stack overflow in a phone's audio library. (Diary p.148-151, 160-161)
- **Loop.** Mutate a valid sample, open it automatically, watch the process ID, log the file when the process restarts, and restart the target regularly to clear hangs. (Diary p.148, 152-154)
- **Know where the fault happens.** The parser may be a separate daemon from the app that opens the file. (Diary p.148, 155)
- **Fuzz early.** One bug took long assembly reading that fuzzing would have found faster. (Diary p.98)
- **Current practice** `(general knowledge)`: build with AddressSanitizer and UBSan, use a coverage-guided fuzzer (AFL++, libFuzzer, Honggfuzz), seed with small valid files, add a dictionary of magic values, fuzz one function per harness, and use QEMU or Frida mode without source. Fuzz only copies on your own machines, never a live service.

```
clang -g -O1 -fsanitize=address,undefined,fuzzer harness.c target.c -o fuzz
./fuzz corpus/
```

## Native code behind a web app

Get the owner's agreement first: these tests can crash the service. (WAHH2 p.670) Use a local copy when you can.

- **Where:** devices, `dll` or `exe` in a URL, and logging or legacy parts. (WAHH2 p.669)
- **Length:** 1100, 4200, 33000, one parameter at a time. If a format check stops you, repeat characters from a valid value. (WAHH2 p.675-676)
- **Numbers:** both sides of 127, 255, 32767, 65535, 2147483647 and 4294967295. In binary fields, try both byte orders. (WAHH2 p.678-679)
- **Signs:** a 500 only for long input, a cut response, a closed connection, or data you did not send. (WAHH2 p.675)
- **A leak without a crash.** One device returned fields of the previous user's request when a parameter reached 4,096 bytes, because the copy had no ending null byte. (WAHH2 p.673-674) Stop as soon as you see data that is not yours.

## Crash triage

1. **Reproduce cleanly.** Restart the target, attach a debugger, open one file. (Diary p.154-155, 158) Use a build with symbols when you can. (Diary p.72)
2. **Record the basics.** Faulting instruction, registers, backtrace. (Diary p.73-74)
   `gdb -q ./target`, then `run FILE`, `x/1i $pc`, `info registers`, `backtrace`. Command tables: gdb p.185-187, WinDbg p.180-181; `!analyze -v` explains Windows faults (p.181).
3. **Read, write or execute?** A bad write or a changed instruction pointer is more serious than a read near zero. An execution fault at an unmapped address suggests an overwritten return address. (Diary p.30-31, 74)
4. **Is the value yours?** Put distinct markers in suspected fields and look for them in registers or the faulting address. Search the file for register values, remembering little-endian order. (Diary p.31, 73-74, 157)
5. **Find the cause, not the symptom.** A crash inside `memmove` belongs to its caller. Break just before the call and inspect destination, source and length. (Diary p.155-157)
6. **Map the byte to its meaning.** Use the format specification to name the changed field. (Diary p.158)
7. **Adjust once.** An oversized copy can fault early and hide the real effect; a smaller value may show what gets overwritten. (Diary p.158-160)
8. **Kernel crashes.** Inspect the dump or panic log for the faulting function and call path. (Diary p.51-52, 134-135) Use a disposable VM `(general knowledge)`.
9. **Follow the right process.** Servers that fork crash in the child. In gdb: `set follow-fork-mode child`, and `set detach-on-fork off` to keep the parent. (Network Protocols p.270-271)
10. **Classify the address.** `info proc mappings` shows whether a corrupted address is stack, heap or a module. (Network Protocols p.273-276)
11. **Late crashes.** With heap overflow and use-after-free, the crash may be far from the bug, or never happen. (Network Protocols p.276) Make it fail at the source:
    - With source, rebuild with AddressSanitizer and `-g`. Read the bug type, access size and first frame in your own code. (Network Protocols p.276-277)
    - Windows without source: `gflags.exe -i app.exe +hpa` puts a guard page after each heap allocation. Turn it off afterwards (`-hpa`), as it is slow and uses much memory. (Network Protocols p.278; the off switch is general knowledge)
12. **Lost backtrace.** If the stack is overwritten, look in stack memory beyond the damage for a leftover return address that names the vulnerable function. (Network Protocols p.274)
13. **Deduplicate and minimize** `(general knowledge)`: group by top stack frames, then shrink the file (`afl-tmin`, `-minimize_crash=1`).

## Proving impact

- **Stop at evidence.** Usually enough: a minimized file or small trigger, a sanitizer or debugger trace, the root-cause line, and which bytes the attacker controls `(general knowledge)`.
- **Describe reach.** Who can trigger it, with what privileges and interaction. An unprivileged local user reaching kernel memory corruption crosses a boundary. (Diary p.46, 104, 116)
- **Do not label NULL dereferences harmless automatically.** Check whether an offset is controlled. (Diary p.70, 83, 168)
- **Shared kernels.** Containers or zones on one kernel share its bugs. (Diary p.53, 63, 201)
- **Conditions.** State any second bug needed, such as XSS on an allowed domain. (Diary p.89)

## Mitigations

- **Check, do not assume.** Protections depend on system policy, compile options and each module opting in. (Diary p.33-35, 195)
- **Linux:** `checksec --file=BIN` shows RELRO, canary, NX and PIE. (Diary p.197-198) Only full RELRO makes the whole GOT read-only. (Diary p.197-199)
- **Windows:** look for DEP, ASLR and `/GS` per module. (Diary p.195)
- **In a report.** State which mitigations were active. A missing one alone is normally a hardening note `(general knowledge)`.

## Disclosure

- **Options.** Coordinated disclosure with the vendor, a broker that coordinates for you, or full disclosure. (Diary p.32) For program targets, follow the program's policy `(general knowledge)`.
- **Review the patch.** The first VLC fix still failed for negative sizes, and the author reported that too. (Diary p.33) Also check whether the pattern that allowed the bug remains elsewhere. (Diary p.63)
- **Expect uneven timing.** Fixes in these cases ranged from a day or so to 471 days. (Diary p.63, 84, 124)
- **Rediscovery happens.** Another researcher found one of these bugs independently. (Diary p.98)
- **Advisory.** Publish after the fix ships. (Diary p.36-37)

## Paid report patterns

- **Safe language, C inside.** PHP's `ftp_genlist()` and Python's `hotshot` module each paid $500 for overflows in their C code. Target native extensions of scripting languages. (Real-World pp.269-272)
- **Length counted in 32 bits.** Sending more than 2^32 bytes wrapped the size counter. (Real-World pp.269-270)
- **Binary data treated as a string.** libcurl copied POST data up to a null byte, so it read too much or too little. $1,000. Look for `strdup` or `strlen` on data that has its own length field. (Real-World pp.272-273; function names `(general knowledge)`)
- **Length field trusted over real size:** the Heartbleed pattern. Send a large length with a short body. (Real-World p.268)

## False positives

- Division by zero and most parser crashes are not security relevant. (Diary p.19)
- Assertion failures, out-of-memory, stack exhaustion and clean aborts are usually plain robustness bugs `(general knowledge)`.
- Harness-only crashes from API misuse, and bugs needing privileges the attacker already has `(general knowledge)`.

## What is dated

Note: the method holds up; the platforms do not. For disassembly, Ghidra is a free alternative to the book's IDA Pro.

- Targets were 32-bit XP and Vista, Solaris 10, Mac OS X 10.4, Ubuntu 9.04 and iPhone OS 2. ActiveX and Internet Explorer are retired.
- Mapping the zero page is now blocked by default on major systems (`mmap_min_addr` on Linux; Windows 8 and later), and SMEP/SMAP limit kernel use of user memory. Kernel NULL dereferences are therefore usually denial of service.
- PIE, full RELRO, canaries and NX are common distribution defaults.
- EMET is discontinued; BinSkim replaces BinScope. OllyDbg and Immunity Debugger are legacy; use x64dbg, WinDbg or gdb.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Diary = A Bug Hunter's Diary
- Spacecraft = Spacecraft Hacker's Handbook (Olchawa and Starcik)
- Network Protocols = Attacking Network Protocols (James Forshaw)
- Tesla TPMS = Tesla TPMS slides (Hexacon 2024)
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF

## Related skills

`bugbounty-source-review`, `bugbounty-network-protocols`, `bugbounty-crypto-tls`, `bugbounty-supply-chain`

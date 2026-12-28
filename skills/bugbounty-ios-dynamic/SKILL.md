---
name: bugbounty-ios-dynamic
description: >
  iOS runtime testing for authorized targets. Use for Frida and objection on iOS, certificate pinning bypass, jailbreak detection, client-side login checks, method tracing and repackaging.
---

# Bug bounty: iOS runtime testing

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Get the binary

- App Store binaries are encrypted. Dump a decrypted copy from a jailbroken device with `frida-ios-dump`. (Frida deck p.15)
- Class and method names: `class-dump`, Frida, Hopper or IDA. (Frida deck p.81)
- Without a jailbreak: add `FridaGadget.dylib`, re-sign, deploy with `ios-deploy`, then `frida -U Gadget`. (Frida deck p.16)

## Find the method, then change it

1. List classes and filter, for example by `jail` or `login`. (Frida deck p.91)
2. List the methods of that class: `ObjC.classes.NAME.$methods`. (Frida deck p.92)
3. Trace it: `frida-trace -U -m "+[LoginValidate isLoginValidated]" APP`. (Frida deck p.88)
4. Replace the return value in `onLeave` with `retval.replace(ptr(1))`. (Frida deck pp.89, 94)

A method name like `isJailbroken` is easy to find and switch off. (IAS p.42)

## Pinning

- `ios sslpinning disable` in objection, or the SSL Kill Switch 2 tweak. (MSTG pp.317-318)
- If it still fails, look for `NSURLSession`, `CFStream`, `AFNetworking` and words like "pinning", or a certificate file in the bundle. (MSTG pp.317-318)
- Cross-platform apps may pin in their own callbacks. (MSTG p.317)
- After the bypass, test the server with `bugbounty-api`. That is where the reportable bugs are. (general knowledge)

## Client-side checks

- A check that returns true or false in the app can be changed, so a login, PIN or paid feature decided only on the device is bypassable. (Frida deck pp.88-89)
- Report it only when it gives access to something real, such as another user's data or a server feature. (general knowledge)

## Watch what the app does

- See which method receives a link: hook `application:openURL:options:` and open the URL; the options show the calling app. (MSTG pp.406-408)
- Fuzz URL parameters and watch for crashes. (MSTG p.413)
- Inspect live WebViews: `ObjC.choose(ObjC.classes.WKWebView, ...)` and check `javaScriptEnabled` and `hasOnlySecureContent`. (MSTG p.419)

## Proving impact

Jailbreak detection and pinning bypasses are test setup, not findings, unless the program says otherwise. (general knowledge)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.

- Frida deck = Mobile Pentesting with Frida
- MSTG = OWASP Mobile Security Testing Guide 1.1.1
- IAS = iOS Application Security (David Thiel)

## Related skills

`bugbounty-ios`, `bugbounty-android-dynamic`, `bugbounty-api`

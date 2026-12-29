---
name: bugbounty-ios
description: >
  iOS app testing for authorized targets. Use for IPA and Info.plist review, local storage, Keychain, data leaks, URL schemes, universal links, WebViews, ATS and certificate checks, and proxy setup.
---

# Bug bounty: iOS app testing

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Setup

- A jailbroken test device gives full access. Without one, repackage the app with a Frida gadget, which needs a decrypted IPA, macOS, Xcode and an Apple developer account. (Frida deck pp.14-16)
- SSH over USB: `iproxy 2222 22`, then `ssh -p 2222 root@localhost`. Change the default `alpine` password. (MSTG pp.311-312)
- Burp over USB: `ssh -R 8080:localhost:8080 root@localhost -p 2222`, then set the Wi-Fi proxy to `127.0.0.1:8080` and install Burp's CA. (MSTG p.312)
- All traffic, not only HTTP: on macOS, `rvictl -s UDID` and capture `rvi0` in Wireshark. (MSTG p.318)
- App folders: the bundle holds the program, the data folder under `/private/var/mobile/Containers/Data/Application/` holds user data. Their IDs differ. (MSTG p.313)

## Local storage

Use every feature first, then search the data folder for your own password, token and test values: `grep -iRn "VALUE" .` (MSTG p.326)

| Place | What to look for |
|---|---|
| `Library/Preferences/BUNDLE_ID.plist` | `NSUserDefaults` is stored unencrypted (MSTG p.327) |
| SQLite, plist, binary cookie and cache databases | tokens, saved requests and replies (MSTG p.328) |
| `Library/Caches/Snapshots/` | screenshot taken when the app goes to the background (IAS p.214) |
| `/private/var/mobile/Library/Keyboard/` | typed secrets kept by autocorrect (MSTG p.331) |
| device log | `NSLog` of passwords or tokens; read it in Xcode's Devices window (IAS pp.193-195; MSTG p.316) |
| iCloud and backups | most app folders sync; `Library/Caches` and `tmp` do not (IAS p.219; MSTG p.327) |

- **Keychain** is the right place for short secrets. (MSTG p.321) On a jailbroken device dump it with Keychain-dumper or Needle; objection also works on a repackaged app. (MSTG pp.313, 327)
- **Protection class.** `NSFileProtectionNone` is the weakest; "until first unlock" is the default since iOS 7. (MSTG p.321)
- Autocorrect should be off (`UITextAutocorrectionTypeNo`) and secrets fields `secureTextEntry`. (MSTG p.331)
- A hidden key window does not cover alerts, so secrets can still appear in the snapshot. (IAS p.215)

## URL schemes and universal links

- Custom schemes are listed in `Info.plist` under `CFBundleURLSchemes`: `grep URLScheme -A 4 Info.plist`. Any app or web page can call them. (IAS p.164; PMAA p.130)
- Read the handler (`application:openURL:options:` in the app delegate). Look for actions taken with no prompt. In one test app a link dialled any phone number. (PMAA pp.133-139)
- Test with a page that has `<a href="scheme://...">`, opened in Safari. (PMAA pp.136-138)
- **Universal links:** read the `com.apple.developer.associated-domains` entitlement, then fetch `https://DOMAIN/.well-known/apple-app-site-association` for the paths the app takes. (MSTG p.374)
- A `NOT` path is a filter, not a security control. Validate every parameter the handler reads. (MSTG pp.375-376)
- Open them from the Notes app; typing into Safari does not trigger them. (MSTG p.378)

## WebViews

- Find them: `egrep -r "(WKWebView|UIWebView)" .` (PMAA p.61) In a binary: `rabin2 -zz APP | grep -i loadHTMLString`. (MSTG p.421)
- **Injection:** send `<h1>x</h1>`, then `<img src=x onerror=alert(location)>`. (PMAA pp.56-59)
- **Local file read:** a `UIWebView` loading a string with `baseURL` nil runs as `applewebdata://` and, in that example, could read app and phone files by XHR. (PMAA pp.58-63) Read only your own test file.
- `loadFileURL:allowingReadAccessTo:` given a folder exposes every file in it. (MSTG p.421)
- Values pasted into a script string need more than HTML escaping. A mail app let a message run script and read the private key. (PMAA pp.231-233)

## Network

- **ATS** blocks plain HTTP and weak TLS. Look for exceptions under `NSAppTransportSecurity` in `Info.plist`. It does not apply to IP addresses or `.local` names. (MSTG p.355)
- **Certificate checks**, in order (MSTG p.360):
  1. No Burp CA on the device. Traffic visible means no validation at all.
  2. Install the CA. Traffic visible means validation but no pinning.
  3. Still nothing means pinning; see `bugbounty-ios-dynamic`.
- Plain HTTP files that are later rendered or unpacked are the impact: a cached CSS file became stored XSS, a ZIP became a file overwrite. (PMAA pp.87-90, 205-208)
- Also check for code that turns validation off, such as `setValidatesSecureCertificate:NO`. (IAS p.156)

## Other checks

- A local web server inside the app may answer other apps. One served `../` paths with no login. (PMAA pp.82-86)
- Source review: `NSXMLParser` with `setShouldResolveExternalEntities:YES`; user text used as a format string in `NSLog`. (IAS pp.224, 238)

## Proving impact

Show what another app, a web page or a network attacker gets. A token in a file that needs a jailbreak and the unlocked phone is usually low. (general knowledge)

## False positives

- Public API keys and IDs meant to ship in apps.
- Data that is only readable on your own jailbroken device.
- Missing pinning or jailbreak detection alone; many programs exclude them. (general knowledge)

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.

- MSTG = OWASP Mobile Security Testing Guide 1.1.1 (old; some tools such as Needle are no longer maintained)
- IAS = iOS Application Security (David Thiel)
- PMAA = Practical Mobile App Attacks by Example
- Frida deck = Mobile Pentesting with Frida

## Related skills

`bugbounty-ios-dynamic`, `bugbounty-api`, `bugbounty-android`, `bugbounty-mobile-oauth`

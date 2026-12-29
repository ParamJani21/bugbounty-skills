---
name: bugbounty-android
description: >
  Android app testing for authorized targets. Use for APK decompiling, manifest review, exported components, deep links, WebViews, local storage, hardcoded secrets, and proxy setup.
---

# Bug bounty: Android static testing

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Setup

- **Lab.** Use a spare device, not your daily phone. Regular, rooted and emulated devices cover most needs. (Bootcamp p.32, 374)
- **Emulator choice.** Match the image architecture to the host CPU for speed. Start from the command line and wipe between runs, or old files and cached downloads will mislead you: `emulator @AVD -wipe-data -no-boot-anim`. (Malware Handbook p.172-173, 181)
  Note: `adb root` works on AOSP and "Google APIs" images, not "Google Play" images or stock phones.
- **adb basics.** `adb devices -l`, `adb install app.apk`, `adb pull REMOTE LOCAL`, `adb push LOCAL REMOTE`. Enable developer options by tapping the build number seven times. (Bootcamp p.377-378)
- **Pull the exact build you test.** `adb shell pm list packages -3` lists installed third-party apps; `adb shell pm path PKG` gives the file paths. (Android FA p.185) Pull every listed file `(general knowledge)`. Preinstalled apps under `/system/priv-app` can be pulled and reviewed in the same way (Android FA p.14). Split APKs hold code and native libraries outside `base.apk`; record package, version and SHA-256 `(general knowledge)`.
- **Practice targets.** The book's author publishes small vulnerable APKs for many of the bugs below, some with exploit apps: `github.com/meisamrce/android-secure-coding`. (Android FA p.160)

## Traffic and pinning

- **Proxy.** Bind the proxy listener to all interfaces on a free port, point the device's Wi-Fi proxy at your computer, and install the proxy CA. Avoid shared Wi-Fi. (Bootcamp p.374-375; Android FA p.377-384)
  From the shell: `adb shell settings put global http_proxy HOST:8080`, and `:0` to clear it. The author found this reliable only up to Android 10 and uses the Wi-Fi settings after that. (Android FA p.382)
  Note: apps targeting API 24+ ignore user-installed CAs by default. This is often mistaken for pinning. Use a rooted image with the CA in the system store, or repackage with a `network_security_config` that trusts user CAs.
- **Pinning.** Suspect it when the proxy works but the target app's HTTPS fails. Try a ready-made Frida unpinning script or Objection: `android sslpinning disable`. (Bootcamp p.375-376; Android FA p.385-388)
- **Custom pinning.** Generic scripts miss home-made checks. Replace the bundled certificate or change the validation code. (Bootcamp p.376) Search for `X509TrustManager`, `checkServerTrusted`, `CertificatePinner`, `HostnameVerifier` and hook what you find `(general knowledge)`.
- **Partial pinning.** Before bypassing anything, open every screen and watch the proxy. One app left a single path unpinned, and that request exposed a credential accepted by the whole API. (API Bug Bounty p.48-49)
- **Traffic that skips the proxy.** Capture at packet level, then identify the host and protocol. Take a baseline without the app, because the capture includes the whole device. (Malware Handbook p.181-182)
  `adb exec-out "/data/local/tmp/tcpdump -i any -U -w - 2>/dev/null" | wireshark -k -S -i -`
  Flutter and some native stacks ignore system proxy settings, so this is a common reason to need it `(general knowledge)`. For Flutter, see reFlutter in `bugbounty-android-dynamic`.
- **Cleartext allowed.** `usesCleartextTraffic="true"` in the manifest permits plain HTTP. (Android FA p.195) Report it only with a captured request that carries something sensitive `(general knowledge)`.

## Static analysis

- **Unpack.** `apktool d app.apk` gives the manifest, resources and smali; `apktool b DIR -o new.apk` rebuilds it. (Bootcamp p.378) jadx gives searchable Java, cross-references and renaming. (Malware Handbook p.118; Android FA p.133-136, 150-151) A rebuilt APK must be aligned and signed before it installs; the steps are in `bugbounty-android-dynamic`. (Android FA p.167-168, 187)
- **What is where.** `AndroidManifest.xml`: components and permissions. `classes*.dex`: code. `resources.arsc` and `res/values/strings.xml`: strings. `assets/`: bundled files. `lib/`: native code per CPU. (Bootcamp p.376-377)
  Note: Bootcamp describes `lib/` as containing kernel modules. It holds user-space `.so` libraries.
- **Find the real first screen.** The class called `MainActivity` is not always the entry point. Look for the activity whose intent filter has `MAIN` and `LAUNCHER`. (Android FA p.112, 204)
- **Signature scheme.** jadx's "APK signature" node lists the schemes found. An APK signed with v1 only may be open to Janus (CVE-2017-13156), where code is added without breaking the signature. (Android FA p.136, 191)
  Note: it also needs an unpatched Android 5.0-8.0 device, so on current phones v1-only signing is a hardening remark, not the "change anything" flaw the book describes.
- **Skip library code first.** Most code in a typical app belongs to third-party SDKs (the authors estimate about 80%). Identify SDK packages by name and by searching distinctive strings, then spend time on first-party packages. (Malware Handbook p.117, 131-132)
- **Work from entry points, broad first.** Cover permissions, exported components, services, the `Application` subclass and strings before any deep read. (Malware Handbook p.119-127, 134)
- **Permissions to code.** Find the request call; the guarded API is usually nearby. Some permissions guard content providers rather than methods. (Malware Handbook p.121-122) Check that the app asks for the minimum it needs. (Tips image 009)
- **Structured search.** Keep one reusable regex of URLs, content URIs, crypto classes, WebView calls and sensitive APIs, and improve it per target. (Malware Handbook p.134)
- **Dynamic code loading.** Find `DexClassLoader`, `java.lang.reflect` and `Class.forName`. Constant arguments are usually harmless; computed ones deserve tracing. (Malware Handbook p.130-132) For a vulnerability, ask whether another app or a network attacker can replace the loaded file `(general knowledge)`.
- **Obfuscated code.** Rename liberally as you learn. To understand one method, start from its return value and pull in only the lines that feed it. (Malware Handbook p.137-138, 150) If jadx fails, enable inconsistent code or try a second decompiler. (Malware Handbook p.145-146)
- **Native code.** Look for `native`, `System.loadLibrary` and `lib/*.so`. (Malware Handbook p.133; Android FA p.409-410) Reading and hooking it: `bugbounty-android-dynamic`. See `bugbounty-binary`.
- **Compare versions.** Decompile two releases with the jadx CLI and diff the folders to find new endpoints and changed checks. (Malware Handbook p.166)
- **Automated leads.** MobSF reports permissions, URLs, emails, hardcoded strings and weak crypto. (Bootcamp p.379; Android FA p.264, 282-288) Confirm each lead by hand `(general knowledge)`.

## Components and deep links

- **List what other apps can reach.** Activities, services, receivers and providers are declared in the manifest. (Bootcamp p.376) `android:exported="true"` makes an activity an outside entry point. For old targets the default depends on other attributes, which has caused accidental exposure. (Malware Handbook p.124-125)
  Note: from target API 31 an explicit value is required for activities, services and receivers that have intent filters, not for every activity. Exported services are entry points too, despite what the book says.
- **Runtime receivers.** Code can register receivers that never appear in the manifest. Search for `registerReceiver`, then match action strings between sender and receiver. (Malware Handbook p.126, 144-145) Check the export flag and any permission `(general knowledge)`.
- **Implicit broadcasts that leak.** Search for `sendBroadcast` with an action string but no package or permission. One app announced every completed network request this way, so any installed app could read its tokens and cookies. Prove it with a small receiver app that holds no permissions. (API Bug Bounty p.2-3)
  Note: since Android 8, manifest receivers do not get most implicit broadcasts. Register the test receiver in code.
- **Drive each component.**
  - Activity: `adb shell am start -n PKG/.Activity --es key value`. Look for skipped login or PIN screens and actions taken from extras. In the book's example an exported dashboard opens without login and greets whatever username is passed in. (Android FA p.205-208)
  - Service: `adb shell am startservice -n PKG/.Svc`, then `stopservice`. The book's example starts audio recording and saves the file to shared storage. (Android FA p.267-269) Newer versions may need `start-foreground-service` `(general knowledge)`.
  - Receiver: `adb shell am broadcast -p PKG -a ACTION --es key value`. Look for receivers that use the app's own permissions for the caller, such as sending an SMS to a number taken from the extras. Test with your own number. (Android FA p.271-273)
  - Provider: see the next entry.
  - Intent redirection: an exported component takes a nested `Intent` from extras and launches it, which reaches non-exported components `(general knowledge)`.
  - adb has more privilege than a normal app `(general knowledge)`. Confirm with a small app that sends the same intent. (Android FA p.208-212)
- **Content providers.** Take the authority from the manifest and the paths from `addURI` calls or `content://` strings. (Android FA p.275-276)
  - Read: `adb shell content query --uri content://AUTHORITY/path`. A provider can hand over records that the app hides behind its PIN screen. (Android FA p.280-281)
  - Write: `adb shell content insert --uri content://AUTHORITY/path --bind name:s:test`. (Android FA p.278)
  - Injection: `--projection "'"`. A SQLite error that shows your quote inside the statement confirms it, and `--projection "* FROM sqlite_master--"` then lists the tables. (Android FA p.278) Test `--where` too, and `../` in `openFile` paths `(general knowledge)`.
- **The fix to check for.** A custom permission with `protectionLevel="signature"`, set on the component. (Android FA p.273-274) A custom permission with the default `normal` level protects nothing, because any app can request it `(general knowledge)`.
- **Deep links.** List schemes and hosts, then fuzz parameters. Check whether a link performs an action without confirmation (CSRF-like), reaches hidden features or bypasses authentication, and whether another app can claim the scheme. (Tips image 009) Entry points are filters with `VIEW` and `BROWSABLE`; build the link as `scheme://host/pathPrefix?query`, then read the activity for `getQueryParameter` names. A "secret" the link must carry is often in `strings.xml`. (Android FA p.214-217)
  Test from a web page as well as adb, since a tapped link is the realistic attack. (Android FA p.215)
  Android test `(general knowledge)`: `adb shell am start -a android.intent.action.VIEW -d "scheme://host/path?url=https://example.com" PKG`. Custom schemes have no owner; verified App Links do (`adb shell pm get-app-links PKG`). OAuth codes on a custom scheme are the high-value case.

## WebViews

- **Checklist.** Is JavaScript on? Is `file://` access on? Can a user influence the loaded URL? Are other schemes such as `tel:` and `sms:` handled? Are native methods exposed to the page? (Tips image 009)
- **Bridge review.** Search for `addJavascriptInterface`. The first argument is the Java object, the second its JavaScript name. Only methods annotated `@JavascriptInterface` are callable. A single `call(name, args)` method often hides a command dispatcher: list every branch. (Malware Handbook p.161-163)
- **Other direction.** `evaluateJavascript` and `loadDataWithBaseURL` push content into the page. (Malware Handbook p.164, 218-219)
- **What makes it a bug.** Untrusted content reaches a WebView holding a bridge or session. The usual path is an exported activity that passes an extra or deep link parameter to `loadUrl`. (Android FA p.218, 224-227) Check the host comparison in `shouldOverrideUrlLoading` and the loader for `contains`, `startsWith` and `endsWith` mistakes: `https://trusted.example.attacker.example`, `https://trusted.example@attacker.example` `(general knowledge)`.
- **Prove a bridge call.** Host a page that runs `alert(window.NAME)`, where `NAME` is the second argument of `addJavascriptInterface`. An object in the dialog confirms access. Then call one read-only method and show its value from your own account. (Android FA p.226-230)
- **Tokens in headers.** Look for `loadUrl(url, headers)` with an `Authorization` value. If the caller controls `url`, the token goes to any server. The book's sample shows the pattern. (Android FA p.225)
- **File access.** With `setAllowUniversalAccessFromFileURLs(true)`, JavaScript in a `file://` page can read the app's private files, such as `shared_prefs`, and send them out. A page loaded over `http` cannot. The attacker needs a local HTML file the app can open. (Android FA p.224, 234, 239-240)
  Note: the book says Android 11 blocks this. More exactly, `setAllowFileAccess` defaults to false for apps targeting API 30+, and scoped storage limits which files are readable. An app that turns file access on is still worth testing.
- **`javascript:` URLs.** If `file://` fails, pass `javascript:alert(1)` as the URL. It shows script execution and lets an attacker replace the page with a fake form. (Android FA p.237-238) Impact depends on what is already loaded in that WebView `(general knowledge)`.

## Storage and secrets

- **Shipped secrets.** Search `strings.xml`, code and assets for keys, tokens, endpoints and passwords. Open bundled `.db` and `.sqlite` files. (Bootcamp p.380; Android FA p.263-265) Regexes are in `bugbounty-source-review`.
- **Runtime storage.** After login, dump the private directory and check real file types, since extensions can mislead. (Malware Handbook p.177-180)
  Open `shared_prefs/*.xml` and `databases/` first: tokens, passwords and card data are often in clear text. (Android FA p.97-98, 219-221, 256-259)
  `adb shell "find /data/data/PKG -type f -exec file {} \;"` then `adb pull /data/data/PKG`
- **Backup extraction.** With `allowBackup="true"`: `adb backup -apk PKG`, then `java -jar abe.jar unpack backup.ab backup.tar`. In the result, `sp` holds shared preferences and `db` the databases. (Android FA p.195-200) From Android 12 this is restricted. (Android FA p.98)
  Note: the limit applies to non-debuggable apps targeting API 31+. The attacker needs an unlocked phone with USB debugging, so severity is usually low.
- **Local SQL injection.** Look for `rawQuery` built by joining strings. A single quote gives an error; `ORDER BY n--` finds the column count and `UNION SELECT` reads other tables. (Android FA p.243-253)
  In a login form on your own phone this only exposes your own data. It matters when another app can reach the query through a provider, intent or deep link `(general knowledge)`.
- **External storage.** Before Android 10 other apps could read it; scoped storage narrowed that. (Malware Handbook p.31, 180)
- **Other leaks.** Backups, clipboard, screenshots, app-switcher snapshot, keyboard cache, notifications, and data that survives logout. (Tips image 009)
- **Logs.** `adb logcat --pid=$(adb shell pidof PKG)`. Search for tokens and keys; the buffer can hold data after the app has exited. (Malware Handbook p.184-185; Android FA p.120-121, 192-194)
  Note: ordinary apps have not been able to read other apps' logs since Android 4.1, so impact is limited.
- **Crypto.** Look for weak algorithms, custom schemes and hardcoded keys. (Bootcamp p.379) Also hardcoded IVs, key reuse and weak randomness. (Tips image 009) A typical find is `AES/ECB/PKCS5Padding` with its key in `strings.xml`. (Android FA p.263)
  Note: Android FA p.257-261 suggests SHA-1, salted, for passwords and storing keys as hex integers in native code. A fast hash is weak even with a salt, and a key split into integers can still be recovered.

## Dynamic analysis

Frida, Objection, hooking, root checks, native hooks, Flutter traffic and smali patching are in `bugbounty-android-dynamic`.

## Server side

- **Endpoints from the package.** `apkurlgrep` lists URLs in an APK. (Recon Notes p.31) Run it on old versions too.
- **Mobile-only endpoints.** Proxy sensitive actions and list endpoints the website never uses. Test them for IDOR, injection and XSS. (Bootcamp p.379-380) Use `bugbounty-access-control`.
- **First launch.** Clear app data and capture the first start: registration and consent requests may never repeat. One carried a return URL that was open to XSS. (Zseano p.63-64)
- **Compare web and mobile.** Mobile sign-up and profile APIs may lack the website's input filtering. (Zseano p.40, p.46) Look for weaker authentication, trust in client-sent values, long-lived or reused sessions, and tokens that survive logout or password change. (Bootcamp p.379) Compare attempt limits on login and 2FA as well: one mobile endpoint had none, although the website did. (API Bug Bounty p.32)
- **What one real app's API got wrong.** A changed `user_id` after sign-up returned another user with a token, the four-digit email code was guessable if attempts are not limited, and profile update accepted an extra `email` field (mass assignment). A success message proves nothing, so re-read the profile to confirm the change. (Android FA p.397-403) Use two accounts of your own, and stop after enough wrong codes to show there is no limit `(general knowledge)`.

## Share targets: the file name comes from the sender (Dirty Stream)

An app that receives a shared file asks the sender's content provider for its name. If the app trusts that name, `../` in `_display_name` can write over files in its private folder, such as libraries, DEX or settings. (Dirty Stream slides 24-25)

- Find activities that accept `SEND` intents, then check how the incoming name becomes a path. (Dirty Stream slides 15, 24)
- Test with your own provider that returns a traversal name pointing to a new, harmless marker file. Do not overwrite real app files. (general knowledge)
- Also check providers that pass a `displayName` query parameter into a cache path. (Dirty Stream slide 38)

## Proving impact

- State the attacker's position: remote link, malicious app with no permissions, network position, or physical access. Demonstrate from that position on a non-rooted device `(general knowledge)`.
- Use your own accounts; give app version, OS version and the exact command or test-app code `(general knowledge)`.
- For an embedded key, check that it is live and what it permits, with one light read-only call. (Bootcamp p.358)

## False positives

- "Exported" alone, launcher activities, and components protected by a signature permission `(general knowledge)`.
- Missing pinning, missing root detection, lack of obfuscation, and your own bypass of them: usually informational unless the program says otherwise `(general knowledge)`.
- Client keys designed to be public (Maps, Firebase config) unless restrictions are missing or rules are open `(general knowledge)`.

## Chains

- Session flaws plus XSS: a stolen cookie that never expires keeps working after logout or password change. (Bootcamp p.379)
- Deep link to WebView URL control to bridge call or token leak to account takeover `(general knowledge)`.

## Citations

- Dirty Stream slides = Dirty Stream Attack (Black Hat Asia), page numbers are slide numbers

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Tips (screenshots, by image number)
- Malware Handbook = Android Malware Handbook
- Zseano = Zseano's methodology
- Recon Notes = recon01 (Persian)
- Android FA = Android Application Penetration Testing (Persian, Meysam Monsef)
- API Bug Bounty (old disclosed reports)

## Related skills

`bugbounty-android-dynamic`, `bugbounty-iot-firmware`, `bugbounty-wireless`, `bugbounty-mobile-oauth`

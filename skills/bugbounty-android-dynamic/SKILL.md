---
name: bugbounty-android-dynamic
description: >
  Android runtime testing for authorized targets. Use for Frida, Objection, certificate pinning, root detection, Flutter traffic, native hooks, and smali patching.
---

# Bug bounty: Android runtime testing

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

Static review, components, WebViews and storage are in `bugbounty-android`.

## Setup

- **Install.** On the computer: `pip3 install frida-tools`. On a rooted device, use the `frida-server` build for its CPU. (Android FA p.290-291)
  `adb push frida-server /data/local/tmp/`, `chmod +x` it, then run it as root.
  Note: client and server versions must match. A mismatch is the usual cause of odd connection errors.
- **Check.** `frida-ps -U` lists processes over USB; use `-D DEVICE_ID` when several devices are attached. (Android FA p.292)
- **Run a script.** `frida -U -f PKG -l hook.js` starts the app with the hook in place. Saving the file reloads it. In the console, `%reload` and `%unload` control the script, and `%resume` continues a paused app. (Android FA p.298-299)
- **No root** `(general knowledge)`: `objection patchapk -s app.apk` embeds the Frida gadget. The app is re-signed, so signature checks and some logins may break.

## Approach and tracing

- **Combine both methods.** A run executes only a small part of the code (the authors say 5-10% at best), while static reading misses runtime values. Let each guide the other. (Malware Handbook p.170-171, 206-209)
- **Trace APIs.** (Malware Handbook p.186-187)
  `frida-trace -U -j 'javax.crypto.Cipher!*' -f PKG`
  If classes load late, attach to the running process with `-p PID`; you lose early calls. (Malware Handbook p.203-204)
- **Find the caller.** Hook the API and print a stack trace to link behaviour to app code. jadx can copy a method as a Frida snippet. (Malware Handbook p.187-190)

```js
Java.perform(() => {
  const C = Java.use("javax.crypto.Cipher");
  C.doFinal.overload("[B").implementation = function (b) {
    console.log(Java.use("android.util.Log").getStackTraceString(
      Java.use("java.lang.Exception").$new()));
    return this.doFinal(b);
  };
});
```

  Note: the book's first version drops the argument when calling the original, which breaks the app; pass it as above. Its file writer also uses `% 0xFF`, which corrupts bytes. Use `& 0xFF`.
- **App-layer encryption.** Hook `SecretKeySpec` and `Cipher.doFinal` to log keys, IVs, input and output, then match them to captured requests. (Malware Handbook p.195-199) Re-encrypt your modified requests with a small script; server-side checks behind such a layer are often less tested `(general knowledge)`.

## Frida recipes

Read the class in jadx first. Everything runs inside `Java.perform`. (Android FA p.300-301)

| Goal | Code | Page |
|---|---|---|
| Read or set a static field | `C.flag.value = 100` | p.301-302 |
| Replace a method | `C.check.implementation = function (a) { return true; }` | p.307-308 |
| Call the original, changed | `return this.check.overload("java.lang.String").call(this, "x")` | p.374 |
| Set instance fields at creation | hook `C.$init` | p.303-306 |
| Make an object | `C.$new(args)`; static methods need none | p.322 |
| Find a live object | `Java.choose("pkg.Cls", {onMatch(o) {}, onComplete() {}})` | p.352-354 |
| Treat a view as its real type | `Java.cast(view, Java.use("android.widget.Button"))` | p.364-365 |

(Pages are Android FA.)

- **Return the declared type.** A method declared `String` needs a string back, or the app fails. (Android FA p.314)
- **Call the original constructor.** When hooking `$init`, call `this.$init(...)` first and then change fields. Note: the book's version leaves this out, which skips the real setup and can crash the app.
- **Activities.** You cannot build a working one with `$new`; find the live one with `Java.choose`. If nothing is found, the screen does not exist yet, so wait with `setTimeout` or hook `onCreate`. (Android FA p.351-354) The `onCreate` option is `(general knowledge)`.
- **"Can't toast on a thread that has not called Looper.prepare".** Wrap interface calls in `Java.scheduleOnMainThread`. (Android FA p.355-356)
- **Need a Context?** `Java.use("android.app.ActivityThread").currentApplication().getApplicationContext()`. (Android FA p.344-345)
- **Call code the app never calls.** Debug or admin methods left in the build can be run from a live instance. (Android FA p.349-356) It is a finding only if the server then does something it should refuse `(general knowledge)`.

## Client-side checks

- **Client-side checks.** If login, PIN or biometric validation happens only on the device, hook it, then see whether the server still refuses. (Tips image 009)
- **Local PIN.** Two routes: force the check to return true, or make the app's own check method test every four-digit value in a loop. The second recovers the real PIN and needs no reimplementation. (Android FA p.319, 333-334) Use your own install and never point the loop at a server `(general knowledge)`.
- **Then ask what it unlocks.** Data already decrypted on the device, or a server that trusts the client, is a bug. A skipped screen on your own rooted phone is not `(general knowledge)`.

## Root detection

- **Find it.** Many apps bundle RootBeer, sometimes renamed. Search for `RootBeer` or `isRooted`. If the names are obfuscated, search for the strings any check needs: `/system/xbin`, `su`, and names of root manager packages. Reading RootBeer's source shows what to expect. (Android FA p.338-340)
- **Bypass it.** With `RootBeer` taken from `Java.use("com.scottyab.rootbeer.RootBeer")`: `RootBeer.isRooted.implementation = function () { return false; }`. (Android FA p.341, 346-347) For several checks at once, use a public script such as `fridantiroot` from Frida CodeShare. (Android FA p.334-339) Read shared scripts before running them, because they run with the app's access `(general knowledge)`.
- **Early or native checks.** Spawn with `-f` so hooks load first, and look in `lib/*.so` if the Java hooks never fire `(general knowledge)`.
- This is a step towards testing, rarely a finding by itself `(general knowledge)`.

## Pinning and hidden traffic

- **Standard apps.** Load a combined unpinning script at launch: `frida -U -f PKG -l unpin.js`, then repeat the failing request. (Android FA p.386-387)
  Note: Android FA p.388 says pinning started with Android 7. What changed there is the default distrust of user CAs. Real pinning works on older versions too.
- **Hook the data instead.** If unpinning fails, hook where the app builds or parses its messages, for example `org.json.JSONObject`, and log contents with no proxy at all. (Android FA p.388) Apps using Gson, Moshi or protobuf need different classes; hooking OkHttp's `RealCall` is another option `(general knowledge)`.
- **Flutter.** The app code sits in native libraries, so little is left in the Java layer. Run `strings` on `libapp.so` and search for `https://` to find the API. To capture traffic, use reFlutter. (Android FA p.389-394)
  Note: the book says the same of React Native, but that normally ships its logic as `assets/index.android.bundle` (JavaScript or Hermes bytecode).
  1. `pip3 install reflutter`, then `reflutter app.apk`. Pick traffic interception and enter your proxy's IP.
  2. Sign and install the resulting `release.RE.apk`.
  3. Have the proxy listen on all interfaces, port 8083, with invisible proxying on.

  Note: reFlutter must support the app's exact engine version. If it does not, hook the certificate check inside `libflutter.so`.

## Native functions

- **Read before hooking.** JNI exports are named `Java_<package>_<Class>_<method>`. Run `strings` on the library first, since keys and URLs often show up, then read the exports in Ghidra and check calls such as `strcpy` and `memcpy`. (Android FA p.408, 416-424)
- **Hook by export name.** List exports in Ghidra or IDA. For a JNI method, `args[0]` is the environment, `args[1]` the object or class, and real parameters start at `args[2]`. (Android FA p.423, 431-434)

```js
const f = Process.getModuleByName("libndk1.so")
  .getExportByName("Java_com_example_ndk1_MainActivity_checkLic");
Interceptor.attach(f, {
  onEnter(args) {
    console.log(Java.vm.getEnv().getStringUtfChars(args[2], null).readCString());
  },
  onLeave(ret) { console.log(ret); ret.replace(ptr(1)); }
});
```

  Note: the book uses `Module.getExportByName(lib, name)`, which Frida 17 removed. The form above replaces it.
- **Library not loaded yet.** Native libraries load late, so attach after the screen opens or delay with `setTimeout`. (Android FA p.432)
- **Good targets.** Native encryption routines: the arguments show the plain text before it is encrypted. (Android FA p.435) Log first and use `ret.replace` only for boolean checks. (Android FA p.436-437)
- **No matching export.** The app may bind methods with `RegisterNatives`. Hook that to get the addresses `(general knowledge)`.

## Smali patching

Use it when hooking is blocked, or when you need a change that lasts.

1. `apktool d app.apk`. Click handlers sit in inner-class files such as `MainActivity$2.smali`; find the right one by searching a string you saw in jadx. Buttons and strings appear as numeric IDs; look the number up in the resources. (Android FA p.139, 150, 158-160, 165)
2. Change one thing: a constant string, or a branch, by swapping `if-eqz` and `if-nez`. (Android FA p.165, 173-175) An inverted check rejects the correct value, so pointing the branch at the success label is cleaner. (Android FA p.180-182)
3. `apktool b DIR`. The output is in `DIR/dist/`. (Android FA p.166-167)
4. Align, then sign: `zipalign -f 4 in.apk out.apk`, then `apksigner sign --ks key.keystore out.apk`. `uber-apk-signer` does both. (Android FA p.168, 186-187)
5. Uninstall the original first, because the signature differs. `INSTALL_PARSE_FAILED_NO_CERTIFICATES` means the file is unsigned. (Android FA p.167-168)

- Keep patched builds on your own device. Do not share them `(general knowledge)`.
- Reopen the result in jadx to check the edit before installing. (Android FA p.169, 177)

## Other tools

- **Objection** covers common Frida tasks without a script, on Android and iOS. (Android FA p.288) Useful commands `(general knowledge)`: `android hooking list activities`, `android hooking watch class_method CLASS.METHOD --dump-args --dump-return`, `android root disable`, `android keystore list`.
- **Drozer** drives components from an unprivileged app, which is closer to a real attacker than adb `(general knowledge)`: `run app.package.attacksurface PKG`, `run app.provider.finduri PKG`, `run scanner.provider.injection -a PKG`.
- **MobSF** is mainly static and has a smaller dynamic mode. (Android FA p.288)

## Proving impact

- A hook changes your own copy of the app. The report needs what follows: a server that accepts the forged request, or another app or link that reaches the same result without Frida `(general knowledge)`.
- Repeat the final request from a plain HTTP client, so that triage can reproduce it without your hooks `(general knowledge)`.

## Citations

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Tips (screenshots, by image number)
- Malware Handbook = Android Malware Handbook
- Android FA = Android Application Penetration Testing (Persian, Meysam Monsef)

## Related skills

`bugbounty-android`, `bugbounty-iot-firmware`, `bugbounty-wireless`

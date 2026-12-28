---
name: bugbounty-deserialization
description: >
  Insecure deserialization on authorized targets. Use for serialized PHP, Java, Python, Ruby and .NET objects, gadget chains, and signed blobs such as ViewState.
---

# Bug bounty: insecure deserialization

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Insecure deserialization

### What to look for

Decode large opaque blobs in cookies, hidden fields, parameters and tokens (Bootcamp p.270-271). Recognise the format:

| Platform | Signature |
|---|---|
| PHP | `O:4:"User":2:{...}` or `a:2:{...}`; base64 of an object often starts `Tz` (Bootcamp p.259, p.270) |
| Java | bytes `AC ED 00 05`, base64 `rO0`, or type `application/x-java-serialized-object` (Bootcamp p.268) |
| Python pickle | base64 starting `gASV` (example in Bootcamp p.271) |
| .NET | base64 `AAEAAAD/////`, or `__VIEWSTATE` `(general knowledge)` |
| Ruby Marshal | bytes `04 08`, base64 `BAh` `(general knowledge)` |

In source, look for `unserialize()` in PHP, `readObject()` in Java, `pickle.loads()` and `yaml.load()` in Python, and `Marshal.load()` in Ruby (Bootcamp p.270, p.364). Note: Python's `yaml.load` is unsafe only with an unsafe loader; `safe_load` is fine.

Burp's Java Deserialization Scanner extension helps spot Java cases (Tips image 68).

### How to test

1. **Is the blob checked?** Flip a harmless field, such as a display name or theme, and see whether the app accepts it. If it is signed or encrypted, changes are rejected and you need the key `(general knowledge)`.
2. **Change a value on your own account.** Edit a role, username or path field and see if behaviour changes (Bootcamp p.260-261, p.268). In PHP, update the length prefix too: `s:9:"not admin"` becomes `s:5:"admin"` (Bootcamp p.261).
3. **Look for type confusion in PHP.** Changing a string to a boolean or integer can pass loose comparisons, for example `b:1` `(general knowledge)`. The cause is `==` where `===` is needed (Attacking PHP p.24-25). In JSON input, try `true`, `0` and `[]` in place of a string on your own account `(general knowledge)`. Note: the book's sample compares `0e123456` with `admin123`, which is false in every PHP version. `0e` strings match only when both sides are `0e` plus digits, as with some hashes, and `0 == "text"` stopped being true in PHP 8.
4. **Test whether arbitrary classes load.** Send an object of a harmless standard class and compare the error with that for an unknown class `(general knowledge)`.
5. **Confirm with a callback before any command.**
   - Java: ysoserial's `URLDNS` chain causes only a DNS lookup and needs no vulnerable library `(general knowledge)`.
   - PHP: an error or timing change from a known class.

### Getting to code execution (only if the program allows)

- **PHP magic methods.** `__wakeup()` and `__destruct()` run automatically; `__toString()` runs when the object is used as a string, and `__call()` on an undefined method. Look for ones that reach dangerous functions using object properties (Bootcamp p.261-263).
- **PHP property-oriented chains.** When no single method is enough, link several classes from the codebase so that one calls the next (Bootcamp p.264-265). You need the source or a known framework. PHPGGC holds ready-made chains for common frameworks `(general knowledge)`.
- **Phar archives.** An archive carries serialized metadata. On older PHP, a file function given a `phar://` path unserializes it, so no `unserialize()` call is needed (Attacking PHP p.17-20). Look for a controllable path plus an upload; the archive can carry an image extension `(general knowledge)`. Note: PHP 8.0 stopped doing this automatically.
- **Class name from the user.** If code runs `new $class($args)` with your values, no serialized data is needed. Search constructors for file, network or evaluation calls (Attacking PHP p.14-17). Built-in classes work too: `SimpleXMLElement` can load a URL and, with the right option argument, expand external entities, which gives XXE (the class is named in Attacking PHP p.14; the options are `(general knowledge)`).
- **Java gadget chains.** Execution comes from libraries on the classpath, such as Commons Collections, Spring or Groovy (Bootcamp p.269). `java -jar ysoserial.jar <chain> '<command>'` builds the object (Bootcamp p.269). Fingerprint libraries first so you send one or two chains, not all of them.
- **Proof command.** Use a DNS lookup or `sleep 5`, once. Avoid `phpinfo()` if you can, since it prints environment secrets, although Bootcamp uses it as the standard proof (p.262-263).

Note: `Runtime.exec` in Java does not go through a shell, so pipes and `$()` fail unless you call a shell explicitly.

Take care with chains that delete or write files. A `__destruct()` method that cleans up files can damage the target (Bootcamp p.261, p.271).

- **PHP property names.** Protected properties are stored as `\0*\0name`, and the length counts the null bytes. A payload that ignores this fails silently. (WHA p.412)
- **Python check without a shell.** A class whose `__reduce__` returns a harmless call, such as a DNS lookup of your host, proves that `pickle.loads` runs. Base64 cookies are a good place to look. (WHA pp.422-425)
- **ASP.NET ViewState.** It needs either the MAC check turned off or a known `machineKey`. (WHA p.418) Blacklist3r tests a ViewState against known keys. (WHA pp.419-420) If a file read gives you `web.config`, the key may be in it; report that and ask before going further.

### Bypasses

- **Blocked classes.** Removing well-known gadget classes is not a full fix, because other libraries offer more (Bootcamp p.270). Say so in the report rather than cycling through many chains on a live system.
- **Hidden encoding.** Blobs may be base64, URL-encoded, hex or gzip-compressed. Look for the signature after each layer (Bootcamp p.268 notes varied encodings; gzip and hex are `(general knowledge)`).

### Proving impact

- Login or role bypass through a changed object is a valid finding without code execution (Bootcamp p.271).
- Impact drops when the entry point is obscure, or needs a login or high privilege (Bootcamp p.271). State the access required.
- Include the original object, the changed object, and the command that built it.

## Paid report pattern: leaked signing key

Michiel Prins found a Rails `secret_key_base` in a public repository and forged a session cookie that ran code. Algolia, $500, H1 134321. (Real-World pp.254-256)

1. Search the organisation's repositories, and its staff's, for `secret_key_base`, including old commits. (Tool used: Gitrob, Real-World p.254; old commits `(general knowledge)`)
2. A cookie shaped `base64--hex` is signed by Rails. (Real-World p.255)
3. Check the key offline first: recompute the signature of your own cookie. A match already proves the leak, without sending anything. `(general knowledge)`
4. Code execution needs the old Marshal cookie format. Newer Rails uses JSON, where a key still lets you forge session values. `(general knowledge)`

### False positives

- A stack trace naming a deserialization class shows a parser was reached, not that you control types `(general knowledge)`.
- Serialized data that is signed and rejected when altered is not a finding `(general knowledge)`.
- JSON is normally plain data. It matters only when the library reads a type field such as `@type` or `$type` `(general knowledge)`.

## .NET XmlSerializer

`XmlSerializer` needs the type when it is built. If the code reads the type name from the input and builds the serializer from it, the attacker picks the class. It only handles public fields and properties. (WEB-300 pp.189-196)

## Chains

- **PHP object injection to SQL injection** when a gadget builds a query from an object property (Bootcamp p.265-267).
- **Leaked signing key to deserialization:** a key found elsewhere can make a signed blob editable, as with .NET ViewState `(general knowledge)`.

## Citations

- WEB-300 = OffSec Advanced Web Attacks and Exploitation (OSWE course book)

Page numbers are PDF pages. Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

- Bootcamp = Bug Bounty Bootcamp (Vickie Li)
- Tips (screenshots, by image number)
- Attacking PHP
- Real-World = Real-World Bug Hunting (Peter Yaworski), 458-page PDF
- WAHH2 = The Web Application Hacker's Handbook, 2nd edition (Stuttard, Pinto, 2011), 914-page PDF
- WHA = Web Hacking Arsenal (Rafay Baloch, CRC Press, 2025), 578-page PDF

## Related skills

`bugbounty-sql-injection`, `bugbounty-ssrf`, `bugbounty-rce`, `bugbounty-ssti`, `bugbounty-path-traversal`, `bugbounty-file-upload`, `bugbounty-xxe`, `bugbounty-request-smuggling`, `bugbounty-http-headers`, `bugbounty-parser-waf`, `bugbounty-other-injection`

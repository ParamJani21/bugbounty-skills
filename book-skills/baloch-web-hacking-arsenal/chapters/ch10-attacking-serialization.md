# Chapter 10: Attacking Serialization

## Core Idea
Rebuilding an object from user data can run code already in the app. That existing code is the gadget (pp.404-433).

## Frameworks Introduced
- **PHP**: find `unserialize()` on input, then a class whose magic method does something useful (pp.407-413).
- **.NET ViewState**: is the MAC checked, and is the machine key known? (pp.417-420).
- **Python**: `pickle.loads` runs what `__reduce__` returns (pp.421-426).
- **Java**: DNS lookup first, command gadget only after that (pp.428-432).

## Reference Tables
| Sign | Means |
|---|---|
| `AC ED 00 05`, or base64 starting `rO0` | Java object (p.432) |
| `application/x-java-serialized-object` | Java object (p.433) |
| `__VIEWSTATE` | ASP.NET page state (p.418) |

## Worked Example
SugarCRM read `rest_data` with `unserialize()`. The `SugarCacheFile` destructor writes a file, so its name and content were set in the object (pp.409-413).

## Key Takeaways
1. Protected PHP properties need null bytes and `*` before the name (p.412).
2. `Runtime.exec` does not understand pipes or redirects (p.430).

## Connects To
- **Ch 6**: reading web.config for the key.

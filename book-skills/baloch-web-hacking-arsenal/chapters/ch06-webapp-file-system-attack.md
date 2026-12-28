# Chapter 6: Webapp File System Attack

## Core Idea
File paths and uploads under user control lead to reading, writing or running files (pp.258-290).

## Frameworks Introduced
- **From inclusion to code**: web log, SSH log, PHP filter chain, temporary upload with `phpinfo()` (pp.266-273).
- **Upload checks one by one**: client side, extension list, server config file, type, magic bytes, parser (pp.280-289).

## Reference Tables
| Check | Bypass |
|---|---|
| browser script | change the name in the proxy (p.280-281) |
| blocked extensions | other extensions of the same language (p.283) |
| all PHP extensions | `.htaccess` that maps your own extension (p.283-284) |
| type header | send an image type (p.284-285) |
| magic bytes | code in EXIF, or added at the end (p.286-288) |

## Worked Example
A download page returned its own source. That named a configuration file, and the same bug returned it with database credentials (pp.274-275).

## Key Takeaways
1. Path in the URL, not only in parameters: keep `../` with `--path-as-is` (p.261).
2. One endpoint read a file and saved the content under a name you choose (pp.263-264).
3. An image library can be the bug (pp.288-290).

## Connects To
- **Ch 4**: XSS by upload.

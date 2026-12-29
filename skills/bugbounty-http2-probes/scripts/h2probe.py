#!/usr/bin/env python3
"""Single-request HTTP/2 downgrade probes. Authorized targets only.

Usage: h2probe.py [--insecure] HOST[:PORT] ...
WAIT on a probe with a fast control is a lead. closed, reset and 400 mean refused.
"""
import socket
import ssl
import struct
import sys
import time

WAIT = 6
STATIC = {8: "200", 9: "204", 10: "206", 11: "304", 12: "400", 13: "404", 14: "500"}
DIGITS = {**{format(i, "05b"): str(i) for i in range(3)}, **{format(22 + i, "06b"): str(i) for i in range(3, 10)}}
PROBES = [
    ("control", [("content-length", "3")], b"a=1"),
    ("H2.TE", [("transfer-encoding", "chunked")], b"1\r\nA\r\n"),
    ("H2.CL", [("content-length", "9")], b"a=1"),
    ("TE-CRLF", [("x-probe", "a\r\ntransfer-encoding: chunked")], b"1\r\nA\r\n"),
    ("CRLF", [("x-probe", "a\r\nx-probe-b: b")], b"a=1"),
    ("LF", [("x-probe", "a\nx-probe-b: b")], b"a=1"),
]


def frame(kind, flags, stream, payload):
    return struct.pack(">I", len(payload))[1:] + bytes([kind, flags]) + struct.pack(">I", stream) + payload


def text(value):
    raw = value.encode("latin1")
    if len(raw) > 126:
        raise ValueError("value too long for this small encoder")
    return bytes([len(raw)]) + raw


def status(block):
    """Read :status from the start of an HPACK block."""
    while block and block[0] & 0xE0 == 0x20:  # table size update
        block = block[1:]
    if not block:
        return "?"
    if block[0] & 0x80:
        return STATIC.get(block[0] & 0x7F, "?")
    if block[0] & 0x3F in STATIC or block[0] & 0x0F in STATIC:
        size, raw = block[1] & 0x7F, block[2:2 + (block[1] & 0x7F)]
        if not block[1] & 0x80:
            return raw.decode("latin1")
        bits, out, part = "".join(format(b, "08b") for b in raw), "", ""
        for bit in bits:
            part += bit
            if part in DIGITS:
                out, part = out + DIGITS[part], ""
            if len(out) == 3:
                return out
    return "?"


def probe(host, port, extra, body, insecure):
    context = ssl.create_default_context()
    if insecure:
        context.check_hostname, context.verify_mode = False, ssl.CERT_NONE
    context.set_alpn_protocols(["h2"])
    try:
        with context.wrap_socket(socket.create_connection((host, port), 5), server_hostname=host) as conn:
            if conn.selected_alpn_protocol() != "h2":
                return "no h2"
            headers = [(":method", "POST"), (":scheme", "https"), (":path", "/h2-probe"), (":authority", host),
                       ("user-agent", "Mozilla/5.0"), ("content-type", "application/x-www-form-urlencoded")] + extra
            block = b"".join(b"\0" + text(k) + text(v) for k, v in headers)
            start = time.time()
            conn.sendall(b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n" + frame(4, 0, 0, b"")
                         + frame(1, 4, 1, block) + frame(0, 1, 1, body))
            data = b""
            while (left := WAIT - (time.time() - start)) > 0:
                conn.settimeout(left)
                try:
                    chunk = conn.recv(8192)
                except TimeoutError:
                    break
                took = f"/{time.time() - start:.1f}s"
                if not chunk:
                    return "closed" + took
                data += chunk
                while len(data) >= 9 and len(data) >= 9 + int.from_bytes(data[:3], "big"):
                    size, kind, flags = int.from_bytes(data[:3], "big"), data[3], data[4]
                    stream = int.from_bytes(data[5:9], "big") & 0x7FFFFFFF
                    payload, data = data[9:9 + size], data[9 + size:]
                    if kind == 4 and not flags & 1:
                        conn.sendall(frame(4, 1, 0, b""))
                    elif kind == 1 and stream == 1:
                        return status(payload) + took
                    elif kind == 3:
                        return "reset" + took
                    elif kind == 7:
                        return "goaway" + took
            return "WAIT"
    except OSError as error:
        return f"NOT TESTED ({type(error).__name__})"


def main():
    args = [a for a in sys.argv[1:] if a != "--insecure"]
    if not args:
        sys.exit(__doc__)
    for target in args:
        host, _, port = target.partition(":")
        print(target)
        for name, extra, body in PROBES:
            result = probe(host, int(port or 443), extra, body, "--insecure" in sys.argv)
            print(f"  {name:8} {result}", flush=True)
            if name == "control" and (result == "no h2" or result == "WAIT" or result.startswith("NOT")):
                print("  skipped: the control did not work")
                break
            time.sleep(0.5)


if __name__ == "__main__":
    main()

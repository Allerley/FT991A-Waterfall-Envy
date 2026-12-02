#!/usr/bin/env python3
"""Tiny IPS tool (no dependencies).

  python3 -I ips.py make  STOCK.bin PATCHED.bin OUT.ips
  python3 -I ips.py apply STOCK.bin PATCH.ips   OUT.bin

'apply' refuses to run on anything but the stock Yaesu TFT_AH067M_V02-00.bin
and checks the result against the tested hash of Waterfall Envy Lite, Full or Classic Spectrum.
"""
import hashlib, sys

STOCK_SHA = "7df2119ce0d9b9074b1a0720bc20bf6f0189696884b2a8cc069fdf5104582fd4"
PATCHED_SHAS = {
    "Lite": "0f8ef5e32f7c7f25b4d2713621278d74e40151bd6477e7f87feec32a9ea398d6",
    "Full": "0b0c101f5e100340c21b9ecc0b7c5e39292d12d580d8ea0d79f9afa9e35eff01",
    "Classic Spectrum": "8be572e91eed87a17448813f630b6171de7fa5d8980527d0851eca5f56fceba4",
}


def sha(b): return hashlib.sha256(b).hexdigest()


def make(a, b):
    assert len(a) == len(b) and len(a) < 0x454F46
    out, i, n = bytearray(b"PATCH"), 0, len(a)
    while i < n:
        if a[i] == b[i]:
            i += 1
            continue
        j = i
        while j < n and (j - i < 0xFFFF) and (a[j] != b[j] or
              (j + 1 < n and a[j + 1] != b[j + 1])):
            j += 1                      # merge runs separated by one equal byte
        out += i.to_bytes(3, "big") + (j - i).to_bytes(2, "big") + b[i:j]
        i = j
    return bytes(out + b"EOF")


def apply(a, p):
    assert p[:5] == b"PATCH", "not an IPS file"
    d, i = bytearray(a), 5
    while p[i:i + 3] != b"EOF":
        off = int.from_bytes(p[i:i + 3], "big")
        ln = int.from_bytes(p[i + 3:i + 5], "big")
        i += 5
        if ln == 0:                      # RLE record
            rl = int.from_bytes(p[i:i + 2], "big")
            d[off:off + rl] = p[i + 2:i + 3] * rl
            i += 3
        else:
            d[off:off + ln] = p[i:i + ln]
            i += ln
    return bytes(d)


def main():
    if len(sys.argv) != 5 or sys.argv[1] not in ("make", "apply"):
        sys.exit(__doc__)
    mode, x, y, z = sys.argv[1:]
    A, B = open(x, "rb").read(), open(y, "rb").read()
    if mode == "make":
        open(z, "wb").write(make(A, B))
        print("wrote", z)
        return
    if sha(A) != STOCK_SHA:
        sys.exit("Input is not the stock TFT_AH067M_V02-00.bin (SHA-256 mismatch). Refusing.")
    R = apply(A, B)
    which = [k for k, v in PATCHED_SHAS.items() if v == sha(R)]
    if not which:
        sys.exit("Result does not match a tested hash (Lite, Full or Classic Spectrum). Not writing.")
    open(z, "wb").write(R)
    print("wrote", z, "(Waterfall Envy %s) sha256" % which[0], sha(R))


if __name__ == "__main__":
    main()

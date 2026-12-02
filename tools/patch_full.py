#!/usr/bin/env python3
"""
FT-991A TFT firmware (TFT_AH067M_V02-00.bin) - Waterfall Envy (Full): smaller frequency digits,
labels moved beside the digits and the whole top band pulled up 16 rows, on top of the Lite
meter/scope changes.

Tested on one FT-991A (TFT V02-00, Main V02-07); see the README for results and risks.

Differences from Waterfall Envy Lite (scope main screen):
  * main frequency digits use the 22x21 glyph set (same height as the VFO-B display); the decimal
    point is rebuilt at 7x21; digits start at x=81 and sit at y=16; the last two digits use the
    15x17 glyph set of the VFO-B display, bottom aligned
  * the MULTI-knob label (MCH, DNR, SQL ...) and the AMP/IPO label move next to the digits
    (x=41, y=18); the MIC gauge, info row (CLAR/SPLIT/VFO-B), VFO-B digits and everything under
    them move up
  * the info row, the box, meter, markers and scope frame move up 16 rows in total; the frame
    grows by 16 rows (WATER FALL mode = 20 spectrum rows + divider + 66 waterfall rows;
    SPECTRUM mode = 87 rows); the waterfall buffer moves into the freed flash area
  * soft keys are untouched

Usage:  python3 -I patch_full.py INPUT.bin OUTPUT.bin [SPECTRUM_ROWS]

SPECTRUM_ROWS defaults to 20 (Waterfall Envy Full: waterfall 66). Giving 29 (the stock height)
builds the "Classic Spectrum" variant with a 57-row waterfall; everything else is identical.
"""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import img10

ORIG_SHA256 = "7df2119ce0d9b9074b1a0720bc20bf6f0189696884b2a8cc069fdf5104582fd4"
BASE = 0x0C000000
TAB = 0x0C0F34F8                  # image pointer table (1024 x u32)
STRIDE = 598                      # 299 px * 2 bytes
WF_BUF = 0x0C3146B8               # waterfall buffer address is unchanged
OLD_SPEC_BUF = 0x0C318A76
OLD_SPECONLY_BUF = 0x0C374888
KEY = 0xF81F                      # colour key (transparent)
DY = 16                           # rows gained under the top bar (info row and below)
TB = 12                           # of which the top band (digits, gauge, labels) gives up beyond patch D1
Y0_OLD, Y0 = 137, 129 - DY        # scope frame top: before / after
MY = 90 - DY                      # meter content y
MSH = 8                           # rows removed from the meter

def off(a): return a - BASE
def be16(d, o): return int.from_bytes(d[o:o + 2], "big")
def be32(d, o): return int.from_bytes(d[o:o + 4], "big")
def put16(d, o, v): d[o:o + 2] = v.to_bytes(2, "big")
def put32(d, o, v): d[o:o + 4] = v.to_bytes(4, "big")
def mov_imm(reg, imm): return 0xE000 | (reg << 8) | (imm & 0xFF)
def align4(x): return (x + 3) & ~3


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    S = int(sys.argv[3]) if len(sys.argv) > 3 else 20      # spectrum rows
    if not 10 <= S <= 29:
        sys.exit("SPECTRUM_ROWS must be between 10 and 29")
    H = 73 + DY                   # frame rows
    W = H - 3 - S                 # waterfall rows
    N = H - 2                     # spectrum-only rows / marker-line rows
    BOXY = 87 - DY                # background box top
    BOX_H = 205 - BOXY            # box bottom stays at y=205 (2 rows under the frame)
    orig = open(src, "rb").read()
    if hashlib.sha256(orig).hexdigest() != ORIG_SHA256:
        sys.exit("Input is not the exact original TFT_AH067M_V02-00.bin - refusing.")
    d = bytearray(orig)
    log = []

    # ---------------------------------------------------------------- helpers
    def hdr_addr(idx): return be32(orig, off(TAB + 4 * idx))
    def hdr(idx):
        p = off(hdr_addr(idx))
        return p, be16(orig, p), be16(orig, p + 2), be16(orig, p + 4), be32(orig, p + 12), off(be32(orig, p + 16))
    def decode(idx):
        p, t, w, h, sz, dp = hdr(idx)
        return img10.decode10(bytes(orig[dp:dp + sz]), w, h), t, w, h

    # ---- free region: the 8 frame blocks (data|hdr chain), 308,576 bytes -----
    order = [825, 827, 828, 829, 830, 831, 832, 826]
    R0 = off(be32(orig, off(hdr_addr(825)) + 16))
    pos = R0
    for i in order:
        p, t, w, h, sz, dp = hdr(i)
        assert (t, w, h, sz) == (3, 316, 61, 38552) and dp == pos and p == pos + 38552, "frame chain"
        pos = p + 20
    R1 = pos
    assert BASE + R1 == 0x0C0E3F80
    d[R0:R1] = bytes(R1 - R0)
    cur = [R0]
    def alloc(n):
        a = align4(cur[0]); cur[0] = a + n
        assert cur[0] <= R1, "region exhausted"
        return a

    def set_image(idx, rows, hp=None):
        """encode rows, store in the free region, update the (existing) header in place"""
        enc = img10.encode10(rows)
        a = alloc(len(enc)); d[a:a + len(enc)] = enc
        p = off(hdr_addr(idx)) if hp is None else hp
        put16(d, p + 4, len(rows)); put32(d, p + 12, len(enc)); put32(d, p + 16, BASE + a)
        return p, a, len(enc)

    # ---------------------------------------------------------- 1. code sites
    def p_mov(a, reg, old, new):
        o = off(a)
        if be16(d, o) != mov_imm(reg, old): sys.exit("Unexpected opcode at %08X" % a)
        assert -128 <= new <= 127
        put16(d, o, mov_imm(reg, new)); log.append("mov  %08X r%-2d #%d -> #%d" % (a, reg, old, new))
    def p_m20(a, reg, old, new):
        o = off(a)
        if be16(d, o) != (reg << 8) or be16(d, o + 2) != old: sys.exit("Unexpected movi20 at %08X" % a)
        put16(d, o + 2, new); log.append("movi20 %08X r%-2d #%d -> #%d" % (a, reg, old, new))
    def p_pool(a, old, new):
        o = off(a)
        if be32(d, o) != old: sys.exit("Unexpected pool word at %08X" % a)
        put32(d, o, new)

    # waterfall-mode spectrum + waterfall update loops (29 -> S, 28 -> W-1)
    for a, r, old, new in [
        (0x0C015D02, 4, 29, S), (0x0C015D2E, 7, 28, S - 1),
        (0x0C015D88, 7, 29, S), (0x0C015D92, 7, 29, S), (0x0C015DF6, 7, 29, S),
        (0x0C015E14, 7, 29, S), (0x0C015E1E, 7, 29, S), (0x0C015E7E, 7, 29, S),
        (0x0C015F46, 7, 28, W - 1), (0x0C015F4E, 2, 28, W - 1),
        (0x0C015F62, 2, 28, W - 1), (0x0C015F82, 7, 28, W - 1)]:
        p_mov(a, r, old, new)
    # spectrum-only update (59 -> N, 58 -> N-1)
    for a, r, old, new in [
        (0x0C015AFE, 4, 59, N), (0x0C015B2A, 7, 58, N - 1), (0x0C015B44, 7, 59, N),
        (0x0C015B4E, 7, 59, N), (0x0C015BB2, 7, 59, N), (0x0C015BD0, 7, 59, N),
        (0x0C015BDA, 7, 59, N), (0x0C015C3A, 7, 59, N)]:
        p_mov(a, r, old, new)
    # scope frame function: heights and y positions
    for a, r, old, new in [(0x0C015902, 13, 61, H), (0x0C01592A, 13, 29, S), (0x0C015952, 13, 29, W),
                           (0x0C01598C, 13, 61, H), (0x0C0159B4, 13, 59, N), (0x0C00A6B8, 13, 61, H)]:
        p_mov(a, r, old, new)
    for a, r, old, new in [(0x0C015914, 13, 137, Y0), (0x0C01593C, 13, 138, Y0 + 1),
                           (0x0C015964, 13, 168, Y0 + S + 2), (0x0C01599E, 13, 137, Y0),
                           (0x0C0159C8, 13, 138, Y0 + 1), (0x0C00A6C8, 13, 137, Y0)]:
        p_m20(a, r, old, new)
    # labels, centre marker lines, R/T markers
    for a, r, old, new in [(0x0C01539E, 9, 187, Y0 + H - 11), (0x0C0153DA, 9, 187, Y0 + H - 11),
                           (0x0C01551C, 1, 140, Y0 + 3), (0x0C01555E, 9, 140, Y0 + 3),
                           (0x0C015600, 9, 138, Y0 + 1), (0x0C015646, 9, 138, Y0 + 1),
                           (0x0C015742, 9, 129, Y0 - 8), (0x0C01577E, 9, 129, Y0 - 8),
                           (0x0C0157C0, 9, 129, Y0 - 8), (0x0C015806, 9, 129, Y0 - 8)]:
        p_m20(a, r, old, new)
    p_mov(0x0C0155F0, 9, 59, N); p_mov(0x0C015636, 9, 59, N)
    # meter: draw height 38 -> 30
    MH = 38 - MSH
    for a, r in [(0x0C00A63C, 12), (0x0C00AD82, 11), (0x0C014FD0, 12), (0x0C0150DC, 12)]:
        p_mov(a, r, 38, MH)
    # background boxes
    # scope-screen box (image 124): draw height > 127 needs movi20, so the 13 words that push the draw
    # arguments are rewritten (x=0 comes from r6 which also supplies the 0 argument; y=BOXY in r7)
    bo = off(0x0C00AC92)
    exp = [0xEB00, 0x2FB6, mov_imm(11, 115), 0x2FB6, 0x0B00, 320, 0x2FB6]
    assert [be16(d, bo + 2 * i) for i in range(7)] == exp, "box draw args changed"
    fp = [be16(d, bo + 2 * i) for i in range(7, 10)]           # sts fpscr,r2 / and r14,r2 / lds r2,fpscr
    assert fp == [0x026A, 0x22E9, 0x426A], "fpscr words"
    assert be16(d, bo + 20) == mov_imm(7, 87) and be16(d, bo + 22) == 0xE600
    new = [0xE600, 0x2F66, 0x0B00 | ((BOX_H >> 16) << 4), BOX_H & 0xFFFF, 0x2FB6, 0x0B00, 320, 0x2FB6] \
          + fp + [mov_imm(7, BOXY)]
    assert len(new) == 12
    for i, w in enumerate(new): put16(d, bo + 2 * i, w)
    log.append("box draw args rewritten: h=%d y=%d" % (BOX_H, BOXY))
    BOX145_H = 44 - MSH + DY
    p_mov(0x0C00A596, 12, 50, BOX145_H)         # meter-only screen box (image 145)

    p_mov(0x0C00A5A6, 7, 87, BOXY)              # meter-only screen box y
    for a in (0x0C00AD94, 0x0C00A64E, 0x0C014FE0, 0x0C0150EC):   # meter content y
        p_mov(a, 7, 90, MY)

    # ------------------------------------------ info row (y 59..86) up by DY
    INFO_Y = [(0xC009BE8, 62), (0xC009C5A, 62), (0xC009C9A, 62), (0xC009CF8, 74), (0xC009D30, 74),
              (0xC009D68, 74), (0xC009DBC, 74), (0xC009DF4, 74), (0xC009E54, 62), (0xC009E8C, 62),
              (0xC009EC4, 62), (0xC009EFC, 62), (0xC009F6E, 74), (0xC009FA6, 74), (0xC009FDE, 74),
              (0xC00A028, 74), (0xC00A06E, 74), (0xC00A110, 62), (0xC00A1F0, 72), (0xC00A248, 62),
              (0xC00A294, 75), (0xC00A2E4, 75), (0xC00A334, 75), (0xC00A3B2, 62), (0xC00A434, 66),
              (0xC00A45A, 72), (0xC00A4DE, 72),
              (0xC014870, 63), (0xC0148CE, 63), (0xC01492C, 63), (0xC0149A8, 63), (0xC014A0E, 63),
              (0xC014A80, 63), (0xC014ACA, 63), (0xC014B22, 63), (0xC014B80, 63), (0xC014BD8, 63),
              (0xC014C36, 67), (0xC014C8E, 67), (0xC014D8E, 63), (0xC014DF4, 63), (0xC014E42, 63),
              (0xC014E74, 67), (0xC014EA8, 67)]
    for a, old in INFO_Y:
        p_mov(a, 7, old, old - DY)
    p_mov(0x0C00A3C4, 12, 66, 66 - DY)           # memory-tag text row (text draw argument)
    # erase rectangles of the info row: top 59 -> 45 (gauge ends at y=44), bottom 86 -> 70
    for a in (0x0C009B84, 0x0C00A0BA):
        p_mov(a, 6, 59, 57 - TB)
    for a in (0x0C009B74, 0x0C00A0A6):
        p_mov(a, 12, 86, 86 - DY)

    # --------------------------------- frequency digits: 22x21 glyphs, left aligned
    for a in (0x0C013918, 0x0C013BE0):
        p_pool(a, 0x0C37D7C0, 0x0C37D7E8)         # use the small-digit index table for the main digits
    # (h_site, w_site, y_site, x_site, x_old, x_new, w_new, kind)
    for h_a, w_a, y_a, x_a, x_old, x_new, w_new, kind in [
            (0x013762, 0x013766, 0x013772, 0x013774, 45, 81, 22, "mov"),
            (0x0137BC, 0x0137C0, 0x0137CC, 0x0137CE, 45, 81, 22, "mov"),
            (0x013816, 0x01381A, 0x013826, 0x013828, 79, 104, 22, "mov"),
            (0x013870, 0x013874, 0x013880, 0x013882, 79, 104, 22, "mov"),
            (0x0138D2, 0x0138D6, 0x0138E2, 0x0138E4, 113, 127, 22, "mov"),
            (0x013954, 0x013958, 0x013964, 0x013966, 113, 127, 22, "mov"),
            (0x01399A, 0x01399E, 0x0139AA, 0x0139AC, 146, 150, 7, "m20"),     # decimal point
            (0x0139F2, 0x0139F6, 0x013A02, 0x013A04, 157, 158, 22, "m20"),
            (0x013A50, 0x013A54, 0x013A60, 0x013A62, 191, 181, 22, "m20"),
            (0x013AA8, 0x013AAC, 0x013AB8, 0x013ABA, 225, 204, 22, "m20")]:
        p_mov(0x0C000000 + h_a, 12, 31, 21); p_mov(0x0C000000 + w_a, 12, 32, w_new)
        p_mov(0x0C000000 + y_a, 7, 18, 16)
        (p_mov if kind == "mov" else p_m20)(0x0C000000 + x_a, 6 if kind == "mov" else 12, x_old, x_new)
    # 10 Hz / 1 Hz digits: use the 15x17 glyph set of the VFO-B small digits (table 0x0C37D838), bottom aligned
    p_pool(0x0C013BF4, 0x0C37D7E8, 0x0C37D838)
    for a, old, new in [(0x0C013B18, 259, 227), (0x0C013B70, 282, 243)]:
        p_m20(a, 12, old, new)
    p_mov(0x0C013B16, 7, 28, 20); p_mov(0x0C013B6E, 7, 28, 20)   # y = 16 + 21 - 17
    for h_a, w_a in [(0x0C013B06, 0x0C013B0A), (0x0C013B5E, 0x0C013B62)]:
        p_mov(h_a, 12, 21, 17); p_mov(w_a, 12, 22, 15)
    p_m20(0x0C009714, 12, 260, 228)               # small label above the last two digits
    p_mov(0x0C009712, 7, 18, 6)
    # AMP/IPO label (image drawn at 0,45): beside the digits
    p_mov(0x0C013D5E, 7, 45, 18); p_mov(0x0C013D60, 6, 0, 41)
    # MIC gauge: image y 53 -> 41, clear rectangles y0 54 -> 42, y1 55 -> 43
    for a in (0x0C013E14, 0x0C013EE2, 0x0C014058): p_mov(a, 7, 53, 53 - TB)
    for a in (0x0C013EA2, 0x0C013F80, 0x0C013FDE, 0x0C01410A, 0x0C014168): p_mov(a, 6, 54, 54 - TB)
    p_mov(0x0C013E94, 7, 55, 55 - TB)
    for a in (0x0C013F70, 0x0C013FC8, 0x0C0140F6, 0x0C014152): p_mov(a, 13, 55, 55 - TB)
    # top bar background gradients (images 11..17): rows move up TB, black rows fill the bottom
    for i in range(11, 18):
        rows, t, w, h = decode(i)
        assert (w, h) == (320, 59), (i, w, h)
        set_image(i, rows[TB:] + [[0] * 320 for _ in range(TB)])
    log.append("top bar backgrounds 11..17 shifted up %d rows" % TB)
    # decimal point image 35: 10x31 -> 7x21 (coverage resample, same grey background)
    rows35, t35, w35, h35 = decode(35)
    assert (t35, w35, h35) == (10, 10, 31)
    def cov(v):
        r, g, b = (v >> 11) & 31, (v >> 5) & 63, v & 31
        assert abs(g - 2 * r - 1) <= 3 and abs(b - r) <= 1 or v == 0x632C, "dot pixel %04X not a grey ramp" % v
        return min(1.0, max(0.0, (r - 12) / 19.0))
    src = [[cov(v) for v in (rows35[y] or [0x632C] * 10)] for y in range(31)]
    dot = []
    for y in range(21):
        y0, y1 = y * 31 / 21, (y + 1) * 31 / 21
        row = []
        for x in range(7):
            x0, x1 = x * 10 / 7, (x + 1) * 10 / 7
            tot = wsum = 0.0
            for sy in range(int(y0), min(31, int(y1) + 1)):
                wy = min(sy + 1, y1) - max(sy, y0)
                for sx in range(int(x0), min(10, int(x1) + 1)):
                    wx = min(sx + 1, x1) - max(sx, x0)
                    if wx > 0 and wy > 0: tot += src[sy][sx] * wx * wy; wsum += wx * wy
            c = tot / wsum
            r = round(12 + c * 19); g = round(25 + c * 38); b = r
            row.append((r << 11) | (g << 5) | b)
        dot.append(row)
    p35, a35, n35 = set_image(35, dot)
    put16(d, p35 + 2, 7)
    log.append("digits: 22x21 glyphs left aligned at x=81, y=16 (pitch 23); decimal point image 35 -> 7x21")

    # ------------------------------------------------- 2. meter image rebuild
    XB = 40                                                    # blank columns 38..41 separate label / scale
    REM_S = {0, 11, 13, 17, 20, 26, 28, 37}                    # removed rows, scale area (x >= 40)
    REM_L = {0, 1, 2, 17, 20, 35, 36, 37}                      # removed rows, label column (x < 40)
    KS = [r for r in range(38) if r not in REM_S]
    KL = [r for r in range(38) if r not in REM_L]
    assert len(KS) == len(KL) == MH
    BG, BAR = [136, 137, 138, 139, 140, 141], [126, 129, 134, 135, 142, 143]
    for i in BG + BAR:
        rows, t, w, h = decode(i)
        assert (w, h) == (314, 38)
        new = []
        for n in range(MH):
            l, s = rows[KL[n]], rows[KS[n]]
            if l is None and s is None:
                new.append(None); continue
            fill = 0 if t == 1 else KEY
            new.append((l[:XB] if l else [fill] * XB) + (s[XB:] if s else [fill] * (314 - XB)))
        # lossless checks: rows removed from the label column must be blank there
        for r in REM_L:
            row = rows[r]
            assert row is None or all(v in (0, KEY) for v in row[:XB]), "label column row %d not blank in %d" % (r, i)
        if i in BAR:                                           # bar zone rows are identical -> removing 2 is lossless
            z = [rows[r] for r in range(16, 22)]
            assert all(x == z[0] for x in z), "bar rows differ in image %d" % i
        set_image(i, new)
    log.append("meter images rebuilt: %d images, 38 -> %d rows" % (len(BG + BAR), MH))

    # label overlays: 144 at y=94 (src rows 4..17), 131 at y=110 (src rows 20..33); crop to 35 px wide
    def rebuild_overlay(idx, y0, y_old, y_site, h_site):
        rows, t, w, h = decode(idx)
        assert (t, w, h) == (1, 36, 14)
        span = list(range(y0, y0 + 14))
        kept = [(s, rows[s - y0]) for s in span if s in KL]
        for s in span:
            if s not in KL: assert rows[s - y0] is None or all(v == 0 for v in rows[s - y0]), "overlay row removed but not blank"
        idxs = [KL.index(s) for s, _ in kept]
        assert idxs == list(range(idxs[0], idxs[0] + len(idxs)))
        new = []
        for _, r in kept:
            if r is None: new.append(None); continue
            assert r[35] == 0, "overlay column 35 not blank"
            new.append(r[:35])
        p, a, n = set_image(idx, new)
        put16(d, p + 2, 35)
        ny = MY + idxs[0]
        p_mov(y_site, 7, y_old - 0, ny)
        p_mov(h_site, 12, 14, len(new))
        return ny, len(new)
    ny1, nh1 = rebuild_overlay(144, 4, 94, 0x0C014F08, 0x0C014EF8)
    ny2, nh2 = rebuild_overlay(131, 20, 110, 0x0C014F5C, 0x0C014F4C)
    p_mov(0x0C014EFC, 12, 36, 35); p_mov(0x0C014F50, 12, 36, 35)
    log.append("overlays: 144 -> y=%d h=%d w=35 | 131 -> y=%d h=%d w=35" % (ny1, nh1, ny2, nh2))
    # bar-zone clear rectangle: scale rows 16..21 -> new rows
    bz = [KS.index(r) for r in (16, 18, 19, 21)]
    assert bz == list(range(bz[0], bz[0] + 4))
    p_mov(0x0C015144, 6, 106, MY + bz[0]); p_mov(0x0C01513C, 12, 112, MY + bz[0] + 4)

    # image 145 (meter-only screen box): drop 8 plain interior rows
    rows, t, w, h = decode(145)
    assert (t, w, h) == (1, 320, 44) and all(rows[r] == rows[10] for r in range(4, 40))
    set_image(145, rows[:4] + [rows[4]] * (BOX145_H - 8) + rows[40:])
    # image 124 (scope-screen box): add rows so the bottom border sits 2 rows under the frame
    rows, t, w, h = decode(124)
    assert (t, w, h) == (1, 320, 115) and all(rows[r] == rows[100] for r in range(100, 110))
    grow = BOX_H - 115
    set_image(124, rows[:110] + [rows[100]] * grow + rows[110:])
    log.append("box images: 145 -> %d rows, 124 -> %d rows" % (BOX145_H, BOX_H))

    # ------------------------------------------------- 3. frames (825..832)
    def px_rows(o, n): return [[be16(orig, o + r * 632 + 2 * c) for c in range(316)] for r in range(n)]
    new_hdrs = {}
    for idx in order:
        p, t, w, h, sz, dp = hdr(idx)
        rows = px_rows(dp, 61)
        A, Bt, C, Dg, E, F, G = rows[0], rows[1], rows[2], rows[15], rows[30], rows[31], rows[59]
        assert all(rows[r] == C for r in list(range(2, 15)) + list(range(16, 30)))
        assert all(rows[r] == F for r in range(31, 59)) and rows[60] == A
        new = [A, Bt] + [Dg if r == 1 + S // 2 else C for r in range(2, S + 1)] + [E] \
              + [F] * (H - S - 4) + [G, A]
        assert len(new) == H
        enc = img10.encode10(new)
        assert img10.decode10(enc, 316, H) == new
        ha = alloc(20)
        a = alloc(len(enc)); d[a:a + len(enc)] = enc
        d[ha:ha + 20] = orig[p:p + 20]
        put16(d, ha, 10); put16(d, ha + 4, H); put32(d, ha + 12, len(enc)); put32(d, ha + 16, BASE + a)
        put32(d, off(TAB + 4 * idx), BASE + ha)
        new_hdrs[idx] = (ha, a, len(enc))
    log.append("frames 825..832: type 10, %d rows, %d bytes each, headers repacked" % (H, new_hdrs[826][2]))

    # spectrum-only frame 159: grid lines at quarter points
    rows, t, w, h = decode(159)
    cls = {c: rows[r] for c, r in (("A", 0), ("B", 1), ("C", 2), ("D", 15), ("E", 30), ("F", 59), ("G", 60))}
    assert [rows[r] for r in (15, 45)] == [cls["D"]] * 2 and all(rows[r] == cls["C"] for r in range(2, 15))
    new = [cls["A"], cls["B"]]
    for r in range(2, H - 2):
        new.append(cls["D"] if r in (round((H - 1) / 4), round(3 * (H - 1) / 4)) else
                   cls["E"] if r == round((H - 1) / 2) else cls["C"])
    new += [cls["F"], cls["G"]]
    assert len(new) == H
    set_image(159, new)

    # centre marker lines 152 (green) / 167 (red): rebuilt with N rows (period-6 dashes, solid end cap)
    for idx, color, gap in ((152, 2016, (1, 2)), (167, 63488, (4, 5))):
        rows, t, w, h = decode(idx)
        pat = lambda i: KEY if (i % 6) in gap else color
        assert [r[0] for r in rows] == [pat(i) for i in range(58)] + [color]
        set_image(idx, [[pat(i)] for i in range(N - 1)] + [[color]])
    log.append("marker lines 152/167 rebuilt at %d rows" % N)

    # ---------------------------------------- 4. buffers, descriptors, sprites
    spec_off = alloc(S * STRIDE)
    speconly_off = alloc(N * STRIDE)
    spec_addr, speconly_addr = BASE + spec_off, BASE + speconly_off
    wf_off = alloc(W * STRIDE)
    wf_addr = BASE + wf_off
    p_pool(0x0C016000, WF_BUF, wf_addr); p_pool(0x0C01622C, WF_BUF, wf_addr)
    p_pool(0x0C015FC8, OLD_SPEC_BUF, spec_addr)
    p_pool(0x0C015D48, OLD_SPECONLY_BUF, speconly_addr)
    for a, hv, ptr, newh, newp in [(0x0C26939C, 59, OLD_SPECONLY_BUF, N, speconly_addr),
                                   (0x0C2693B4, 29, WF_BUF, W, wf_addr),
                                   (0x0C2693CC, 29, OLD_SPEC_BUF, S, spec_addr)]:
        o = off(a)
        assert be16(d, o) == 12 and be16(d, o + 4) == hv and be32(d, o + 16) == ptr, "descriptor %08X" % a
        put16(d, o + 4, newh); put32(d, o + 12, newh * STRIDE); put32(d, o + 16, newp)
    log.append("buffers: spectrum %d rows @%08X, spectrum-only %d rows @%08X, waterfall %d rows @%08X"
               % (S, spec_addr, N, speconly_addr, W, wf_addr))

    def resample(sprite, m, n):
        return [sprite[round(r * (m - 1) / (n - 1)) * m + round(c * (m - 1) / (n - 1))]
                for r in range(n) for c in range(n)]
    # 29x29 waterfall-mode fill sprites -> SxS copies (originals stay untouched)
    for pool, sa in [(0x0C015D54, 0x0C0E4874), (0x0C015D58, 0x0C0E4F1C), (0x0C015D5C, 0x0C0E55C4),
                     (0x0C015D60, 0x0C0E5C6C), (0x0C015D64, 0x0C0E6314), (0x0C015D68, 0x0C0E69BC),
                     (0x0C015D6C, 0x0C0E3F80)]:
        px = [be16(orig, off(sa) + 2 * i) for i in range(29 * 29)]
        data = b"".join(v.to_bytes(2, "big") for v in resample(px, 29, S))
        a = alloc(len(data)); d[a:a + len(data)] = data
        p_pool(pool, sa, BASE + a)
    # 59x59 spectrum-only fill sprites -> NxN copies
    new59 = {}
    for pool, sa in [(0x0C015AC4, 0x0C08D000), (0x0C015AC8, 0x0C08EB4C), (0x0C015ACC, 0x0C090698),
                     (0x0C015AD0, 0x0C0921E4), (0x0C015AD4, 0x0C093D30), (0x0C015AD8, 0x0C09587C),
                     (0x0C015ADC, 0x0C08B4B4)]:
        px = [be16(orig, off(sa) + 2 * i) for i in range(59 * 59)]
        data = b"".join(v.to_bytes(2, "big") for v in resample(px, 59, N))
        a = alloc(len(data)); d[a:a + len(data)] = data
        new59[sa] = BASE + a
        p_pool(pool, sa, BASE + a)
    p_pool(0x0C015D38, 0x0C08B4B4, new59[0x0C08B4B4])
    log.append("fill sprites: 7 x %dx%d + 7 x %dx%d (copies)" % (S, S, N, N))
    log.append("free region used: %d of %d bytes" % (cur[0] - R0, R1 - R0))

    assert len(d) == len(orig)
    open(dst, "wb").write(d)
    print("\n".join(log))
    print("layout: meter %d rows | frame y=%d H=%d | spectrum S=%d, waterfall W=%d | spectrum-only N=%d"
          % (MH, Y0, H, S, W, N))
    print("wrote", dst, "sha256", hashlib.sha256(d).hexdigest())


if __name__ == "__main__":
    main()

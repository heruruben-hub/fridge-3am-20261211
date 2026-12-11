#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""One Image: The Fridge at 3 A.M.

A single 1024x1024 PNG drawn with a tiny pure-stdlib rasterizer:
inside a glowing fridge at 3 a.m., the leftovers hold a secret
round-table meeting while a milk carton stands guard.  Caught!
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


def px(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i], buf[i + 1], buf[i + 2] = c[0], c[1], c[2]
        elif a > 0:
            t = a / 255.0
            buf[i] = clamp(buf[i] * (1 - t) + c[0] * t)
            buf[i + 1] = clamp(buf[i + 1] * (1 - t) + c[1] * t)
            buf[i + 2] = clamp(buf[i + 2] * (1 - t) + c[2] * t)


def rect(x0, y0, x1, y1, c, a=255):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            px(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        for x in range(max(0, int(cx - rx)), min(W, int(cx + rx) + 1)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(x, y, c, a)


def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)


def ring(cx, cy, r, wdt, c, a=255):
    for y in range(max(0, int(cy - r - wdt)), min(H, int(cy + r + wdt) + 1)):
        for x in range(max(0, int(cx - r - wdt)), min(W, int(cx + r + wdt) + 1)):
            if abs(math.hypot(x - cx, y - cy) - r) <= wdt / 2:
                px(x, y, c, a)


def line(x0, y0, x1, y1, wdt, c, a=255):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt / 2, c, a)


def polygon(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                px(x, y, c, a)


def rrect(x0, y0, x1, y1, r, c, a=255):
    rect(x0 + r, y0, x1 - r, y1, c, a)
    rect(x0, y0 + r, x1, y1 - r, c, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c, a)


def eyes(cx, cy, dx, r=13, look=(0, 0), wide=False):
    for s in (-1, 1):
        ex = cx + s * dx
        ellipse(ex, cy, r * (1.15 if wide else 1) + 2.5,
                r * (1.35 if wide else 1.15) + 2.5, (40, 42, 54))
        ellipse(ex, cy, r * (1.15 if wide else 1), r * (1.35 if wide else 1.15),
                (252, 252, 248))
        circle(ex + look[0], cy + look[1], r * 0.48, (28, 24, 34))
        circle(ex + look[0] + 3, cy + look[1] - 4, r * 0.16, (255, 255, 255))


def mouth_o(cx, cy, r=9):
    ellipse(cx, cy, r, r * 1.25, (90, 38, 40))


def smile(cx, cy, r=16):
    for ang in range(15, 166, 4):
        a = math.radians(ang)
        circle(cx + r * math.cos(a), cy + r * 0.62 * math.sin(a), 3.2, (70, 36, 34))


def brows(cx, cy, dx, raised=0):
    line(cx - dx - 14, cy - raised, cx - dx + 14, cy - 4 - raised, 6, (52, 38, 34))
    line(cx + dx - 14, cy - 4 - raised, cx + dx + 14, cy - raised, 6, (52, 38, 34))


# ---------------------------------------------------------------- scene
def draw():
    # dark kitchen, vignette
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - 512, y - 500) / 760.0
            base = max(0.0, 1.0 - d)
            px(x, y, (clamp(8 + 26 * base), clamp(12 + 30 * base),
                      clamp(30 + 48 * base)))
    # moon + stars top corners
    circle(942, 72, 34, (238, 238, 205))
    circle(924, 60, 30, (16, 24, 52))
    for sx, sy in ((60, 210), (36, 330), (968, 220), (986, 380), (52, 560), (972, 600)):
        circle(sx, sy, 3, (210, 220, 240), 180)

    # wall clock, exactly 3:00
    circle(68, 84, 52, (30, 34, 52))
    circle(68, 84, 45, (240, 236, 220))
    for k in range(12):
        a = math.radians(k * 30)
        circle(68 + 35 * math.sin(a), 84 - 35 * math.cos(a), 3.2, (60, 58, 70))
    line(68, 84, 68, 54, 7, (40, 38, 52))          # minute hand up
    line(68, 84, 94, 84, 9, (40, 38, 52))          # hour hand at 3
    circle(68, 84, 6, (200, 60, 60))

    # fridge body
    rrect(118, 52, 906, 978, 42, (58, 66, 84))                    # outer shadow edge
    rrect(130, 62, 894, 968, 36, (196, 208, 220))                 # door frame
    rrect(158, 88, 866, 942, 24, (24, 58, 66))                    # interior
    # interior back-wall gradient, brighter near the lamp
    for y in range(88, 942):
        for x in range(158, 866):
            d = math.hypot(x - 512, y - 150) / 720.0
            glow = max(0.0, 1.0 - d) ** 1.6
            px(x, y, (clamp(22 + 86 * glow), clamp(56 + 104 * glow),
                      clamp(64 + 92 * glow)))
    # side walls shading
    rect(158, 88, 196, 942, (10, 30, 40), 120)
    rect(828, 88, 866, 942, (10, 30, 40), 120)

    # lamp + light cone
    polygon([(512, 150), (238, 700), (786, 700)], (255, 240, 180), 34)
    polygon([(512, 150), (330, 700), (694, 700)], (255, 244, 196), 30)
    rrect(452, 96, 572, 128, 14, (120, 130, 140))
    ellipse(512, 140, 52, 26, (255, 246, 200))
    ellipse(512, 140, 92, 44, (255, 240, 175), 70)
    ellipse(512, 140, 150, 70, (255, 240, 175), 34)

    def shelf(y):
        rect(178, y, 846, y + 10, (170, 205, 215), 200)
        rect(178, y + 10, 846, y + 16, (90, 130, 145), 160)

    # ---- top shelf: jars having a quiet party -------------------------
    # pickle jar
    rrect(222, 238, 306, 362, 16, (150, 200, 170), 150)
    for gx, gy in ((248, 300), (282, 322), (258, 340)):
        ellipse(gx, gy, 15, 30, (74, 150, 74))
    rect(218, 222, 310, 244, (196, 70, 60))
    eyes(264, 288, 20, 11, wide=True)
    mouth_o(264, 318, 7)
    # jam jar with party hat
    rrect(348, 262, 424, 362, 14, (190, 60, 86))
    rect(344, 244, 428, 266, (240, 200, 90))
    polygon([(386, 188), (360, 246), (412, 246)], (90, 170, 230))
    polygon([(374, 218), (398, 218), (386, 188)], (255, 220, 90))
    circle(386, 186, 10, (255, 120, 160))
    eyes(386, 306, 19, 11, wide=True)
    smile(386, 326, 13)
    # sleeping cheese wedge
    polygon([(492, 362), (632, 362), (632, 282)], (248, 196, 72))
    for hx, hy, hr in ((590, 330, 15), (548, 348, 10), (612, 306, 9)):
        circle(hx, hy, hr, (224, 160, 48))
    line(540, 322, 562, 322, 6, (90, 62, 30))       # closed eye
    line(586, 322, 608, 322, 6, (90, 62, 30))
    ellipse(574, 342, 9, 6, (120, 74, 34))
    for i, (zx, zy, zs) in enumerate(((640, 268, 10), (666, 238, 13), (698, 202, 16))):
        line(zx - zs, zy - zs, zx + zs, zy - zs, 5, (210, 230, 245))
        line(zx + zs, zy - zs, zx - zs, zy + zs, 5, (210, 230, 245))
        line(zx - zs, zy + zs, zx + zs, zy + zs, 5, (210, 230, 245))
    # soda can, sunglasses cool
    rrect(716, 238, 792, 362, 14, (64, 160, 220))
    rect(716, 238, 792, 262, (205, 215, 222))
    rect(716, 300, 792, 330, (240, 240, 240), 170)
    rrect(726, 282, 752, 302, 6, (26, 26, 34))
    rrect(758, 282, 784, 302, 6, (26, 26, 34))
    smile(754, 318, 13)
    shelf(362)

    # ---- main shelf: the round-table meeting --------------------------
    # characters behind the table (drawn first, table covers their laps)
    # pizza slice, chairman, one pepperoni eye-patch of dignity
    polygon([(268, 470), (372, 470), (320, 640)], (246, 196, 92))
    ellipse(320, 468, 58, 24, (222, 150, 74))
    for gx, gy in ((320, 578), (320, 612)):
        circle(gx, gy, 15, (196, 62, 54))
        circle(gx - 4, gy - 4, 5, (224, 104, 92))
    eyes(320, 508, 24, 13, wide=True)
    brows(320, 482, 24, raised=6)
    mouth_o(320, 542, 9)
    line(282, 566, 226, 618, 13, (246, 196, 92))    # arms on table
    line(358, 566, 414, 618, 13, (246, 196, 92))
    # burger
    ellipse(472, 560, 72, 30, (232, 168, 92))       # bottom bun
    rect(404, 528, 540, 552, (110, 66, 42))         # patty
    polygon([(404, 528), (540, 528), (520, 552), (492, 534), (462, 554),
             (434, 534)], (120, 200, 96))           # lettuce
    ellipse(472, 512, 74, 48, (244, 186, 104))      # top bun
    for gx, gy in ((438, 486), (478, 474), (514, 490)):
        ellipse(gx, gy, 7, 4, (255, 240, 200))
    eyes(472, 508, 26, 13, wide=True)
    mouth_o(472, 540, 8)
    line(412, 566, 368, 616, 12, (232, 168, 92))    # stubby arms
    line(532, 566, 570, 612, 12, (232, 168, 92))
    # cake slice pretending to be untouched (a bite is clearly missing)
    polygon([(584, 648), (704, 648), (704, 472), (584, 536)], (250, 226, 196))
    polygon([(584, 536), (704, 472), (704, 508), (584, 572)], (244, 130, 170))
    polygon([(584, 596), (704, 548), (704, 574), (584, 622)], (244, 160, 190))
    circle(690, 462, 21, (214, 48, 70))             # cherry
    circle(683, 454, 6, (255, 150, 160))
    line(690, 444, 706, 418, 5, (90, 60, 40))
    circle(586, 548, 14, (34, 76, 84))              # the bite, interior colour
    circle(584, 574, 12, (34, 76, 84))
    eyes(652, 540, 22, 12, look=(6, 0), wide=True)  # looking away, guilty
    brows(652, 514, 22, raised=8)
    line(640, 578, 668, 574, 6, (120, 70, 60))      # flat innocent mouth
    # ketchup bottle taking notes
    rrect(726, 500, 788, 640, 18, (206, 52, 48))
    polygon([(738, 500), (776, 500), (766, 462), (748, 462)], (206, 52, 48))
    rect(744, 438, 770, 464, (250, 246, 238))
    rrect(736, 548, 778, 600, 8, (250, 244, 226))
    eyes(757, 528, 17, 11, wide=True)
    mouth_o(757, 552, 7)

    # the round table
    ellipse(498, 706, 252, 42, (70, 44, 34), 120)   # shadow
    rect(478, 676, 518, 772, (104, 68, 44))         # pedestal
    ellipse(498, 774, 86, 18, (88, 56, 38))
    ellipse(498, 652, 268, 74, (140, 92, 58))       # tabletop
    ellipse(498, 644, 268, 74, (168, 112, 70))
    ellipse(498, 644, 228, 58, (150, 98, 60))
    # cards, chips and tiny cups on the table
    for cx, cy, ang in ((392, 648, -18), (498, 668, 8), (604, 646, 20)):
        a = math.radians(ang)
        pts = []
        for dx, dy in ((-26, -17), (26, -17), (26, 17), (-26, 17)):
            pts.append((cx + dx * math.cos(a) - dy * math.sin(a),
                        cy + dx * math.sin(a) + dy * math.cos(a)))
        polygon(pts, (248, 246, 240))
        for dx, dy in ((-16, -9), (0, 0), (16, 9)):
            px_ = cx + dx * math.cos(a) - dy * math.sin(a)
            py_ = cy + dx * math.sin(a) + dy * math.cos(a)
            circle(px_, py_, 5, (206, 52, 48))
    for cx, cy, c in ((442, 632, (70, 140, 230)), (464, 622, (230, 80, 80)),
                      (544, 624, (90, 200, 120)), (564, 634, (240, 200, 80))):
        ellipse(cx, cy, 19, 10, c)
        ellipse(cx, cy - 4, 19, 10, tuple(min(255, v + 36) for v in c))
        ellipse(cx, cy - 4, 9, 5, (248, 248, 248), 200)
    for cx, cy in ((330, 664), (668, 666)):
        polygon([(cx - 13, cy), (cx + 13, cy), (cx + 9, cy + 20), (cx - 9, cy + 20)],
                (240, 240, 246))
        ellipse(cx, cy, 13, 5, (120, 72, 44))

    # milk carton on guard duty, spoon spear, flashlight beam off-frame
    polygon([(806, 470), (862, 470), (834, 424)], (244, 244, 240))   # gable top
    polygon([(806, 470), (834, 424), (834, 470)], (214, 226, 238))
    rrect(800, 470, 868, 660, 8, (248, 248, 244))
    rect(800, 540, 868, 612, (70, 140, 220))
    circle(834, 576, 17, (248, 248, 244))
    eyes(834, 512, 19, 12, look=(-5, 0), wide=True)
    brows(834, 486, 19, raised=8)
    mouth_o(834, 538, 8)
    line(804, 576, 762, 626, 12, (240, 240, 236))   # arm holding spoon
    line(762, 626, 730, 700, 7, (196, 205, 214))    # spoon handle
    ellipse(726, 714, 13, 19, (214, 222, 230))      # spoon bowl
    line(820, 660, 812, 706, 14, (240, 240, 236))   # legs
    line(850, 660, 860, 706, 14, (240, 240, 236))
    ellipse(808, 712, 17, 8, (52, 52, 66))
    ellipse(864, 712, 17, 8, (52, 52, 66))
    shelf(786)

    # ---- crisper drawer: vegetables peeking ---------------------------
    # carrot and broccoli heads above the drawer
    polygon([(300, 786), (340, 786), (320, 884)], (244, 132, 52))
    for lx in (306, 320, 334):
        line(320, 788, lx, 748, 8, (86, 190, 96))
    eyes(320, 820, 15, 10, wide=True)
    mouth_o(320, 846, 6)
    rect(452, 826, 478, 884, (96, 170, 92))
    for gx, gy, gr in ((430, 800, 34), (466, 778, 40), (502, 802, 34), (466, 812, 36)):
        circle(gx, gy, gr, (70, 160, 84))
    eyes(466, 806, 18, 11, wide=True)
    mouth_o(466, 834, 7)
    # egg twins
    for ex in (612, 676):
        ellipse(ex, 830, 34, 44, (250, 246, 236))
        eyes(ex, 822, 14, 9, wide=True)
        mouth_o(ex, 846, 6)
    # drawer front, translucent
    rect(206, 856, 818, 934, (150, 200, 210), 92)
    rect(222, 864, 802, 872, (220, 242, 248), 90)
    rrect(452, 884, 572, 902, 9, (120, 165, 180), 210)

    # cold mist spilling at the bottom + breath puffs
    for mx, my, mr in ((250, 930, 90), (430, 946, 110), (640, 940, 100), (800, 926, 80)):
        ellipse(mx, my, mr, 26, (220, 240, 248), 46)
    for mx, my in ((250, 966), (512, 974), (770, 966)):
        ellipse(mx, my, 130, 20, (200, 228, 240), 36)

    # startled sweat drops: caught in the act
    for sx, sy in ((252, 452), (392, 452), (556, 462), (796, 420)):
        polygon([(sx, sy - 16), (sx - 8, sy + 6), (sx + 8, sy + 6)],
                (170, 220, 245), 220)
        circle(sx, sy + 6, 8, (170, 220, 245), 220)

    # fridge handle on the frame edge
    rrect(874, 300, 890, 560, 8, (150, 164, 178))


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    try:
        d = os.path.dirname(os.path.abspath(out))
        os.makedirs(d, exist_ok=True)
        write_png(out)
    except OSError:
        write_png("./entry.png")


if __name__ == "__main__":
    main()

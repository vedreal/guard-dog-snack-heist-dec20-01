#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

A wordless comedy picture drawn entirely with the Python standard library.
The guard dog proudly acts as a living ladder (raccoon tiptoeing on its head,
arm buried in the cookie jar) and holds the loot sack open with both paws.
Rendered at 2x supersample with a tiny scanline rasterizer, box-downsampled
to 1024x1024, written as PNG via zlib/struct to /output/entry.png.
No lettering of any kind is drawn.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S           # render size; output is 1024x1024
px = bytearray(W * H * 3)

# palette
INK    = (43, 32, 48)
WALL_T = (24, 74, 92)
WALL_B = (16, 52, 70)
HALO   = (38, 102, 116)
FLOOR  = (92, 58, 44)
FLOOR2 = (76, 46, 36)
CREAM  = (250, 222, 168)
DOG    = (244, 183, 96)
DOG_D  = (214, 138, 62)
DOG_L  = (252, 226, 178)
EAR    = (150, 88, 48)
PINK   = (244, 122, 142)
TONGUE = (238, 96, 120)
MOUTH  = (122, 38, 52)
RED    = (206, 52, 62)
NAVY   = (38, 62, 128)
GOLD   = (250, 196, 64)
GRAY   = (138, 146, 160)
GRAY_D = (84, 92, 108)
GRAY_L = (214, 220, 228)
MASK   = (52, 56, 72)
COOKIE = (198, 132, 70)
CHIP   = (92, 52, 30)
GLASS  = (176, 224, 232)
GLASS_D = (120, 188, 204)
WOOD   = (222, 170, 110)
WOOD_D = (186, 132, 76)
CAB    = (30, 96, 104)
CAB_D  = (22, 74, 82)
SACK   = (196, 158, 104)
SACK_D = (158, 120, 72)
WHITE  = (255, 252, 244)
MOON   = (252, 232, 160)


def _span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        _span(y, int(x0 * S), int(x1 * S), c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    if rot == 0.0:
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            dy = (yy / S - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            _span(yy, int((cx - dx) * S), int((cx + dx) * S), c)
    else:
        poly([(cx + rx * math.cos(a) * math.cos(rot) - ry * math.sin(a) * math.sin(rot),
               cy + rx * math.cos(a) * math.sin(rot) + ry * math.sin(a) * math.cos(rot))
              for a in [i * math.pi / 40 for i in range(80)]], c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, int(xs[i] * S), int(xs[i + 1] * S), c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def line(x1, y1, x2, y2, w, c):
    d = max(abs(x2 - x1), abs(y2 - y1), 1)
    steps = int(d * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def polyline(pts, w, c):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, c)


def arc(cx, cy, r, a0, a1, w, c):
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / 40),
            cy + r * math.sin(a0 + (a1 - a0) * i / 40)) for i in range(41)]
    polyline(pts, w, c)


def oellipse(cx, cy, rx, ry, c, ow=7, rot=0.0):
    ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
    ellipse(cx, cy, rx, ry, c, rot)


def ocircle(cx, cy, r, c, ow=6):
    oellipse(cx, cy, r, r, c, ow)


def opoly(pts, c, ow=7):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    big = []
    for x, y in pts:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) or 1
        big.append((x + dx / d * ow, y + dy / d * ow))
    poly(big, INK)
    poly(pts, c)


def oline(x1, y1, x2, y2, w, c, ow=6):
    line(x1, y1, x2, y2, w + ow * 2, INK)
    line(x1, y1, x2, y2, w, c)


def cookie(cx, cy, r):
    ocircle(cx, cy, r, COOKIE, 5)
    for dx, dy in [(-0.4, -0.3), (0.35, -0.45), (0.05, 0.1), (-0.45, 0.4), (0.45, 0.35)]:
        circle(cx + dx * r, cy + dy * r, r * 0.16, CHIP)


def heart(cx, cy, s, c=PINK):
    circle(cx - s * 0.42, cy - s * 0.25, s * 0.48, c)
    circle(cx + s * 0.42, cy - s * 0.25, s * 0.48, c)
    poly([(cx - s * 0.85, cy - s * 0.05), (cx + s * 0.85, cy - s * 0.05),
          (cx, cy + s * 0.95)], c)


def star(cx, cy, r, c=GOLD):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    opoly(pts, c, 4)


def sparkle(cx, cy, s, c=MOON):
    poly([(cx, cy - s), (cx + s * 0.22, cy - s * 0.22), (cx + s, cy),
          (cx + s * 0.22, cy + s * 0.22), (cx, cy + s),
          (cx - s * 0.22, cy + s * 0.22), (cx - s, cy),
          (cx - s * 0.22, cy - s * 0.22)], c)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def scene():
    # ---- kitchen backdrop -------------------------------------------------
    for i in range(40):
        rect(0, i * 1024 / 40, 1024, (i + 1) * 1024 / 40 + 1,
             lerp(WALL_T, WALL_B, i / 39))
    ellipse(540, 520, 540, 500, HALO)                 # warm halo behind gag
    rect(0, 892, 1024, 1024, FLOOR)
    for x in range(-200, 1100, 170):
        line(x, 1024, x + 90, 892, 5, FLOOR2)
    line(0, 892, 1024, 892, 7, INK)

    # window with moon (top-left, wordless night cue)
    rect(64, 64, 308, 336, INK)
    rect(80, 80, 292, 320, (18, 40, 74))
    circle(228, 150, 42, MOON)
    circle(208, 138, 36, (18, 40, 74))
    for sx, sy in [(120, 120), (150, 230), (110, 285), (262, 258), (190, 300)]:
        sparkle(sx, sy, 11, WHITE)
    rect(178, 80, 194, 320, INK)
    rect(80, 192, 292, 208, INK)

    # ---- counter (right) --------------------------------------------------
    rect(596, 664, 1024, 1024, CAB)
    rect(596, 664, 1024, 690, CAB_D)
    for dx in (640, 806):
        rect(dx, 716, dx + 140, 952, CAB_D)
        rect(dx + 12, 728, dx + 128, 940, CAB)
        circle(dx + 70, 752, 10, GOLD)
    opoly([(566, 618), (1024, 618), (1024, 668), (566, 668)], WOOD, 6)
    line(566, 643, 1024, 643, 5, WOOD_D)

    # ---- cookie jar on the counter ---------------------------------------
    # glass body
    opoly([(726, 356), (944, 356), (958, 618), (712, 618)], GLASS, 7)
    # cookies piled inside
    for cx, cy, r in [(770, 560, 52), (856, 548, 58), (922, 572, 44),
                      (806, 478, 50), (892, 466, 48), (848, 404, 44)]:
        cookie(cx, cy, r)
    # glass shine + rim
    poly([(742, 380), (776, 380), (762, 600), (734, 600)], (214, 242, 246))
    oellipse(835, 352, 112, 30, GLASS_D, 6)
    ellipse(835, 352, 88, 20, (70, 96, 104))
    cookie(800, 348, 30)
    cookie(872, 344, 27)
    # lid popped off, flying, with motion ticks
    opoly([(862, 252), (962, 206), (976, 232), (876, 278)], RED, 6)
    oellipse(920, 228, 56, 20, (232, 84, 92), 6, rot=-0.42)
    ocircle(920, 212, 13, GOLD, 4)
    for a in (-0.9, -0.4, 0.1):
        line(918 + 78 * math.cos(a), 238 + 78 * math.sin(a),
             918 + 102 * math.cos(a), 238 + 102 * math.sin(a), 7, MOON)
    sparkle(700, 300, 20)
    sparkle(966, 420, 15)

    # ---- dog tail (behind body) + wag arcs --------------------------------
    def qbez(p0, p1, p2, t):
        return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
    dtail = [qbez((282, 820), (128, 780), (118, 618), i / 24) for i in range(25)]
    for i, (x, y) in enumerate(dtail):
        circle(x, y, 42 - i * 0.55, INK)
    for i, (x, y) in enumerate(dtail):
        circle(x, y, 34 - i * 0.55, DOG_L if i > 19 else DOG)
    for r in (86, 128):
        arc(150, 700, r, -2.5, -1.15, 10, MOON)

    # ---- dog body: standing on hind legs, leaning into the job ------------
    # hind legs + feet
    oline(348, 836, 322, 956, 74, DOG)
    oline(486, 836, 512, 956, 74, DOG)
    oellipse(306, 968, 66, 30, DOG_L, 6)
    oellipse(532, 968, 66, 30, DOG_L, 6)
    for fx in (272, 306, 498, 532):
        line(fx, 952, fx, 978, 6, INK)
    # torso
    oellipse(418, 736, 168, 196, DOG, 8, rot=0.10)
    ellipse(452, 772, 104, 140, DOG_L, rot=0.10)
    # spot
    ellipse(330, 668, 44, 62, DOG_D, rot=0.4)

    # ---- loot sack held open in front of the counter ----------------------
    opoly([(566, 724), (764, 724), (800, 930), (742, 992), (588, 992),
           (532, 930)], SACK, 7)
    poly([(566, 724), (764, 724), (776, 792), (554, 792)], SACK_D)
    oellipse(665, 724, 104, 30, SACK_D, 6)
    ellipse(665, 724, 82, 20, (96, 68, 40))
    cookie(618, 716, 34)
    cookie(692, 710, 38)
    cookie(656, 690, 30)
    # patch + stitching (no lettering)
    rect(606, 838, 686, 918, (176, 96, 84))
    for i in range(5):
        circle(618 + i * 17, 848, 4, WHITE)
        circle(618 + i * 17, 908, 4, WHITE)
    # falling cookies: jar -> sack

    # dog front paws gripping the sack rim (helping!)
    oline(520, 700, 588, 736, 56, DOG)
    oline(540, 780, 742, 748, 56, DOG)
    ocircle(588, 736, 36, DOG_L, 6)
    ocircle(748, 744, 36, DOG_L, 6)
    for fx, fy in [(572, 724), (592, 718), (732, 732), (754, 728)]:
        line(fx, fy, fx + 4, fy + 18, 6, INK)

    # ---- dog head (the ladder) --------------------------------------------
    # floppy ears behind head
    oellipse(286, 500, 62, 138, EAR, 7, rot=0.28)
    oellipse(646, 486, 56, 122, EAR, 7, rot=-0.30)
    # head
    oellipse(468, 468, 196, 172, DOG, 8)
    ellipse(468, 330, 150, 44, DOG)          # flattened top where feet stand
    # muzzle
    oellipse(512, 556, 118, 82, DOG_L, 7)
    # big beaming open grin (proud, not alarmed): wide crescent, two buck teeth
    ellipse(478, 578, 84, 56, MOUTH)
    ellipse(478, 540, 88, 40, DOG_L)            # carve top -> crescent smile
    poly([(452, 566), (504, 566), (500, 600), (456, 600)], WHITE)
    line(478, 568, 478, 598, 5, INK)
    arc(478, 566, 84, math.pi * 0.08, math.pi * 0.92, 9, INK)
    # collar + star tag, low on the neck, clear of the tongue
    polyline([(356, 646), (478, 682), (592, 640)], 28, RED)
    star(540, 676, 25)
    # tongue lolling out to the side, proud and useless (in front of collar)
    opoly([(404, 592), (458, 580), (452, 684), (414, 706), (392, 660)], TONGUE, 6)
    line(426, 606, 422, 678, 6, (198, 64, 92))
    # nose
    oellipse(548, 512, 44, 32, INK, 4)
    ellipse(532, 500, 14, 9, (120, 110, 130))
    # eyes rolled UP at the raccoon, cross-eyed with pride
    oellipse(408, 432, 40, 48, WHITE, 6)
    oellipse(512, 424, 40, 48, WHITE, 6)
    circle(424, 402, 17, INK)
    circle(500, 396, 17, INK)
    circle(430, 396, 6, WHITE)
    circle(506, 390, 6, WHITE)
    # raised happy brows: short high arcs, well clear of the eyes
    arc(408, 392, 42, math.pi * 1.22, math.pi * 1.78, 11, INK)
    arc(512, 384, 42, math.pi * 1.22, math.pi * 1.78, 11, INK)
    # blush + freckles
    ellipse(352, 540, 34, 20, PINK)
    ellipse(612, 532, 30, 18, PINK)
    for fx, fy in [(420, 540), (446, 552), (596, 556)]:
        circle(fx, fy, 5, DOG_D)
    # guard cap, knocked askew (he is NOT guarding anything): dome + brim
    ellipse(372, 332, 96, 62, INK, rot=-0.22)
    ellipse(372, 328, 88, 54, NAVY, rot=-0.22)
    ellipse(372, 364, 96, 30, DOG, rot=-0.22)   # carve dome bottom
    oellipse(282, 378, 58, 18, NAVY, 6, rot=-0.30)
    star(388, 312, 20)
    # hearts: he LOVES helping
    heart(196, 452, 34)
    heart(140, 540, 24)
    heart(246, 366, 22)

    # falling cookies in the front layer: jar -> sack, with motion ticks
    for cx, cy, r in [(712, 468, 27), (692, 558, 30), (706, 640, 25)]:
        cookie(cx, cy, r)
        line(cx - 6, cy - r - 26, cx - 6, cy - r - 8, 7, MOON)
        line(cx + 16, cy - r - 20, cx + 16, cy - r - 6, 7, MOON)
    # wobble ticks where the raccoon's feet squish the dog's head
    for wx in (478, 668):
        line(wx, 330, wx - 14, 306, 8, MOON)
        line(wx + 8, 344, wx - 12, 334, 8, MOON)

    # ---- raccoon: tiptoeing on the dog's head, arm in the jar -------------
    # striped bushy tail curling up behind: tapered circles along a bezier,
    # colour alternating in bands along its length
    def bez(p0, p1, p2, t):
        return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
    tail_pts = [bez((552, 286), (392, 268), (404, 92), i / 28) for i in range(29)]
    tail_pts += [bez((404, 92), (420, 40), (492, 52), i / 14)[0:2]
                 for i in range(1, 15)]
    for x, y in tail_pts:
        circle(x, y, 40, INK)
    for i, (x, y) in enumerate(tail_pts):
        band = int(i / 7) % 2
        circle(x, y, 33, GRAY_D if band else GRAY)
    # legs: tiptoe stretch down to the dog's head
    oline(580, 300, 540, 356, 40, GRAY)
    oline(636, 306, 622, 362, 40, GRAY)
    oellipse(532, 364, 34, 16, GRAY_D, 5, rot=0.25)
    oellipse(624, 370, 34, 16, GRAY_D, 5, rot=-0.2)
    # body leaning toward the jar
    oellipse(606, 238, 92, 104, GRAY, 7, rot=-0.35)
    ellipse(636, 262, 54, 72, GRAY_L, rot=-0.35)
    # arm buried in the jar: paw disappears INTO the jar mouth
    oline(676, 262, 798, 348, 38, GRAY)
    ellipse(812, 356, 30, 16, GRAY_D, rot=0.5)
    for fx in (792, 810, 828):
        line(fx, 344, fx + 6, 366, 7, GRAY_D)
    # other paw holding a cookie up high, trophy-style
    oline(606, 272, 540, 188, 36, GRAY)
    cookie(524, 152, 40)
    ocircle(544, 192, 19, GRAY_D, 5)
    # head
    # pointy ears
    opoly([(640, 128), (622, 58), (692, 96)], GRAY, 6)
    opoly([(748, 104), (772, 40), (800, 118)], GRAY, 6)
    poly([(644, 112), (636, 76), (674, 98)], PINK)
    poly([(758, 96), (770, 62), (786, 104)], PINK)
    oellipse(714, 168, 88, 78, GRAY, 7)
    # cheek bulges stuffed with cookies
    ocircle(652, 216, 36, GRAY_L, 5)
    ocircle(782, 208, 34, GRAY_L, 5)
    # mask band
    ellipse(714, 158, 84, 34, MASK, rot=-0.06)
    # smug delighted eyes: happy crescents inside the mask
    arc(680, 166, 17, math.pi * 1.08, math.pi * 1.92, 10, WHITE)
    arc(744, 162, 17, math.pi * 1.08, math.pi * 1.92, 10, WHITE)
    # muzzle + nose + pleased grin
    oellipse(718, 208, 42, 30, GRAY_L, 5)
    oellipse(720, 194, 15, 11, INK, 3)
    arc(718, 206, 26, math.pi * 0.15, math.pi * 0.8, 8, INK)
    circle(688, 232, 6, CHIP)
    circle(756, 228, 6, CHIP)
    sparkle(842, 120, 16)
    heart(852, 196, 20)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    return out


def write_png(path, rgb):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    rgb = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        n = write_png(path, rgb)
    except OSError:
        path = os.path.join(os.getcwd(), "entry.png")
        n = write_png(path, rgb)
    print(f"wrote {path} 1024x1024 {n} bytes")


if __name__ == "__main__":
    main()

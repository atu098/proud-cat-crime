#!/usr/bin/env python3
"""Proud Cat, Obvious Crime Scene -- a wordless picture, drawn by hand in code.

Draft notes (how the gag was staged):
1. One scene, two actors only: the cat on the left, the mess on the right.
2. The cat sits bolt upright, chest out, chin high -- a statue of innocence.
3. Its eyes are half-lidded and slid sideways, away from the flowerpot.
4. Looking away is the whole performance: it has never seen that pot before.
5. The terracotta pot lies on its side, mouth open toward the cat.
6. Soil pours out of the mouth in a dark mound across the rug.
7. A trail of muddy paw prints walks from the soil straight to the cat.
8. The prints end at the cat's own front paw, which is still brown.
9. A green leaf is stuck to the top of the cat's head, unnoticed.
10. The plant sprawls on the floor, one pink flower face-down in the dirt.
11. A picture frame on the wall hangs crooked -- the room felt the fall.
12. Everything else stays quiet: cream wall, wood floor, one teal rug.
13. The rug is a stage; cat and crime share it, nothing competes.
14. Orange cat against teal rug and terracotta pot keeps the read instant.
15. No words anywhere: posture, side-eye and paw prints tell the story.
16. Drawn with pure-standard-library shapes at 2x, then downsampled.
17. Ellipses, capsules, polygons and arcs only -- no image libraries.
18. The PNG is encoded by hand with zlib and struct, chunk by chunk.
"""

import math
import os
import struct
import zlib

W = H = 1024
S = 2  # supersampling factor, downsampled at the end for smooth edges
CW, CH = W * S, H * S
canvas = bytearray(CW * CH * 3)


def put(x, y, rgb):
    i = (y * CW + x) * 3
    canvas[i:i + 3] = bytes(rgb)


def fill_rows(y0, y1, top, bottom):
    """Vertical gradient band across the full width (in output pixels)."""
    for oy in range(y0, y1):
        t = (oy - y0) / max(1, y1 - y0 - 1)
        rgb = bytes(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        row = rgb * CW
        for sy in range(S):
            y = oy * S + sy
            canvas[y * CW * 3:(y + 1) * CW * 3] = row


def ellipse(cx, cy, rx, ry, rgb, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    r = max(rx, ry)
    cosr, sinr = math.cos(rot), math.sin(rot)
    for y in range(max(0, int(cy - r)), min(CH, int(cy + r) + 1)):
        dy = y - cy
        for x in range(max(0, int(cx - r)), min(CW, int(cx + r) + 1)):
            dx = x - cx
            u = (dx * cosr + dy * sinr) / rx
            v = (-dx * sinr + dy * cosr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, rgb)


def ellipse_ring(cx, cy, rx, ry, width, rgb):
    cx, cy, rx, ry, width = cx * S, cy * S, rx * S, ry * S, width * S
    for y in range(max(0, int(cy - ry - width)), min(CH, int(cy + ry + width) + 1)):
        for x in range(max(0, int(cx - rx - width)), min(CW, int(cx + rx + width) + 1)):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if abs(d - 1.0) * min(rx, ry) <= width / 2:
                put(x, y, rgb)


def polygon(points, rgb):
    pts = [(x * S, y * S) for x, y in points]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(max(0, int(min(ys))), min(CH, int(max(ys)) + 1)):
        for x in range(max(0, int(min(xs))), min(CW, int(max(xs)) + 1)):
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, rgb)


def capsule(x1, y1, x2, y2, width, rgb):
    x1, y1, x2, y2, width = x1 * S, y1 * S, x2 * S, y2 * S, width * S
    r = width / 2
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    for y in range(max(0, int(min(y1, y2) - r)), min(CH, int(max(y1, y2) + r) + 1)):
        for x in range(max(0, int(min(x1, x2) - r)), min(CW, int(max(x1, x2) + r) + 1)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            px, py = x1 + t * dx, y1 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                put(x, y, rgb)


def arc(cx, cy, r, width, a0, a1, rgb):
    """Thick circular arc; angles in degrees, 0 = right, growing clockwise."""
    cx, cy, r, width = cx * S, cy * S, r * S, width * S
    for y in range(max(0, int(cy - r - width)), min(CH, int(cy + r + width) + 1)):
        for x in range(max(0, int(cx - r - width)), min(CW, int(cx + r + width) + 1)):
            d = math.hypot(x - cx, y - cy)
            if abs(d - r) <= width / 2:
                ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
                if a0 <= ang <= a1:
                    put(x, y, rgb)


def curve(points, width, rgb):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        capsule(x1, y1, x2, y2, width, rgb)


# Palette
CREAM_WALL = (248, 233, 211)
WALL_LOW = (243, 219, 187)
FLOOR = (186, 130, 84)
FLOOR_LOW = (165, 110, 68)
RUG = (46, 125, 123)
RUG_DARK = (36, 102, 100)
RUG_LINE = (240, 220, 180)
ORANGE = (238, 145, 58)
ORANGE_DARK = (205, 105, 36)
ORANGE_DEEP = (176, 84, 28)
CAT_CREAM = (253, 238, 214)
PINK = (244, 150, 150)
INK = (62, 42, 32)
TERRA = (196, 96, 60)
TERRA_DARK = (164, 74, 44)
TERRA_LIGHT = (216, 122, 80)
SOIL = (96, 64, 42)
SOIL_DARK = (72, 46, 30)
SOIL_LIGHT = (122, 86, 56)
LEAF = (74, 150, 76)
LEAF_DARK = (52, 116, 58)
FLOWER = (240, 120, 160)
GOLD = (246, 196, 76)
SHADOW = (210, 186, 152)
RUG_SHADOW = (33, 94, 92)


def draw_room():
    fill_rows(0, 762, CREAM_WALL, WALL_LOW)
    fill_rows(762, 1024, FLOOR, FLOOR_LOW)
    # baseboard
    polygon([(0, 736), (1024, 736), (1024, 762), (0, 762)], (252, 244, 226))
    # floor plank seams
    for y in (812, 876, 944):
        capsule(0, y, 1024, y, 3, (150, 98, 60))
    for x, y in ((180, 762), (520, 812), (860, 762), (330, 876), (700, 876), (140, 944), (600, 944)):
        capsule(x, y, x, y + 50, 3, (150, 98, 60))
    # crooked picture frame on the wall, knocked askew by the fall
    cx, cy = 792, 196
    ang = math.radians(9)
    def rot(px, py):
        return (cx + px * math.cos(ang) - py * math.sin(ang),
                cy + px * math.sin(ang) + py * math.cos(ang))
    polygon([rot(-118, -88), rot(118, -88), rot(118, 88), rot(-118, 88)], (146, 96, 58))
    polygon([rot(-98, -68), rot(98, -68), rot(98, 68), rot(-98, 68)], (250, 242, 222))
    # little painted flower inside the frame, leaning with it
    fx, fy = rot(0, 8)
    capsule(fx, fy + 52, fx + 6, fy - 6, 7, LEAF_DARK)
    for dx, dy in ((-20, -24), (20, -24), (-24, 2), (24, 2), (0, -38)):
        px, py = rot(dx, dy)
        ellipse(px, py, 17, 17, FLOWER)
    ellipse(fx + 4, fy - 16, 14, 14, GOLD)
    # rug: the stage
    ellipse(512, 872, 478, 132, RUG_DARK)
    ellipse(512, 864, 478, 132, RUG)
    ellipse_ring(512, 864, 430, 106, 7, RUG_LINE)
    ellipse_ring(512, 864, 372, 82, 4, RUG_LINE)


def draw_mess():
    # soft shadow under the fallen pot and soil
    ellipse(790, 862, 150, 28, RUG_SHADOW)
    # soil mound pouring out of the pot mouth toward the cat
    ellipse(652, 818, 168, 56, SOIL)
    ellipse(600, 838, 128, 42, SOIL_DARK)
    ellipse(700, 792, 118, 44, SOIL_LIGHT)
    ellipse(652, 810, 104, 36, SOIL)
    for x, y, r in ((520, 812, 13), (486, 842, 10), (556, 856, 12), (700, 846, 14),
                    (760, 858, 10), (452, 812, 8), (610, 862, 9), (800, 824, 9)):
        ellipse(x, y, r, r * 0.62, SOIL_DARK)
    for x, y, r in ((600, 786, 8), (660, 770, 7), (560, 806, 7), (716, 800, 8)):
        ellipse(x, y, r, r * 0.7, SOIL_LIGHT)
    # the plant, sprawled out of the pot across the rug
    curve([(700, 742), (640, 780), (576, 812), (520, 838)], 9, LEAF_DARK)
    curve([(706, 716), (660, 752), (624, 800)], 8, LEAF_DARK)
    curve([(712, 768), (668, 818), (640, 852)], 8, LEAF_DARK)
    leaves = ((596, 796, 34, 15, -0.6), (548, 830, 32, 14, -0.35), (640, 776, 30, 13, 0.7),
              (612, 826, 30, 13, 0.4), (668, 830, 28, 12, 0.9), (700, 756, 30, 13, -0.9),
              (508, 852, 26, 11, -0.2))
    for x, y, rx, ry, rot in leaves:
        ellipse(x, y, rx, ry, LEAF, rot)
        ellipse(x, y, rx * 0.55, ry * 0.5, (104, 178, 100), rot)
    # one pink flower face-down in the dirt, clear of the cat
    for dx, dy in ((-26, -8), (26, -8), (-15, 15), (15, 15), (0, -24)):
        ellipse(618 + dx, 856 + dy, 21, 16, FLOWER)
    ellipse(618, 854, 14, 12, GOLD)
    # overturned pot: body tapering from open mouth (left) to base (right)
    polygon([(700, 618), (902, 652), (902, 818), (700, 852)], TERRA)
    polygon([(700, 618), (902, 652), (902, 706), (700, 678)], TERRA_LIGHT)
    polygon([(700, 798), (902, 774), (902, 818), (700, 852)], TERRA_DARK)
    # base of the pot, now the far end
    ellipse(902, 735, 36, 84, TERRA_DARK)
    ellipse(908, 735, 24, 62, TERRA)
    # rim band at the mouth
    ellipse(700, 735, 56, 118, TERRA_DARK)
    ellipse(694, 735, 47, 107, TERRA_LIGHT)
    # dark soil still packed inside the mouth
    ellipse(692, 735, 36, 92, SOIL_DARK)
    ellipse(684, 706, 23, 50, SOIL)
    ellipse(686, 768, 21, 40, SOIL_LIGHT)
    # a crack zig-zagging down the pot body
    curve([(822, 654), (802, 698), (828, 732), (806, 778), (822, 814)], 5, TERRA_DARK)
    # two terracotta shards on the rug
    polygon([(640, 892), (682, 878), (676, 908)], TERRA)
    polygon([(838, 884), (876, 896), (844, 912)], TERRA_DARK)


def draw_prints():
    # soil that spilled in front of the pot, over the rug
    ellipse(716, 866, 176, 36, SOIL)
    ellipse(664, 880, 120, 28, SOIL_DARK)
    ellipse(752, 852, 96, 24, SOIL_LIGHT)
    for x, y, r in ((612, 888, 10), (700, 894, 9), (800, 882, 11), (856, 868, 8)):
        ellipse(x, y, r, r * 0.6, SOIL_DARK)
    # a couple of leaves flopped over the spilled soil
    ellipse(676, 848, 36, 15, LEAF, -0.45)
    ellipse(736, 872, 32, 13, LEAF, 0.35)
    ellipse(676, 848, 19, 7, (104, 178, 100), -0.45)
    # the fallen flower, resting on top of the spilled soil
    for dx, dy in ((-26, -8), (26, -8), (-15, 15), (15, 15), (0, -24)):
        ellipse(618 + dx, 856 + dy, 21, 16, FLOWER)
    ellipse(618, 854, 14, 12, GOLD)
    # muddy paw prints in the foreground: from the soil, straight to the cat
    prints = ((618, 912), (556, 940), (498, 916))
    for x, y in prints:
        ellipse(x, y, 17, 12, SOIL_DARK, -0.35)
        for dx, dy in ((-19, -9), (-10, -16), (2, -18), (14, -13)):
            ellipse(x + dx, y + dy, 6.5, 8, SOIL_DARK)


def draw_cat():
    # shadow on the rug
    ellipse(356, 906, 212, 42, RUG_SHADOW)
    # tail curling around the front, tip resting by the paws
    curve([(500, 800), (548, 852), (520, 902), (440, 924), (356, 926)], 44, ORANGE)
    curve([(500, 800), (548, 852), (520, 902), (440, 924), (356, 926)], 44, ORANGE)
    for x, y in ((536, 838), (532, 880), (486, 912)):
        ellipse(x, y, 13, 20, ORANGE_DARK, 0.5)
    ellipse(368, 924, 22, 18, ORANGE_DARK)
    # haunches and upright body
    ellipse(238, 800, 96, 116, ORANGE)
    ellipse(474, 800, 96, 116, ORANGE)
    ellipse(356, 656, 172, 238, ORANGE)
    # side stripes: short slanted marks on each flank
    for y in (618, 672, 726):
        capsule(206, y, 238, y + 14, 11, ORANGE_DARK)
        capsule(506, y, 474, y + 14, 11, ORANGE_DARK)
    # cream chest, puffed out with pride
    ellipse(356, 690, 106, 172, CAT_CREAM)
    ellipse(356, 560, 84, 84, CAT_CREAM)
    # front legs planted neatly together
    capsule(316, 716, 310, 884, 52, ORANGE)
    capsule(398, 716, 404, 884, 52, ORANGE)
    ellipse(308, 896, 40, 24, CAT_CREAM)
    ellipse(406, 896, 40, 24, CAT_CREAM)
    for x in (308, 406):
        capsule(x - 13, 884, x - 13, 902, 4, ORANGE_DARK)
        capsule(x + 13, 884, x + 13, 902, 4, ORANGE_DARK)
    # the right front paw is still muddy -- the smoking gun
    ellipse(418, 890, 22, 15, SOIL, 0.3)
    ellipse(396, 902, 13, 9, SOIL_DARK)
    for x, y, r in ((372, 842, 7), (388, 812, 6), (356, 790, 5)):
        ellipse(x, y, r, r * 0.8, SOIL)
    # ears, tall and unbothered
    polygon([(248, 330), (224, 178), (348, 252)], ORANGE)
    polygon([(464, 330), (488, 178), (364, 252)], ORANGE)
    polygon([(262, 306), (248, 214), (322, 258)], PINK)
    polygon([(450, 306), (464, 214), (390, 258)], PINK)
    # head held high
    ellipse(356, 386, 158, 142, ORANGE)
    ellipse(262, 446, 62, 56, ORANGE)
    ellipse(450, 446, 62, 56, ORANGE)
    # forehead stripes
    for x, y1, y2 in ((316, 262, 308), (356, 252, 302), (396, 262, 308)):
        capsule(x, y1, x, y2, 13, ORANGE_DARK)
    # cream muzzle
    ellipse(356, 466, 84, 56, CAT_CREAM)
    # half-lidded eyes, pupils slid away from the mess (to the left)
    for cx in (292, 420):
        ellipse(cx, 392, 40, 34, (255, 252, 244))
        ellipse(cx - 17, 396, 15, 21, INK)
        ellipse(cx - 21, 388, 5, 7, (255, 255, 255))
        # heavy lid pressing down from above
        ellipse(cx, 364, 44, 26, ORANGE)
        arc(cx, 392, 40, 8, 195, 345, ORANGE_DEEP)
    # one brow raised, mildly offended by the accusation
    arc(420, 330, 34, 8, 205, 320, ORANGE_DEEP)
    arc(292, 338, 34, 8, 220, 335, ORANGE_DEEP)
    # nose and a small, satisfied smirk
    polygon([(338, 442), (374, 442), (356, 462)], (232, 110, 120))
    arc(338, 458, 20, 6, 15, 130, INK)
    arc(376, 456, 22, 6, 30, 150, INK)
    # whiskers, fanned with dignity
    for x1, y1, x2, y2 in ((286, 452, 176, 428), (284, 470, 172, 472), (288, 486, 190, 514),
                           (426, 452, 536, 428), (428, 470, 540, 472), (424, 486, 522, 514)):
        capsule(x1, y1, x2, y2, 5, (255, 250, 238))
    # collar and bell: a respectable house cat
    arc(356, 492, 104, 26, 25, 155, RUG)
    ellipse(356, 592, 24, 24, GOLD)
    capsule(340, 600, 372, 600, 5, ORANGE_DEEP)
    ellipse(356, 608, 6, 6, ORANGE_DEEP)
    # the leaf stuck to its head that it has not noticed
    ellipse(462, 238, 42, 17, LEAF, -0.55)
    capsule(430, 256, 494, 220, 5, LEAF_DARK)
    # a smudge of soil on one cheek
    ellipse(466, 456, 13, 9, SOIL, 0.4)
    ellipse(482, 444, 7, 5, SOIL_DARK)
    ellipse(456, 442, 6, 5, SOIL)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for k in range(3):
                total = 0
                for dy in range(S):
                    base = ((y * S + dy) * CW + x * S) * 3 + k
                    for dx in range(S):
                        total += canvas[base + dx * 3]
                out[i + k] = total // (S * S)
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw_room()
    draw_mess()
    draw_cat()
    draw_prints()
    pixels = downsample()
    out_dir = "/output" if os.path.isdir("/output") else "."
    write_png(os.path.join(out_dir, "entry.png"), pixels)


if __name__ == "__main__":
    main()

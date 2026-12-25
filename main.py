"""Grandpa napping through his own birthday surprise, drawn in pure stdlib.

Scene: grandpa fast asleep in his armchair at the centre, mouth open,
"Zzz" rising, while his family freezes mid-surprise around him: party
hats, a big cake with lit candles, balloons, a SURPRISE banner, and
everyone caught between shouting and whispering. Writes a 1024x1024
PNG to /output/entry.png.
"""

import os
import struct
import zlib

W = 1024
H = 1024
PX = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PX[i] = rgb[0]
        PX[i + 1] = rgb[1]
        PX[i + 2] = rgb[2]


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            PX[i] = rgb[0]
            PX[i + 1] = rgb[1]
            PX[i + 2] = rgb[2]


def disc(cx, cy, r, rgb):
    r2 = r * r
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        rem = r2 - dy * dy
        if rem < 0:
            continue
        dx = int(rem ** 0.5)
        for x in range(cx - dx, cx + dx + 1):
            put(x, y, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    if rx <= 0 or ry <= 0:
        return
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / ry
        rem = 1.0 - dy * dy
        if rem < 0:
            continue
        dx = int(rx * rem ** 0.5)
        for x in range(cx - dx, cx + dx + 1):
            put(x, y, rgb)


def seg(x0, y0, x1, y1, thick, rgb):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, thick // 2)
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i // steps
        y = y0 + (y1 - y0) * i // steps
        disc(x, y, r, rgb)


def poly(points, rgb):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            for x in range(xs[j], xs[j + 1] + 1):
                put(x, y, rgb)


# 5x7 letters for the banner and the Zzz.
FONT = {
    "S": ("01110", "10001", "10000", "01110", "00001", "10001", "01110"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
}


def text(x, y, s, scale, rgb):
    cx = x
    for ch in s:
        glyph = FONT.get(ch)
        if glyph:
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "1":
                        rect(cx + col_i * scale, y + row_i * scale,
                             cx + (col_i + 1) * scale, y + (row_i + 1) * scale,
                             rgb)
        cx += 6 * scale
    return cx


WALL = (250, 224, 178)
FLOOR = (146, 96, 58)
RUG = (178, 52, 60)
CHAIR = (122, 60, 140)
CHAIR_D = (96, 44, 112)
SKIN = (244, 196, 150)
SKIN2 = (198, 138, 96)
HAIR = (238, 238, 238)
SHIRT = (86, 130, 178)
PANTS = (70, 74, 96)
BLANKET = (64, 158, 120)


def person(x, y, s, body, hat, shout=True):
    """A family member standing at (x, y) with scale s, frozen mid-shout."""
    disc(x, y, 26 * s // 10, SKIN)                       # head
    poly([(x - 16 * s // 10, y - 22 * s // 10),
          (x + 16 * s // 10, y - 22 * s // 10),
          (x, y - 62 * s // 10)], hat)                   # party hat
    disc(x, y - 62 * s // 10, 5 * s // 10, (255, 220, 90))
    rect(x - 20 * s // 10, y + 24 * s // 10,
         x + 20 * s // 10, y + 92 * s // 10, body)        # torso
    seg(x - 18 * s // 10, y + 34 * s // 10, x - 44 * s // 10,
        y - 6 * s // 10, 9 * s // 10, body)               # arm up
    seg(x + 18 * s // 10, y + 34 * s // 10, x + 42 * s // 10,
        y + 2 * s // 10, 9 * s // 10, body)               # arm out
    rect(x - 18 * s // 10, y + 92 * s // 10,
         x - 4 * s // 10, y + 140 * s // 10, PANTS)       # legs
    rect(x + 4 * s // 10, y + 92 * s // 10,
         x + 18 * s // 10, y + 140 * s // 10, PANTS)
    disc(x - 7 * s // 10, y - 2 * s // 10, 3 * s // 10, (40, 30, 30))
    disc(x + 7 * s // 10, y - 2 * s // 10, 3 * s // 10, (40, 30, 30))
    if shout:
        ellipse(x, y + 12 * s // 10, 7 * s // 10, 9 * s // 10, (90, 30, 30))
    else:
        seg(x - 6 * s // 10, y + 12 * s // 10, x + 6 * s // 10,
            y + 12 * s // 10, 3 * s // 10, (90, 30, 30))


def balloon(cx, cy, rgb):
    ellipse(cx, cy, 44, 54, rgb)
    ellipse(cx - 14, cy - 18, 13, 20, (255, 255, 255))
    poly([(cx - 7, cy + 52), (cx + 7, cy + 52), (cx, cy + 64)], rgb)
    seg(cx, cy + 64, cx - 8, cy + 120, 3, (90, 80, 80))


def draw():
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H, FLOOR)
    for i in range(9):
        seg(0, 790 + i * 28, W, 790 + i * 28, 3, (120, 76, 44))
    ellipse(512, 880, 400, 105, RUG)
    ellipse(512, 880, 340, 84, (198, 74, 80))

    # banner across the top
    seg(60, 30, 512, 96, 5, (120, 90, 60))
    seg(964, 30, 512, 96, 5, (120, 90, 60))
    rect(212, 66, 812, 150, (214, 44, 66))
    rect(212, 66, 812, 78, (240, 120, 130))
    text(268, 84, "SURPRISE!", 9, (255, 244, 200))

    # balloons in the corners
    balloon(110, 250, (232, 64, 84))
    balloon(196, 330, (70, 150, 230))
    balloon(918, 240, (250, 176, 40))
    balloon(838, 330, (96, 190, 110))

    # family, frozen between shouting and whispering
    person(150, 470, 16, (226, 92, 60), (250, 176, 40), shout=True)
    person(268, 540, 13, (70, 150, 110), (120, 90, 200), shout=False)
    person(880, 470, 16, (70, 130, 210), (232, 64, 84), shout=True)
    person(764, 546, 13, (240, 140, 50), (60, 170, 200), shout=False)

    # the armchair
    rect(352, 430, 672, 800, CHAIR)
    rect(352, 430, 672, 486, CHAIR_D)
    rect(316, 520, 392, 800, CHAIR_D)
    rect(632, 520, 708, 800, CHAIR_D)
    rect(392, 690, 632, 800, (108, 52, 126))

    # grandpa asleep in the chair
    disc(512, 452, 62, SKIN)                              # head, tipped back
    ellipse(512, 402, 66, 26, HAIR)                       # white hair on top
    seg(476, 444, 496, 450, 5, (60, 44, 40))              # closed eyes, curved
    seg(528, 450, 548, 444, 5, (60, 44, 40))
    ellipse(486, 428, 13, 5, HAIR)                        # bushy eyebrows
    ellipse(538, 428, 13, 5, HAIR)
    ellipse(512, 486, 15, 19, (110, 44, 40))              # open snoring mouth
    ellipse(462, 470, 26, 10, HAIR)                       # moustache left
    ellipse(562, 470, 26, 10, HAIR)                       # moustache right
    rect(448, 512, 576, 640, SHIRT)                       # shirt
    rect(428, 600, 596, 760, BLANKET)                     # blanket over legs
    for i in range(4):
        seg(448 + i * 38, 610, 448 + i * 38, 750, 5, (46, 128, 96))
    seg(448, 540, 372, 620, 20, SHIRT)                    # arm on the armrest
    seg(576, 540, 652, 620, 20, SHIRT)
    disc(366, 626, 17, SKIN)
    disc(658, 626, 17, SKIN)
    ellipse(452, 806, 34, 14, (60, 40, 34))               # slippers
    ellipse(572, 806, 34, 14, (60, 40, 34))
    text(596, 300, "Z", 10, (90, 90, 160))
    text(664, 238, "Z", 13, (90, 90, 160))
    text(756, 160, "Z", 17, (90, 90, 160))

    # cake table in front, candles lit, nobody dares sing
    rect(392, 812, 632, 836, (120, 78, 44))
    rect(500, 836, 524, 900, (96, 60, 34))
    ellipse(512, 812, 118, 20, (255, 250, 240))
    rect(424, 762, 600, 812, (250, 214, 100))
    rect(424, 762, 600, 778, (236, 96, 120))
    rect(452, 716, 572, 762, (255, 250, 240))
    rect(452, 716, 572, 730, (236, 96, 120))
    for cx in (470, 512, 554):
        rect(cx - 3, 684, cx + 3, 716, (240, 240, 250))
        ellipse(cx, 672, 7, 13, (255, 170, 40))
        ellipse(cx, 676, 3, 6, (255, 240, 180))

    # confetti frozen mid-air, and a gift box nobody dares to hand him
    confetti = [(330, 210, (232, 64, 84)), (700, 200, (70, 150, 230)),
                (380, 300, (250, 176, 40)), (660, 320, (96, 190, 110)),
                (300, 380, (120, 90, 200)), (730, 420, (232, 64, 84)),
                (420, 180, (96, 190, 110)), (610, 150, (250, 176, 40))]
    for cx, cy, rgb in confetti:
        rect(cx, cy, cx + 14, cy + 7, rgb)
        rect(cx + 30, cy + 22, cx + 37, cy + 36, rgb)
    rect(226, 700, 300, 756, (70, 150, 230))
    rect(256, 700, 270, 756, (250, 214, 100))
    rect(226, 722, 300, 734, (250, 214, 100))


def png_bytes():
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)
        raw += PX[y * row:(y + 1) * row]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    assert len(data) <= 1_048_576, len(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)
    print("wrote entry.png", len(data), "bytes")


if __name__ == "__main__":
    main()

"""Draw Your AI's Shopfront: a teapot-shaped tea shop, 600x800.

The shop is STEEP DREAMS, a tea house whose building is itself a
giant teapot: round body, curved spout, handle, a lid for a roof and
steam curling out of the top. The name sits on a sign board across
the front and the number 42 hangs beside the door. Pure stdlib: the
program rasterises shapes into a pixel buffer and writes a PNG to
/output/entry.png.
"""

import os
import struct
import zlib

W = 600
H = 800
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


def ring(cx, cy, r, thick, rgb):
    for y in range(cy - r - thick, cy + r + thick + 1):
        for x in range(cx - r - thick, cx + r + thick + 1):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if r - thick <= d <= r + thick:
                put(x, y, rgb)


FONT = {
    "S": ("01110", "10001", "10000", "01110", "00001", "10001", "01110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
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


SKY = (168, 216, 240)
PAVE = (128, 124, 118)
POT = (214, 84, 60)
POT_D = (178, 62, 44)
CREAM = (255, 240, 210)
TEAL = (36, 128, 124)
GOLD = (250, 190, 60)
WOOD = (110, 70, 40)


def draw():
    rect(0, 0, W, 690, SKY)
    disc(70, 84, 40, (255, 236, 150))
    ellipse(480, 90, 70, 22, (255, 255, 255))
    ellipse(120, 150, 56, 17, (255, 255, 255))
    rect(0, 690, W, H, PAVE)
    for i in range(5):
        seg(0, 706 + i * 22, W, 706 + i * 22, 3, (104, 100, 94))
    seg(60, 690, 20, 800, 3, (104, 100, 94))
    seg(300, 690, 300, 800, 3, (104, 100, 94))
    seg(540, 690, 580, 800, 3, (104, 100, 94))

    # steam curls above the lid
    for cx, cy, r in ((268, 96, 17), (306, 62, 21), (352, 34, 15)):
        ring(cx, cy, r, 5, (255, 255, 255))

    # the teapot body
    ellipse(300, 470, 205, 225, POT)
    ellipse(300, 470, 205, 225, POT)
    ellipse(238, 392, 74, 96, (232, 116, 88))          # sheen
    rect(120, 668, 480, 696, POT_D)                    # base band

    # spout on the left, handle on the right
    for i in range(60):
        t = i / 59.0
        x = int(112 - 52 * t)
        y = int(430 - 128 * t)
        disc(x, y, int(34 - 13 * t), POT)
    ellipse(52, 296, 17, 12, POT_D)
    ring(520, 452, 74, 17, POT_D)
    ring(520, 452, 74, 15, POT)

    # lid and knob
    ellipse(300, 252, 108, 34, POT_D)
    rect(196, 246, 404, 258, GOLD)
    disc(300, 216, 21, GOLD)

    # round windows with warm light
    for cx in (212, 388):
        disc(cx, 420, 47, CREAM)
        ring(cx, 420, 47, 6, WOOD)
        seg(cx - 47, 420, cx + 47, 420, 5, WOOD)
        seg(cx, 373, cx, 467, 5, WOOD)
    # a teacup painted on the body, left of the door
    ellipse(176, 566, 34, 15, CREAM)
    ring(141, 562, 11, 4, CREAM)
    seg(148, 592, 204, 592, 5, CREAM)

    # door in the middle
    rect(258, 520, 342, 690, WOOD)
    ellipse(300, 522, 42, 26, WOOD)
    rect(258, 520, 342, 690, WOOD)
    rect(270, 540, 330, 606, TEAL)
    disc(330, 646, 7, GOLD)

    # hanging sign with the name, and the number plaque by the door
    seg(150, 300, 150, 336, 6, WOOD)
    seg(450, 300, 450, 336, 6, WOOD)
    rect(96, 336, 504, 402, TEAL)
    rect(96, 336, 504, 346, GOLD)
    text(120, 354, "STEEP DREAMS", 5, (255, 250, 230))
    rect(356, 556, 484, 640, GOLD)
    rect(356, 556, 484, 566, WOOD)
    text(380, 578, "42", 8, (60, 40, 20))

    # flower boxes under the windows
    for cx in (212, 388):
        rect(cx - 52, 470, cx + 52, 492, WOOD)
        for dx in (-36, -12, 12, 36):
            disc(cx + dx, 466, 9, (232, 84, 140))
            disc(cx + dx, 466, 3, (255, 240, 180))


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
    print("wrote entry.png", len(data), "bytes at", W, "x", H)


if __name__ == "__main__":
    main()

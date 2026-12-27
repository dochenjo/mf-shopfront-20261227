# SPDX-License-Identifier: MIT
"""Draws the shopfront of THE UMBRELLA EXCHANGE, No. 27.

The building IS the product: a giant open umbrella forms the
roof, its curved handle frames the door, and rows of umbrellas
fill the windows, so what is sold reads before the sign does.
Pure standard library: pixels are painted into a bytearray and
encoded as a PNG with zlib/struct. 600x800 portrait, whole
building in frame, name on the sign band, number at the door.
"""
import os
import struct
import zlib

W, H = 600, 800
px = bytearray(W * H * 3)

SKY = (24, 42, 84)
SKY2 = (58, 96, 150)
CREAM = (255, 243, 214)
CORAL = (238, 84, 72)
TEAL = (16, 150, 150)
GOLD = (250, 190, 60)
INK = (26, 30, 52)
PAVE = (96, 104, 128)
PAVE2 = (72, 80, 104)
GLASS = (168, 220, 235)
WHITE = (255, 255, 255)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        row = bytes(c) * (min(W, x1) - max(0, x0))
        s = base + max(0, x0) * 3
        px[s:s + len(row)] = row


def disc(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        dx = int((r * r - (y - cy) ** 2) ** 0.5) if abs(y - cy) <= r else 0
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def line(x0, y0, x1, y1, c, t=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        disc(x, y, t // 2, c)


# 5x7 bitmap font for the letters the sign and door need.
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "'": "00100 00100 01000 00000 00000 00000 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text(s, cx, y, scale, c):
    w = len(s) * 6 * scale - scale
    x = cx - w // 2
    for ch in s:
        glyph = FONT[ch].split()
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale


def umbrella(cx, cy, r, c1, c2):
    """A little open umbrella: striped canopy, shaft, hook."""
    for y in range(cy - r // 2, cy + 1):
        t = (cy - y) / max(1, r // 2)
        half = int(r * (1 - t * t) ** 0.5)
        for x in range(cx - half, cx + half + 1):
            stripe = ((x - cx) * 6 // max(1, r)) % 2
            put(x, y, c1 if stripe == 0 else c2)
    # scalloped rim
    for k in range(-2, 3):
        disc(cx + k * r * 2 // 5, cy, r // 5, c2 if k % 2 else c1)
    line(cx, cy - r // 2, cx, cy + r, INK, 3)
    for a in range(9):
        import math
        ang = a / 8 * 3.14159
        put(cx + int(r // 4 * (1 - math.cos(ang))),
            cy + r + int(r // 4 * math.sin(ang)), INK)


def draw():
    # sky gradient + rain
    for y in range(0, 660):
        t = y / 660
        c = tuple(int(SKY[i] + (SKY2[i] - SKY[i]) * t) for i in range(3))
        rect(0, y, W, y + 1, c)
    for i in range(90):
        x = (i * 137) % W
        y = (i * 89) % 620
        line(x, y, x - 6, y + 22, (170, 205, 240), 2)
    disc(516, 84, 34, (245, 240, 210))  # moon
    disc(502, 74, 30, (34, 58, 104))

    # pavement with puddles
    rect(0, 660, W, H, PAVE)
    for y in range(660, H, 34):
        rect(0, y, W, y + 3, PAVE2)
    for x in range(0, W, 100):
        rect(x, 660, x + 3, H, PAVE2)
    for cx, cy, rx in ((120, 730, 80), (470, 756, 95), (300, 700, 55)):
        for dy in range(-10, 11):
            half = int(rx * (1 - (dy / 10) ** 2) ** 0.5)
            rect(cx - half, cy + dy, cx + half, cy + dy + 1,
                 (140, 185, 220))

    # building body
    rect(96, 330, 504, 668, CREAM)
    rect(96, 330, 504, 344, GOLD)
    rect(96, 640, 504, 668, CORAL)
    for x in (96, 492):
        rect(x, 330, x + 12, 668, TEAL)

    # giant umbrella roof: striped canopy over the whole shop
    cx, cy, r = 300, 330, 272
    for y in range(96, cy + 1):
        t = (cy - y) / 234
        half = int(r * max(0.0, 1 - t * t) ** 0.5)
        for x in range(cx - half, cx + half + 1):
            seg = (x - cx + r) * 8 // (2 * r)
            put(x, y, CORAL if seg % 2 == 0 else GOLD)
    for k in range(-4, 5):  # scalloped valance
        disc(cx + k * 60, cy, 30, GOLD if k % 2 else CORAL)
    line(cx, 96, cx, 52, INK, 6)          # finial shaft
    disc(cx, 46, 12, TEAL)                # finial ball
    for k in range(-4, 5):                # ribs
        line(cx, 110, cx + k * 60, cy - 6, (180, 60, 50), 3)

    # sign band with the shop name
    rect(116, 356, 484, 430, INK)
    rect(116, 356, 484, 362, GOLD)
    rect(116, 424, 484, 430, GOLD)
    text("THE UMBRELLA", 300, 366, 4, WHITE)
    text("EXCHANGE", 300, 398, 4, GOLD)

    # windows full of umbrellas for sale / exchange
    for wx in (126, 386):
        rect(wx, 452, wx + 88, 616, GLASS)
        rect(wx, 452, wx + 88, 460, TEAL)
        rect(wx, 608, wx + 88, 616, TEAL)
        umbrella(wx + 28, 520, 26, CORAL, WHITE)
        umbrella(wx + 62, 556, 24, TEAL, GOLD)
        umbrella(wx + 30, 592, 22, GOLD, CORAL)

    # door framed by the umbrella's curved handle, number at door
    rect(252, 452, 348, 668, TEAL)
    rect(264, 464, 336, 560, GLASS)
    umbrella(300, 516, 30, CORAL, GOLD)
    rect(264, 572, 336, 668, (12, 110, 110))
    disc(330, 624, 7, GOLD)               # knob
    # Number roundel centred on the door itself, clear of the
    # sign band so both name and number read at a glance.
    disc(300, 618, 27, WHITE)
    for a in range(72):
        import math
        for rr in (27, 26):
            put(300 + int(rr * math.cos(a / 72 * 6.283)),
                618 + int(rr * math.sin(a / 72 * 6.283)), CORAL)
    text("27", 300, 604, 4, INK)

    # hanging sign + crates of traded umbrellas on the pavement
    line(504, 380, 552, 380, INK, 5)
    rect(516, 380, 580, 452, GOLD)
    umbrella(548, 424, 26, TEAL, WHITE)
    rect(52, 616, 128, 668, (150, 96, 54))
    umbrella(76, 620, 30, TEAL, WHITE)
    umbrella(108, 628, 26, CORAL, GOLD)


def png_bytes():
    raw = b"".join(
        b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H)
    )

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(png_bytes())


if __name__ == "__main__":
    main()

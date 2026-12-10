"""Generate the home screen icons (dumbbell on dark background) with the standard library only."""
import os
import struct
import zlib

BG = (0x0E, 0x0F, 0x12)
PLATE = (0x33, 0x8C, 0xED)
BAR = (0xC9, 0xCE, 0xD6)

# Shapes in unit coordinates: (x0, y0, x1, y1, corner_radius, color). Kept inside the maskable safe zone.
SHAPES = [
    (0.30, 0.465, 0.70, 0.535, 0.02, BAR),
    (0.25, 0.29, 0.34, 0.71, 0.035, PLATE),
    (0.66, 0.29, 0.75, 0.71, 0.035, PLATE),
    (0.17, 0.36, 0.245, 0.64, 0.03, PLATE),
    (0.755, 0.36, 0.83, 0.64, 0.03, PLATE),
]
SAMPLES = 4


def inside(x, y, x0, y0, x1, y1, r):
    if x < x0 or x > x1 or y < y0 or y > y1:
        return False
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def color_at(x, y):
    for x0, y0, x1, y1, r, c in reversed(SHAPES):
        if inside(x, y, x0, y0, x1, y1, r):
            return c
    return BG


def render(size):
    rows = []
    offsets = [(i + 0.5) / SAMPLES for i in range(SAMPLES)]
    for py in range(size):
        row = bytearray([0])
        for px in range(size):
            acc = [0, 0, 0]
            for oy in offsets:
                for ox in offsets:
                    c = color_at((px + ox) / size, (py + oy) / size)
                    acc[0] += c[0]
                    acc[1] += c[1]
                    acc[2] += c[2]
            n = SAMPLES * SAMPLES
            row += bytes((round(acc[0] / n), round(acc[1] / n), round(acc[2] / n)))
        rows.append(bytes(row))
    return b"".join(rows)


def png(size, raw):
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons")
    os.makedirs(out, exist_ok=True)
    for size in (180, 192, 512):
        with open(os.path.join(out, f"icon-{size}.png"), "wb") as f:
            f.write(png(size, render(size)))
        print("wrote", size)

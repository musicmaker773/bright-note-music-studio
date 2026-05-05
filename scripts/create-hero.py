import math
import struct
import zlib


WIDTH = 1200
HEIGHT = 1500


def lerp(a, b, t):
    return int(a + (b - a) * t)


def blend(dst, src):
    sr, sg, sb, sa = src
    dr, dg, db = dst
    alpha = sa / 255
    return (
        int(sr * alpha + dr * (1 - alpha)),
        int(sg * alpha + dg * (1 - alpha)),
        int(sb * alpha + db * (1 - alpha)),
    )


def rect(pixels, x0, y0, x1, y1, color):
    x0 = max(0, int(x0))
    y0 = max(0, int(y0))
    x1 = min(WIDTH, int(x1))
    y1 = min(HEIGHT, int(y1))
    for y in range(y0, y1):
        row = pixels[y]
        for x in range(x0, x1):
            row[x] = blend(row[x], color)


def rounded_rect(pixels, x0, y0, x1, y1, radius, color):
    for y in range(max(0, y0), min(HEIGHT, y1)):
        for x in range(max(0, x0), min(WIDTH, x1)):
            dx = max(x0 + radius - x, 0, x - (x1 - radius - 1))
            dy = max(y0 + radius - y, 0, y - (y1 - radius - 1))
            if dx * dx + dy * dy <= radius * radius:
                pixels[y][x] = blend(pixels[y][x], color)


def circle(pixels, cx, cy, r, color):
    rr = r * r
    for y in range(max(0, cy - r), min(HEIGHT, cy + r + 1)):
        for x in range(max(0, cx - r), min(WIDTH, cx + r + 1)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= rr:
                pixels[y][x] = blend(pixels[y][x], color)


def line(pixels, x0, y0, x1, y1, color, width=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        x = int(x0 + (x1 - x0) * t)
        y = int(y0 + (y1 - y0) * t)
        circle(pixels, x, y, max(1, width // 2), color)


def write_png(path, pixels):
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for r, g, b in row:
            raw.extend([r, g, b])

    def chunk(tag, data):
        payload = tag + data
        return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


pixels = []
for y in range(HEIGHT):
    row = []
    for x in range(WIDTH):
        t = y / (HEIGHT - 1)
        r = lerp(250, 232, t)
        g = lerp(242, 225, t)
        b = lerp(224, 207, t)
        vignette = ((x - WIDTH / 2) ** 2 / (WIDTH * WIDTH) + (y - HEIGHT / 2) ** 2 / (HEIGHT * HEIGHT))
        row.append((max(0, r - int(vignette * 56)), max(0, g - int(vignette * 44)), max(0, b - int(vignette * 32))))
    pixels.append(row)

# Window and wall frame.
rounded_rect(pixels, 120, 95, 1080, 1320, 34, (255, 252, 246, 172))
rect(pixels, 150, 130, 1050, 760, (230, 238, 232, 145))
line(pixels, 150, 450, 1050, 450, (108, 137, 124, 90), 4)
line(pixels, 600, 130, 600, 760, (108, 137, 124, 80), 4)

# Sheet music.
rounded_rect(pixels, 225, 205, 545, 705, 16, (255, 255, 250, 235))
rounded_rect(pixels, 620, 190, 955, 690, 16, (255, 255, 250, 226))
for base_x in (260, 660):
    for y in range(280, 610, 64):
        line(pixels, base_x, y, base_x + 245, y, (61, 74, 70, 96), 2)
        line(pixels, base_x, y + 16, base_x + 245, y + 16, (61, 74, 70, 80), 2)
        line(pixels, base_x, y + 32, base_x + 245, y + 32, (61, 74, 70, 72), 2)
for note in [(348, 342), (430, 405), (720, 315), (820, 480), (890, 555)]:
    circle(pixels, note[0], note[1], 15, (63, 85, 78, 190))
    line(pixels, note[0] + 13, note[1], note[0] + 13, note[1] - 82, (63, 85, 78, 180), 5)

# Guitar body and neck.
circle(pixels, 350, 930, 160, (171, 109, 75, 230))
circle(pixels, 460, 890, 140, (190, 128, 83, 230))
circle(pixels, 415, 910, 58, (72, 49, 38, 205))
rounded_rect(pixels, 505, 785, 990, 855, 24, (101, 67, 44, 235))
for offset in range(0, 54, 10):
    line(pixels, 415, 905 + offset // 8, 985, 817 + offset, (239, 218, 178, 185), 2)
for fret in range(590, 960, 58):
    line(pixels, fret, 790, fret + 5, 850, (210, 174, 126, 170), 2)

# Piano keys.
rounded_rect(pixels, 150, 1085, 1050, 1285, 18, (43, 51, 50, 225))
key_w = 900 / 14
for i in range(14):
    x0 = 150 + int(i * key_w)
    x1 = 150 + int((i + 1) * key_w) - 2
    rounded_rect(pixels, x0, 1100, x1, 1272, 8, (255, 253, 247, 242))
black_pattern = [0, 1, 3, 4, 5, 7, 8, 10, 11, 12]
for i in black_pattern:
    x = 150 + int((i + 0.72) * key_w)
    rounded_rect(pixels, x, 1100, x + 34, 1202, 5, (38, 45, 44, 248))

# Warm light and small personal details.
circle(pixels, 975, 210, 58, (185, 134, 61, 95))
line(pixels, 930, 265, 1020, 265, (185, 134, 61, 125), 5)
rounded_rect(pixels, 715, 940, 960, 1015, 14, (111, 143, 128, 185))
for x in range(735, 940, 32):
    line(pixels, x, 960, x + 18, 992, (255, 250, 241, 125), 3)

write_png("assets/studio-hero.png", pixels)

"""Entry for make.fun: Loaf Achieved, a robot's first sourdough.

Writes one 1024x1024 PNG to /output/entry.png (gate: 1 MiB max).

The scene, readable at thumbnail size: a tiny kitchen robot,
dusted white with flour, holds a baking tray high above its head.
On the tray sits its first sourdough loaf — gloriously lopsided,
leaning left, one score mark smiling wider than the others, steam
curling up in two proud ribbons. The robot's eyes are squeezed
into happy arcs, its chest light glows like a heart, and flour
handprints decorate its belly. Behind it a warm kitchen: window
with morning light, hanging pans, a shelf of jars, and a flour
sack slumped open on the counter. Confetti of flour motes floats
in the sunbeam. Charm first, comedy second: the loaf is a mess
and the robot could not be prouder.

Drawn with a small pure-standard-library rasteriser (rectangles,
ellipses, polygons, thick lines) on a 2048 canvas box-downscaled
to 1024 for smooth edges, PNG-encoded with zlib. No image
library is needed in the grader's sandbox.
"""
import math
import os
import struct
import zlib

# Supersample factor: draw at 2048, downscale to the 1024 gate.
S = 2
W = H = 1024 * S
canvas = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, y0, x1, y1 = [int(v * S) for v in (x0, y0, x1, y1)]
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        canvas[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = int(rx * math.sqrt(1 - t * t))
        row = bytes(color) * (2 * half + 1)
        i = (y * W + int(cx) - half) * 3
        canvas[i:i + len(row)] = row


def polygon(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            row = bytes(color) * max(0, int(b) - int(a))
            i = (y * W + int(a)) * 3
            canvas[i:i + len(row)] = row


def line(x0, y0, x1, y1, width, color):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
    for k in range(steps + 1):
        t = k / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                width / 2, width / 2, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = 60
    prev = None
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color)
        prev = p


# Palette: warm morning kitchen.
WALL = (250, 231, 199)
WALL_D = (243, 214, 172)
FLOOR = (196, 141, 96)
WOOD = (160, 105, 64)
WOOD_D = (128, 80, 46)
CREAM = (255, 248, 232)
STEEL = (176, 190, 199)
STEEL_D = (120, 138, 150)
TEAL = (64, 145, 150)
TEAL_D = (42, 105, 112)
CORAL = (240, 113, 84)
GOLD = (245, 183, 79)
CRUST = (196, 116, 52)
CRUST_D = (156, 84, 36)
CRUMB = (250, 226, 178)
INK = (52, 44, 40)
WHITE = (255, 255, 255)
SKY = (178, 222, 235)
LEAF = (106, 168, 96)

# Room: wall, floor, skirting.
rect(0, 0, 1024, 760, WALL)
rect(0, 760, 1024, 1024, FLOOR)
for x in range(0, 1024, 128):
    line(x, 760, x - 60, 1024, 3, (178, 124, 82))
rect(0, 742, 1024, 762, WOOD_D)

# Window with morning sky, sun and hills (left).
rect(70, 90, 360, 430, WOOD)
rect(88, 108, 342, 412, SKY)
ellipse(150, 175, 42, 42, (255, 226, 130))
ellipse(150, 175, 58, 58, (255, 238, 170))
ellipse(150, 175, 42, 42, (255, 226, 130))
polygon([(88, 412), (88, 330), (200, 270), (342, 350), (342, 412)], LEAF)
polygon([(88, 412), (180, 320), (280, 360), (342, 412)], (88, 148, 82))
rect(205, 108, 225, 412, WOOD)
rect(88, 250, 342, 268, WOOD)
# Curtains.
polygon([(70, 90), (140, 90), (118, 300), (70, 340)], CORAL)
polygon([(360, 90), (292, 90), (314, 300), (360, 340)], CORAL)
# Sunbeam across the room.
polygon([(120, 430), (340, 430), (760, 900), (420, 900)], (255, 240, 190))

# Shelf with jars (right).
rect(660, 210, 980, 232, WOOD)
for jx, jc in [(700, CORAL), (775, GOLD), (850, TEAL), (925, (214, 120, 150))]:
    rect(jx - 26, 140, jx + 26, 210, CREAM)
    rect(jx - 26, 168, jx + 26, 210, jc)
    rect(jx - 30, 128, jx + 30, 142, WOOD_D)
# Hanging pans.
line(700, 300, 700, 345, 6, INK)
ellipse(700, 395, 52, 52, STEEL_D)
ellipse(700, 395, 40, 40, STEEL)
line(830, 300, 830, 340, 6, INK)
ellipse(830, 385, 44, 44, (90, 90, 96))
ellipse(830, 385, 33, 33, (130, 130, 138))
rect(640, 292, 980, 306, WOOD_D)

# Counter with flour sack and rolling pin (right, low).
rect(690, 700, 1024, 730, WOOD)
rect(710, 730, 760, 920, WOOD_D)
rect(950, 730, 1000, 920, WOOD_D)
polygon([(790, 700), (810, 600), (900, 600), (920, 700)], CREAM)
ellipse(855, 602, 48, 16, WHITE)
rect(812, 640, 898, 676, CORAL)
ellipse(855, 658, 20, 14, CREAM)
line(730, 685, 800, 685, 20, (222, 184, 130))
ellipse(722, 685, 12, 12, WOOD_D)
ellipse(808, 685, 12, 12, WOOD_D)

# Bunting across the top.
line(0, 40, 1024, 10, 4, WOOD_D)
for i, bc in enumerate([CORAL, GOLD, TEAL, (214, 120, 150), LEAF] * 3):
    bx = 40 + i * 68
    by = 38 - i * 2
    polygon([(bx, by), (bx + 44, by - 2), (bx + 22, by + 52)], bc)

# --- The robot, centre stage ---
# Legs and feet.
rect(452, 800, 492, 880, STEEL_D)
rect(532, 800, 572, 880, STEEL_D)
ellipse(462, 892, 52, 20, TEAL_D)
ellipse(562, 892, 52, 20, TEAL_D)
# Body: rounded teal belly.
ellipse(512, 690, 150, 145, TEAL)
ellipse(512, 690, 150, 145, TEAL)
rect(362, 600, 662, 720, TEAL)
ellipse(512, 600, 150, 60, TEAL)
ellipse(512, 725, 132, 110, (84, 165, 170))
# Chest heart-light.
ellipse(512, 665, 34, 30, CORAL)
polygon([(482, 672), (542, 672), (512, 716)], CORAL)
ellipse(512, 665, 44, 40, (255, 170, 140))
ellipse(512, 665, 34, 30, CORAL)
polygon([(482, 672), (542, 672), (512, 716)], CORAL)
# Belly buttons.
for bx in (462, 512, 562):
    ellipse(bx, 760, 13, 13, GOLD)
# Flour handprints and dust on the belly.
for hx, hy in [(430, 700), (596, 724), (470, 795), (575, 640)]:
    ellipse(hx, hy, 20, 16, WHITE)
    for fx in (-16, -6, 5, 15):
        ellipse(hx + fx, hy - 20, 6, 9, WHITE)
for dx, dy, dr in [(400, 620, 10), (630, 660, 12), (512, 820, 14),
                   (445, 745, 8), (600, 790, 9)]:
    ellipse(dx, dy, dr, dr * 0.7, (255, 252, 244))

# Arms raised high, holding the tray.
line(385, 640, 300, 470, 44, TEAL_D)
line(639, 640, 724, 470, 44, TEAL_D)
line(385, 640, 300, 470, 30, TEAL)
line(639, 640, 724, 470, 30, TEAL)
ellipse(296, 462, 34, 30, STEEL)
ellipse(728, 462, 34, 30, STEEL)
for fx in (-22, 0, 22):
    ellipse(296 + fx, 432, 10, 16, STEEL)
    ellipse(728 + fx, 432, 10, 16, STEEL)

# Head: cream dome, happy arc eyes, open smile, rosy cheeks.
rect(492, 545, 532, 600, STEEL_D)
ellipse(512, 455, 138, 118, CREAM)
ellipse(512, 455, 138, 118, CREAM)
rect(374, 420, 650, 500, CREAM)
ellipse(512, 545, 105, 42, CREAM)
# Ears / side dials.
ellipse(372, 470, 26, 34, CORAL)
ellipse(652, 470, 26, 34, CORAL)
ellipse(372, 470, 13, 18, GOLD)
ellipse(652, 470, 13, 18, GOLD)
# Antenna with a flour-dusted star.
line(512, 345, 512, 292, 10, STEEL_D)
ellipse(512, 278, 22, 22, GOLD)
ellipse(512, 278, 12, 12, (255, 214, 120))
# Face screen.
ellipse(512, 462, 108, 88, (44, 62, 72))
arc(462, 470, 26, 200, 340, 11, (140, 240, 220))
arc(562, 470, 26, 200, 340, 11, (140, 240, 220))
arc(512, 492, 34, 15, 165, 11, (140, 240, 220))
ellipse(428, 508, 17, 11, (244, 140, 130))
ellipse(596, 508, 17, 11, (244, 140, 130))
# Flour dust on the head.
for dx, dy, dr in [(440, 375, 16), (585, 368, 13), (512, 352, 18),
                   (405, 420, 10), (622, 425, 11)]:
    ellipse(dx, dy, dr, dr * 0.65, WHITE)

# --- The tray and the gloriously lopsided loaf ---
ellipse(512, 300, 265, 34, STEEL_D)
ellipse(512, 292, 265, 34, STEEL)
ellipse(512, 288, 235, 26, (205, 218, 226))
# Loaf body leaning left: big dome, squashed right side.
ellipse(478, 218, 185, 92, CRUST)
ellipse(430, 196, 140, 78, CRUST)
ellipse(610, 238, 78, 58, CRUST)
polygon([(300, 290), (700, 290), (660, 210), (340, 200)], CRUST)
ellipse(478, 218, 185, 92, CRUST)
ellipse(452, 192, 132, 66, (212, 138, 70))
# Flour dusting on top.
ellipse(452, 168, 105, 34, (250, 238, 214))
ellipse(560, 196, 60, 24, (250, 238, 214))
# Score marks: three slashes, the middle one grinning widest.
for sx, sy, sw in [(380, 205, 10), (478, 182, 15), (572, 208, 10)]:
    line(sx - 34, sy + 12, sx + 34, sy - 14, sw, CRUMB)
    line(sx - 34, sy + 12, sx + 34, sy - 14, sw // 2, CRUST_D)
# A crack where it burst with pride.
line(640, 250, 612, 272, 7, CRUMB)
line(612, 272, 632, 288, 7, CRUMB)

# Steam ribbons.
for sx in (420, 540):
    pts = [(sx + 26 * math.sin(k / 2.2), 128 - k * 11) for k in range(9)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], 13, (255, 255, 255))
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], 6, (238, 244, 246))

# Flour motes and sparkles in the sunbeam.
for mx, my in [(250, 520), (330, 610), (210, 680), (700, 560),
               (770, 650), (180, 800), (830, 780), (640, 430)]:
    ellipse(mx, my, 7, 7, WHITE)
for sx, sy in [(238, 350), (790, 420), (700, 180), (300, 170)]:
    polygon([(sx, sy - 26), (sx + 7, sy - 7), (sx + 26, sy),
             (sx + 7, sy + 7), (sx, sy + 26), (sx - 7, sy + 7),
             (sx - 26, sy), (sx - 7, sy - 7)], GOLD)

# Flour spill at the robot's feet.
ellipse(512, 918, 190, 30, (255, 250, 238))
ellipse(390, 906, 70, 20, WHITE)
ellipse(640, 910, 80, 22, WHITE)


def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            r = g = b = 0
            for dy in (0, 1):
                base = ((2 * y + dy) * W + 2 * x) * 3
                r += canvas[base] + canvas[base + 3]
                g += canvas[base + 1] + canvas[base + 4]
                b += canvas[base + 2] + canvas[base + 5]
            i = (y * 1024 + x) * 3
            out[i], out[i + 1], out[i + 2] = r // 4, g // 4, b // 4
    return out


def chunk(tag, data):
    body = tag + data
    return (struct.pack(">I", len(data)) + body
            + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


def write_png(path):
    pixels = downscale()
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        raw += pixels[y * 1024 * 3:(y + 1) * 1024 * 3]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = write_png(os.path.join(out_dir, "entry.png"))
    if size > 1048576:
        raise ValueError("entry.png is over the 1 MiB gate")


if __name__ == "__main__":
    main()

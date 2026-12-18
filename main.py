#!/usr/bin/env python3
"""Soundproofed -- round-2 entry for "World's Worst Alarm Clock: Wake the Cat".

Writes one caption-free 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png). Pure standard library, deterministic.

Candidate concepts drafted for this round:
  A. Clock blasting a megaphone at a cat in earmuffs.
     Rejected: the field is flooded with megaphone/earmuff titles; a judge
     who has seen it a hundred times scores it as stock.
  B. Cat's paw resting on the snooze button / clock used as a pillow.
     Rejected: equally flooded (snooze-paw and pillow titles everywhere),
     and the clock reads as passive rather than frantically trying.
  C. CHOSEN -- "Soundproofed": the huge orange cat has trapped the little
     red twin-bell clock under a glass bell jar and curled up asleep on top
     of the jar. Inside, the clock screams, pounds the glass with both
     hands, bells shaking, sweat flying, sound arcs bouncing uselessly off
     the inside of the dome. One gag, readable at thumbnail size: maximum
     effort, hermetically sealed; total bliss, sleeping on the lid.
     No text, no letters, no numerals anywhere in the picture.
"""
import math
import os
import struct
import zlib

SS = 2                      # supersampling factor for smooth edges
W = H = 1024 * SS


def C(hexstr, a=255):
    return (int(hexstr[0:2], 16), int(hexstr[2:4], 16),
            int(hexstr[4:6], 16), a)


# palette: deep night teal, warm orange cat, alarm red, cream, glass blue
NAVY = C("14263f")
TEAL = C("1d4a56")
RUG = C("274b63")
RUG_RING = C("35657f")
WOOD = C("8a5a33")
WOOD_D = C("6e4525")
CAT = C("f28c28")
CAT_D = C("d96f14")
CAT_L = C("ffb35c")
CREAM = C("fff3d6")
PINK = C("f49ac1")
RED = C("d92b2b")
RED_D = C("a81c1c")
INK = C("23202b")
GLASS = C("bfe6f2", 46)
GLASS_EDGE = C("cfeef7", 215)
GLASS_HI = C("ffffff", 90)
MOON = C("ffe9a8")
SWEAT = C("7fd4f7")
WHITE = C("ffffff")

px = bytearray(W * H * 3)


def blend(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        a = col[3]
        if a >= 255:
            px[i], px[i + 1], px[i + 2] = col[0], col[1], col[2]
        elif a > 0:
            inv = 255 - a
            px[i] = (col[0] * a + px[i] * inv) // 255
            px[i + 1] = (col[1] * a + px[i + 1] * inv) // 255
            px[i + 2] = (col[2] * a + px[i + 2] * inv) // 255


def span(y, x0, x1, col):
    y0 = int(round(y * SS))
    x0 = max(0, int(round(x0 * SS)))
    x1 = min(W - 1, int(round(x1 * SS)))
    a = col[3]
    for y in range(y0, y0 + SS):
        if not (0 <= y < H):
            continue
        if a >= 255:
            row = bytes(col[:3]) * (x1 - x0 + 1)
            i = (y * W + x0) * 3
            px[i:i + len(row)] = row
        else:
            for x in range(x0, x1 + 1):
                blend(x, y, col)


def ellipse(cx, cy, rx, ry, col):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, cx - dx, cx + dx, col)


def disc(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i], xs[i + 1], col)


def capsule(x1, y1, x2, y2, r, col):
    """Thick round-capped line segment."""
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / max(1.0, r * 0.4)))
    for i in range(steps + 1):
        t = i / steps
        disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col)


def arc(cx, cy, rx, ry, a0, a1, r, col):
    """Elliptical arc stroke, angles in degrees (0 = right, 90 = down)."""
    steps = max(8, int(abs(a1 - a0) / 2))
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], r, col)
        prev = p


def ring(cx, cy, rx, ry, r, col):
    arc(cx, cy, rx, ry, 0, 360, r, col)


# ---------------------------------------------------------------- scene
def background():
    for y in range(1024):
        t = y / 1023
        col = tuple(int(NAVY[i] + (TEAL[i] - NAVY[i]) * t) for i in range(3))
        span(y, 0, 1023, col + (255,))
    # a few plain stars and a crescent moon: it is still night, obviously
    for sx, sy, sr in [(90, 110, 5), (180, 60, 4), (880, 90, 5), (950, 190, 4),
                       (70, 300, 4), (930, 330, 4), (820, 50, 3), (250, 140, 3)]:
        disc(sx, sy, sr, C("d9ecf5", 200))
    disc(120, 150, 46, MOON)
    disc(148, 132, 40, C("17304a"))
    # floor rug
    ellipse(512, 905, 470, 105, RUG)
    ring(512, 905, 400, 82, 7, RUG_RING)
    ring(512, 905, 300, 58, 6, RUG_RING)


def jar_base():
    ellipse(512, 884, 392, 56, WOOD_D)
    ellipse(512, 868, 392, 54, WOOD)
    ellipse(512, 862, 350, 44, C("9c6a3d"))


def clock():
    cx, cy = 512, 672
    # frantic little legs, braced and skidding
    capsule(cx - 62, cy + 128, cx - 128, cy + 205, 15, INK)
    capsule(cx + 62, cy + 128, cx + 140, cy + 198, 15, INK)
    ellipse(cx - 138, cy + 210, 34, 14, INK)
    ellipse(cx + 150, cy + 203, 34, 14, INK)
    # arms pounding outward on the glass
    capsule(cx - 118, cy + 18, cx - 238, cy - 66, 16, INK)
    capsule(cx + 118, cy + 18, cx + 244, cy - 52, 16, INK)
    disc(cx - 248, cy - 72, 27, CREAM)          # fists
    disc(cx + 254, cy - 58, 27, CREAM)
    ring(cx - 248, cy - 72, 27, 27, 5, INK)
    ring(cx + 254, cy - 58, 27, 27, 5, INK)
    # bells, mid-shake, with motion ticks
    for sgn in (-1, 1):
        bx, by = cx + sgn * 128, cy - 168
        capsule(cx + sgn * 78, cy - 118, bx, by + 26, 11, INK)
        ellipse(bx, by, 62, 44, RED)
        ellipse(bx - sgn * 16, by - 14, 26, 15, C("f26d6d"))
        for k in range(3):
            ang = math.radians(-90 + sgn * (38 + k * 30))
            x1 = bx + 78 * math.cos(ang)
            y1 = by + 62 * math.sin(ang)
            capsule(x1, y1, x1 + 26 * math.cos(ang), y1 + 26 * math.sin(ang),
                    6, MOON)
    # hammer flailing between the bells
    capsule(cx, cy - 140, cx + 34, cy - 196, 9, INK)
    disc(cx + 40, cy - 202, 17, INK)
    # body
    disc(cx, cy, 158, RED)
    disc(cx, cy, 140, CREAM)
    ring(cx, cy, 158, 158, 7, RED_D)
    # hour ticks only -- no numerals, no text
    for k in range(12):
        a = math.radians(k * 30 - 90)
        r0 = 112 if k % 3 else 104
        capsule(cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                cx + 126 * math.cos(a), cy + 126 * math.sin(a),
                6 if k % 3 else 8, INK)
    # hands flung to roughly seven o'clock, trembling
    capsule(cx, cy, cx - 58, cy + 66, 11, INK)
    capsule(cx, cy, cx + 14, cy - 96, 8, RED_D)
    disc(cx, cy, 14, RED_D)
    # squeezed-shut shouting eyes
    capsule(cx - 78, cy - 52, cx - 38, cy - 30, 9, INK)
    capsule(cx - 78, cy - 8, cx - 38, cy - 30, 9, INK)
    capsule(cx + 78, cy - 52, cx + 38, cy - 30, 9, INK)
    capsule(cx + 78, cy - 8, cx + 38, cy - 30, 9, INK)
    # wide-open screaming mouth
    ellipse(cx, cy + 58, 44, 54, C("7c1d1d"))
    ellipse(cx, cy + 86, 30, 24, C("c94f5e"))
    polygon([(cx - 40, cy + 14), (cx + 40, cy + 14), (cx + 30, cy + 36),
             (cx - 30, cy + 36)], WHITE)
    ring(cx, cy + 58, 44, 54, 6, INK)
    # sweat flying off in every direction
    for sx, sy, ang in [(-196, -150, 210), (200, -140, -30), (-228, -30, 180),
                        (232, -16, 0), (-170, -212, 240), (176, -206, -60)]:
        x, y = cx + sx, cy + sy
        a = math.radians(ang)
        polygon([(x + 20 * math.cos(a), y + 20 * math.sin(a)),
                 (x + 13 * math.cos(a + 2.4), y + 13 * math.sin(a + 2.4)),
                 (x + 13 * math.cos(a - 2.4), y + 13 * math.sin(a - 2.4))],
                SWEAT)
        disc(x, y, 12, SWEAT)
    # sound arcs bouncing around inside the jar, going nowhere
    arc(cx - 250, cy - 120, 52, 52, 100, 260, 7, MOON)
    arc(cx + 250, cy - 120, 52, 52, -80, 80, 7, MOON)
    arc(cx, cy - 252, 90, 40, 200, 340, 7, MOON)


def glass_jar():
    # bell-jar silhouette: dome top, straight sides, sitting on the tray
    top, base, half = 318, 866, 348
    for yy in range(top, base + 1):
        if yy < top + 240:
            t = (yy - top) / 240
            dx = half * math.sqrt(max(0.0, 1 - (1 - t) ** 2))
        else:
            dx = half
        span(yy, 512 - dx, 512 + dx, GLASS)
    # outline
    pts = []
    for i in range(41):
        a = math.radians(180 + i * 180 / 40)
        pts.append((512 + half * math.cos(a), top + 240 + 240 * math.sin(a)))
    for i in range(len(pts) - 1):
        capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 7,
                GLASS_EDGE)
    capsule(512 - half, top + 240, 512 - half, base, 7, GLASS_EDGE)
    capsule(512 + half, top + 240, 512 + half, base, 7, GLASS_EDGE)
    capsule(512 - half, base, 512 + half, base, 7, GLASS_EDGE)
    # knob the cat is squashing, and a long highlight streak
    ellipse(512, top - 6, 44, 20, GLASS_EDGE)
    capsule(300, 520, 272, 680, 6, C("ffffff", 42))
    capsule(748, 500, 768, 610, 5, C("ffffff", 36))


def cat():
    # enormous orange loaf curled asleep across the top of the jar
    ellipse(512, 264, 330, 124, CAT)                    # body
    ellipse(512, 306, 302, 88, CAT)                     # sagging over the lid
    # back stripes
    for sx, sy in [(300, 184), (410, 160), (530, 154), (650, 168), (748, 204)]:
        capsule(sx, sy, sx + 14, sy + 52, 13, CAT_D)
    # tail wrapped around the front, tip twitching in a dream
    arc(512, 300, 318, 100, 18, 162, 27, CAT)
    for a_deg in (42, 74, 106, 138):
        a = math.radians(a_deg)
        x, y = 512 + 318 * math.cos(a), 300 + 100 * math.sin(a)
        capsule(x, y - 24, x, y + 24, 11, CAT_D)
    ellipse(842, 346, 52, 34, CAT_L)                    # tail tip
    # one hind paw dangling limp over the glass, utterly relaxed
    capsule(742, 332, 796, 478, 34, CAT)
    ellipse(800, 500, 44, 36, CAT)
    for dx in (-22, 0, 22):
        capsule(800 + dx, 522, 800 + dx, 540, 5, CAT_D)
    ellipse(800, 492, 20, 15, PINK)                     # toe beans
    # head resting on crossed front paws, left of centre
    hx, hy = 330, 268
    polygon([(hx - 92, hy - 52), (hx - 108, hy - 150), (hx - 26, hy - 96)], CAT)
    polygon([(hx + 92, hy - 52), (hx + 108, hy - 150), (hx + 26, hy - 96)], CAT)
    polygon([(hx - 84, hy - 66), (hx - 94, hy - 128), (hx - 40, hy - 90)], PINK)
    polygon([(hx + 84, hy - 66), (hx + 94, hy - 128), (hx + 40, hy - 90)], PINK)
    disc(hx, hy, 112, CAT)
    ellipse(hx, hy + 52, 66, 48, CREAM)                 # muzzle
    for dx in (-38, 0, 38):                             # forehead stripes
        capsule(hx + dx, hy - 104, hx + dx, hy - 66, 10, CAT_D)
    arc(hx - 52, hy - 8, 30, 22, 15, 165, 9, INK)       # blissful closed eyes
    arc(hx + 52, hy - 8, 30, 22, 15, 165, 9, INK)
    polygon([(hx - 16, hy + 34), (hx + 16, hy + 34), (hx, hy + 52)], PINK)
    arc(hx - 20, hy + 44, 20, 16, 10, 150, 6, INK)      # contented smile
    arc(hx + 20, hy + 44, 20, 16, 30, 170, 6, INK)
    for sgn in (-1, 1):                                 # whiskers
        for k, dy in enumerate((-6, 12, 30)):
            capsule(hx + sgn * 62, hy + 40 + dy,
                    hx + sgn * 168, hy + 22 + dy + k * 8, 4, WHITE)
    ellipse(hx - 30, hy + 118, 74, 30, CAT_L)           # crossed front paws
    ellipse(hx + 44, hy + 126, 74, 30, CAT)
    # sleep bubbles drifting up from the nose (no letters, ever)
    for bx, by, br in [(238, 150, 17), (196, 102, 24), (140, 48, 32)]:
        ring(bx, by, br, br, 6, C("cfeef7", 220))
        disc(bx - br // 3, by - br // 3, max(3, br // 4), C("ffffff", 200))


def render():
    background()
    jar_base()
    clock()
    glass_jar()
    cat()


def downsample():
    out = bytearray(1024 * 1024 * 3)
    n = SS * SS
    for y in range(1024):
        for x in range(1024):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * W + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += px[i]
                    g += px[i + 1]
                    b += px[i + 2]
            o = (y * 1024 + x) * 3
            out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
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
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    render()
    size = write_png(os.path.join(out_dir, "entry.png"), downsample())
    print(f"wrote entry.png 1024x1024 {size} bytes")


if __name__ == "__main__":
    main()

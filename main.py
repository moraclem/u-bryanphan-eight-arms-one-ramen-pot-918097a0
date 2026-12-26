#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot.

A single focused octopus chef runs a whole ramen counter at once:
noodles lifted, broth poured, toppings sprinkled, steam fanned,
tickets read, the counter wiped and bowls served -- eight arms,
eight jobs, one steaming pot.  Pure standard library: the picture
is painted into a pixel buffer by hand and encoded as PNG with
zlib/struct, so it runs on a stock Python with nothing installed.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)
rng = random.Random(918097)


# ---------------------------------------------------------------- pixels
def blend(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = col
        elif a > 0.0:
            buf[i] = int(buf[i] + (col[0] - buf[i]) * a)
            buf[i + 1] = int(buf[i + 1] + (col[1] - buf[i + 1]) * a)
            buf[i + 2] = int(buf[i + 2] + (col[2] - buf[i + 2]) * a)


def mix(c1, c2, t):
    return tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))


def shade(col, f):
    return tuple(max(0, min(255, int(c * f))) for c in col)


# ---------------------------------------------------------------- shapes
def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            blend(x, y, col, a)


def ellipse(cx, cy, rx, ry, col, a=1.0, grad=None):
    """Filled ellipse; grad=(top, bottom) paints a vertical gradient."""
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        t = (y - cy) / ry if ry else 0.0
        span = rx * math.sqrt(max(0.0, 1.0 - t * t))
        c = mix(grad[0], grad[1], (t + 1) / 2) if grad else col
        for x in range(max(0, int(cx - span)), min(W, int(cx + span) + 1)):
            blend(x, y, c, a)


def ring(cx, cy, rx, ry, thick, col, a=1.0, a0=0.0, a1=2 * math.pi):
    steps = max(24, int(max(rx, ry) * 2.2))
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        ellipse(cx + rx * math.cos(t), cy + ry * math.sin(t),
                thick, thick, col, a)


def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(W, int(xs[i + 1]) + 1)):
                blend(x, y, col, a)


def line(x1, y1, x2, y2, thick, col, a=1.0):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / max(1.0, thick * 0.45)))
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                thick, thick, col, a)


def bez(p0, p1, p2, p3, n=42):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


def tube(pts, r0, r1, col, a=1.0):
    for i, (x, y) in enumerate(pts):
        r = r0 + (r1 - r0) * i / max(1, len(pts) - 1)
        ellipse(x, y, r, r, col, a)


def curve(p0, p1, p2, p3, thick, col, a=1.0):
    tube(bez(p0, p1, p2, p3), thick, thick, col, a)


# ---------------------------------------------------------------- palette
TEAL_D = (16, 52, 58)
TEAL = (24, 84, 88)
TEAL_L = (44, 122, 118)
WOOD_D = (92, 52, 28)
WOOD = (146, 88, 44)
WOOD_L = (196, 132, 74)
SKIN_T = (255, 150, 84)
SKIN = (242, 106, 58)
SKIN_D = (196, 70, 42)
OUTLINE = (96, 34, 30)
CREAM = (255, 238, 205)
BROTH = (255, 178, 72)
BROTH_D = (222, 122, 34)
NOODLE = (255, 222, 140)
RED = (198, 48, 44)
INDIGO = (38, 58, 104)
WHITE = (252, 248, 238)
INK = (34, 26, 30)


# ---------------------------------------------------------------- room
def background():
    for y in range(H):
        t = y / H
        base = mix((18, 66, 72), (52, 34, 30), t ** 1.4)
        for x in range(W):
            glow = 0.0
            for gx, gy, gr in ((128, 190, 330), (896, 190, 330), (512, 700, 460)):
                d = math.hypot(x - gx, y - gy) / gr
                if d < 1:
                    glow += (1 - d) ** 2
            warm = min(0.55, glow * 0.42)
            c = mix(base, (255, 176, 92), warm)
            i = (y * W + x) * 3
            buf[i], buf[i + 1], buf[i + 2] = c
    # tiled back wall, subtle checker + grout
    for ty in range(0, 700, 64):
        for tx in range(0, W, 64):
            if (tx // 64 + ty // 64) % 2 == 0:
                rect(tx + 2, ty + 2, tx + 62, ty + 62, TEAL_L, 0.10)
            rect(tx, ty, tx + 64, ty + 2, TEAL_D, 0.35)
        rect(0, ty, W, ty + 2, TEAL_D, 0.3)
    # noren curtain across the top, indigo with white wave dots
    for i in range(5):
        x = i * 208
        rect(x + 4, 0, x + 200, 118, INDIGO)
        rect(x + 4, 104, x + 200, 118, shade(INDIGO, 0.7))
        for d in range(6):
            ellipse(x + 34 + d * 30, 46 + (d % 2) * 26, 9, 9, CREAM, 0.85)
            ellipse(x + 34 + d * 30, 46 + (d % 2) * 26, 4, 4, INDIGO, 0.9)
    rect(0, 118, W, 128, WOOD_D)
    # menu boards left and right with brush-stroke rows
    for bx in (36, 856):
        rect(bx, 150, bx + 132, 330, (58, 36, 24))
        rect(bx + 8, 158, bx + 124, 322, (238, 220, 182))
        for r in range(6):
            y = 182 + r * 24
            ellipse(bx + 26, y, 7, 7, RED if r == 0 else INK, 0.9)
            x = bx + 44
            while x < bx + 108:
                wlen = rng.randint(10, 26)
                line(x, y + rng.randint(-3, 3), x + wlen, y + rng.randint(-3, 3),
                     2.6, INK, 0.8)
                x += wlen + 8
    # shelf of stacked bowls behind the chef
    rect(196, 300, 828, 314, WOOD_D)
    for sx in range(226, 800, 72):
        for k in range(3):
            y = 292 - k * 17
            ellipse(sx, y, 30, 11, (232, 226, 214))
            ellipse(sx, y - 3, 30, 9, RED if k == 2 else TEAL)
            ellipse(sx, y - 4, 22, 6, (240, 236, 224))


def lantern(cx, cy):
    for r in range(150, 40, -14):
        ellipse(cx, cy, r, r, (255, 170, 80), 0.055)
    line(cx, 128, cx, cy - 74, 3, INK)
    ellipse(cx, cy, 58, 76, None, grad=((255, 214, 130), (244, 132, 52)))
    for k in range(-3, 4):
        ring(cx, cy, abs(k) * 15 + 4, 74, 2.2, (196, 84, 40), 0.55)
    for k in range(-2, 3):
        ring(cx, cy + k * 26, 56 - abs(k) * 9, 12, 2.0, (196, 84, 40), 0.4)
    ellipse(cx, cy, 17, 24, RED, 0.92)
    ellipse(cx, cy, 8, 13, CREAM, 0.95)
    rect(cx - 16, cy - 84, cx + 16, cy - 72, INK)
    rect(cx - 16, cy + 72, cx + 16, cy + 84, INK)
    for k in range(-2, 3):
        line(cx + k * 6, cy + 84, cx + k * 9, cy + 122, 2.4, RED, 0.9)


# ---------------------------------------------------------------- food
def steam(cx, cy, scale=1.0, alpha=0.5):
    for k, off in enumerate((-40, 4, 44)):
        x = cx + off * scale
        curve((x, cy), (x - 30 * scale, cy - 48 * scale),
              (x + 32 * scale, cy - 88 * scale),
              (x - 6 * scale, cy - 136 * scale),
              7.5 * scale, (255, 250, 240), alpha * 0.62)
        curve((x, cy), (x - 30 * scale, cy - 48 * scale),
              (x + 32 * scale, cy - 88 * scale),
              (x - 6 * scale, cy - 136 * scale),
              3.4 * scale, (255, 255, 250), alpha * 0.8)


def bowl(cx, cy, r, body_col, toppings=True):
    """A steaming ramen bowl seen slightly from above."""
    ellipse(cx, cy + r * 0.52, r * 0.98, r * 0.30, (0, 0, 0), 0.28)  # shadow
    poly([(cx - r, cy), (cx + r, cy), (cx + r * 0.62, cy + r * 0.78),
          (cx - r * 0.62, cy + r * 0.78)], body_col)
    for k in range(5):  # painted stripes down the bowl wall
        t = k / 4
        line(cx - r * 0.92 + t * r * 1.84, cy + r * 0.10,
             cx - r * 0.55 + t * r * 1.10, cy + r * 0.72, 3.2, CREAM, 0.35)
    rect(cx - r * 0.42, cy + r * 0.78, cx + r * 0.42, cy + r * 0.92,
         shade(body_col, 0.72))
    ellipse(cx, cy, r, r * 0.34, shade(body_col, 1.18))          # rim
    ellipse(cx, cy, r * 0.90, r * 0.29, None,
            grad=(BROTH, BROTH_D))                                # glowing broth
    ellipse(cx - r * 0.3, cy - r * 0.08, r * 0.34, r * 0.10,
             (255, 214, 130), 0.75)                               # broth shine
    for k in range(7):                                            # noodle swirls
        nx = cx + rng.uniform(-0.62, 0.62) * r
        ny = cy + rng.uniform(-0.13, 0.13) * r
        ring(nx, ny, rng.uniform(0.13, 0.24) * r, rng.uniform(0.05, 0.09) * r,
             3.4, NOODLE, 0.95)
    if toppings:
        # halved egg
        ex, ey = cx - r * 0.52, cy - r * 0.05
        ellipse(ex, ey, r * 0.21, r * 0.15, WHITE)
        ellipse(ex, ey, r * 0.11, r * 0.09, (255, 166, 40))
        ellipse(ex - r * 0.03, ey - r * 0.03, r * 0.04, r * 0.03, (255, 214, 120))
        # nori sheet standing at the back
        poly([(cx + r * 0.34, cy - r * 0.10), (cx + r * 0.72, cy - r * 0.34),
              (cx + r * 0.82, cy + r * 0.02), (cx + r * 0.46, cy + r * 0.12)],
             (24, 52, 40))
        # narutomaki swirl
        nx, ny = cx + r * 0.38, cy + r * 0.10
        ellipse(nx, ny, r * 0.15, r * 0.11, WHITE)
        ring(nx, ny, r * 0.085, r * 0.06, 3.0, (244, 120, 150))
        ellipse(nx, ny, r * 0.03, r * 0.025, (244, 120, 150))
        # chashu slices + spring onion confetti
        for k in range(2):
            ellipse(cx + r * (0.02 + 0.24 * k), cy - r * 0.14,
                    r * 0.17, r * 0.10, (206, 138, 104))
            ring(cx + r * (0.02 + 0.24 * k), cy - r * 0.14,
                 r * 0.10, r * 0.055, 2.6, (238, 196, 160))
        for _ in range(26):
            gx = cx + rng.uniform(-0.8, 0.8) * r
            gy = cy + rng.uniform(-0.2, 0.2) * r
            ellipse(gx, gy, 3.6, 2.6, (84, 190, 84), 0.95)
            ellipse(gx, gy, 1.6, 1.2, (190, 240, 170), 0.95)


def big_pot(cx, cy):
    ellipse(cx, cy + 118, 168, 34, (0, 0, 0), 0.3)
    poly([(cx - 158, cy), (cx + 158, cy), (cx + 132, cy + 128),
          (cx - 132, cy + 128)], (52, 54, 62))
    for k in range(9):  # brushed metal + rivets
        x = cx - 140 + k * 35
        line(x, cy + 14, x - 12, cy + 118, 3, (96, 100, 112), 0.5)
        ellipse(x, cy + 26, 4, 4, (150, 154, 166))
    ellipse(cx - 168, cy + 34, 20, 13, (40, 42, 50))   # handles
    ellipse(cx + 168, cy + 34, 20, 13, (40, 42, 50))
    ellipse(cx, cy, 162, 46, (110, 114, 126))
    ellipse(cx, cy, 148, 39, None, grad=(BROTH, BROTH_D))
    ellipse(cx - 44, cy - 10, 58, 14, (255, 218, 140), 0.8)
    for k in range(9):
        ring(cx + rng.uniform(-105, 105), cy + rng.uniform(-20, 20),
             rng.uniform(18, 34), rng.uniform(6, 11), 4, NOODLE, 0.95)
    for _ in range(20):  # bubbles
        ellipse(cx + rng.uniform(-130, 130), cy + rng.uniform(-26, 26),
                rng.uniform(3, 8), rng.uniform(2, 5), (255, 232, 180), 0.8)
    # burner flames licking under the pot
    for k in range(7):
        fx = cx - 108 + k * 36
        poly([(fx - 15, cy + 140), (fx, cy + 104 + (k % 2) * 14),
              (fx + 15, cy + 140)], (255, 122, 40), 0.9)
        poly([(fx - 7, cy + 140), (fx, cy + 120), (fx + 7, cy + 140)],
             (255, 206, 92), 0.95)


# ---------------------------------------------------------------- octopus
def arm(p0, p1, p2, p3, r0=44, r1=25):
    """One tapered tentacle: dark outline, warm skin, highlight, suckers."""
    pts = bez(p0, p1, p2, p3, 46)
    tube(pts, r0 + 7, r1 + 7, OUTLINE)
    tube(pts, r0, r1, SKIN)
    hi = [(x - 9, y - 13) for x, y in pts]
    tube(hi, r0 * 0.42, r1 * 0.42, SKIN_T, 0.65)
    for i in range(6, len(pts) - 2, 5):  # cream suckers along the underside
        x, y = pts[i]
        r = r0 + (r1 - r0) * i / (len(pts) - 1)
        ellipse(x + r * 0.34, y + r * 0.52, r * 0.30, r * 0.30, CREAM, 0.95)
        ellipse(x + r * 0.34, y + r * 0.52, r * 0.15, r * 0.15,
                (232, 178, 140), 0.95)
    for _ in range(26):  # skin speckle
        x, y = pts[rng.randrange(len(pts))]
        ellipse(x + rng.uniform(-22, 22), y + rng.uniform(-22, 22),
                rng.uniform(2, 5), rng.uniform(2, 5), SKIN_D, 0.4)
    return pts[-1]


def octopus_body():
    # torso in a white chef coat with a teal apron, behind the counter
    ellipse(512, 700, 252, 250, None, grad=((255, 252, 244), (224, 214, 196)))
    poly([(392, 620), (632, 620), (668, 900), (356, 900)], TEAL)
    poly([(392, 620), (632, 620), (640, 680), (384, 680)], shade(TEAL, 1.25))
    for k in range(4):  # apron pocket stitching + coat buttons
        line(430 + k * 4, 760, 430 + k * 4, 850, 2, CREAM, 0.5)
        ellipse(512, 648 + k * 44, 7, 7, INK, 0.75)
    rect(448, 786, 576, 862, shade(TEAL, 0.82))
    ring(512, 824, 34, 24, 4, CREAM, 0.8)  # little bowl emblem on the pocket
    # the great head
    ellipse(512, 408, 238, 252, OUTLINE)
    ellipse(512, 404, 228, 242, None, grad=(SKIN_T, SKIN_D))
    ellipse(428, 262, 104, 74, (255, 196, 140), 0.55)      # crown highlight
    ellipse(512, 596, 168, 74, SKIN_D, 0.35)               # jaw shadow
    for _ in range(340):                                   # mottled skin
        a = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.random())
        x, y = 512 + 218 * rr * math.cos(a), 404 + 232 * rr * math.sin(a)
        ellipse(x, y, rng.uniform(2, 7), rng.uniform(2, 7),
                SKIN_D if rng.random() < 0.6 else SKIN_T, 0.32)
    # cheeks, freckles
    ellipse(356, 500, 44, 26, (255, 120, 96), 0.55)
    ellipse(668, 500, 44, 26, (255, 120, 96), 0.55)
    for cx in (356, 668):
        for _ in range(9):
            ellipse(cx + rng.uniform(-30, 30), 492 + rng.uniform(-14, 14),
                    3, 3, SKIN_D, 0.6)


def face():
    # hachimaki headband: white band, red disc, knot tails flying right
    poly([(724, 272), (798, 238), (810, 272), (738, 312)], WHITE)
    poly([(730, 310), (806, 316), (798, 348), (734, 342)], shade(WHITE, 0.92))
    line(738, 288, 798, 258, 4, RED, 0.85)
    line(738, 328, 796, 330, 4, RED, 0.85)
    for y in range(212, 330):
        t = (y - 212) / 118
        half = 228 * math.sqrt(max(0.0, 1 - ((y - 404) / 242) ** 2))
        c = mix(WHITE, (226, 216, 198), t)
        for x in range(int(512 - half), int(512 + half)):
            blend(x, y, c)
    rect(284, 316, 740, 330, shade(WHITE, 0.82))
    ellipse(512, 270, 40, 40, RED)
    ellipse(512, 270, 40, 40, RED)
    ring(512, 270, 40, 40, 3, shade(RED, 0.7))
    ellipse(498, 254, 13, 10, (255, 150, 130), 0.8)
    for sx in (348, 676):  # brush-stroke marks on the band
        line(sx - 26, 252, sx + 26, 252, 7, INK, 0.85)
        line(sx, 232, sx, 288, 7, INK, 0.85)
        line(sx - 20, 292, sx + 20, 292, 6, INK, 0.85)
    ellipse(730, 292, 30, 34, WHITE)      # knot
    ring(730, 292, 30, 34, 3, shade(WHITE, 0.75))
    # focused eyes, glancing down-left at the pot
    for cx in (424, 600):
        ellipse(cx, 436, 52, 58, WHITE)
        ring(cx, 436, 52, 58, 5, OUTLINE)
        ellipse(cx - 14, 452, 25, 29, INK)
        ellipse(cx - 22, 440, 9, 11, WHITE)
        ellipse(cx - 4, 464, 5, 6, WHITE, 0.9)
        curve((cx - 54, 412), (cx - 20, 388), (cx + 26, 388), (cx + 54, 414),
              9, OUTLINE)                                    # upper lid
    # determined brows angled in, plus a centre crease
    line(362, 356, 472, 392, 15, OUTLINE)
    line(662, 356, 552, 392, 15, OUTLINE)
    line(500, 372, 506, 402, 6, SKIN_D, 0.8)
    line(524, 372, 518, 402, 6, SKIN_D, 0.8)
    # mouth open mid-shout, calling the next order across the counter
    ellipse(512, 558, 40, 32, OUTLINE)
    ellipse(512, 560, 33, 26, (120, 36, 40))
    ellipse(512, 576, 22, 13, (244, 120, 130))               # tongue
    ellipse(512, 542, 26, 10, WHITE)                         # top teeth
    curve((466, 540), (486, 528), (538, 528), (558, 540), 6, SKIN_D, 0.7)
    ellipse(512, 528, 15, 9, SKIN_D, 0.55)                   # nose bump shadow
    # sweat drops flying off the effort
    for sx, sy, s in ((252, 330, 1.0), (282, 262, 0.8), (772, 392, 0.9),
                      (214, 430, 0.7)):
        poly([(sx, sy - 26 * s), (sx + 15 * s, sy + 12 * s),
              (sx - 15 * s, sy + 12 * s)], (150, 216, 244))
        ellipse(sx, sy + 8 * s, 15 * s, 13 * s, (150, 216, 244))
        ellipse(sx - 5 * s, sy + 4 * s, 5 * s, 6 * s, WHITE, 0.9)


# ---------------------------------------------------------------- counter
def counter():
    rect(0, 792, W, H, WOOD)
    for y in range(792, H):  # plank shading
        t = (y - 792) / (H - 792)
        rect(0, y, W, y + 1, mix(WOOD_L, WOOD_D, t), 0.55)
    rect(0, 792, W, 812, WOOD_L)
    rect(0, 812, W, 820, WOOD_D)
    for py in (884, 956):
        rect(0, py, W, py + 5, WOOD_D, 0.8)
    for _ in range(150):  # wood grain streaks and knots
        y = rng.uniform(820, 1010)
        x = rng.uniform(0, 900)
        curve((x, y), (x + 40, y + rng.uniform(-4, 4)),
              (x + 90, y + rng.uniform(-4, 4)), (x + 140, y),
              rng.uniform(1.2, 2.6), WOOD_D, 0.35)
    for _ in range(12):
        x, y = rng.uniform(40, 984), rng.uniform(840, 990)
        ring(x, y, rng.uniform(8, 16), rng.uniform(4, 8), 2, WOOD_D, 0.5)
    # hanging order tickets on a rail above the counter, far left/right
    for tx in (52, 112, 852, 912):
        rect(tx, 596, tx + 46, 668, CREAM)
        rect(tx, 596, tx + 46, 608, RED)
        for r in range(3):
            line(tx + 8, 622 + r * 14, tx + 38, 622 + r * 14, 3, INK, 0.7)


def customer(cx, flip):
    """Back-of-head silhouette of a hungry customer at the counter."""
    col = (30, 34, 52)
    ellipse(cx, 1030, 118, 92, col)                    # shoulders
    ellipse(cx, 918, 72, 80, col)                      # head
    ellipse(cx - 20 * flip, 872, 40, 30, shade(col, 1.7), 0.8)  # hair sheen
    ellipse(cx + 70 * flip, 928, 15, 20, (232, 178, 140))       # ear
    line(cx + 60 * flip, 990, cx + 128 * flip, 884, 6, (60, 40, 28))  # chopsticks
    line(cx + 76 * flip, 996, cx + 140 * flip, 896, 6, (60, 40, 28))
    for k in range(4):                                 # noodles on the sticks
        curve((cx + (128 + k * 4) * flip, 884 + k * 3),
              (cx + (118 + k * 5) * flip, 930), (cx + (140 + k * 4) * flip, 958),
              (cx + (126 + k * 4) * flip, 986), 3.4, NOODLE, 0.95)


# ---------------------------------------------------------------- props
def chopstick_noodles(tip):
    """Arm 1: chopsticks hoisting a tall curtain of noodles from the pot."""
    x, y = tip
    line(x - 6, y + 8, x + 34, y - 124, 7, (84, 52, 30))
    line(x + 16, y + 14, x + 62, y - 110, 7, (104, 66, 38))
    for k in range(13):
        sx = x + 32 + k * 3.2
        sway = math.sin(k * 1.7) * 15
        curve((sx, y - 118 + abs(k - 6) * 3), (sx + sway, y - 40),
              (sx - sway, y + 90), (sx + sway * 0.6, y + 210),
              4.2, NOODLE if k % 2 else (244, 196, 104), 0.97)
    ellipse(x + 52, y - 122, 34, 15, NOODLE, 0.95)    # noodle bundle on sticks
    for k in range(5):
        ring(x + 32 + k * 11, y - 122, 9, 6, 3, (232, 178, 92))


def ladle(tip):
    """Arm 2: ladle pouring a glossy stream of broth into a bowl."""
    x, y = tip
    line(x, y, x - 92, y - 66, 9, (70, 46, 30))
    ellipse(x - 112, y - 72, 42, 26, (64, 66, 76))
    ellipse(x - 112, y - 80, 36, 19, BROTH)
    ellipse(x - 126, y - 86, 14, 6, (255, 220, 150), 0.9)
    for k in range(5):  # the pour
        curve((x - 140 + k * 5, y - 62), (x - 148 + k * 5, y - 10),
              (x - 142 + k * 5, y + 44), (x - 146 + k * 6, y + 92),
              4.6, (255, 196, 96) if k % 2 else BROTH_D, 0.9)
    for _ in range(16):  # splash droplets
        ellipse(x - 146 + rng.uniform(-26, 26), y + 92 + rng.uniform(-8, 14),
                rng.uniform(2, 5), rng.uniform(2, 5), (255, 214, 140), 0.9)


def sprinkle(tip):
    """Arm 4: a pinch of spring onion and chilli raining onto a bowl."""
    x, y = tip
    ellipse(x, y - 26, 40, 20, TEAL)                   # little topping dish
    ellipse(x, y - 32, 34, 14, (84, 190, 84))
    for _ in range(30):
        ellipse(x + rng.uniform(-28, 28), y - 34 + rng.uniform(-6, 6),
                3.4, 2.6, (150, 230, 130))
    for _ in range(72):  # falling confetti
        fx = x + rng.uniform(-52, 46)
        fy = y + rng.uniform(6, 162)
        col = (84, 190, 84) if rng.random() < 0.7 else RED
        ellipse(fx, fy, 5.0, 3.6, col, 0.95)


def fan(tip):
    """Arm 5: a paper fan beating the steam sideways."""
    x, y = tip
    cx, cy = x + 26, y - 88
    pts = [(x, y)]
    for k in range(13):
        a = math.radians(-158 + k * 11)
        pts.append((cx + 94 * math.cos(a), cy + 94 * math.sin(a)))
    poly(pts, (250, 226, 178))
    for k in range(7):
        a = math.radians(-152 + k * 19)
        line(x, y, cx + 90 * math.cos(a), cy + 90 * math.sin(a),
             3, (196, 132, 74), 0.8)
    ellipse(cx - 6, cy - 28, 25, 25, RED, 0.92)
    ellipse(cx - 6, cy - 28, 12, 12, CREAM, 0.95)
    line(x, y, x - 8, y + 44, 8, (84, 52, 30))         # handle in the tentacle
    for k in range(3):  # motion arcs
        ring(x + 96, y - 52, 36 + k * 22, 54 + k * 24, 4.5,
             (255, 240, 210), 0.5 - k * 0.12, -1.15, 0.65)


def ticket(tip):
    """Arm 6: the next order ticket, held up and read at a glance."""
    x, y = tip
    poly([(x - 8, y - 128), (x + 78, y - 104), (x + 62, y + 26),
          (x - 24, y + 2)], CREAM)
    poly([(x - 8, y - 128), (x + 78, y - 104), (x + 74, y - 78),
          (x - 12, y - 102)], RED)
    for r in range(5):
        yy = y - 66 + r * 20
        line(x - 2 + r * 1.5, yy, x + 52 - (r % 2) * 16, yy + 5, 4, INK, 0.75)
    ring(x + 34, y - 6, 15, 15, 4, RED, 0.9)           # stamp
    ellipse(x + 34, y - 6, 5, 5, RED, 0.9)


def cloth(tip):
    """Arm 7: wiping the counter in a soapy swirl."""
    x, y = tip
    poly([(x - 92, y + 26), (x - 30, y - 22), (x + 66, y - 12),
          (x + 96, y + 34), (x + 20, y + 56), (x - 58, y + 52)], INDIGO)
    poly([(x - 92, y + 26), (x - 30, y - 22), (x + 10, y + 6),
          (x - 40, y + 48)], shade(INDIGO, 1.35))
    for k in range(4):
        line(x - 70 + k * 36, y + 34, x - 34 + k * 36, y - 8, 3, CREAM, 0.5)
    for _ in range(22):  # soap bubbles trailing the wipe
        ellipse(x + rng.uniform(-130, 130), y + rng.uniform(-6, 52),
                rng.uniform(3, 9), rng.uniform(3, 9), (220, 244, 255), 0.75)
    for k in range(2):  # swoosh arcs
        ring(x - 118, y + 18, 34 + k * 22, 20 + k * 12, 4,
             (255, 240, 210), 0.55 - k * 0.18, 2.6, 4.4)


# ---------------------------------------------------------------- scene
def paint():
    background()
    lantern(128, 252)
    lantern(896, 252)
    octopus_body()
    counter()
    # the one great pot, front-left of the chef, flames under it
    big_pot(238, 676)
    # bowl waiting on the counter for its toppings
    bowl(792, 830, 90, TEAL)
    # ---- eight arms, eight jobs -------------------------------------
    # 1: hoist noodles high out of the pot (upper left)
    tip = arm((356, 520), (224, 404), (150, 336), (148, 446))
    chopstick_noodles(tip)
    # 2: ladle broth, dripping back into the pot (mid left, over the pot)
    tip = arm((330, 626), (300, 556), (316, 596), (338, 612), 40, 24)
    ladle(tip)
    # 3: hold a finished bowl out over the counter (lower left)
    tip = arm((356, 756), (252, 848), (192, 884), (142, 818), 40, 24)
    bowl(142, 768, 86, (146, 62, 120))
    # 5: fan the steam (upper right) -- drawn before the sprinkle arm
    # so the topping dish stays in front of the fan arm's loop
    tip = arm((700, 640), (842, 622), (884, 556), (826, 492))
    fan(tip)
    # 4: sprinkle toppings over the teal bowl (mid right)
    tip = arm((668, 520), (800, 446), (848, 572), (758, 662))
    sprinkle(tip)
    # 6: hold up the next order ticket (lower right)
    tip = arm((688, 736), (816, 828), (876, 866), (894, 824), 40, 24)
    ticket(tip)
    # 7: wipe the counter (front left-centre)
    tip = arm((420, 820), (352, 904), (322, 942), (350, 934), 38, 24)
    cloth(tip)
    # 8: present a steaming bowl to the customer (front right-centre)
    tip = arm((612, 820), (702, 882), (720, 942), (688, 926), 38, 24)
    bowl(622, 866, 94, (198, 96, 36))
    face()
    # steam everywhere the food is
    steam(238, 628, 1.05, 0.4)
    steam(792, 782, 0.72, 0.42)
    steam(142, 718, 0.68, 0.42)
    steam(622, 812, 0.76, 0.46)
    customer(96, 1)
    customer(928, -1)
    finish()


def finish():
    """Warm vignette plus a fine hand-painted grain over everything.

    The grain is laid in 2x2 dabs, like dry-brush texture: it keeps
    the surface rich and painterly without blowing the file past
    the size gate the way per-pixel noise would.
    """
    dabs = [rng.randint(-8, 8) for _ in range(512 * 512)]
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - 512, y - 470) / 760.0
            vig = max(0.0, d - 0.62) * 0.55
            i = (y * W + x) * 3
            n = dabs[(y // 2) * 512 + (x // 2)]
            for k in range(3):
                v = buf[i + k] * (1 - vig) + n
                buf[i + k] = max(0, min(255, int(v)))


# ---------------------------------------------------------------- output
def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        # Sub filter: each byte stored as its difference from the
        # pixel to its left, which the gradients here compress well.
        raw.append(1)
        row = buf[y * stride:(y + 1) * stride]
        raw += row[:3]
        raw += bytes((row[i] - row[i - 3]) & 0xFF
                     for i in range(3, stride))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    paint()
    data = png_bytes()
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as fh:
            fh.write(data)
    except OSError:
        with open("entry.png", "wb") as fh:
            fh.write(data)


if __name__ == "__main__":
    main()

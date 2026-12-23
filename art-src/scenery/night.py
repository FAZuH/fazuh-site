"""Behind the about section: the clear sky above the station."""

import random
from math import exp, sin

from kit import NIGHT, W, Strip, mix, smooth, threshold

SKY = 420
EAVES = 56
ATLAS = 150

# A cat, asleep. scenery.js draws the lines between the same stars.
STARS = [
    (18, 62), (22, 44), (14, 28), (30, 34), (42, 32), (55, 24), (53, 42), (72, 36),
    (98, 32), (122, 42), (134, 62), (122, 78), (92, 82), (58, 80), (34, 76), (146, 80), (134, 92), (106, 94),
]
LINES = [
    (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12),
    (12, 13), (13, 14), (14, 0), (10, 15), (15, 16), (16, 17),
]
CAT = (190, 38)


def star(p, x, y, size, color):
    if size > 1:
        p.light(x, y, 3 * size + 3, 3 * size + 3, color, 0.5)
    for i in range(1, size + 1):
        tone = (*mix(color, NIGHT, 0.25 + i * 0.6 / (size + 1)), 255)
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            p.dot(x + dx, y + dy, tone)
    p.dot(x, y, "ffffff" if size else color)


def band(x, y):
    """How far a point is from the middle of the Milky Way. The sky repeats downwards."""
    return min(((y + shift + x * 0.42 - 330) for shift in (-SKY, 0, SKY)), key=abs)


def haze():
    p = Strip(SKY)

    def milky(x, y):
        across = band(x, y)
        total = exp(-((across / 92) ** 2)) * (0.72 + 0.28 * sin(x / 37 + across / 23) * sin(x / 19 - across / 41))
        total -= 0.42 * exp(-(((across - 8 - 9 * sin(x / 33)) / 17) ** 2)) * (0.6 + 0.4 * sin(x / 27))
        level = int(max(0, total) * 6 + threshold(x, y)) / 6
        if level <= 0:
            return None
        return mix("2b2a63", "7a5a9c", level), 0.05 + 0.17 * level

    p.fill(milky)
    return p.image


def stars():
    """Loose stars, except where the text column is."""
    r = random.Random(90)
    p = Strip(SKY)
    column = range(158, 404)
    for _ in range(1100):
        x, y = r.randrange(W), r.randrange(SKY)
        if x in column or r.random() > 0.2 + 0.8 * exp(-((band(x, y) / 80) ** 2)):
            continue
        glow = r.random() ** 3
        p.dot(x, y, (*mix("4a4c86", r.choice(["dbe7ff", "ffd9b8", "f3b6dc"]), glow), round(110 + 145 * glow)))
    for _ in range(34):
        x, y = r.randrange(6, W - 6), r.randrange(6, SKY - 6)
        if x not in column:
            star(p, x, y, 1, r.choice(["dbe7ff", "ffe2c4", "c9d6ff"]))
    for x, y in [(146, 96), (410, 300), (584, 190), (52, 262), (700, 360), (462, 40)]:
        star(p, x, y, 2, "e6efff")
    return p.image


def bulb(p, x, y, tone):
    p.box(x, y, 1, 3, "0a0a16")
    p.box(x - 1, y + 2, 3, 2, "4a3a52")
    p.box(x - 1, y + 4, 4, 4, tone)
    p.box(x, y + 8, 2, 1, tone)
    p.box(x, y + 4, 1, 3, "fff8dc")
    p.light(x, y + 6, 17, 16, "ffab5a", 0.5)


FESTOON = [(-30, 116, 26), (116, 300, 30), (300, 470, 34), (470, 604, 24), (604, 760, 30)]
HOOKS = [6, 10, 6, 10, 4, 8]


def bulbs():
    """Where every bulb hangs, for the art and for scenery.js."""
    points = []
    for n, (x, u, sag) in enumerate(FESTOON):
        a, b = HOOKS[n], HOOKS[n + 1]
        count = (u - x) // 21
        for i in range(1, count + 1):
            t = (i - 0.5) / count
            points.append((round(x + (u - x) * t), round(a + (b - a) * t + 4 * sag * t * (1 - t) * 0.8)))
    return [(x, y) for x, y in points if 2 < x < W - 4]


def festoon():
    p = Strip(EAVES)
    p.box(0, 0, W, 5, NIGHT)
    for n, (x, u, sag) in enumerate(FESTOON):
        p.wire(x, HOOKS[n], u, HOOKS[n + 1], sag * 0.8, "2c2440")
    for i, (x, y) in enumerate(bulbs()):
        bulb(p, x, y, ("ffc46c", "ffb05a", "ffd98a")[i % 3])
    return p.image


def constellation():
    p = Strip(ATLAS)
    r = random.Random(4)
    ox, oy = CAT
    for _ in range(120):
        glow = r.random() ** 3
        tone = mix("4a4c86", r.choice(["dbe7ff", "ffd9b8", "f3b6dc"]), glow)
        p.dot(r.randrange(W), r.randrange(24, ATLAS), (*tone, round(110 + 145 * glow)))
    for a, b in LINES:
        (x, y), (u, v) = STARS[a], STARS[b]
        steps = max(abs(u - x), abs(v - y))
        for s in range(3, steps - 2):
            if s % 3:
                p.dot(ox + round(x + (u - x) * s / steps), oy + round(y + (v - y) * s / steps), "4a5590")
    for i, (x, y) in enumerate(STARS):
        star(p, ox + x, oy + y, 2 if i in (2, 5, 9, 13, 17) else 1, "ffe9c8" if i % 4 else "dbe7ff")
    for x, y in ((30, 56), (42, 55)):
        p.line("8fa0dc", ox + x - 2, oy + y - 1, ox + x, oy + y, ox + x + 2, oy + y - 1)
    p.tint(NIGHT, lambda x, y: smooth((y - ATLAS + 14) / 14))
    return p.image

"""Under the homelab: the cable from a house in Indonesia, along the seabed, to Singapore."""

import random
from math import cos, exp, pi, sin

from kit import NIGHT, W, Strip, mix, ramp, smooth, threshold

H = 212
SEA = 88
BED = 176
# scenery.js sends packets along the same points.
CABLE = [
    (207, 74),
    (207, 94),
    (216, 106),
    (232, 122),
    (246, 144),
    (264, 160),
    (290, 170),
    (318, 173),
    (470, 173),
    (490, 169),
    (502, 160),
    (510, 146),
    (512, 130),
    (512, 117),
]
DEEP = [(0, "2c6a97"), (0.1, "24558a"), (0.32, "1a3f72"), (0.62, "132a56"), (1, "0e1a3c")]


def horizon(p):
    def paint(x, y):
        rise = (y / SEA) ** 2.6
        dusk = 0.3 + 0.7 * exp(-(((x - 330) / 170) ** 2))
        level = int(rise * dusk * 18 + threshold(x, y)) / 18
        color = ramp([(0, "1b2450"), (0.3, "38397c"), (0.6, "7c4f92"), (0.85, "d86e8c"), (1, "ffa98c")], level)
        return color, smooth(level * 2.8)

    p.fill(paint, 0, SEA)


def haze(p, r):
    for x, y, size, color in [(250, 58, 120, "5a4486"), (330, 66, 90, "a3588c"), (300, 74, 130, "ef8a8c"), (150, 62, 90, "4c3d7c")]:
        for _ in range(9):
            dx = r.randint(0, size)
            p.box(x + dx, y + r.randint(-2, 2), r.randint(2, 40), 1, color)
        p.box(x, y, size, 1, color)


def tower(p, r, x, y, w, body, edge, lamps, step=3):
    p.box(x, y, w, SEA - y, body)
    p.box(x, y, 1, SEA - y, edge)
    p.box(x, y, w, 1, edge)
    for j in range(y + 3, SEA - 6, step):
        for i in range(x + 2, x + w - 1, 2):
            if r.random() < 0.46:
                p.dot(i, j, r.choice(lamps))
    if r.random() < 0.5:
        p.box(x + w // 2, y - r.randint(4, 8), 1, 8, body)


def sands(p, r):
    """Three leaning towers with a boat on top."""
    for x in (516, 541, 566):
        for y in range(34, 84):
            lean = round(5 * ((y - 34) / 50) ** 2)
            p.box(x - lean, y, 7, 1, "2b3f74")
            p.box(x + 7, y, 9, 1, "1d2b58")
            p.dot(x - lean, y, "8fd9e6")
            p.dot(x + 15, y, "46619c")
            if y % 3 == 1:
                for i in range(1, 15):
                    if r.random() < 0.62:
                        p.dot(x - (lean if i < 7 else 0) + i, y, r.choice(["ffe2a0", "ffc87c", "9fe6ea", "ffd48c"]))
    p.shape("30457c", 502, 29, 594, 29, 589, 34, 508, 34)
    p.box(502, 28, 93, 1, "dff6f2")
    p.box(506, 32, 84, 1, "6fc3d6")
    for i in range(506, 592, 4):
        p.dot(i, 30, "ffe7ae")
    for i in range(520, 584, 7):
        p.box(i, 25, 1, 3, "2f6d68")
        p.box(i - 1, 24, 3, 1, "4fa88c")
    p.light(548, 30, 70, 26, "58c9dc", 0.34)


def flyer(p, x, y, r):
    for a in range(0, 180, 15):
        t = a * pi / 180
        p.line("2c4478", x - r * cos(t), y - r * sin(t), x + r * cos(t), y + r * sin(t))
    p.ring(x, y, r, "7fc7e2")
    p.ring(x, y, r - 3, "39568e")
    for i in range(24):
        t = i * pi / 12
        u, v = round(x + (r + 1) * cos(t)), round(y + (r + 1) * sin(t))
        p.box(u - 1, v - 1, 2, 2, "ff8fc0" if i % 3 == 0 else "bdf4ff")
    p.line("6a86ba", x, y, x - 13, SEA)
    p.line("6a86ba", x, y, x + 13, SEA)
    p.box(x - 1, y - 1, 3, 3, "fff2c4")
    p.light(x, y, r + 16, r + 16, "5fc4ff", 0.3)


def lotus(p, x, y):
    for dx, h, w in [(-14, 8, 4), (-9, 13, 4), (-3, 16, 4), (4, 15, 4), (10, 11, 4), (15, 7, 3)]:
        p.shape("8d9ac8", x, y, x + dx - w // 2, y - h + 1, x + dx + w // 2 + 1, y - h, x + 2, y)
        p.line("f4f0ff", x, y, x + dx - w // 2, y - h + 1)
    p.box(x - 7, y - 1, 15, 2, "cfd6f2")


def supertree(p, x, y, h, light):
    for j in range(h):
        flare = round(1 + 8 * (1 - j / h) ** 3)
        if j > 1:
            p.box(x - flare, y - h + j, 1, 1, light)
            p.box(x + flare, y - h + j, 1, 1, light)
        if j % 2:
            p.dot(x, y - h + j, mix(light, "1d2b58", 0.4))
    p.box(x - 8, y - h, 17, 1, light)
    p.box(x - 6, y - h - 1, 13, 1, "4fa88c")
    p.light(x, y - h + 4, 16, 16, light, 0.45)


def merlion(p, x, y):
    rows = ["..ww..", ".wwww.", "wwwwww", "wwdwww", ".wwwww", "..wwww", "..wwww", ".wwwww", ".wdwdw", ".wwwww", ".wdwdw", "..wwww", ".wwwww", "wwwwww", "wwwwww"]
    for j, row in enumerate(rows):
        for i, key in enumerate(row):
            if key != ".":
                p.dot(x + i, y + j, {"w": "eaf6ff", "d": "8ea6cc"}[key])
    for i in range(17):
        drop = round((i / 16) ** 2 * 19 - 3 * sin(i / 16 * pi))
        p.box(x - 1 - i, y + 4 + drop, 1, 2, "c9f3ff")
    p.light(x + 2, y + 6, 18, 16, "bfe9ff", 0.4)


def singapore(p, r):
    for x in range(486, W, 9):
        y = 88 - r.randint(12, 34) - round(18 * smooth((x - 610) / 80))
        tower(p, r, x, y, r.randint(7, 12), "2a3566", "43538c", ["6f86bd", "c99ac0", "8fb8d8"], 4)
    for x, y, w in [(664, 24, 13), (680, 12, 12), (695, 30, 11), (708, 18, 14), (652, 44, 11)]:
        tower(p, r, x, y, w, "1a2550", "6fb6d6", ["ffe0a0", "8fe0ea", "ffb983", "6d88c0"], 3)
    p.box(680, 12, 12, 2, "ff7f9f")
    p.light(686, 14, 18, 14, "ff6f9f", 0.45)
    flyer(p, 628, 53, 23)
    sands(p, r)
    lotus(p, 602, 82)
    for x, h, light in [(480, 22, "d879e0"), (490, 30, "ff8ec4"), (500, 24, "a98bff")]:
        supertree(p, x, 84, h, light)
    p.box(468, 82, W - 468, 12, "141c40")
    p.box(468, 82, W - 468, 1, "6fa9c8")
    for x in range(472, W, 7):
        p.dot(x, 81, "ffe6a6")
        p.light(x, 82, 6, 5, "ffb765", 0.4)
    merlion(p, 463, 67)


def priok(p):
    """Harbour cranes, far off on the left."""
    for x, h in [(18, 40), (56, 46), (96, 38)]:
        ink = "232b5c"
        for i in (x, x + 12):
            p.box(i, SEA - h, 2, h, ink)
        p.box(x - 14, SEA - h, 40, 2, ink)
        p.line(ink, x + 6, SEA - h - 12, x - 13, SEA - h)
        p.line(ink, x + 6, SEA - h - 12, x + 25, SEA - h)
        p.box(x + 6, SEA - h - 12, 1, 12, ink)
        p.dot(x + 6, SEA - h - 13, "ff6a5a")
        p.dot(x - 13, SEA - h - 1, "ff6a5a")
    for i, color in enumerate(["6b3f6a", "35527e", "7c4a5c", "2f5f74"] * 4):
        p.box(2 + i * 8, SEA - 8 - (i % 3) * 3, 7, 3, color)


def lighthouse(p, x, y):
    for j in range(38):
        half = 3 + j // 13
        band = "d9e2f4" if (j // 7) % 2 else "c8506a"
        p.box(x - half, y - 38 + j, 2 * half + 1, 1, band)
        p.box(x + 1, y - 38 + j, half, 1, mix(band, "1b2450", 0.4))
    p.box(x - 5, y - 40, 11, 2, "2a2f5c")
    p.box(x - 3, y - 46, 7, 6, "ffe9a8")
    p.box(x - 1, y - 46, 1, 6, "8d6a5c")
    p.box(x - 4, y - 48, 9, 2, "8c3550")
    p.light(x, y - 43, 30, 22, "ffe08a", 0.62)


def home(p, x, y):
    """The house with the homelab in its window."""
    p.box(x, y - 25, 34, 25, "35234c")
    p.box(x, y - 25, 1, 25, "8a5578")
    p.box(x + 33, y - 25, 1, 25, "4a2f5e")
    for j in range(13):
        half = 9 + j
        p.box(x + 17 - half, y - 38 + j, 2 * half, 1, ("6e2f44", "7e3a4b", "4a1f38")[j % 3])
        if j % 3 == 0:
            for i in range(x + 18 - half + j % 2, x + 17 + half, 4):
                p.box(i, y - 38 + j, 2, 1, "b0545a")
        p.dot(x + 17 + half - 1, y - 38 + j, "e8806a")
    p.box(x + 7, y - 39, 20, 1, "f0a07a")
    p.box(x + 5, y - 20, 13, 12, "150c24")
    p.box(x + 6, y - 19, 11, 10, "ffbe6a")
    p.box(x + 6, y - 19, 11, 2, "ffe5a8")
    p.box(x + 12, y - 18, 4, 9, "17203f")
    for j in range(4):
        p.dot(x + 13, y - 17 + j * 2, "7ff5dc")
        p.dot(x + 15, y - 17 + j * 2, "ff9c5a" if j % 2 else "7ff5dc")
    p.box(x + 7, y - 13, 1, 1, "e8833c")
    p.box(x + 9, y - 13, 1, 1, "e8833c")
    p.box(x + 7, y - 12, 4, 3, "f3913f")
    p.light(x + 11, y - 14, 24, 18, "ffa24e", 0.5)
    p.box(x + 22, y - 14, 7, 14, "1b1030")
    p.box(x + 23, y - 13, 5, 13, "7a3d52")
    p.dot(x + 27, y - 7, "ffd487")
    p.box(x + 24, y - 47, 1, 10, "1b1030")
    for i, w in enumerate((9, 7, 5)):
        p.box(x + 24 - w // 2, y - 46 + i * 2, w, 1, "1b1030")


def pinisi(p, x, y, size=1):
    ink = "1a1434"
    p.shape("5e2f48", x, y - 7, x + 58, y - 9, x + 50, y + 2, x + 8, y + 2)
    p.line("f0a07a", x, y - 7, x + 58, y - 9)
    p.line("f4ead6", x + 3, y - 4, x + 54, y - 5)
    p.line("33183a", x + 7, y + 1, x + 50, y + 1)
    p.line(ink, x + 56, y - 9, x + 74, y - 17)
    p.box(x + 8, y - 13, 12, 5, "7a3f50")
    p.box(x + 8, y - 13, 12, 1, "e8906e")
    p.box(x + 10, y - 11, 3, 2, "ffe0a0")
    p.box(x + 15, y - 11, 3, 2, "ffe0a0")
    for i, h in [(24, 44), (42, 50)]:
        p.box(x + i, y - h, 1, h - 8, ink)
        p.box(x + i + 1, y - h + 4, 1, h - 12, "6b4468")
        p.line("6b4468", x + i, y - h + 2, x + i - 18, y - 9)
        p.line("6b4468", x + i, y - h + 2, x + i + 15, y - 10)
        p.line("c9b6c8", x + i - 1, y - h + 14, x + i - 13, y - 14, width=2)
    p.line("6b4468", x + 42, y - 48, x + 73, y - 17)
    for i in range(9):
        t = i / 8
        p.dot(round(x + 6 + t * 66), round(y - 20 - 26 * sin(t * pi)), "ffd98a")
    p.light(x + 14, y - 10, 20, 12, "ffab5a", 0.45)


def ship(p, x, y):
    p.shape("1e2550", x, y - 4, x + 48, y - 4, x + 44, y, x + 4, y)
    p.box(x, y - 4, 48, 1, "8a5a8c")
    for i, color in enumerate(["7c4a6c", "3c5a8a", "93556a", "3a6c80", "6a4a88", "8c5f5c"]):
        p.box(x + 12 + i * 5, y - 7 - 3 * (i % 2), 4, 3 + 3 * (i % 2), color)
    p.box(x + 3, y - 12, 6, 8, "46548c")
    p.dot(x + 4, y - 10, "ffe7a8")
    p.dot(x + 7, y - 10, "ffe7a8")
    p.box(x + 6, y - 15, 1, 3, "1e2550")
    p.dot(x + 6, y - 16, "ff6a5a")


def shore(y):
    """Edge of the Indonesian coast, then of Singapore, at a depth."""
    d = y - SEA
    west = 222 + d * 0.62 + 5 * sin(d / 7) + 2 * sin(d / 2.7) + 26 * smooth((d - 62) / 24)
    east = 470 + d * 0.34 + 6 * sin(d / 8 + 2) + 2 * sin(d / 3) - 14 * smooth((d - 62) / 24)
    return west, east


def water(p, r):
    def paint(x, y):
        crest = SEA + 1.3 * sin(x / 8.5) + 0.8 * sin(x / 3.7 + 2)
        if y < crest:
            return None
        depth = (y - SEA) / (H - SEA)
        shaft = max(0, sin((x + y * 0.55) / 21) * sin((x + y * 0.55) / 8.3 + 1)) * (1 - depth) ** 2
        tone = ramp(DEEP, min(1, max(0, depth + (threshold(x, y) - 0.5) * 0.07)))
        light = int(shaft * 5 + threshold(x, y)) / 5
        return mix(tone, "6fcbe0", 0.3 * light), 1

    p.fill(paint, SEA - 3, H)
    for x in range(0, W):
        y = round(SEA + 1.3 * sin(x / 8.5) + 0.8 * sin(x / 3.7 + 2))
        p.dot(x, y, "a9e4ee" if r.random() < 0.6 else "5fa9c8")
        if r.random() < 0.3:
            p.box(x, y + 2, r.randint(2, 6), 1, "4c93b8")
    for x, color, reach in [(332, "ffd27a", 40), (246, "ffab5a", 34), (390, "ff9c7a", 22)]:
        for y in range(SEA + 2, SEA + reach):
            fade = 1 - (y - SEA) / reach
            if r.random() < fade * 0.8:
                w = r.randint(1, 4)
                p.box(x + r.randint(-4, 4) - w // 2, y, w, 1, mix("24558a", color, 0.5 * fade))


def ground(p, r):
    def paint(x, y):
        west, east = shore(y) if y < BED else (2 * W, 0)
        inside = west - x if x < 360 or y >= BED else x - east
        if inside < 0 or y < SEA - 3:
            return None
        band = sin(x / 46) * 4 + sin(x / 17) * 2 + y
        base = "1b1938" if int(band / 9) % 2 else "201d40"
        if inside < 1.2:
            return "5d86a8", 1
        if inside < 3:
            return "33436c", 1
        return mix(base, NIGHT, smooth((y - 120) / 70) * 0.8), 1

    p.fill(paint, SEA - 3, H)
    for _ in range(170):
        x, y = r.randrange(W), r.randrange(SEA + 8, H - 24)
        west, east = shore(y)
        if (x < 360 and x < west - 9) or (x > 360 and x > east + 8):
            w = r.randint(2, 7)
            p.box(x, y, w, r.randint(1, 3), r.choice(["2a2650", "2e2a52", "17142f"]))
            p.box(x, y, w - 1, 1, r.choice(["3a3462", "2e2a52"]))

    def sand(x, y):
        top = BED + 2.4 * sin(x / 31) + 1.2 * sin(x / 11 + 1)
        if y < top or min(x - 268, 506 - x) / 34 < threshold(x, y):
            return None
        if y < top + 1:
            return "6f93ac", 1
        if y < top + 2:
            return "3d5a80", 1
        return mix("22345c", NIGHT, smooth((y - BED) / 26)), 1

    p.fill(sand, BED - 5, H)
    for _ in range(80):
        x, y = r.randrange(300, 462), r.randrange(BED + 4, H - 12)
        p.box(x, y, r.randint(4, 18), 1, mix("2f4a72", NIGHT, smooth((y - BED) / 30)))


def coral(p, r, x, y, kind, color):
    dark = mix(color, "0e1a3c", 0.5)
    if kind == "fan":
        for i in range(-6, 7):
            h = round(13 - abs(i) * 1.1 + r.randint(-2, 1))
            p.line(dark if i % 2 else color, x, y, x + i, y - h)
            p.dot(x + i, y - h, mix(color, "ffffff", 0.3))
    if kind == "tube":
        for i, h in [(-5, 8), (-1, 13), (3, 10), (6, 6)]:
            p.box(x + i, y - h, 3, h, color)
            p.box(x + i + 2, y - h, 1, h, dark)
            p.box(x + i, y - h, 3, 1, mix(color, "ffffff", 0.35))
            p.dot(x + i + 1, y - h, dark)
    if kind == "brain":
        for j in range(7):
            half = round((49 - (6 - j) ** 2) ** 0.5) + 1
            p.box(x - half, y - 7 + j, 2 * half, 1, color if j % 2 else dark)
        p.box(x - 3, y - 7, 5, 1, mix(color, "ffffff", 0.35))
    if kind == "grass":
        for i in range(-7, 8, 2):
            h = r.randint(7, 17)
            for j in range(h):
                p.dot(round(x + i + 1.6 * sin(j / 3 + i)), y - j, color if j > h // 2 else dark)


def whale_shark(p, x, y):
    body, back, belly = "1f4a78", "2f6796", "4f86a8"
    for i in range(62):
        t = i / 61
        half = 6.4 * sin(pi * min(1, t * 1.02 + 0.06)) ** 0.62 * (1 - 0.62 * t)
        for j in range(-round(half), round(half * 0.8) + 1):
            p.dot(x + i, round(y + j - 2 * t), back if j < -half * 0.4 else body if j < half * 0.45 else belly)
    p.shape(back, x + 60, y - 2, x + 70, y - 12, x + 65, y - 2, x + 69, y + 5)
    p.shape(back, x + 34, y - 6, x + 43, y - 12, x + 42, y - 4)
    p.shape(body, x + 17, y + 3, x + 27, y + 11, x + 25, y + 3)
    for i in range(6, 56, 4):
        for j in (-4, -1, 2):
            if abs(j) < 5 - i / 15:
                p.dot(x + i + (j % 3), y + j - i // 30, "a9dcec")
    p.box(x + 1, y, 3, 1, "12305a")
    p.dot(x + 6, y - 1, "0b1530")


def fishes(p, r):
    for cx, cy, n, color in [(420, 122, 24, "8fd4e2"), (296, 128, 12, "ffb07a")]:
        for _ in range(n):
            x, y = round(r.gauss(cx, 17)), round(r.gauss(cy, 6))
            p.box(x, y, 3, 1, color)
            p.dot(x + 1, y - 1, mix(color, "24558a", 0.4))
            p.dot(x + 4, y, mix(color, "24558a", 0.5))
    for x, y in [(343, 163), (352, 158)]:
        p.box(x, y, 6, 3, "ff8a3c")
        p.box(x + 1, y - 1, 3, 1, "ff8a3c")
        p.box(x + 2, y, 1, 3, "fff2dc")
        p.box(x + 6, y - 1, 2, 2, "ff8a3c")
        p.dot(x, y, "1a1030")


def route():
    points = []
    for (x, y), (u, v) in zip(CABLE, CABLE[1:]):
        steps = max(abs(u - x), abs(v - y))
        points += [(x + round((u - x) * s / steps), y + round((v - y) * s / steps)) for s in range(steps)]
    return [*points, CABLE[-1]]


def cable(p):
    points = route()
    for size, color in [(5, "100a1e"), (3, "a94a40"), (1, "ff9d5c")]:
        for x, y in points:
            p.box(x - size // 2, y - size // 2 - (size == 1), size, size, color)
    for x in range(336, 480, 44):
        p.box(x - 6, 169, 13, 8, "100a1e")
        p.box(x - 5, 170, 11, 6, "3a5680")
        p.box(x - 5, 170, 11, 1, "9cc7dc")
        p.box(x - 1, 172, 2, 2, "7ff5dc")
        p.light(x, 173, 14, 11, "7ff5dc", 0.35)
    for x, y in (CABLE[0], CABLE[-1]):
        p.box(x - 4, y - 4, 9, 8, "100a1e")
        p.box(x - 3, y - 3, 7, 6, "e58a52")
        p.box(x - 3, y - 3, 7, 1, "ffd79a")
        p.box(x - 1, y - 1, 3, 2, "fff4c4")


def server_room(p):
    p.box(503, 101, 50, 24, "3c4674")
    p.box(504, 102, 48, 22, "0f1430")
    p.box(504, 102, 48, 2, "24305e")
    for x in (514, 534, 546):
        p.box(x, 102, 4, 1, "dffaff")
        p.light(x + 2, 104, 12, 9, "7fdcff", 0.4)
    for n, x in enumerate((518, 527, 536, 545)):
        p.box(x, 106, 7, 17, "080b1c")
        p.box(x, 106, 7, 1, "5f86b4")
        p.box(x, 106, 1, 17, "33467c")
        for j in range(108, 122, 3):
            p.box(x + 2, j, 4, 1, "24305e")
            p.dot(x + 2 + (j + n) % 4, j, "7ff5dc" if (j + n) % 5 else "ffb765")
    p.box(504, 123, 48, 1, "4a5a8c")


def buried(p, r):
    """Things only a cat would know about."""
    bone, dim = "8d84a8", "5b5480"
    p.line(bone, 176, 136, 198, 134)
    for i in range(5):
        p.line(dim, 180 + i * 4, 132 - (i > 1), 182 + i * 4, 139 - i // 2)
    p.shape(bone, 197, 131, 204, 134, 198, 138)
    p.dot(200, 133, "1b1938")
    p.shape(bone, 176, 136, 171, 131, 172, 140)
    for x, length in [(178, 15), (190, 22), (204, 12), (216, 9), (160, 18), (146, 11)]:
        u = x
        for y in range(SEA - 2, SEA + length):
            u += r.choice([-1, 0, 0, 1])
            p.dot(u, y, "4a3a5c" if y < SEA + length // 2 else "33294c")


def tunnel(p):
    p.box(566, 118, W - 566, 17, "0b0c1e")
    p.box(566, 117, W - 566, 1, "3c4674")
    p.box(566, 135, W - 566, 1, "3c4674")
    p.box(565, 118, 1, 17, "3c4674")
    for x in range(572, W, 18):
        p.box(x, 118, 1, 17, "171a38")
        p.box(x + 6, 120, 5, 1, "7fd0dc")
        p.light(x + 8, 121, 9, 8, "4fb6cc", 0.3)
    p.box(566, 132, W - 566, 1, "4a4f7a")


def strip():
    r = random.Random(7)
    p = Strip(H)
    horizon(p)
    for _ in range(46):
        x, y = r.randrange(W), round(r.random() ** 1.6 * 58)
        glow = r.random() ** 2
        p.dot(x, y, (*mix("5a62a0", "e9efff", glow), round(120 + 135 * glow)))
    haze(p, r)
    priok(p)
    singapore(p, r)
    ship(p, 372, SEA + 1)
    p.box(326, SEA - 7, 12, 4, "2a2350")
    p.box(331, SEA - 16, 1, 10, "2a2350")
    p.box(330, SEA - 17, 3, 2, "fff2c0")
    p.light(331, SEA - 15, 26, 18, "ffcf7a", 0.6)
    p.box(0, SEA - 6, 222, 12, "1b1938")
    p.box(0, SEA - 6, 222, 1, "7d6a9c")
    for x in range(3, 220, 5):
        p.box(x, SEA - 6 - r.randint(0, 2), r.randint(1, 3), 2, r.choice(["2f5a5c", "24484e", "3c6e62"]))
    lighthouse(p, 146, SEA - 5)
    home(p, 172, SEA - 5)
    water(p, r)
    ground(p, r)
    pinisi(p, 236, SEA + 1)
    whale_shark(p, 352, 128)
    fishes(p, r)
    tunnel(p)
    server_room(p)
    buried(p, r)
    for x, kind, color in [
        (276, "grass", "3f9a86"),
        (300, "tube", "d9688c"),
        (322, "fan", "e2794f"),
        (346, "tube", "8a6fd0"),
        (368, "grass", "3c8f94"),
        (402, "brain", "c9698a"),
        (430, "fan", "a76fd6"),
        (452, "grass", "3f9a86"),
        (470, "tube", "e0935a"),
        (484, "fan", "d9688c"),
    ]:
        coral(p, r, x, BED + 2, kind, color)
    cable(p)
    p.tint(NIGHT, lambda x, y: smooth((y - BED - 6) / 26))
    p.box(0, H - 4, W, 4, NIGHT)
    return p.image

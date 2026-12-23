"""Around the coding agents: the wall of their workshop, past the edges of the stage."""

import random
from math import atan2, cos, hypot, pi, sin

from kit import NIGHT, W, Strip, mix, smooth

DIM = 0.5
INK = "100f22"
BRICK = ["542941", "492544", "492540", "5c2f4a", "452240"]
GIRDER = 124
FLOOR = 128
BASE = 88


def dim(color, amount=DIM):
    return mix(color, NIGHT, amount)


def tile():
    """Bricks the size of the stage's own, in the shade."""
    r = random.Random(163)
    p = Strip(224, 240)
    p.box(0, 0, 240, 224, dim("2a1b38", 0.55))
    for j in range(32):
        for i in range(-1, 16):
            x = i * 15 + (7 if j % 2 else 0)
            tone = random.Random(j * 40 + i % 16).choice(BRICK)
            shade = 0.62 + 0.05 * sin(j * 1.7 + (i % 16) * 2.3)
            for dx in range(14):
                p.box((x + dx) % 240, j * 7, 1, 6, dim(tone, shade))
            for dx in range(14):
                p.dot((x + dx) % 240, j * 7, dim("7a3f58", shade))
    for _ in range(90):
        x, y = r.randrange(236), r.randrange(222)
        p.box(x, y, r.randint(2, 7), 1, r.choice([dim("6a3550", 0.55), dim("201935", 0.3)]))
    return p.image


def risers():
    """Pipes in the page margins. Repeats down the wall."""
    p = Strip(39)
    pipe(p, 132, 0, 39, vertical=True)
    pipe(p, 703, 0, 39, vertical=True, cool=True)
    return p.image


def rivet(p, x, y):
    p.box(x - 1, y - 1, 3, 3, INK)
    p.box(x - 1, y - 1, 2, 1, "b56a62")
    p.dot(x, y, "8d4352")


def pipe(p, x, y, length, vertical=False, cool=False, width=8):
    tones = ("997a91", "5c5374", "40375d", "29213f") if cool else ("d8755a", "a04a50", "6e3547", "3b2040")
    for offset, color in zip((0, 1, 2, width // 2 + 1, width - 2), (INK, *tones)):
        if vertical:
            p.box(x + offset, y, width - offset - (offset > 0), length, dim(color, 0.22) if offset else INK)
        else:
            p.box(x, y + offset, length, width - offset - (offset > 0), dim(color, 0.22) if offset else INK)
    for j in range(8, length - 5, 39):
        if vertical:
            p.box(x - 2, y + j, width + 4, 6, INK)
            p.box(x - 1, y + j + 1, width + 2, 1, tones[0])
        else:
            p.box(x + j, y - 2, 6, width + 4, INK)
            p.box(x + j + 1, y - 1, 1, width + 2, tones[0])


def lamp(p, x, y, top):
    p.box(x, top, 2, y - top, INK)
    for j in range(11):
        half = round((121 - (10 - j) ** 2) ** 0.5 * 1.55) + 2
        p.box(x - half, y + j, 2 * half + 2, 1, INK if j == 0 else "c7513f" if j < 5 else "e57440")
        p.box(x - half + 2, y + j, half // 2, 1, "f79a58" if j else INK)
    p.box(x - 19, y + 11, 40, 2, "ffcf76")
    p.box(x - 9, y + 13, 20, 1, "fff4bb")
    p.box(x - 3, y - 3, 8, 3, "8d4352")
    p.light(x + 1, y + 16, 92, 58, "ff8a4c", 0.62)
    p.light(x + 1, y + 13, 30, 18, "ffd98a", 0.7)


def vines(p, r, x, y, n, height, back=0.15):
    for _ in range(n):
        u = x + r.randint(-13, 14)
        for j in range(0, r.randint(10, height), 4):
            u += r.randint(-1, 1)
            side = r.choice([-1, 1])
            p.box(u, y + j, 1, 6, dim("19514f", back))
            p.shape(dim(r.choice(["165358", "1f6257", "1a454d"]), back), u, y + j, u + 5 * side, y + j + 1, u + 4 * side, y + j + 6, u, y + j + 3)
            p.line(dim(r.choice(["43916e", "277963"]), back), u, y + j, u + 3 * side, y + j + 3)


def girder():
    r = random.Random(12)
    p = Strip(GIRDER)
    p.box(0, 0, W, 8, NIGHT)
    pipe(p, 0, 24, W, cool=True, width=6)
    for x in range(-20, W, 120):
        p.shape(INK, x, 21, x + 26, 21, x + 13, 34)
        p.line("6b3450", x + 3, 22, x + 13, 32)
    p.box(0, 7, W, 15, INK)
    p.box(0, 8, W, 2, "9d5150")
    p.box(0, 10, W, 3, "5c2e46")
    p.box(0, 13, W, 5, "2a1a34")
    p.box(0, 18, W, 3, "4a2740")
    p.box(0, 18, W, 1, "7e4152")
    for x in range(8, W, 24):
        rivet(p, x, 15)
    p.tint(NIGHT, lambda x, y: 0.34 if y > 6 else 0)
    for x, u, sag in [(30, 148, 18), (150, 300, 14), (296, 430, 20), (432, 560, 12), (556, 604, 9), (606, 719, 20), (440, 690, 26)]:
        p.wire(x, 21, u, 21, sag, INK, 1 + (sag > 18))
    for x, y in [(141, 36), (438, 36)]:
        lamp(p, x, y, 21)
    for x in (560, 566):
        for y in range(21, 50, 3):
            p.box(x + (y % 2), y, 2, 2, "4d4362")
    p.box(556, 50, 15, 9, INK)
    p.box(557, 51, 13, 7, "a04a50")
    p.box(557, 51, 13, 1, "e58a5a")
    p.line("8f86a8", 563, 59, 563, 63, 566, 66, 563, 69, 560, 67)
    vines(p, r, 14, 20, 8, 44)
    vines(p, r, 700, 20, 9, 52)
    vines(p, r, 330, 21, 4, 16)
    return p.image


def gear(size, teeth, turn, tone):
    p = Strip(2 * size + 1, 2 * size + 1)
    face, light, dark = tone
    for y in range(2 * size + 1):
        for x in range(2 * size + 1):
            dx, dy = x - size, y - size
            d = hypot(dx, dy)
            a = atan2(dy, dx) + turn
            rim = size - 4 + (3.4 if cos(a * teeth) > 0.05 else 0)
            if d > rim or size * 0.42 < d < size * 0.62 and cos(a * 5) < 0.72 or d < size * 0.14:
                continue
            p.dot(x, y, light if d > rim - 1.2 and dx + dy < 0 or abs(d - size * 0.62) < 0.7 and dx + dy > 0 else dark if d > rim - 1.2 else face)
    return p.image


BRASS = ("8a4a44", "e58a5a", "4a2540")
STEEL = ("50476e", "8f86b4", "2a2344")
FRAMES = 6
HOUSING = (628, 26)
WHEELS = [(26, 12, BRASS, 30, 31), (17, 8, STEEL, 66, 50)]


def wheels(frame):
    """The gear case. The canvas repaints it, so it is a closed box."""
    p = Strip(74, 90)
    p.box(0, 0, 90, 74, INK)
    p.box(1, 1, 88, 72, "6b3450")
    p.box(1, 1, 88, 1, "c8655a")
    p.box(4, 4, 82, 66, INK)
    p.box(5, 5, 80, 64, "15122a")
    for j in range(5, 69, 7):
        p.box(5, j, 80, 1, "1c1834")
    for n, (size, teeth, tone, x, y) in enumerate(WHEELS):
        turn = 2 * pi / teeth * frame / FRAMES * (-1 if n else 1) + (0.2 if n else 0)
        p.light(x, y, size + 14, size + 14, "ff9a5a", 0.12)
        p.paste(gear(size, teeth, turn, tone), x - size, y - size)
        p.disc(x, y, 3, INK)
        p.disc(x, y, 2, "ffcf8b")
    for x, y in ((3, 3), (86, 3), (3, 70), (86, 70)):
        rivet(p, x, y)
    return p.image


def crate(p, x, y, w, h, tone="6e3d46"):
    p.box(x, y - h, w, h, INK)
    p.box(x + 1, y - h + 1, w - 2, h - 2, tone)
    for j in range(y - h + 5, y - 2, 5):
        p.box(x + 1, j, w - 2, 1, mix(tone, INK, 0.45))
    p.line(mix(tone, "ffb461", 0.35), x + 2, y - 3, x + w - 3, y - h + 2, width=2)
    for i in (x + 1, x + w - 4):
        p.box(i, y - h + 1, 3, h - 2, mix(tone, "ffb461", 0.22))
    p.box(x + 1, y - h + 1, w - 2, 1, "d9805e")


def barrel(p, x, y, tone="3f5f74"):
    for j in range(26):
        half = 9 + round(2 * sin(j / 25 * pi))
        p.box(x - half, y - 26 + j, 2 * half, 1, INK if j in (0, 25) else tone)
        p.box(x - half + 2, y - 26 + j, 3, 1, mix(tone, "ffffff", 0.22))
        p.box(x + half - 4, y - 26 + j, 4, 1, mix(tone, INK, 0.5))
    for j in (6, 18):
        p.box(x - 11, y - 26 + j, 22, 2, INK)
        p.box(x - 10, y - 26 + j, 12, 1, "c08a6a")


def sleeper(p, x, y):
    """A helper on its break, plugged in."""
    p.box(x - 7, y - 14, 15, 12, INK)
    p.box(x - 6, y - 13, 13, 10, "2f9a94")
    p.box(x - 6, y - 13, 4, 10, "7fe0c8")
    p.box(x - 2, y - 10, 6, 4, "f3e4c4")
    p.box(x - 9, y - 4, 7, 4, INK)
    p.box(x + 3, y - 4, 7, 4, INK)
    p.box(x - 8, y - 3, 5, 2, "8a7fa8")
    p.box(x + 4, y - 3, 5, 2, "8a7fa8")
    for j in range(17):
        half = round((81 - (8 - j) ** 2) ** 0.5 * 1.25) + 1
        p.box(x - half, y - 31 + j, 2 * half + 1, 1, INK)
        if 0 < j < 16:
            p.box(x - half + 1, y - 31 + j, 2 * half - 1, 1, "f0dcc0")
            p.box(x - half + 1, y - 31 + j, half // 2, 1, "fff4dc")
    p.box(x - 9, y - 26, 19, 9, INK)
    p.box(x - 8, y - 25, 17, 7, "1c1a36")
    for i in (-6, 3):
        p.box(x + i, y - 21, 4, 1, "7ff5dc")
        p.dot(x + i, y - 22, "7ff5dc")
        p.dot(x + i + 3, y - 22, "7ff5dc")
    p.box(x, y - 35, 1, 4, INK)
    p.box(x - 1, y - 37, 3, 3, "ffb461")
    for i, j, s in [(15, -38, 3), (20, -45, 4)]:
        p.box(x + i, y + j, s, 1, "cfe8e4")
        p.line("cfe8e4", x + i + s - 1, y + j, x + i, y + j + s - 1)
        p.box(x + i, y + j + s - 1, s, 1, "cfe8e4")


def boxed_cat(p, x, y):
    fur, dark, cream = "f3913f", "a34a2c", "ffe2ae"
    for i in (0, 15):
        p.shape(fur, x + 7 + i, y - 22, x + 9 + i, y - 29, x + 14 + i, y - 23)
        p.dot(x + 9 + i, y - 25, "ff9d8a")
    p.box(x + 7, y - 24, 22, 12, fur)
    p.box(x + 6, y - 22, 24, 9, fur)
    for i in (15, 18, 21):
        p.box(x + i, y - 24, 1, 4, dark)
    p.box(x + 14, y - 17, 8, 4, cream)
    p.dot(x + 17, y - 17, "8b3346")
    p.dot(x + 18, y - 17, "8b3346")
    for i in (9, 22):
        p.box(x + i, y - 19, 5, 1, "2a1430")
        p.dot(x + i, y - 20, "2a1430")
    p.box(x, y - 14, 36, 14, INK)
    p.box(x + 1, y - 13, 34, 12, "b5764c")
    p.box(x + 1, y - 13, 34, 1, "f0b57c")
    p.box(x + 1, y - 4, 34, 3, "8c5540")
    p.box(x + 16, y - 13, 4, 12, "d79a66")
    p.shape("9a6044", x, y - 14, x - 7, y - 10, x - 5, y - 6, x, y - 9)
    p.shape("9a6044", x + 35, y - 14, x + 42, y - 10, x + 40, y - 6, x + 35, y - 9)
    for i in (12, 21):
        p.box(x + i, y - 15, 4, 3, cream)


def jar(p, x, y, light):
    p.box(x, y - 16, 12, 16, INK)
    p.box(x + 1, y - 14, 10, 13, "20344c")
    p.box(x + 1, y - 16, 10, 2, "a04a50")
    p.box(x + 2, y - 13, 1, 11, "6f93ac")
    p.box(x + 4, y - 8, 5, 4, light)
    p.box(x + 5, y - 9, 3, 1, light)
    for i in (3, 9):
        p.dot(x + i, y - 9, light)
        p.dot(x + i, y - 5, light)
    p.light(x + 6, y - 7, 16, 14, light, 0.4)


def boiler(p, x, y):
    for j in range(58):
        half = 17 if j > 9 else round(8 + j)
        p.box(x - half, y - 58 + j, 2 * half, 1, INK if j in (0, 57) else "57304a")
        p.box(x - half + 2, y - 58 + j, 5, 1, "a25a5c")
        p.box(x + half - 6, y - 58 + j, 6, 1, "331c38")
    for j in (14, 36):
        p.box(x - 18, y - 58 + j, 36, 3, INK)
        p.box(x - 17, y - 58 + j, 34, 1, "c8755e")
        for i in range(-14, 17, 7):
            p.dot(x + i, y - 57 + j, "ffcf8b")
    p.disc(x, y - 33, 7, INK)
    p.disc(x, y - 33, 6, "2f8f94")
    p.disc(x, y - 33, 4, "123a4c")
    p.line("ffb461", x, y - 33, x + 3, y - 36)
    p.box(x - 9, y - 16, 19, 12, INK)
    p.box(x - 8, y - 15, 17, 10, "ff8a3c")
    p.box(x - 6, y - 11, 13, 6, "ffd06a")
    for i in range(x - 6, x + 8, 4):
        p.box(i, y - 15, 1, 10, INK)
    p.light(x, y - 10, 46, 34, "ff8a3c", 0.55)


def bench():
    r = random.Random(5)
    p = Strip(FLOOR)
    pipe(p, 0, 60, W, cool=True, width=6)
    p.box(0, BASE - 7, W, 8, INK)
    p.box(0, BASE - 6, W, 1, "8d4352")
    p.box(0, BASE - 5, W, 5, "3b2038")
    p.box(0, BASE, W, FLOOR - BASE, "2a1830")
    for j, y in enumerate((BASE, BASE + 6, BASE + 14, BASE + 25)):
        p.box(0, y, W, 1, ("8d4a4e", "58304a", "472843", "38203a")[j])
        for x in range((j * 37) % 60, W, 74):
            p.box(x, y, 1, (6, 8, 11, 14)[j], "1c1026")
    for _ in range(150):
        x, y = r.randrange(W), r.randrange(BASE + 2, FLOOR - 8)
        p.box(x, y, r.randint(4, 26), 1, r.choice(["341d38", "3c2240", "24142a"]))
    boiler(p, 156, BASE + 2)
    crate(p, 20, BASE + 3, 34, 30)
    crate(p, 58, BASE + 3, 26, 22, "5c3a56")
    crate(p, 26, BASE - 27, 22, 17, "7a4a44")
    barrel(p, 104, BASE + 4)
    crate(p, 190, BASE + 3, 30, 24)
    sleeper(p, 206, BASE - 20)
    p.wire(218, BASE - 28, 246, BASE - 30, 20, INK, 2)
    p.wire(218, BASE - 28, 246, BASE - 30, 19, "e57458")
    p.box(243, BASE - 36, 9, 12, INK)
    p.box(244, BASE - 35, 7, 10, "4d4362")
    p.box(246, BASE - 32, 3, 3, "7ff5dc")
    barrel(p, 268, BASE + 5, "6a3a52")
    p.box(300, BASE - 21, 74, 4, INK)
    p.box(300, BASE - 21, 74, 1, "d9805e")
    p.box(300, BASE - 20, 74, 2, "6e3d46")
    for x in (304, 367):
        p.box(x, BASE - 17, 3, 20, INK)
    for x, light in [(308, "83fee0"), (326, "ffb461"), (344, "ff7fb0")]:
        jar(p, x, BASE - 21, light)
    boxed_cat(p, 312, BASE + 6)
    crate(p, 398, BASE + 3, 32, 20, "5c3a56")
    p.box(402, BASE - 29, 24, 12, INK)
    p.box(403, BASE - 28, 22, 10, "b8403f")
    p.box(403, BASE - 28, 22, 1, "ff9a70")
    p.box(409, BASE - 33, 10, 2, INK)
    p.box(412, BASE - 25, 4, 3, "ffcf8b")
    p.paste(gear(24, 12, 0.1, STEEL), 440, BASE - 45)
    p.paste(gear(15, 8, 0.3, BRASS), 480, BASE - 27)
    p.line("a8674e", 528, BASE + 2, 541, BASE - 52, width=3)
    p.line("e0a06a", 528, BASE + 2, 541, BASE - 52)
    p.shape("8a5a3c", 520, BASE + 5, 524, BASE - 9, 532, BASE - 8, 536, BASE + 6)
    for i in range(521, 536, 3):
        p.line("d9a566", i, BASE + 5, 527, BASE - 7)
    crate(p, 548, BASE + 3, 28, 26, "7a4a44")
    p.tint(NIGHT, lambda x, y: 0.2 if y < BASE else 0.12)
    p.paste(wheels(0), *HOUSING)
    for x, color in [(152, "ff8a4c"), (438, "ffb06a"), (330, "ff9a5a")]:
        p.light(x, BASE + 10, 100, 16, color, 0.3)
    p.tint(NIGHT, lambda x, y: smooth((y - BASE - 9) / 26))
    p.box(0, FLOOR - 4, W, 4, NIGHT)
    return p.image


def sheet():
    """Gear case frames for scenery.js."""
    p = Strip(74, 90 * FRAMES)
    for i in range(FRAMES):
        p.paste(wheels(i), 90 * i, 0)
    return p.image

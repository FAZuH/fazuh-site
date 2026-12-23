"""Behind the projects: a kampung in the last light, below the hero's river."""

import random
from math import exp, sin

from kit import NIGHT, W, Strip, hero, hero_layer, mix, ramp, smooth, threshold

H = 176
SUN = 468
GROUND = 118
HEAT = [
    (0, "2a1840"),
    (0.3, "5a2a66"),
    (0.52, "a23c74"),
    (0.7, "e25a6e"),
    (0.86, "ff8f68"),
    (1, "ffce8a"),
]


def afterglow(p):
    def paint(x, y):
        rise = min(1, y / GROUND)
        near = exp(-(((x - SUN) / 250) ** 2))
        heat = rise**2.1 * (0.42 + 0.58 * near)
        level = (int(heat * 22 + threshold(x, y))) / 22
        return ramp(HEAT, level), smooth(level * 3.1)

    p.fill(paint, 0, GROUND + 14)


def streaks(p, r):
    for x, y, size, color in [
        (92, 34, 96, "4a2560"),
        (300, 22, 120, "55296a"),
        (560, 28, 110, "5c2c6a"),
        (196, 48, 88, "7a356f"),
        (408, 42, 132, "a04476"),
        (620, 52, 84, "8a3c72"),
        (330, 62, 90, "cc5574"),
        (482, 58, 104, "ee7a70"),
        (250, 74, 70, "b84a72"),
        (420, 76, 118, "ff9a70"),
        (566, 72, 86, "f07a6e"),
        (520, 88, 96, "ffb878"),
        (380, 92, 74, "ffa06c"),
        (120, 66, 70, "7c3670"),
        (650, 86, 70, "d65f72"),
    ]:
        for _ in range(12):
            dx = r.randint(0, size)
            p.box(x + dx, y + r.randint(-3, 2), r.randint(2, max(3, (size - dx) // 2 + 2)), 1, color)
        p.box(x, y, size, 1, color)


def skyline():
    random.seed(1812)
    for depth, low, high, step in [(0, 172, 212, (6, 13)), (1, 190, 222, (8, 16))]:
        x = hero.LEFT
        while x < hero.RIGHT:
            w = random.randint(*step)
            y = random.randint(low, high) + round(62 * exp(-((x / 95) ** 2)))
            hero.tower(x, min(y, 233), w, depth, random.randint(0, 3))
            x += w + random.randint(-2, 3)
    for x, y, w, style in [
        (-222, 146, 22, 1),
        (-196, 168, 17, 3),
        (-150, 182, 18, 2),
        (-112, 160, 20, 3),
        (-91, 184, 15, 1),
        (66, 178, 16, 3),
        (92, 154, 20, 2),
        (113, 176, 15, 1),
        (182, 148, 22, 2),
        (206, 172, 18, 0),
        (-344, 158, 24, 3),
        (-318, 178, 18, 1),
        (-268, 186, 20, 2),
    ]:
        hero.tower(x, y, w, 2, style)
    hero.shine(0, 236, 150, "ff9a5e/ff8a78", 0.7, 0.42)


def drift():
    """Long clouds behind the text, close to the colour of the sky."""
    r = random.Random(58)
    p = Strip(300)
    for x, y, size, tone in [
        (-40, 40, 220, "241537"),
        (430, 26, 250, "28173b"),
        (170, 92, 300, "2b193f"),
        (560, 118, 220, "321c45"),
        (-60, 150, 260, "311c45"),
        (300, 178, 260, "38204b"),
        (90, 226, 240, "3d2250"),
        (480, 236, 280, "442554"),
        (250, 276, 200, "4a2858"),
    ]:
        for _ in range(size // 5):
            t = r.uniform(-1, 1)
            w = r.randint(12, max(16, round(size * 0.5 * (1 - abs(t)))))
            p.box(round(x + r.uniform(0, size - w * 0.6)), round(y + t * 11), w, r.randint(1, 3), tone)
        for _ in range(size // 16):
            p.box(x + r.randint(0, size - 20), y - r.randint(6, 12), r.randint(10, 44), 1, mix(tone, "a04476", 0.2))
    p.tint("21143a", lambda x, y: 0.5)
    return p.image


def crane(p, x, y, reach, color):
    p.box(x, y, 2, GROUND - y, color)
    for j in range(y + 4, GROUND, 5):
        p.line(color, x - 1, j, x + 2, j + 4)
    p.box(x - reach // 3, y, reach + reach // 3, 1, color)
    p.box(x - reach // 3, y + 1, 5, 4, color)
    p.line(color, x, y - 9, x + reach - 4, y)
    p.line(color, x, y - 9, x - reach // 3, y)
    p.box(x, y - 9, 1, 9, color)
    p.box(x + reach - 9, y, 1, 13, color)
    p.dot(x, y - 10, "ff5a4e")


def mosque(p, x, y):
    body, shade, rim = "45224f", "331b43", "e8697a"
    p.box(x + 38, y - 44, 5, 58, body)
    p.box(x + 38, y - 44, 1, 58, rim)
    for j in (y - 30, y - 12):
        p.box(x + 36, j, 9, 2, shade)
        p.box(x + 36, j, 9, 1, "ffb46e")
    p.shape(body, x + 38, y - 45, x + 40, y - 54, x + 42, y - 45)
    p.dot(x + 40, y - 56, "ffe9a8")
    p.box(x - 4, y - 2, 38, 18, body)
    p.box(x - 4, y - 2, 38, 1, rim)
    for i in range(7):
        p.box(x - 1 + i * 5, y + 4, 2, 7, "ffb765" if i % 3 else "8b3c62")
        p.dot(x - 1 + i * 5, y + 3, shade)
    p.box(x + 5, y - 5, 21, 3, shade)
    for dy in range(-15, 0):
        half = round((15 * 15 - dy * dy) ** 0.5 * 0.7)
        p.box(x + 15 - half, y - 5 + dy, 2 * half + 1, 1, "2f6a6c")
        p.box(x + 15 - half, y - 5 + dy, max(1, half // 3), 1, "75c0a4")
        p.box(x + 15 + half // 2, y - 5 + dy, half // 2 + 1, 1, "22495a")
    p.box(x + 15, y - 26, 1, 7, "ffd487")
    p.box(x + 14, y - 28, 1, 3, "fff0b8")
    p.dot(x + 15, y - 26, "fff0b8")
    p.dot(x + 15, y - 29, "fff0b8")


def far_roofs(p, r):
    """The kampung's back rows, still in the haze."""
    for row, (y, tones) in enumerate([
        (110, ("7a3a63", "a04a68", "e8707a")),
        (115, ("5c2c58", "7d3a5e", "c85a74")),
        (120, ("431f49", "5e2c50", "a0486a")),
    ]):
        x = -r.randint(2, 12)
        while x < W:
            w = r.randint(12, 24)
            top = y - r.randint(0, 4)
            rise = r.randint(4, 6)
            for j in range(rise):
                cut = (rise - 1 - j) * w // (3 * rise)
                p.box(x + cut, top + j, w - 2 * cut, 1, tones[1] if j % 2 else tones[0])
            p.box(x + (rise - 1) * w // (3 * rise), top, w - 2 * ((rise - 1) * w // (3 * rise)), 1, tones[2])
            p.box(x + 1, top + rise, w - 2, 14, mix(tones[0], "2a1438", 0.45))
            for i in range(x + 3, x + w - 4, 5):
                if r.random() < 0.55:
                    p.box(i, top + rise + 2, 2, 2, r.choice(["ffc46c", "ff9a52", "ffdf9a"]))
            if r.random() < 0.3:
                p.disc(x + w, top + 2, r.randint(4, 7), mix("3a1c44", tones[0], 0.3))
            x += w + r.randint(-2, 3)


GLYPHS = {
    "W": "101101111111101",
    "A": "010101111101101",
    "R": "110101110101101",
    "T": "111010010010010",
    "E": "111100110100111",
    "G": "011100101101011",
}


def sign(p, x, y, text):
    w = 4 * len(text) + 5
    p.box(x, y, w, 11, "1d0c22")
    p.box(x + 1, y + 1, w - 2, 9, "e33e63")
    p.box(x + 2, y + 2, w - 4, 7, "3d1230")
    for n, key in enumerate(text):
        for i, bit in enumerate(GLYPHS[key]):
            if bit == "1":
                p.dot(x + 3 + n * 4 + i % 3, y + 3 + i // 3, "ffe0a0")
    p.light(x + w // 2, y + 5, 30, 22, "ff3f6e", 0.45)


def window(p, x, y, r, w=6, h=7):
    lit = r.random()
    frame, pane = "2a1430", r.choice(["ffc46c", "ffb05a", "ff9a52"]) if lit < 0.62 else "57284c"
    p.box(x - 1, y - 1, w + 2, h + 2, frame)
    p.box(x, y, w, h, pane)
    if lit < 0.62:
        p.box(x, y, w, 2, "ffe3a0")
        p.light(x + w // 2, y + h // 2, 15, 12, "ff9a4e", 0.42)
        if r.random() < 0.4:
            p.box(x, y, 2, h, "c85a4a")
    p.box(x + w // 2, y, 1, h, frame)


def tiled(p, x, y, w, rise, r, tone):
    """A hipped clay roof, lit along the edge that faces the afterglow."""
    dark, mid, light, rim = tone
    ridge = max(6, round(w * 0.42))
    for j in range(rise):
        t = j / (rise - 1)
        half = (ridge + (w + 8 - ridge) * t) / 2
        left = round(x + w / 2 - half)
        width = round(2 * half)
        p.box(left, y + j, width, 1, dark if j % 3 == 2 else mid)
        for i in range(left + (j // 3 % 2) * 2, left + width, 4):
            if j % 3 == 0:
                p.box(i, y + j, 2, 1, light)
            if j % 3 == 1 and r.random() < 0.12:
                p.box(i, y + j, 3, 1, light)
        edge = left + width - 1 if x + w / 2 < SUN else left
        p.dot(edge, y + j, rim)
        p.dot(edge + (-1 if x + w / 2 < SUN else 1), y + j, light)
    p.box(round(x + w / 2 - ridge / 2) - 1, y - 1, ridge + 2, 2, rim)
    p.box(round(x + w / 2 - ridge / 2) - 1, y, ridge + 2, 1, light)
    p.box(x - 4, y + rise, w + 8, 2, "1c0f26")


ROOFS = [
    ("4a1f38", "6e2f44", "93434c", "f0826a"),
    ("3e1c3c", "5c2a4a", "7e3a55", "d9667a"),
    ("52263a", "7c3a42", "a5534c", "ff9a6c"),
]


def house(p, x, y, w, rise, wall, r, tone):
    base = y + rise + wall
    p.box(x, y + rise, w, wall + 40, mix(tone[0], "1d1230", 0.45))
    p.box(x, y + rise + 2, 1, wall + 38, tone[2])
    p.box(x + w - 1, y + rise + 2, 1, wall + 38, tone[1])
    for i in range(x + 5, x + w - 8, 12):
        window(p, i, y + rise + 5, r)
    p.box(x, base, w, 1, tone[1])
    tiled(p, x, y, w, rise, r, tone)


def tank(p, x, y, color="d8693f", light="ffab66"):
    p.box(x, y, 11, 12, mix(color, "2a1430", 0.35))
    p.box(x, y, 7, 12, color)
    p.box(x + 1, y, 2, 12, light)
    p.box(x + 2, y - 2, 7, 2, color)
    for j in range(2, 12, 3):
        p.box(x, y + j, 11, 1, mix(color, "2a1430", 0.5))
    for i in (x, x + 5, x + 10):
        p.box(i, y + 12, 1, 9, "1d1029")
    p.line("1d1029", x, y + 13, x + 10, y + 20)


def dish(p, x, y, flip=1):
    p.oval(x, y, 6, 5, "8f5a78")
    p.oval(x + flip, y - 1, 4, 3, "c98a94")
    p.line("2a1430", x, y, x + 5 * flip, y - 5)
    p.box(x, y + 5, 1, 7, "2a1430")


def aerial(p, x, y, h):
    p.box(x, y, 1, h, "1d1029")
    for i, w in enumerate((9, 7, 5, 11)):
        p.box(x - w // 2, y + 1 + i * 2, w, 1, "1d1029")
    p.dot(x, y - 1, "ff6a5a")


def laundry(p, x, y, end, r):
    for i in (x, end):
        p.box(i, y - 2, 1, 16, "1d1029")
    p.wire(x, y, end, y, 2, "2a1430")
    i = x + 3
    while i < end - 6:
        w = r.randint(4, 7)
        color = r.choice(["f5d7c0", "6fb7b0", "e8646a", "8b7ac0", "ffbf72"])
        h = r.randint(5, 9)
        p.box(i, y + 1, w, h, color)
        p.box(i + w - 1, y + 1, 1, h, mix(color, "2a1430", 0.4))
        p.box(i, y + 1, w, 1, mix(color, "ffffff", 0.35))
        i += w + r.randint(1, 3)


def flat(p, x, y, w, r, tone="2c1738"):
    """A concrete house with a roof you can stand on."""
    p.box(x, y, w, 70, tone)
    p.box(x - 2, y - 3, w + 4, 3, "6b3154")
    p.box(x - 2, y - 3, w + 4, 1, "f0826a")
    p.box(x, y, w, 1, "1c0f26")
    for j in range(y + 5, y + 40, 15):
        for i in range(x + 5, x + w - 7, 13):
            window(p, i, j, r, 7, 7)
        p.box(x, j + 10, w, 1, "4a2348")


def kid(p, x, y):
    p.box(x, y - 5, 2, 5, "241232")
    p.box(x + 3, y - 5, 2, 5, "241232")
    p.box(x, y - 10, 5, 6, "2f7f86")
    p.box(x, y - 10, 1, 6, "9fe0cc")
    p.box(x, y - 14, 4, 4, "a65a48")
    p.box(x, y - 15, 5, 2, "241232")
    p.line("a65a48", x + 4, y - 9, x + 8, y - 13)


def tabby(p, x, y):
    rows = [
        ".o...o......",
        ".oo.oo......",
        ".ooooo......",
        ".odood......",
        ".ooooo......",
        "..cooooo....",
        "..coodood...",
        "..cooooooo..",
        "..codooodoo.",
        "..cooooooo..",
        "..co.o.oood.",
    ]
    tones = {"o": "f3913f", "d": "a34a2c", "c": "ffe2ae"}
    for j, row in enumerate(rows):
        for i, key in enumerate(row):
            if key in tones:
                p.dot(x + i, y + j, tones[key])


def pole(p, x, y):
    ink, rim = "150c20", "9a4560"
    p.box(x, y, 4, H - y, ink)
    p.box(x, y, 1, H - y, rim)
    for j, w in ((5, 15), (13, 11)):
        p.box(x - w, y + j, 2 * w + 4, 2, ink)
        p.box(x - w, y + j, w, 1, rim)
        for i in (x - w, x - w + 6, x + w - 4, x + w + 2):
            p.box(i, y + j - 3, 2, 3, ink)
    p.box(x + 5, y + 20, 8, 12, ink)
    p.box(x + 5, y + 20, 1, 11, "4b2548")
    p.box(x + 4, y + 19, 10, 1, rim)


def trees():
    random.seed(77)
    night, leaf, edge = "140c20", "1f122c", "6d2d4c"
    for x, y, h in [(118, 172, 98), (150, 190, 82), (-250, 178, 96), (252, 198, 80), (-20, 204, 78)]:
        hero.palm(x, y, h, night, edge)
    for x, y, size in [(-300, 268, 30), (-268, 272, 26), (22, 262, 26), (44, 268, 24), (-108, 270, 24), (226, 268, 30)]:
        for dx in range(-14, 15, 6):
            hero.leaves(x + dx, y, size, (night, leaf, "2c1836", "a04458"))


def foreground():
    random.seed(9)
    for x in range(hero.LEFT - 4, hero.RIGHT + 6, 7):
        height = 12 + 9 * sin(x / 41) + 6 * sin(x / 13)
        hero.leaves(x, 304, max(8, round(height)), ("0c0b16", "110d1c", "181024", "3d1c36"))


def strip():
    r = random.Random(41)
    p = Strip(H)
    afterglow(p)
    streaks(p, r)
    top = 244 - GROUND
    city = hero_layer(W, 360, SUN, 0.42, skyline)
    p.paste(city.crop((0, top, W, top + H)))
    for x, y, reach in [(214, 36, 40), (616, 30, 46)]:
        crane(p, x, y, reach, "4a2150")
    mosque(p, 330, 106)
    far_roofs(p, r)
    p.fill(lambda x, y: ("2a1438", 1), GROUND + 12, H)

    for x, y, w, rise, wall, tone in [
        (20, 108, 46, 15, 14, 1),
        (92, 112, 40, 13, 14, 0),
        (150, 106, 48, 16, 16, 1),
        (250, 110, 44, 14, 14, 0),
        (392, 112, 40, 13, 14, 1),
        (446, 108, 50, 16, 14, 0),
        (560, 110, 44, 14, 14, 1),
        (664, 106, 48, 15, 16, 0),
    ]:
        house(p, x, y, w, rise, wall, r, ROOFS[tone])
    flat(p, 206, 112, 44, r)
    laundry(p, 210, 97, 244, r)
    flat(p, 504, 108, 52, r)
    tank(p, 538, 84)
    dish(p, 513, 98)
    kid(p, 524, 105)
    tank(p, 128, 94, "4f7fa0", "8fc4d2")
    aerial(p, 272, 92, 18)
    aerial(p, 470, 88, 20)
    aerial(p, 40, 90, 18)
    aerial(p, 690, 86, 20)
    dish(p, 414, 104, -1)

    p.paste(hero_layer(W, 360, SUN, 0.5, trees).crop((0, top, W, top + H)))
    for x, y, w, rise, wall, tone in [
        (-10, 132, 62, 18, 20, 0),
        (70, 138, 56, 16, 20, 1),
        (182, 134, 60, 18, 20, 2),
        (300, 136, 66, 18, 20, 1),
        (420, 138, 56, 16, 20, 2),
        (586, 134, 64, 18, 20, 2),
        (676, 138, 60, 16, 20, 1),
    ]:
        house(p, x, y, w, rise, wall, r, ROOFS[tone])
    sign(p, 258, 141, "WARTEG")
    tabby(p, 612, 123)
    pole(p, 652, 74)
    for x, y, u, v, sag in [
        (0, 92, 641, 79, 26),
        (0, 98, 666, 79, 30),
        (0, 110, 643, 87, 22),
        (654, 79, 719, 70, 5),
        (654, 87, 719, 82, 6),
    ]:
        p.wire(x, y, u, v, sag, "1a0e24")

    p.tint(NIGHT, lambda x, y: smooth((y - 134) / 44) * 0.92)
    p.paste(hero_layer(W, 360, SUN, 0.5, foreground).crop((0, top, W, top + H)))
    p.tint(NIGHT, lambda x, y: smooth((y - 154) / 17))
    p.box(0, H - 5, W, 5, NIGHT)
    return p.image

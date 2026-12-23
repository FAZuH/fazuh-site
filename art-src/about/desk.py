from math import sin
from pathlib import Path
from random import Random

from PIL import Image, ImageChops
from pixels import OUTPUT, Pixels, mix

PHOTO = Path(__file__).resolve().parents[2] / "assets" / "profile.jpg"
SIZE = (240, 216)
PRINT = (150, 182)
INK = "211933"
GOLD = "ffcf77"
SUN = "fff1ad"
LEAF = (9, 3, 43, 30, 11, "254c56", "48926c")
PAW = [
    ".....###...###.....",
    ".....####.####.....",
    "....#####.#####....",
    ".##..####.####..##.",
    "####.####.####.####",
    "####..##...##..####",
    "####....###....####",
    ".##...#######...##.",
    ".....#########.....",
    "....###########....",
    "...#############...",
    "...#############...",
    "...#############...",
    "....####...####....",
]


def sunbeam(x, y):
    return max(0, min(1, (29 - abs((x - y * 0.74 + 11) % 86 - 31)) / 4))


def timber(a, rng):
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            plank = (y + x // 12) % 41
            grain = sin((y + x / 12) * 3 + sin(x / 15) + sin(y / 8))
            grain += sin((y + x / 12) * 0.9 + sin(x / 13)) + rng.random()
            sun = max(0.04, 1.15 - (x + y) / 370)
            value = int(2.5 + grain * 0.7 + 6 * sun + sunbeam(x, y) * sun * 8)
            if plank in (0, 40):
                value = 1 if plank == 0 else value // 2
            elif plank == 1:
                value += 3
            color = mix("231832", "a44148", value / 11)
            if value > 10:
                color = mix("a44148", "ffb05b", (value - 10) / 9)
            a.dot(color, x, y)
    for _ in range(260):
        x, y = rng.randrange(SIZE[0]), rng.randrange(SIZE[1])
        width = rng.randrange(3, 36)
        color = a.image.getpixel((x, y))
        streak = mix(color, rng.choice((INK, "431b38", GOLD)), rng.uniform(0.08, 0.32))
        a.line(streak, x, y, x + width, y - width // 12)
    for x, y in [(74, 13), (45, 56), (195, 175), (222, 84), (17, 107)]:
        a.line("5d2339", x - 18, y + 4, x - 6, y + 1, x, y - 3, x + 5, y - 3, x + 11, y - 2)
        a.line("4d1d3b", x - 6, y + 3, x, y, x + 5, y, x + 3, y + 1, x, y + 1)
        a.line("461939", x + 2, y + 3, x + 8, y + 3, x + 14, y)


def shadow(a, shape, offset, opacity):
    mask = Image.new("L", SIZE)
    mask.paste(round(255 * opacity), offset, shape)
    a.image.paste("#14112b", mask=mask)


def snapshot(a, rng):
    print_ = Pixels(PRINT, "f8cd93")
    print_.line("ffe6ab", 0, 181, 0, 0, 149, 0)
    print_.line("8b4a55", 1, 181, 149, 181, 149, 1)
    for y in range(134):
        sky = mix("373267", "f0705c", y / 72)
        if y > 72:
            sky = mix("f0705c", "ffc46c", (y - 72) / 18)
        print_.line(sky, 8, y + 10, 141, y + 10)
    print_.oval("ffeab0", 28, 76, 22, 22)
    for _ in range(46):
        x, y = rng.randrange(8, 74), rng.randrange(18, 90)
        print_.line("f79c74" if y > 50 else "d9a59b", x, y, min(141, x + y // 12), y)
    for i, color in enumerate(["b9565f", "6c335f", "40244c", "1f1a35"]):
        x = 8
        while x < 142:
            w = min(rng.randint(3, 8), 141 - x)
            h = rng.randint(78, 98) + i * 10
            print_.polygon(color, x, h, x + w, h, x + w, 143, x, 143)
            print_.line("ec8a62" if i < 2 else "a34d62", x + w, h, x + w, h + 8)
            for j in range(h + 2, min(h + 15, 143), 3):
                if rng.random() > 0.45:
                    print_.dot(GOLD, x + 1, j)
            x += w + 1
    print_.line(INK, 19, 143, 19, 34, width=2)
    print_.line(INK, 13, 37, 26, 37)
    print_.line(INK, 8, 31, 19, 36, 38, 46, 50, 49, 66, 50, 90, 43)
    print_.line(INK, 8, 39, 19, 40, 38, 52, 52, 57, 72, 60)
    print_.line(INK, 8, 92, 33, 102, 60, 105)
    image = print_.image.convert("RGBA").rotate(-13, expand=True)
    left, top = 62 - image.width // 2, 194 - image.height // 2
    mask = image.getchannel("A")
    shadow(a, mask, (left + 4, top + 5), 0.55)
    a.image.paste(image, (left, top), mask)


def coffee(a):
    p, l, o = a.polygon, a.line, a.oval
    o("2d1a35", 199, 23, 58, 55)
    o(INK, 212, 51, 23, 35)
    o("3a395b", 214, 51, 19, 33)
    o("4c7e89", 214, 51, 19, 30)
    o("b1c789", 214, 53, 18, 26)
    o("70aca2", 215, 53, 17, 25)
    o(INK, 218, 59, 10, 17)
    o("4f2a40", 219, 65, 8, 10)
    l(SUN, 215, 71, 216, 76, 219, 78)
    o(INK, 194, 10, 58, 61)
    o("393556", 195, 11, 56, 58)
    o("476580", 195, 12, 56, 54)
    o("70a8a2", 195, 11, 56, 52)
    o("d8dc99", 195, 11, 56, 50)
    o("fff4bc", 196, 12, 54, 48)
    o("866360", 198, 14, 50, 44)
    o("552235", 199, 15, 48, 42)
    o("2d1a32", 201, 18, 44, 37)
    o("6e2e3c", 203, 20, 42, 33)
    o("ab4c3b", 206, 22, 37, 31)
    o("cf6e43", 210, 23, 34, 27)
    p("ffb25a", 211, 32, 216, 28, 215, 32, 220, 36, 230, 33, 235, 29, 235, 37, 231, 42, 224, 48, 217, 45, 212, 39)
    p("ffe29a", 211, 35, 213, 30, 218, 29, 222, 34, 225, 29, 231, 28, 234, 32, 232, 37, 226, 41, 224, 46, 221, 42, 216, 41)
    p("fff6c3", 214, 33, 218, 31, 222, 35, 226, 30, 231, 31, 231, 36, 224, 42, 217, 38)
    l("ef9950", 209, 45, 215, 49, 225, 51, 233, 48)
    l(GOLD, 232, 23, 236, 26, 238, 30)
    l(SUN, 200, 34, 202, 27, 208, 21)
    l(GOLD, 203, 35, 204, 29)
    l("ffe791", 203, 43, 206, 47)
    for x, y in [(208, 29), (205, 34), (206, 37), (215, 24), (231, 45), (234, 43)]:
        a.dot("ffcc73", x, y)
    l("fffedf", 196, 33, 198, 26, 205, 17, 212, 14)
    l("9cbd94", 199, 48, 204, 54, 209, 58, 215, 60)
    l("ffe2a0", 196, 46, 199, 52, 204, 57)
    l("96bca1", 213, 64, 223, 65)


def leaf(a, x, y, u, v, w, base, shine):
    p, l = a.polygon, a.line
    dx, dy = u - x, v - y
    norm = (dx * dx + dy * dy) ** 0.5
    rx, ry = round(dy * w / norm), round(-dx * w / norm)
    cx, cy = x + dx // 2, y + dy // 2
    p(INK, x, y, cx + rx, cy + ry - 1, u + 1, v, cx - rx, cy - ry + 2)
    p(base, x, y, cx + rx, cy + ry, u, v, cx - rx, cy - ry)
    p(shine, x, y, cx + rx, cy + ry, u, v, cx, cy)
    p(mix(shine, GOLD, 0.36), cx + rx, cy + ry, u, v, cx + rx // 2, cy + ry // 2)
    l(mix(shine, GOLD, 0.6), cx, cy, u, v)


def foliage(a):
    p, l, o = a.polygon, a.line, a.oval
    p("53233a", 0, 0, 43, 0, 69, 22, 50, 21, 58, 29, 24, 58, 12, 42, 3, 70, 0, 65)
    o(INK, -19, -20, 56, 50)
    o("b8503e", -20, -24, 55, 52)
    o("ff9554", -20, -23, 55, 48)
    o("5f2638", -17, -22, 50, 44)
    for blade in [
        (0, 6, 1, 60, 11, "1c3044", "336263"),
        (4, 8, 22, 47, 9, "17404d", "448069"),
        (18, 0, 66, 17, 10, "254d54", "78944f"),
        (14, 1, 62, -4, 8, "2d6560", "c6b650"),
        LEAF,
        (8, 0, 12, 35, 8, "205356", "73ab63"),
        (4, 0, -5, 31, 7, "25665d", "81b15b"),
        (10, 3, 34, -8, 9, "316e5c", "b2bf58"),
        (6, 0, 35, 16, 6, "418663", "bed05e"),
    ]:
        leaf(a, *blade)
    for x, y in [(3, 15), (28, 6), (48, 13), (15, 49), (28, 58), (218, 95), (171, 206)]:
        o("8a3341", x, y + 2, 6, 4)
        p("ff7863", x - 1, y, x + 2, y - 2, x + 6, y, x + 4, y + 3, x, y + 2)
        l("ffd9a1", x, y, x + 2, y - 1, x + 4, y)


def pencil(a):
    p, l = a.polygon, a.line
    p("2a1a35", 222, 212, 231, 123, 232, 108, 237, 122, 229, 212)
    p(INK, 209, 207, 220, 119, 227, 103, 232, 120, 222, 208, 219, 212, 212, 212)
    p("ffd98a", 221, 119, 227, 106, 228, 120)
    p("dba067", 226, 120, 227, 106, 231, 120)
    p("231932", 226, 109, 227, 104, 228, 109)
    p("ffd865", 210, 197, 221, 119, 224, 120, 213, 198)
    p("fe8239", 213, 198, 223, 120, 228, 121, 218, 198)
    p("b0483b", 218, 198, 228, 121, 231, 120, 221, 198)
    p("faf0a4", 211, 198, 216, 198, 215, 205, 210, 205)
    p("8e5866", 217, 199, 221, 199, 220, 205, 216, 205)
    l("a8695b", 211, 201, 220, 202)
    p("ff9881", 210, 206, 215, 206, 215, 211, 212, 211, 210, 210)
    p("d45257", 216, 206, 220, 206, 220, 209, 218, 211, 216, 211)


def desk():
    rng = Random(7)
    a = Pixels(SIZE, INK)
    timber(a, rng)
    snapshot(a, rng)
    mask = Image.new("L", PRINT, 255).rotate(6, expand=True)
    for dx, dy, density in [(6, 9, 0.3), (4, 6, 0.51), (1, 3, 0.73), (0, 1, 0.9)]:
        shadow(a, mask, ((SIZE[0] - mask.width) // 2 + dx, (SIZE[1] - mask.height) // 2 + dy), density)
    pencil(a)
    coffee(a)
    foliage(a)
    a.save("desk")


def instant():
    rng = Random(9)
    w, h = PRINT
    a = Pixels(PRINT, "fff0cf")
    for y in range(h):
        for x in range(w):
            u, v = x - w / 2, y - h / 2
            shade = 1 - sunbeam(SIZE[0] / 2 + u + v / 9.5, SIZE[1] / 2 + v - u / 9.5)
            sun = (x + y) / 420 + shade * 0.24 + rng.uniform(-0.02, 0.02)
            a.dot(mix("fffceb", "f8cb9d", round(sun * 24) / 24), x, y)
    a.line("fffff4", 0, h - 3, 0, 0, w - 2, 0)
    a.polygon("18202c", 8, 10, 141, 10, 141, 143, 8, 143)
    a.line("ffffe8", 8, 144, 142, 144, 142, 10)
    a.line("a4676a", 7, 144, 7, 9, 142, 9)
    a.line("d98f68", 1, h - 2, w - 2, h - 2, w - 2, 1)
    a.line("a55a53", 0, h - 1, w - 1, h - 1, w - 1, 0)
    for y, row in enumerate(PAW):
        for x, ink in enumerate(row):
            if ink == "#":
                a.dot("c9664f", 121 + x, 157 + y)
    a.save("instant")


def overhang():
    a = Pixels(SIZE, "ff00ff")
    backdrop = a.image.copy()
    leaf(a, *LEAF)
    mask = ImageChops.difference(a.image, backdrop).convert("L").point(lambda value: 255 if value else 0)
    image = Image.new("RGBA", SIZE)
    image.paste((56, 26, 48, 125), (2, 3), mask)
    image.paste(a.image, mask=mask)
    image.paste((0, 0, 0, 0), (0, 0, 34, SIZE[1]))
    image.save(OUTPUT / "leaf.webp", lossless=True, method=6)


def photo():
    image = Image.open(PHOTO).convert("RGB").resize((640, 640), Image.Resampling.LANCZOS)
    image.save(OUTPUT / "photo.webp", quality=86, method=6)


if __name__ == "__main__":
    desk()
    instant()
    overhang()
    photo()

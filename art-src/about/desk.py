from math import sin
from random import Random

from PIL import Image
from pixels import Pixels, mix

SIZE = (240, 184)
INK = "211933"
GOLD = "ffcf77"
SUN = "fff1ad"


def timber(a, rng):
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            plank = (y + x // 12) % 41
            grain = sin((y + x / 12) * 3 + sin(x / 15) + sin(y / 8))
            grain += sin((y + x / 12) * 0.9 + sin(x / 13)) + rng.random()
            ray = (x - y * 0.74 + 11) % 86
            light = max(0, (29 - abs(ray - 31)) / 4)
            sun = max(0.04, 1.15 - (x + y) / 344)
            value = int(2.5 + grain * 0.7 + 6 * sun + min(1, light) * sun * 8)
            if plank in (0, 40):
                value = 1 if plank == 0 else value // 2
            elif plank == 1:
                value += 3
            color = mix("231832", "a44148", value / 11)
            if value > 10:
                color = mix("a44148", "ffb05b", (value - 10) / 9)
            a.dot(color, x, y)
    for _ in range(260):
        x, y = rng.randrange(240), rng.randrange(184)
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
    print_ = Pixels((126, 121), "ffdda1")
    print_.line("fff1b0", 0, 120, 0, 0, 125, 0)
    print_.line("8b4a55", 1, 120, 125, 120, 125, 1)
    for y in range(88):
        sky = mix("373267", "fe7961", y / 42)
        if y > 42:
            sky = mix("fe7961", "ffd773", (y - 42) / 14)
        print_.line(sky, 6, y + 6, 119, y + 6)
    print_.oval("fff4be", 19, 41, 16, 16)
    for _ in range(36):
        x, y = rng.randrange(6, 60), rng.randrange(10, 53)
        print_.line("ffaf7c" if y > 29 else "ffdeae", x, y, x + (y // 12), y)
    for i, color in enumerate(["ce6268", "783967", "462551", "211a37"]):
        x = 6
        while x < 112:
            w = rng.randint(3, 8)
            h = rng.randint(41, 59) + i * 10
            print_.polygon(color, x, h, x + w, h, x + w, 93, x, 93)
            print_.line("ff9c69" if i < 2 else "bb576a", x + w, h, x + w, h + 8)
            for j in range(h + 2, min(h + 15, 93), 3):
                if rng.random() > 0.45:
                    print_.dot(GOLD, x + 1, j)
            x += w + 1
    print_.line(INK, 12, 93, 12, 23, width=2)
    print_.line(INK, 7, 25, 17, 25)
    print_.line(INK, 6, 21, 12, 25, 28, 34, 37, 37, 50, 38, 70, 32)
    print_.line(INK, 6, 26, 12, 27, 28, 38, 40, 43, 57, 46)
    print_.line(INK, 6, 65, 23, 74, 46, 76)
    image = print_.image.convert("RGBA").rotate(-12, expand=True)
    mask = image.getchannel("A")
    shadow(a, mask, (-6, 75), 0.55)
    a.image.paste(image, (-10, 69), mask)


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


def foliage(a):
    p, l, o = a.polygon, a.line, a.oval
    p("53233a", 0, 0, 43, 0, 69, 22, 50, 21, 58, 29, 24, 58, 12, 42, 3, 70, 0, 65)
    o(INK, -19, -20, 56, 50)
    o("b8503e", -20, -24, 55, 52)
    o("ff9554", -20, -23, 55, 48)
    o("5f2638", -17, -22, 50, 44)
    for x, y, u, v, w, base, shine in [
        (0, 6, 1, 60, 11, "1c3044", "336263"),
        (4, 8, 22, 47, 9, "17404d", "448069"),
        (18, 0, 66, 17, 10, "254d54", "78944f"),
        (14, 1, 62, -4, 8, "2d6560", "c6b650"),
        (9, 3, 43, 30, 11, "254c56", "48926c"),
        (8, 0, 12, 35, 8, "205356", "73ab63"),
        (4, 0, -5, 31, 7, "25665d", "81b15b"),
        (10, 3, 34, -8, 9, "316e5c", "b2bf58"),
        (6, 0, 35, 16, 6, "418663", "bed05e"),
    ]:
        dx, dy = u - x, v - y
        norm = (dx * dx + dy * dy) ** 0.5
        rx, ry = round(dy * w / norm), round(-dx * w / norm)
        cx, cy = x + dx // 2, y + dy // 2
        p(INK, x, y, cx + rx, cy + ry - 1, u + 1, v, cx - rx, cy - ry + 2)
        p(base, x, y, cx + rx, cy + ry, u, v, cx - rx, cy - ry)
        p(shine, x, y, cx + rx, cy + ry, u, v, cx, cy)
        p(mix(shine, GOLD, 0.36), cx + rx, cy + ry, u, v, cx + rx // 2, cy + ry // 2)
        l(mix(shine, GOLD, 0.6), cx, cy, u, v)
    for x, y in [(3, 15), (28, 6), (48, 13), (15, 49), (28, 58), (217, 93), (164, 171)]:
        o("8a3341", x, y + 2, 6, 4)
        p("ff7863", x - 1, y, x + 2, y - 2, x + 6, y, x + 4, y + 3, x, y + 2)
        l("ffd9a1", x, y, x + 2, y - 1, x + 4, y)


def pencil(a):
    p, l = a.polygon, a.line
    p("261833", 201, 184, 228, 111, 237, 103, 239, 107, 214, 184)
    p(INK, 198, 179, 222, 106, 232, 95, 232, 109, 209, 182, 206, 183, 200, 181)
    p(GOLD, 199, 178, 223, 106, 231, 97, 231, 109, 208, 180)
    p("231932", 228, 101, 231, 96, 231, 103)
    p("b0483b", 204, 167, 227, 108, 229, 110, 231, 109, 211, 171)
    p("fe8239", 204, 166, 225, 107, 227, 110, 208, 167)
    l("ffdd6c", 224, 108, 204, 166)
    l("fff4b0", 223, 107, 227, 102)
    p("8e5866", 202, 167, 211, 170, 209, 175, 201, 172)
    p("faf0a4", 203, 166, 208, 169, 206, 174, 201, 172)
    l("a8695b", 202, 169, 210, 172)
    p("d45257", 201, 173, 209, 176, 207, 181, 199, 178)
    p("ff9881", 201, 173, 205, 175, 204, 179, 199, 178)


def desk():
    rng = Random(7)
    a = Pixels(SIZE, INK)
    timber(a, rng)
    snapshot(a, rng)
    pencil(a)
    coffee(a)
    foliage(a)
    mask = Image.new("L", (164, 146), 255).rotate(6, expand=True)
    for dx, dy, density in [(6, 9, 0.3), (4, 6, 0.51), (1, 3, 0.73), (0, 1, 0.9)]:
        shadow(a, mask, (117 - mask.width // 2 + dx, 92 - mask.height // 2 + dy), density)
    a.save("desk")


def instant():
    rng = Random(9)
    a = Pixels((164, 146), "ffe9b8")
    for y in range(146):
        for x in range(164):
            sun = round(((x + y) / 370 + rng.uniform(-0.02, 0.02)) * 24) / 24
            a.dot(mix("fff7ce", "ffc591", sun), x, y)
    for _ in range(100):
        x, y = rng.randrange(164), rng.randrange(146)
        a.dot(rng.choice(["ffe7a8", "efb883", "fff6c9"]), x, y)
    a.line("ffffdb", 0, 143, 0, 0, 162, 0)
    a.line("ffffd2", 7, 116, 156, 116, 156, 7)
    a.line("b17168", 7, 115, 7, 7, 155, 7)
    a.line("db946c", 1, 144, 162, 144, 162, 1)
    a.line("a55a53", 0, 145, 163, 145, 163, 0)
    stamp = "c36353"
    a.polygon(stamp, 139, 132, 143, 128, 146, 128, 150, 134, 150, 137, 147, 137, 144, 135, 140, 136, 138, 135)
    for x, y in [(135, 126), (140, 122), (146, 122), (150, 127)]:
        a.oval(stamp, x, y, 4, 5)
    a.save("instant")


if __name__ == "__main__":
    desk()
    instant()

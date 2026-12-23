from math import hypot
from random import Random

from paint import Painting, W, mix


def glaze(under, color, strength):
    *tone, alpha = under
    cover = strength + alpha / 255 * (1 - strength)
    return (*mix(tone, color, strength / cover), round(255 * cover))


class Cutout(Painting):
    """Light on empty pixels keeps its own alpha, so any sky can pass behind it."""

    def light(self, x, y, rx, ry, color, power=1):
        pixels = self.image.load()
        for j in range(max(y - ry, 0), min(y + ry, self.image.height)):
            for i in range(max(x - rx, 0), min(x + rx, self.image.width)):
                d = hypot((i - x) / rx, (j - y) / ry)
                if d < 1:
                    pixels[i, j] = glaze(pixels[i, j], color, power * (1 - d) ** 2)


def tower(p, r, x, y, w, depth, style=0):
    face, side, edge, windows = (
        ("9e5c91", "ae658d", "ef90a0", ("ffb990", "db7a9b", "ce82aa")),
        ("513e79", "69497e", "ba6796", ("8991cc", "ffbd99", "af78af", "ff8593")),
        ("26264e", "392d59", "974d78", ("a277b6", "74bacd", "fd9e87", "fcd7ac")),
        ("151934", "22204a", "694269", ("906ca0", "62acbf", "f18b77", "ffdd9b")),
    )[depth]
    bright_left = x > 440
    inset = w // 3
    sx = x if bright_left else x + w - inset
    offset = (x + inset) if bright_left else x
    rim = x if bright_left else x + w - 1
    if w > 12:
        p.box(x + 3, y - r.randint(1, 5), w - 8, 7, face)
        if r.random() < 0.5:
            p.box(x + 4, y - r.randint(5, 13), 1, 16, side)
    p.wash(x, y, w, 215 - y, face, mix(face, side, 0.85))
    p.wash(sx, y, inset, 215 - y, side, mix(side, edge, 0.24))
    p.box(rim, y, 1, 215 - y, edge)
    p.box(x, y, w, 1, mix(side, edge, 0.65))
    gap = r.choice([2, 3, 4]) if depth > 0 else 2
    for j in range(y + 2, 204, gap):
        if style == 1:
            p.box(offset, j, w - inset, 1, side)
        brightrow = r.random() < 0.095
        for i in range(x + 1, x + w - 1, 3 if w > 12 else 2):
            lit = r.random()
            if lit < 0.14 or brightrow:
                c = r.choice(windows)
                p.box(i, j, 2 if w > 12 and lit > 0.04 else 1, 1 if gap <= 3 else 2, c)
            elif lit < 0.54:
                p.dot(i, j, mix(side, windows[0], r.random() * 0.54))
    if style == 2:
        for i in range(x + 2, x + w - 1, 5):
            p.box(i, y, 1, 196 - y, face)
            p.box(i, y, 1, r.randint(3, 16), r.choice(windows[:2]))
    if style == 3:
        p.box(x, y + 2, w, 2, windows[1])
        p.box(x, y + 10, w, 1, edge)
        p.box(x + 3, y - 10, 2, 10, side)
        p.dot(x + 3, y - 11, "ff6d85")
    if depth >= 2:
        for _ in range(3):
            p.box(x + r.randrange(w - 3), y - 2, 3, 2, face)


def city():
    p = Cutout()
    r = Random(2400)
    r.getrandbits(32 * 12523)  # the draws of the first, flat sky; every window depends on them
    for depth in range(3):
        x = 0
        while x < W:
            w = r.randint(5 + depth * 2, 14 + depth * 5)
            y = r.randint(125 + depth * 17, 156 + depth * 13)
            tower(p, r, x, y, w, depth)
            x += w + r.randint(-2, 3)
    for x, y, w, style in [
        (203, 93, 23, 1),
        (248, 80, 22, 3),
        (301, 85, 25, 1),
        (337, 102, 15, 2),
        (372, 126, 24, 3),
        (397, 135, 12, 1),
        (432, 142, 14, 2),
        (463, 132, 13, 1),
        (519, 114, 17, 2),
        (541, 96, 25, 1),
        (567, 118, 19, 0),
        (640, 61, 24, 3),
        (666, 65, 24, 3),
        (698, 119, 29, 1),
    ]:
        tower(p, r, x, y, w, 1, style)
    for x, y, w, style in [
        (201, 126, 23, 3),
        (263, 110, 18, 2),
        (289, 114, 21, 3),
        (306, 106, 25, 2),
        (357, 120, 15, 1),
        (382, 145, 25, 2),
        (412, 158, 20, 1),
        (458, 152, 14, 3),
        (528, 145, 21, 2),
        (568, 110, 18, 3),
        (626, 128, 31, 1),
        (663, 99, 19, 2),
        (715, 109, 29, 2),
    ]:
        tower(p, r, x, y, w, 2, style)
    for x in [335, 355]:
        top = 82 if x == 335 else 96
        tower(p, r, x, top, 17, 2, 1)
        p.box(x + 1, top - 3, 15, 4, "4a325d")
        p.box(x + 3, top - 5, 11, 2, "5e487b")
        p.box(x + 4, top - 8, 2, 9, "694875")
        p.box(x + 12, top - 6, 1, 8, "694875")
        p.box(x + 2, top - 3, 1, 52, "a96a9a")
        p.box(x + 13, top - 3, 1, 52, "f9908f")
        p.box(x + 6, top, 2, 52, "493568")
        p.box(x + 1, top, 15, 1, "fba580")
        p.dot(x + 4, top - 8, "fa5778")
    for j in range(76, 190):
        x = 588 + round(13 * ((j - 115) / 47) ** 2)
        end = 607 + min((j - 76) // 2, 11)
        p.box(x, j, max(1, end - x), 1, "292651" if j % 3 else "505184")
        p.dot(x, j, "afd4e8")
        p.dot(end - 1, j, "1d1d40")
        if j % 3 == 0:
            for i in range(x + 2, end - 2, 3):
                if r.random() < 0.42:
                    p.box(i, j, 2, 1, r.choice(["939dd3", "fac8a5", "a36d9a"]))
    p.shape("4d4678", 596, 83, 608, 57, 607, 84)
    p.line("ffd6ad", 592, 90, 608, 57, 608, 79)
    p.line("7e7aba", 598, 79, 605, 66, 604, 77)
    p.box(609, 84, 2, 60, "1a1c42")
    p.box(607, 79, 1, 48, "5da2bd")
    p.dot(608, 56, "ff5268")
    p.box(617, 92, 1, 57, "db5c8b")
    tower(p, r, 610, 127, 27, 3, 1)
    monas(p)
    for x in [312, 368, 416, 494, 522, 662]:
        p.light(x, 176, 58, 26, "ff8596", 0.32)
    for x in range(0, W, 24):
        tower(p, r, x, r.randint(170, 184), r.randint(24, 41), 3, r.choice([0, 1, 2]))
    for x in range(0, W, 43):
        p.box(x, 181, 1, 24, "493362")
        p.box(x - 2, 181, 6, 1, "63365b")
        p.light(x, 181, 12, 12, "ffac59", 0.75)
        p.box(x - 1, 181, 4, 1, "fff5ba")
    p.box(0, 194, W, 2, "1b1c3b")
    p.box(0, 195, W, 1, "b16176")
    p.box(0, 197, W, 3, "191939")
    p.box(0, 200, W, 1, "986686")
    for x in range(4, W, 14):
        p.box(x, 199, 2, 10, "292247")
        p.box(x, 199, 1, 10, "8d5d7c")
    p.wash(0, 207, W, 17, "161638", "090e1d")
    p.box(0, 212, W, 1, "e7887e")
    p.box(0, 214, W, 1, "44304d")
    for x in range(0, W, 18):
        p.line("3b324c", x, 216, x - 3, 223, width=4)
    wires(p)
    return p


def monas(p):
    p.light(493, 99, 23, 27, "fa815f", 0.54)
    p.shape("f47744", 489, 97, 490, 91, 492, 93, 495, 85, 495, 91, 497, 90, 496, 97, 493, 99)
    p.line("ffe594", 493, 97, 492, 95, 494, 91, 494, 95, 495, 94)
    p.dot(493, 94, "fff8ac")
    p.box(491, 98, 5, 3, "7b425d")
    p.box(485, 100, 17, 2, "fff6ce")
    p.box(486, 102, 15, 2, "df8592")
    p.box(488, 104, 11, 2, "875675")
    p.shape("ffe7bb", 491, 106, 495, 106, 497, 147, 489, 147)
    p.shape("ec8f8f", 493, 106, 495, 106, 497, 147, 493, 147)
    p.line("fffbd5", 491, 107, 490, 145)
    p.shape("f29392", 473, 144, 513, 144, 500, 152, 500, 157, 486, 157, 486, 152)
    p.line("ffe1af", 473, 144, 513, 144, width=2)
    p.box(478, 156, 31, 8, "945274")
    p.box(476, 156, 35, 2, "ffc49d")
    for i in range(480, 509, 4):
        p.box(i, 158, 1, 5, "ffaf91")
    p.box(471, 164, 45, 2, "f98d8b")
    p.box(469, 166, 49, 2, "864766")
    p.light(493, 146, 39, 23, "ffb867", 0.43)


def wires(p):
    for start, end, dip, color in [(100, 102, 10, "25213e"), (111, 110, 3, "1a2038")]:
        for x in range(W):
            t = (x - 279) / 370
            y = round(start + (end - start) * t + 4 * t * (1 - t) * dip)
            p.dot(x, y, color)
    for x in [277, 645]:
        p.box(x, 69, 8, 144, "201d3c")
        p.box(x + 2, 69, 2, 144, "594172")
        p.box(x + 7, 69, 1, 144, "9c5980")
        for y in range(72, 162, 9):
            p.line("111731", x, y, x + 7, y + 8)
            p.box(x - 1, y, 10, 1, "151839")
        p.box(x - 4, 76, 17, 3, "201932")
        p.box(x - 15, 99, 40, 3, "151834")
        p.line("151834", x + 4, 82, x + 23, 99, width=2)
        p.line("151834", x - 11, 100, x, 111)
        for dx in (-10, 15):
            for y in range(102, 112, 3):
                p.box(x + dx, y, 4, 2, "201936")
            p.box(x + dx + 2, 102, 1, 12, "201936")
    p.line("232044", 279, 76, 309, 87, 353, 99, 414, 110)
    p.line("232044", 645, 77, 616, 87, 574, 98, 535, 109)
    for x in [323, 367, 414, 467, 535, 585, 620]:
        t = (x - 279) / 370
        p.box(x, round(100 + 2 * t + 40 * t * (1 - t)), 1, round(12 - 28 * t * (1 - t)), "352646")

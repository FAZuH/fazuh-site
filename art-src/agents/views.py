"""Draws the art for the views that open from the workshop's computer, gauge and scope.

Packs everything into one sheet and writes the cell positions to public/agent-sprites.js.
"""

import json
import sys
from math import atan2, cos, hypot, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter

HERE = Path(__file__).resolve()
sys.path.append(str(HERE.parents[1] / "projects"))

import workshop as shop
from hypr_type import TYPE, cut
from workshop import (
    OUT,
    arch,
    box,
    copper,
    cream,
    dot,
    glow,
    gold,
    ink,
    line,
    mint,
    mix,
    paint,
    path,
    rivet,
    shadow,
)

rng = Random(7)
glass, sand = "#5c98a0", "#efae67"
glyphs = cut(TYPE, 9)


def rgb(color):
    return ImageColor.getrgb(color)[:3]


def blend(a, b, amount):
    return mix(rgb(a), rgb(b), max(0, min(1, amount)))


def stamp(rows, colors):
    rows = rows.strip("\n").split("\n")
    image = Image.new("RGBA", (max(map(len, rows)), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in colors:
                image.putpixel((x, y), (*rgb(colors[c]), 255))
    return image


def write(text, x, y, color):
    for i, c in enumerate(text):
        for v, row in enumerate(glyphs.get(c, [])):
            for u, bit in enumerate(row):
                if bit == "#":
                    shop.d.point((x + i * 6 + u, y + v), color)


def typeface():
    image = Image.new("RGBA", (96, 60))
    paint(image)
    for code in range(33, 127):
        cell = code - 32
        write(chr(code), cell % 16 * 6, cell // 16 * 10, "#ffffff")
    return image


ICONS = r"""
...#####....|........##..|...######...|..#####.....|.##.........|...######...|...#####....|............|............|.....##.....
.###...###..|.......##...|....#..#....|.#.....#....|#..#........|..#......#..|..##...##...|.........##.|.##......##.|....####....
.#.#####.#..|......##..#.|....#..#....|#..##...#...|#..#........|.#..#..#..#.|..#.....#...|........###.|.###....###.|...######...
.#.......#..|......######.|....#..#....|#.#.....#...|.##.........|.#..#..#..#.|..#.....#...|.......###..|..###..###..|...######...
.#.#.###.#..|.....#####...|...#....#...|#.......#...|.##.........|.#..####..#.|.#########..|......###...|...######...|...######...
.#.......#..|....###......|...#....#...|#.......#...|.###.....##.|.#...##...#.|.#########..|.##..###....|....####....|..########..
.#.#.###.#..|...###.......|..########..|.#.....#....|.##.##..#..#|..#..##..#..|.####.####..|.######.....|....####....|..########..
.#.......#..|..###........|..#.####.#..|..#####.#...|.##..####..#|...######...|.####.####..|..####......|...######...|..########..
.#.#.###.#..|.###.........|.#.######.#.|.......###..|.##....#.##.|...######...|.#########..|...##.......|..###..###..|.##########.
.#.......#..|###..........|.##########.|........###.|#..#........|...######...|.#########..|............|.###....###.|.##########.
.#########..|.#...........|..########..|.........##.|#..#........|....####....|............|............|.##......##.|.....##.....
............|............|............|............|.##.........|............|............|............|............|............
"""
ICON_NAMES = [
    "plan",
    "build",
    "test",
    "review",
    "merge",
    "learn",
    "lock",
    "check",
    "cross",
    "bell",
]

BADGE = """
.IIIIIIIIIII.
ICCCCCCCCCCCI
IGGGGGGKKKGGI
IGGGGGGGKKGGI
IGGGGGGKGKGGI
IGGGGGKGGGGGI
IGGGGKGGGGGGI
IGGKGKGGGGGGI
IGGKKGGGGGGGI
IGGKKKGGGGGGI
IGGGGGGGGGGGI
IRRRRRRRRRRRI
.IIIIIIIIIII.
"""


def icons():
    image = Image.new("RGBA", (12 * len(ICON_NAMES), 12))
    for y, row in enumerate(ICONS.strip("\n").split("\n")):
        for i, cells in enumerate(row.split("|")):
            for x, c in enumerate(cells):
                if c == "#":
                    image.putpixel((i * 12 + x, y), (255, 255, 255, 255))
    return image


def computer():
    box(18, 96, 48, 45, 255, radius=5)
    box(18, 97, 53, 48, 255, radius=5)
    box(18, 143, 51, 7, 255, radius=1)


def gauge():
    dot(293, 102, 36, 255)
    box(274, 111, 45, 43, 255, radius=6)


def scope():
    arch(490, 102, 25, 47, 255)
    arch(493, 103, 25, 46, 255)


def outline(shape):
    """The object's silhouette as a one-pixel ring and a halo, both six pixels wider than the object."""
    mask = Image.new("L", (540, 220))
    paint(mask)
    shape()
    x, y, right, bottom = mask.getbbox()
    area = (x - 6, y - 6, right + 6, bottom + 6)
    grown = [mask.filter(ImageFilter.MaxFilter(1 + 2 * n)) for n in range(1, 6)]
    ring, halo = [Image.new("RGBA", mask.size) for _ in range(2)]
    for j in range(area[1], area[3]):
        for i in range(area[0], area[2]):
            if mask.getpixel((i, j)):
                continue
            near = next((n for n, g in enumerate(grown) if g.getpixel((i, j))), None)
            if near == 0:
                ring.putpixel((i, j), (255, 244, 187, 255))
            elif near:
                halo.putpixel((i, j), (*rgb(gold), [0, 150, 92, 52, 24][near]))
    return ring.crop(area), halo.crop(area)


ROLES = {
    "planner": ("#ffce71", "#ed7844", "#a23d43", mint),
    "builder": ("#b9bcff", "#6f70de", "#3d3a86", "#a5dcff"),
    "mason": ("#cdf08c", "#6cae4c", "#2f6148", "#e0ff9e"),
    "reviewer": ("#89f4d4", "#36afa9", "#346085", "#ffda74"),
    "scout": ("#ffe7a0", "#dc9b45", "#875434", "#fff4bb"),
    "hunter": ("#ffa086", "#eb4761", "#8a304d", "#ffb999"),
    "prover": ("#ffffff", "#c5d8f7", "#4a6fb8", "#a5dcff"),
    "critic": ("#e6b8ff", "#9d5fd6", "#55307f", "#ffc9ef"),
}


def mini(role, frame):
    """A 28 by 32 robot with its feet on the bottom row. Frames: stand, two steps, arms up."""
    image = Image.new("RGBA", (28, 32))
    paint(image)
    light, mid, dark, eye = ROLES[role]
    y = [0, -1, -1, -2][frame]
    for x, raised in [(7, frame == 1), (14, frame == 2)]:
        box(x, 28 - 2 * raised, 6, 4, "#8b6a70", ink, 1)
    if frame == 3:
        for a, b in [((8, 21), (3, 14)), ((18, 21), (23, 14))]:
            line([a, b], ink, 4)
            line([a, b], "#d3816a", 2)
    box(6, 20 + y, 14, 10, dark, ink, 3)
    box(8, 21 + y, 10, 7, mid, radius=2)
    box(8, 22 + y, 2, 4, light)
    box(12, 23 + y, 4, 2, cream)
    for x, up in [(3, (3, 13)), (22, (23, 13))]:
        dot(*(up if frame == 3 else (x, 24 + y)), 2, "#fff2ce", ink)
    box(2, 7 + y, 22, 15, "#894652", ink, 6)
    box(3, 8 + y, 20, 12, "#ffe5ae", radius=5)
    box(6, 8 + y, 13, 1, "#fff9de")
    for x in [0, 23]:
        box(x, 12 + y, 4, 7, mid, ink, 1)
        box(x + 1, 13 + y, 1, 3, light)
    box(5, 11 + y, 16, 9, "#1c1d38", ink, 3)
    for x in [9, 15]:
        if frame == 3:
            line([(x - 1, 16 + y), (x, 14 + y), (x + 1, 14 + y), (x + 2, 16 + y)], eye)
        else:
            box(x, 13 + y, 2, 5, eye)
            box(x, 13 + y, 1, 2, "#fffada")
    crown(role, y, light, mid, dark)
    return image


def crown(role, y, light, mid, dark):
    if role == "planner":
        shop.d.arc((2, 3 + y, 23, 20 + y), 195, 345, ink, 3)
        shop.d.arc((2, 4 + y, 23, 20 + y), 200, 340, mid, 1)
        line([(2, 18 + y), (5, 21 + y), (9, 21 + y)], ink, 2)
        box(8, 20 + y, 3, 2, light)
    elif role in ("builder", "mason"):
        shop.d.chord((3, 1 + y, 22, 17 + y), 180, 360, gold, ink)
        box(11, 1 + y, 4, 8, "#ffd68c", ink)
        box(1, 8 + y, 24, 3, "#e88f45", ink, 1)
        box(3, 8 + y, 16, 1, cream)
    elif role == "reviewer":
        for x in [9, 16]:
            dot(x, 6 + y, 4, light, ink)
            dot(x, 6 + y, 2, "#1c6a76")
            shop.d.point((x - 1, 5 + y), "#d4fff4")
    elif role == "scout":
        shop.d.chord((6, -3 + y, 20, 9 + y), 0, 180, light, ink)
        box(7, 3 + y, 13, 1, "#fff9de")
        line([(13, 3 + y), (13, 1 + y)], ink)
        box(12, y, 3, 2, mint)
    elif role == "hunter":
        shop.d.chord((4, 1 + y, 22, 17 + y), 180, 360, sand, ink)
        box(5, 7 + y, 16, 2, "#8a304d")
        path([(0, 11 + y), (4, 8 + y), (21, 8 + y), (25, 11 + y)], sand, ink)
        box(4, 9 + y, 14, 1, "#ffe0a0")
        path([(13, 3 + y), (15, 5 + y), (13, 7 + y), (11, 5 + y)], "#34d399")
        line([(24, 27 + y), (25, 8 + y)], "#b0573f", 2)
        dot(24, 5 + y, 3, (255, 242, 206, 150), gold)
    elif role == "prover":
        box(4, 11 + y, 18, 4, (165, 220, 255, 110), glass)
        path([(20, 27 + y), (23, 21 + y), (26, 27 + y)], "#34d399", ink)
        box(22, 18 + y, 3, 4, "#d4ffff", ink)
    elif role == "critic":
        box(7, 1 + y, 12, 8, "#2c2140", ink, 1)
        box(8, 2 + y, 2, 5, "#6a4f8f")
        box(7, 6 + y, 12, 2, mid)
        box(3, 8 + y, 20, 2, "#2c2140", ink, 1)
        shop.d.arc((12, 11 + y, 20, 19 + y), 0, 360, gold)
        line([(20, 17 + y), (22, 23 + y)], gold)


def wall():
    image = Image.new("RGB", (210, 112), "#1d1229")
    paint(image)
    for j in range(0, 112, 7):
        for i in range(0, 210, 15):
            x = i + (7 if j % 2 else 0)
            c = rng.choice(["#38213a", "#331e39", "#3c2439", "#311b34", "#40283d"])
            for u in [x, x - 210]:
                box(u, j, 14, 6, c)
                box(u, j, 14, 1, blend(c, "#8d4352", 0.2))
            box(x + rng.randrange(5), j + 3, rng.randrange(2, 6), 1, "#2a182f")
    return image


def bench():
    image = Image.new("RGB", (112, 64), ink)
    paint(image)
    box(0, 0, 112, 9, "#7a3447")
    box(0, 0, 112, 1, "#ffb573")
    box(0, 1, 112, 2, "#c25a50")
    box(0, 8, 112, 1, "#4a2138")
    box(0, 9, 112, 3, "#381d36")
    for i in range(0, 112, 28):
        box(i, 12, 27, 21, "#6b2e44", ink)
        box(i + 1, 13, 25, 1, "#af5150")
        for j in [16, 23]:
            box(i + 7, j, 13, 4, "#38213a", ink, 1)
            box(i + 8, j + 1, 10, 1, "#d3795b")
    box(0, 34, 112, 2, "#cd715a")
    box(0, 36, 112, 28, "#251a33")
    for i in range(0, 112, 16):
        dot(i + 8, 45, 5, "#48395c", ink)
        dot(i + 8, 45, 2, "#ae675e")
    return image


def board(w, h):
    image = Image.new("RGB", (w, h), shadow)
    paint(image)
    box(0, 0, w, h, "#5a2a3e", ink)
    box(1, 1, w - 2, 5, "#a3504f")
    box(1, 1, w - 2, 1, "#ffb573")
    box(1, 1, 5, h - 2, "#8d4352")
    box(1, 1, 1, h - 2, "#e08a62")
    box(6, 6, w - 12, h - 14, ink)
    for j in range(7, h - 9):
        box(7, j, w - 14, 1, blend("#1d4247", "#142a37", j / h))
    for _ in range(w * h // 260):
        x, y, n = (
            rng.randrange(9, w - 34),
            rng.randrange(9, h - 14),
            rng.randrange(6, 26),
        )
        for i in range(n):
            u, v = x + i, y - i // 5
            if v > 7:
                image.putpixel(
                    (u, v), mix(image.getpixel((u, v)), (188, 226, 214), 0.05)
                )
    for x in [w // 5, w // 2, w - w // 5]:
        glow(x, 6, w // 4, h * 2 // 3, "#4a4a30", 0.55)
    box(5, h - 9, w - 10, 7, copper, ink)
    box(6, h - 8, w - 12, 1, "#ffb573")
    box(6, h - 4, w - 12, 2, "#5a2a3e")
    for i, c in enumerate(["#fff4e2", "#ffcf87", "#9ff0d6", "#ff9db0"]):
        box(w // 2 - 34 + i * 13, h - 10, 9, 2, c)
        box(w // 2 - 34 + i * 13, h - 10, 1, 2, "#ffffff")
    box(w // 2 + 24, h - 13, 18, 5, "#3f3565", ink)
    box(w // 2 + 25, h - 12, 16, 1, "#8b7ec4")
    for x in [3, w - 4]:
        for y in [3, h - 4]:
            rivet(x, y)
    return image


def lamp():
    image = Image.new("RGBA", (34, 20))
    paint(image)
    line([(17, 0), (17, 7)], ink, 3)
    line([(17, 0), (17, 6)], "#cf806d")
    path([(2, 15), (9, 6), (25, 6), (32, 15)], "#bc3a38", ink)
    path([(6, 13), (11, 7), (16, 7), (13, 13)], "#ff7950")
    path([(24, 8), (30, 14), (25, 14)], "#742343")
    box(2, 14, 31, 3, "#de4940", ink)
    box(7, 17, 21, 2, cream)
    return image


def hall():
    image = Image.new("RGB", (96, 84), "#0e0d24")
    paint(image)
    for i, j in [(0, 0), (48, 42), (48, -42), (48, 0 + 126)]:
        box(i, j, 47, 41, "#1b1940")
        box(i, j, 47, 1, "#2d2a60")
        box(i, j, 1, 41, "#262352")
    for i, j in [(48, 0), (0, 42)]:
        box(i, j, 47, 41, "#181638")
        box(i, j, 47, 1, "#292658")
        box(i, j, 1, 41, "#232049")
    for i in range(0, 96, 48):
        for j in range(0, 84, 42):
            for u, v in [(4, 4), (42, 4), (4, 36), (42, 36)]:
                box(i + u, j + v, 2, 2, "#0a091c")
                shop.d.point((i + u, j + v), "#4a4590")
            for k in range(3):
                x, y = i + rng.randrange(8, 30), j + rng.randrange(8, 32)
                box(x, y, rng.randrange(4, 12), 1, rng.choice(["#211e4c", "#15132f"]))
    return image


def gears():
    """Eight frames of one turn between two holes, so the wheel loops."""
    r, teeth, frames = 40, 12, 8
    size = 2 * r + 2
    sheet = Image.new("RGBA", (size * frames, size))
    for f in range(frames):
        turn = f / frames * 2 * pi / 6
        cell = Image.new("RGBA", (size, size))
        for y in range(size):
            for x in range(size):
                u, v = x - r - 0.5, y - r - 0.5
                d, a = hypot(u, v), atan2(v, u) - turn
                rim = r if cos(teeth * a) > -0.1 else r - 6
                hole = (
                    d > 14
                    and hypot(
                        d - 23, d * ((a * 6 / (2 * pi) + 0.5) % 1 - 0.5) * 2 * pi / 6
                    )
                    < 6.5
                )
                if d > rim or d < 5 or hole:
                    continue
                lit = (-u - v) / (d + 1)
                c = blend("#2a2658", "#3d387c", 0.5 + lit / 2)
                if d > rim - 2:
                    c = blend("#322d66", "#5a54a8", 0.5 + lit / 2)
                if abs(d - 32) < 1 or abs(d - 13) < 1:
                    c = rgb("#1d1a42")
                cell.putpixel((x, y), (*c, 255))
        sheet.paste(cell, (f * size, 0))
    return sheet


def tank(w, h):
    image = Image.new("RGBA", (w, h))
    paint(image)
    for x, flip in [(3, False), (w - 12, True)]:
        box(x, 14, 9, h - 28, ink)
        box(x + 1, 14, 7, h - 28, "#24506a")
        box(x + 2, 14, 2, h - 28, "#8fe0da" if not flip else glass)
        box(x + 6, 14, 1, h - 28, "#173a52")
    veil = Image.new("RGBA", (w, h))
    paint(veil)
    box(17, 18, 5, h - 36, (212, 255, 255, 34))
    box(24, 18, 2, h - 36, (212, 255, 255, 22))
    box(w - 20, 18, 3, h - 36, (212, 255, 255, 16))
    image.alpha_composite(veil)
    paint(image)
    for y in [0, h - 17]:
        box(0, y, w, 17, copper, ink, 4)
        box(2, y + 1, w - 4, 3, "#f0855f", radius=1)
        box(3, y + 1, w - 6, 1, "#ffcf87")
        box(2, y + 11, w - 4, 4, "#5e2844")
        for x in range(9, w - 4, 18):
            rivet(x, y + 7)
    return image


def dome(w, h, base):
    """A glass bell on a brass foot. The brain and its graph go behind it."""
    r = w // 2 - 1
    image = Image.new("RGBA", (w, h))
    mask = Image.new("L", (w, h))
    paint(mask)
    top = h - base
    dot(r, r + 1, r, 255)
    box(0, r + 1, 2 * r + 1, max(1, top - r), 255)
    box(0, top + 2, w, base, 0)
    inner = [mask]
    for _ in range(3):
        inner.append(inner[-1].filter(ImageFilter.MinFilter(3)))
    for y in range(h):
        for x in range(w):
            if not mask.getpixel((x, y)):
                continue
            if x == 0 or y == 0 or not inner[1].getpixel((x, y)):
                c = (*rgb(ink), 255)
            elif not inner[2].getpixel((x, y)):
                c = (*blend("#9ff0ea", "#2e7484", (x + y) / (w + h) * 1.5), 255)
            elif not inner[3].getpixel((x, y)):
                c = (*rgb("#3b8f9a"), 120)
            else:
                c = (120, 220, 230, 14)
            image.putpixel((x, y), c)
    shine = Image.new("RGBA", (w, h))
    paint(shine)
    for k, alpha in [(7, 60), (8, 100), (9, 100), (13, 45)]:
        shop.d.arc((k, k, 2 * r - k, 2 * r - k), 196, 238, (225, 255, 255, alpha), 1)
    shop.d.arc((8, 8, 2 * r - 8, 2 * r - 8), 246, 254, (225, 255, 255, 90), 2)
    shop.d.arc((9, 9, 2 * r - 9, 2 * r - 9), 10, 40, (160, 240, 240, 40), 2)
    image.alpha_composite(shine)
    paint(image)
    box(2, top - 1, w - 4, 7, copper, ink, 2)
    box(4, top, w - 8, 1, "#ffcf87")
    box(8, top + 5, w - 16, base - 9, "#6b2f44", ink, 2)
    box(10, top + 6, w - 20, 2, "#a3504f")
    box(0, h - 6, w, 6, copper, ink, 2)
    box(2, h - 5, w - 4, 1, "#ffb573")
    middle = top + 5 + (base - 11) // 2
    box(w // 2 - 24, middle - 5, 48, 13, "#2a1532", gold, 2)
    write("memory", w // 2 - 17, middle - 2, cream)
    for x in [*range(18, w // 2 - 30, 12), *range(w - 19, w // 2 + 30, -12)]:
        rivet(x, middle + 1)
    return image


def folds(w, h):
    """Winding ridges, grown from noise by blurring and sharpening it over and over."""
    image = Image.new("L", (w, h))
    image.putdata([rng.randrange(256) for _ in range(w * h)])
    for _ in range(30):
        near, far = [image.filter(ImageFilter.GaussianBlur(n)) for n in (1.9, 3.8)]
        image = ImageChops.subtract(near, far, scale=0.12, offset=158)
    return image.load()


def brain(w, h):
    image = Image.new("RGBA", (w, h))
    ridges = folds(w, h)

    def part(x, y):
        u, v = (x + 0.5) / w, (y + 0.5) / h
        a, b = (u - 0.47) / 0.455, (v - 0.43) / 0.41
        turn = atan2(b, a)
        edge = 1 + 0.022 * sin(9 * turn + 0.6) + 0.016 * sin(15 * turn + 2)
        if hypot(a, b) < edge and v < 0.7 + 0.03 * sin(u * 16):
            return "cortex"
        if hypot((u - 0.4) / 0.25, (v - 0.7) / 0.15) < 1:
            return "cortex"
        if hypot((u - 0.75) / 0.175, (v - 0.78) / 0.15) < 1:
            return "small"
        if 0.72 < v and abs(u - 0.6 - (v - 0.72) * 0.16) < 0.055 - (v - 0.72) * 0.06:
            return "stem"
        return None

    def fold(x, y):
        return ridges[max(0, x), max(0, y)] < 100

    parts = {(x, y): part(x, y) for y in range(-1, h + 1) for x in range(-1, w + 1)}
    for y in range(h):
        for x in range(w):
            kind = parts[x, y]
            if not kind:
                continue
            light = 0.95 - y / h * 0.8 - abs(x / w - 0.4) * 0.55
            c = blend("#2a1f55", "#7a4f9c", light)
            if kind == "small":
                c = blend("#2a1f55", "#6a4590", light + 0.3)
                if y % 4 == 0:
                    c = rgb("#1c1540")
            elif kind == "stem":
                c = blend("#241b4a", "#5c3d80", light + 0.2)
            elif fold(x, y):
                c = blend("#1a1339", "#33235c", light)
            elif fold(x, y - 1) or fold(x - 1, y):
                c = blend("#3d2c70", "#a06cba", light)
            rim = [parts[x - 1, y], parts[x, y - 1], parts[x + 1, y], parts[x, y + 1]]
            if not all(rim):
                c = blend(
                    "#4a3a86",
                    "#8fe6dc",
                    1.15 - y / h * 1.1 if not (rim[0] and rim[1]) else 0.1,
                )
            elif any(other != kind for other in rim):
                c = rgb("#1a1339")
            image.putpixel((x, y), (*c, 255))
    return image


def dial():
    scene = Image.new("RGB", (shop.W, shop.H), "#2a1c37")
    paint(scene)
    shop.dial(293, 102)
    cell = scene.crop((256, 65, 331, 140)).convert("RGBA")
    mask = Image.new("L", cell.size)
    ImageDraw.Draw(mask).ellipse((1, 1, 73, 73), 255)
    cell.putalpha(mask)
    return cell


def ticket():
    return stamp(
        """
.IIIIIII...
IPPPPPPII..
IPRRRPPPII.
IPPPPPPPPI.
IPDDDDDDPI.
IPPPPPPPPI.
IPDDDDPPPI.
IPPPPPRRPI.
IPDDPPRRPI.
ISSSSSSSSI.
.IIIIIIII..
""",
        {"I": ink, "P": "#fff0b9", "R": "#e9383d", "D": "#c65a42", "S": "#efb673"},
    )


def bug(frame):
    """A 24 by 20 beetle that faces up. Frames: two steps, a jump, asleep."""
    image = Image.new("RGBA", (24, 20))
    paint(image)
    for i, y in enumerate([9, 12, 15]):
        kick = [(i % 2) * 3, (i + 1) % 2 * 3, 4, 0][frame]
        for hip, knee, foot in [(8, 4, 2), (15, 19, 21)]:
            line([(hip, y), (knee, y + 1 - kick // 2), (foot, y + 3 - kick)], ink, 2)
            shop.d.point((knee, y + 1 - kick // 2), "#8c3a5c")
    for base, tip in [(10, 6), (13, 17)]:
        line([(base, 4), (tip, 0 if frame < 3 else 3)], ink)
        shop.d.point((tip, 0 if frame < 3 else 3), "#ffb3a8")
    shop.d.ellipse((7, 2, 16, 10), "#43203f", ink)
    shop.d.ellipse((5, 6, 18, 19), "#e23a56", ink)
    shop.d.arc((6, 7, 17, 18), 150, 280, "#ff8f98")
    shop.d.arc((6, 7, 17, 18), 10, 100, "#9c1f42")
    line([(11, 7), (11, 18)], "#7a1838", 2)
    for x, y in [(8, 11), (14, 11), (9, 15), (14, 15)]:
        box(x, y, 2, 2, "#5a1230")
    for x in [8, 13]:
        if frame == 3:
            box(x, 5, 3, 1, "#c9a24a")
        else:
            box(x, 4, 3, 3, "#ffe680")
            shop.d.point((x + (2 if x < 11 else 0), 4), "#43203f")
            shop.d.point((x + 1, 5), ink)
    return image


def jar():
    """A 26 by 25 bell jar that stands on its bottom row."""
    image = Image.new("RGBA", (26, 25))
    paint(image)
    arch(12, 13, 11, 9, "#c9fbf2")
    arch(12, 13, 10, 9, (165, 240, 235, 46))
    shop.d.arc((4, 4, 21, 21), 185, 250, (255, 255, 255, 210))
    line([(20, 10), (20, 17)], (255, 255, 255, 110))
    box(0, 21, 26, 4, copper, ink, 1)
    box(2, 22, 21, 1, gold)
    dot(12, 1, 1, gold, ink)
    return image


PLANE = """
III..................
IPPIII...............
.IPPPPIII............
.IPPPPPPPIII.........
..IPPPPPPPPPIII......
..IWPPPPPPPPPPPIII...
...IWWWWWWWWWWWWPPII.
...ISSSSSSSSSSPPPPPPI
..ISSSSSSSSPPPIIIIII.
..ISDDDSSPPIII.......
.IDDIIDDIII..........
.IDI..IDI............
.II....I.............
"""


def strip(frames):
    sheet = Image.new("RGBA", (frames[0].width * len(frames), frames[0].height))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * frame.width, 0))
    return sheet


def pack(cells, width=664):
    """Shelves, tallest first. Returns the sheet and {name: [x, y, frame width, height]}."""
    x = y = shelf = 0
    spots = {}
    for name, (image, frames) in sorted(
        cells.items(), key=lambda c: (-c[1][0].height, c[0])
    ):
        if x + image.width > width:
            x, y, shelf = 0, y + shelf, 0
        spots[name] = [x, y, image.width // frames, image.height]
        x += image.width
        shelf = max(shelf, image.height)
    sheet = Image.new("RGBA", (width, y + shelf))
    for name, (image, _) in cells.items():
        sheet.paste(image, spots[name][:2])
    return sheet, spots


def cells():
    art = {
        "type": (typeface(), 1),
        "icon": (icons(), len(ICON_NAMES)),
        "badge": (
            stamp(
                BADGE, {"I": ink, "C": cream, "G": gold, "K": "#3b1830", "R": "#bb6447"}
            ),
            1,
        ),
        "ticket": (ticket(), 1),
        "bug": (strip([bug(f) for f in range(4)]), 4),
        "jar": (jar(), 1),
        "plane": (
            stamp(
                PLANE,
                {
                    "I": ink,
                    "P": "#fffaf0",
                    "W": "#e8d9c8",
                    "S": "#d8b9a4",
                    "D": "#a87a72",
                },
            ),
            1,
        ),
        "wall": (wall(), 1),
        "bench": (bench(), 1),
        "lamp": (lamp(), 1),
        "boardWide": (board(520, 176), 1),
        "boardTall": (board(186, 186), 1),
        "hall": (hall(), 1),
        "gear": (gears(), 8),
        "tankWide": (tank(164, 238), 1),
        "tankTall": (tank(108, 126), 1),
        "domeWide": (dome(262, 244, 40), 1),
        "domeTall": (dome(186, 138, 26), 1),
        "brainWide": (brain(216, 168), 1),
        "brainTall": (brain(150, 104), 1),
        "dial": (dial(), 1),
    }
    for name, shape in [("Computer", computer), ("Gauge", gauge), ("Scope", scope)]:
        ring, halo = outline(shape)
        art[f"ring{name}"] = (ring, 1)
        art[f"halo{name}"] = (halo, 1)
    for i, name in [(3, "builder"), (4, "mason")]:
        art[name] = (strip([shop.helper(i, f) for f in range(6)]), 6)
    for role in ROLES:
        art[f"{role}Mini"] = (strip([mini(role, f) for f in range(4)]), 4)
    return art


if __name__ == "__main__":
    sheet, spots = pack(cells())
    sheet.save(OUT / "views.webp", lossless=True)
    rows = "".join(f"  {name}: {json.dumps(spots[name])},\n" for name in sorted(spots))
    (OUT.parents[1] / "agent-sprites.js").write_text(
        f"// Written by art-src/agents/views.py.\nexport const sprites = {{\n{rows}}};\n"
        f"export const icons = {json.dumps(ICON_NAMES)};\n"
    )

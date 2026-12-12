from functools import lru_cache
from math import hypot
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2] / "public/art/projects"
W, H = 280, 204
INK = "140f2a"
PAPER = "fff2cb"
image = Image.new("RGB", (W, H))
draw = ImageDraw.Draw(image)
rng = Random(215)


@lru_cache(None)
def rgb(c):
    return bytes.fromhex(c) if isinstance(c, str) else c


def mix(a, b, amount):
    return tuple(round(u + (v - u) * amount) for u, v in zip(rgb(a), rgb(b)))


def box(x, y, w, h, c):
    draw.rectangle((x, y, x + w - 1, y + h - 1), tuple(rgb(c)))


def point(x, y, c):
    draw.point((x, y), tuple(rgb(c)))


def path(c, width, *coords):
    draw.line(coords, tuple(rgb(c)), width, "curve")


def poly(c, *coords):
    draw.polygon(coords, tuple(rgb(c)))


def oval(x, y, rx, ry, c):
    draw.ellipse((x - rx, y - ry, x + rx, y + ry), tuple(rgb(c)))


def rim(x, y, w, h, radius, c):
    draw.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius, tuple(rgb(c)))


def wash(x, y, w, h, a, b):
    for i in range(h):
        box(x, y + i, w, 1, mix(a, b, i / max(1, h - 1)))


def tint(c, strength, *coords):
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).polygon(coords, round(strength * 255))
    image.paste(tuple(rgb(c)), (0, 0, W, H), mask)


def light(x, y, rx, ry, c, strength):
    for i in range(max(0, x - rx), min(W, x + rx + 1)):
        for j in range(max(0, y - ry), min(H, y + ry + 1)):
            d = hypot((i - x) / rx, (j - y) / ry)
            if d < 1:
                p = image.getpixel((i, j))
                point(i, j, mix(p, c, strength * (1 - d) ** 2))


def save(name):
    ROOT.mkdir(parents=True, exist_ok=True)
    image.save(ROOT / f"{name}.webp", lossless=True, method=6)


def windows(left, right, horizon, heights, palette, lights):
    x = left
    while x < right:
        y = horizon - rng.randint(*heights)
        w = rng.randrange(5, 14)
        c = rng.choice(palette)
        box(x, y, w, horizon - y, c)
        box(x + 1, y - 2, w // 2, 2, c)
        if rng.random() < 0.3:
            box(x + 2, y - 7, 1, 7, c)
            point(x + 2, y - 8, lights[0])
        for j in range(y + 1, horizon - 1, 3):
            for i in range(x + 1, x + w - 1, 3):
                if rng.random() < 0.42:
                    box(i, j, rng.randint(1, 2), 1, rng.choice(lights))
        x += w + rng.randint(0, 2)


def desk(y, hues):
    wash(0, y, W, H - y, hues[0], hues[1])
    for _ in range(760):
        i, j = rng.randrange(W), rng.randrange(y, H)
        w = rng.choice([2, 3, 4, 7, 11, 18, 36, 51])
        c = mix(image.getpixel((i, j)), rng.choice(hues), rng.uniform(0.06, 0.22))
        box(i, j, w, 1, c)
        if w > 25:
            box(i + w, j - 1, 4, 1, c)
    for j in (y + 9, y + 28, y + 58, y + 103):
        box(0, j, W, 2, hues[3])
        box(0, j + 2, W, 1, hues[2])
        for _ in range(8):
            box(rng.randrange(W), j + rng.choice([-1, 3]), rng.randrange(2, 12), 1, hues[3])


def tabby(x, y, eyes_open=True):
    def shape(c, *coords):
        poly(c, *(n + (x if i % 2 == 0 else y) for i, n in enumerate(coords)))

    def stroke(c, *coords):
        path(c, 1, *(n + (x if i % 2 == 0 else y) for i, n in enumerate(coords)))

    amber, warm, red, dark = "ffae56", "ffda83", "df673b", "8e3941"
    peach, milk = "ffb17d", "fff3ca"
    oval(x, y + 1, 25, 20, INK)
    shape(INK, -24, 0, -24, -23, -22, -25, -18, -25, -8, -17, 8, -17, 19, -26, 23, -25, 24, -23, 24, 2)
    oval(x, y + 1, 24, 19, dark)
    shape(dark, -23, 1, -23, -23, -19, -24, -7, -14, 8, -14, 20, -25, 23, -23, 23, 3)
    oval(x - 1, y, 23, 18, red)
    shape(red, -22, -2, -22, -23, -20, -23, -8, -12, 6, -14, 20, -24, 22, -23, 21, -2)
    oval(x - 2, y - 2, 21, 16, amber)
    shape(amber, -23, -4, -22, -23, -20, -23, -6, -13, 9, -13, 19, -23, 21, -23, 20, -1)
    shape(dark, -20, -9, -20, -19, -13, -13)
    shape(dark, 13, -12, 19, -19, 19, -7)
    shape("fd8881", -19, -9, -19, -16, -14, -12)
    shape("fd8881", 14, -11, 18, -16, 18, -7)
    shape(warm, -22, -5, -22, -22, -20, -23, -11, -15, -18, -18, -21, -20)
    stroke(PAPER, -23, -6, -23, -22, -21, -24, -18, -23, -11, -17)
    stroke(warm, 10, -16, 19, -24, 21, -24, 22, -22)
    oval(x - 3, y - 7, 16, 9, "ffbd60")
    for i, length in [(-9, 5), (-4, 8), (2, 5)]:
        shape(red, i, -16, i + 4, -16, i + 2, -16 + length, i, -14 + length)
        stroke(dark, i, -17, i + 3, -17)
    stroke(warm, -14, -14, -9, -17, -5, -18, 3, -18, 8, -17)
    for j in (-3, 3):
        shape(red, -23, j, -17, j + 1, -23, j + 3)
        shape(dark, 22, j - 1, 16, j + 2, 22, j + 3)
    oval(x - 3, y + 11, 14, 8, peach)
    oval(x - 4, y + 11, 13, 6, milk)
    oval(x - 8, y + 8, 6, 4, milk)
    oval(x, y + 8, 6, 4, milk)
    for i in (-13, 6):
        box(x + i - 3, y + 7, 6, 2, "f3845b")
        if eyes_open:
            rim(x + i - 2, y, 5, 6, 1, INK)
            box(x + i - 2, y, 2, 2, PAPER)
            point(x + i + 1, y + 4, "a05569")
        else:
            stroke(INK, i - 3, 2, i - 2, 3, i + 1, 3, i + 3, 1)
            box(x + i - 2, y + 4, 4, 1, INK)
    shape(dark, -6, 6, -2, 6, -4, 8)
    stroke(INK, -8, 9, -7, 10, -6, 10, -4, 8, -2, 10, -1, 10, 0, 9)
    for a, b in ((5, 3), (8, 10)):
        stroke(peach, 12, a, 26, b)
        stroke(milk, -18, a, -28, b)


def paw(x, y):
    for i, j, w, h, c in [
        (0, 0, 10, 7, INK),
        (0, -1, 9, 6, "d77152"),
        (-1, -2, 8, 5, "ffbd80"),
        (-2, -1, 7, 4, "fff3c2"),
    ]:
        oval(x + i, y + j, w, h, c)
    for i in (-5, 0):
        path("cb6850", 1, x + i, y + 3, x + i, y, x + i + 1, y - 1)

import itertools
import random
from functools import cache
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw

OUT = Path(__file__).resolve().parents[2] / "public/art/hero"
OUT.mkdir(exist_ok=True, parents=True)

WIDTH, HEIGHT = 1024, 360
CENTER, SUN = 720, 145
LEFT, RIGHT = -CENTER, WIDTH - CENTER
HEADS = 18 + 9 * 76
TABBY = ("120e22", "35132d", "842b39", "c44a38", "ee7937", "ffb946", "ffefaf")
pick = random.choice
rand = random.randint
chance = random.random


@cache
def rgb(color):
    if isinstance(color, tuple):
        return color
    pair = color.split("/")
    return ImageColor.getrgb("#" + pair[-1 if night else 0])


def mix(a, b, amount):
    f = min(1, max(0, amount))
    return tuple(round(x + (y - x) * f) for x, y in zip(rgb(a), rgb(b)))


def stops(palette, y):
    for (top, a), (base, b) in itertools.pairwise(palette):
        if y <= base:
            return mix(a, b, (y - top) / (base - top))
    return rgb(palette[-1][1])


def rect(x, y, w, h, color):
    if w > 0 and h > 0:
        x, y = round(x) + CENTER, round(y)
        draw.rectangle((x, y, x + w - 1, y + h - 1), fill=rgb(color))


def line(x, y, u, v, color, width=1):
    draw.line((x + CENTER, y, u + CENTER, v), fill=rgb(color), width=width)


def path(points, color):
    draw.polygon([(x + CENTER, y) for x, y in points], fill=rgb(color))


def oval(x, y, w, h, color):
    draw.ellipse((x + CENTER - w, y - h, x + CENTER + w, y + h), fill=rgb(color))


def dot(x, y, color):
    draw.point((round(x) + CENTER, round(y)), fill=rgb(color))


def wire(x, y, u, v, sag, color, width=1):
    for i in range(x, u + 1):
        t = (i - x) / (u - x)
        rect(i, y + t * (v - y + 4 * sag * (1 - t)), 1, width, color)


def shine(x, y, size, color, amount, aspect=1):
    pixels = layer.load()
    for dx in range(-size, size + 1):
        for dy in range(-int(size * aspect), int(size * aspect) + 1):
            u, v = CENTER + x + dx, y + dy
            d = hypot(dx, dy / aspect) / size
            if d < 1 and 0 <= u < WIDTH and 0 <= v < HEIGHT:
                pixel = pixels[u, v]
                if pixel[3]:
                    pixels[u, v] = mix(pixel[:3], color, amount * (1 - d) ** 2)


def star(x, y, color, edge, size):
    rect(x - size, y, 2 * size + 1, 1, edge)
    rect(x, y - size - 1, 1, 2 * size + 3, edge)
    dot(x, y, color)


def firmament():
    random.seed(73)
    gradient = [
        (-1, "10132b/080c21"),
        (36, "212057/0d1033"),
        (71, "583f94/18195d"),
        (97, "a157ac/243580"),
        (123, "eb678a/374791"),
        (149, "ff866f/6350a1"),
        (178, "ffb663/8d619e"),
        (207, "ffe89a/d27699"),
        (254, "f75756/712c77"),
    ]
    colors = [stops(gradient, y) for y in range(255)]
    px = layer.load()
    for x in range(LEFT, RIGHT):
        darken = min(112, round(x**2 * 0.00094))
        for y in range(254):
            color = colors[max(0, y - darken)]
            distance = hypot(x, y - SUN)
            if distance < 146:
                color = mix(color, "ff9659/3385e5", (1 - distance / 146) ** 1.4)
                color = mix(
                    color,
                    "ffeb69/77ebff",
                    0.84 * (1 - min(1, max(0, distance - 32) / 59)) ** 2,
                )
            px[x + CENTER, y] = color

    for _ in range(1950):
        x, y = rand(LEFT, RIGHT), rand(3, 178 if night else 110)
        if x == RIGHT or hypot(x, y - SUN) < 50 or chance() < y * 0.004:
            continue
        light = chance() ** 4
        edge = mix(
            px[x + CENTER, y][:3],
            pick(["dbe7ff", "ffd4b1", "fa74b9"]),
            0.06 + 0.7 * light,
        )
        if light > 0.95 and chance() < 0.36:
            star(x, y, "fff5dd", edge, 1)
        else:
            dot(x, y, edge)

    for x, y in [
        (-203, 39),
        (-127, 61),
        (-42, 51),
        (43, 72),
        (173, 48),
        (-315, 56),
        (-432, 96),
    ]:
        star(x, y, "fffdec", "d184ae/88aaff", 1)

    radius = 33 if night else 41
    disc = [
        (102, "ffffea/f6ffff"),
        (126, "fffac8/d3ffff"),
        (153, "ffe482/95dcff"),
        (187, "ffad43/7c8eff"),
    ]
    for y in range(-radius, radius + 1):
        side = max(5, round(sqrt(radius**2 - y**2)))
        rect(-side, SUN + y, 2 * side + 1, 1, stops(disc, SUN + y))
    if night:
        for x, y, size in [
            (-21, 1, 8),
            (-17, -6, 4),
            (3, 17, 5),
            (14, -14, 3),
            (19, 13, 6),
            (9, 9, 3),
            (-14, -16, 5),
            (-5, -21, 3),
        ]:
            fill = mix(stops(disc, SUN + y), "8184ef", 0.24)
            oval(x, SUN + y, size, size - 1, fill)
            oval(x - 2, SUN + y - 3, size - 2, size - 2, fill)
        for _ in range(75):
            x, y = rand(-30, 30), rand(-30, 30)
            if hypot(x, y) < 29:
                rect(
                    x, SUN + y, rand(1, 2), 1, mix(stops(disc, SUN + y), "7582de", 0.32)
                )


def billow(base, tops, palette, lean):
    a, b, c, d, rim = palette
    bulbs = []
    for x, height, radius in tops:
        bulbs.append((x, height, radius))
        for _ in range(7):
            t = random.uniform(-1, 1)
            bulbs.append(
                (
                    x + round(t * radius),
                    round(height - abs(t) ** 2 * radius * 0.66) + rand(-4, 4),
                    rand(3, max(4, radius // 2)),
                )
            )
    start = min(x - r for x, _, r in bulbs)
    end = max(x + r for x, _, r in bulbs)
    heights = []
    for x in range(start, end + 1):
        h = max(
            [0]
            + [
                top - r + sqrt(r * r - (x - cx) ** 2)
                for cx, top, r in bulbs
                if abs(x - cx) <= r
            ]
        )
        heights.append(max(0, round(h + sin(x * 0.22) + sin(x * 0.58) * 0.5)))
    for i, h in enumerate(heights):
        x = i + start
        warmth = max(0, 1 - abs(x) / 165)
        if not h:
            continue
        angle = (heights[max(i - 6, 0)] - heights[min(i + 6, len(heights) - 1)]) * lean
        line_color = mix(c, rim, (max(0, angle) / 16 + 0.28) * warmth)
        for rise in range(h):
            depth = h - rise
            rolling = (
                sin(x * 0.12 + rise * 0.13)
                + sin(x * 0.29 - rise * 0.21) * 0.6
                + sin(x * 0.73) * 0.3
            )
            shade = (depth - (angle * 0.34 + rolling * 3)) / (h + 9)
            color = a if shade < 0.26 else b if shade < 0.58 else c
            if depth == 1 or depth < max(2, angle * 0.19) or h < 6:
                color = line_color
            if rise < 2 + rolling:
                color = rim if rise == 0 else d
            elif rise < 6 + rolling * 2:
                color = d if chance() > 0.12 else c
            if depth > 4 and shade < 0.62 and rise > 4 and rolling > 1.2:
                color = b
            dot(x, base - rise, mix(color, rim, warmth**2 * 0.48))
    for _ in range((end - start) * 2 // 3):
        x = rand(start, end)
        y = base + round(random.gauss(0, 5))
        if y > base + 2 and chance() < 0.64:
            continue
        rect(
            x - 4,
            y,
            rand(1, 17),
            1,
            pick([b, c, c, d]) if y < base else pick([d, rim, d]),
        )
    for _ in range((end - start) // 8):
        x = rand(start, end)
        height = heights[x - start]
        if height < 19:
            continue
        y = base - rand(10, height - 7)
        for i in range(rand(3, 6)):
            rect(x - rand(1, 8), y - i, rand(2, 13), 1, pick([a, b, b]))


def clouds():
    random.seed(212)
    high = (
        "282459/141440",
        "43326c/201956",
        "644283/292461",
        "9d4f93/313778",
        "ee698c/584a9b",
    )
    mid = (
        "53337c/241e53",
        "773f84/272769",
        "a65093/343779",
        "f87389/575198",
        "ffbb77/9283e7",
    )
    low = (
        "a34375/382c6b",
        "cc5180/4b3279",
        "f56779/614389",
        "ff896d/8264ab",
        "ffcc74/af97f6",
    )
    billow(
        97,
        [
            (-382, 81, 52),
            (-343, 72, 47),
            (-301, 53, 37),
            (-248, 27, 38),
            (-206, 23, 18),
            (-189, 14, 17),
            (-160, 3, 11),
        ],
        high,
        1,
    )
    billow(
        89,
        [
            (79, 3, 12),
            (99, 13, 17),
            (118, 27, 20),
            (160, 49, 43),
            (209, 64, 33),
            (256, 70, 45),
            (307, 90, 55),
        ],
        high,
        -1,
    )
    billow(
        129,
        [
            (-320, 85, 54),
            (-268, 51, 44),
            (-224, 54, 27),
            (-190, 43, 31),
            (-161, 62, 32),
            (-129, 42, 28),
            (-111, 27, 15),
            (-93, 25, 15),
            (-78, 14, 10),
            (-62, 9, 10),
            (-49, 1, 6),
        ],
        mid,
        1,
    )
    billow(
        116,
        [
            (58, 4, 8),
            (75, 10, 14),
            (94, 17, 13),
            (118, 29, 20),
            (139, 27, 16),
            (163, 41, 26),
            (193, 55, 38),
            (236, 74, 40),
            (292, 96, 47),
        ],
        mid,
        -1,
    )
    billow(
        157,
        [
            (-207, 44, 22),
            (-176, 45, 26),
            (-140, 28, 24),
            (-120, 36, 17),
            (-101, 19, 15),
            (-79, 13, 17),
            (-59, 8, 10),
            (-44, 6, 10),
            (-32, 2, 10),
        ],
        low,
        1,
    )
    billow(
        144,
        [
            (38, 1, 8),
            (49, 6, 10),
            (66, 11, 12),
            (87, 26, 15),
            (109, 27, 19),
            (142, 37, 24),
            (173, 28, 21),
            (201, 47, 22),
        ],
        low,
        -1,
    )
    for x, y, size, color in [
        (-132, 80, 50, "915197/323d82"),
        (-101, 94, 32, "c9609b/51509a"),
        (32, 94, 46, "e9729a/7973b0"),
        (26, 118, 67, "ff8a84/6262af"),
        (-94, 128, 67, "ffa579/6565bb"),
        (-65, 134, 29, "ff9684/4d56a9"),
        (18, 144, 72, "ffa56b/7374c3"),
        (-70, 155, 56, "ff9364/7568bc"),
        (-80, 168, 108, "ffb366/6361b6"),
        (1, 163, 53, "ffb866/8777bc"),
        (-58, 179, 67, "ffc66c/7864ad"),
        (28, 174, 63, "ff9968/805eaf"),
    ]:
        for _ in range(11):
            dx = rand(0, size)
            rect(x + dx, y + rand(-3, 2), rand(1, max(3, size - dx)), 1, color)
        rect(x, y, size, 1, color)


LIGHTS = [
    "ffbf65/fff3bc",
    "ff8755/ffb25e",
    "df6481/ff8988",
    "fe9d68/ffbb6a",
    "9aa1df/89ecff",
]
DEPTH = [
    ("91406a/36295f", "bb526e/54356c", "e57068/885094", "ff9870/ff7198"),
    ("5e3164/201e55", "773665/332d70", "b35574/5d4596", "ff885d/ae68bb"),
    ("372452/131641", "542a61/212059", "7e3c6e/3f3677", "fc6f76/966fb7"),
    ("251c41/111231", "392052/1a1b44", "553064/302556", "af426b/67478d"),
    ("171530/0d0e26", "20183d/141333", "392052/261c4b", "712c58/4e2f7a"),
]


def tower(x, y, w, depth, style=0, top=True):
    a, b, c, d = DEPTH[depth]
    sunny = x < 0
    face = rand(w // 5, w // 2)
    edge = x + (w - face if sunny else 0)
    side = x + (w - 1 if sunny else 0)
    height = 244 - y
    rect(x, y, w, height, a)
    rect(edge, y, face, height, b)
    rect(side, y, 1, height, c)
    rect(x, y, w, 1, c)
    if top:
        rx = x + rand(1, w // 2)
        rect(rx, y - 3, w // 3, 3, a)
        rect(rx, y - 3, w // 3, 1, b)
        if chance() < 0.5:
            h = rand(5, 14)
            rect(rx + 1, y - h, 1, h, a)
            rect(rx, y - h // 2, 3, h // 2, b)
            dot(rx + 1, y - h, "ff6d49/ff494d")
    if style == 2:
        for i in range(x + 2, x + w, 3):
            color = c if edge <= i < edge + face else b
            rect(i, y + 1, 1, height, color)
            if chance() < 0.24:
                rect(i, y + 1, 1, rand(8, 27), d)
    elif style == 3:
        for i in range(1, face):
            r = rand(2, 14)
            rect(edge + i, y + 1, 1, height, mix(b, d, r * 0.047))
        rect(side, y, 1, height * 3 // 4, d)
    step = 3 if depth <= 1 or style == 1 else pick([3, 4, 5])
    for j in range(y + 2, 242, step):
        if style == 1:
            rect(x + 1, j, w - 2, 1, b)
            rect(edge, j, face, 1, c)
            if chance() < 0.23:
                width = rand(2, w - 2)
                rect(x + rand(1, w - width), j, width, 1, pick([d, c] + LIGHTS))
        else:
            if style == 3:
                rect(x, j, w, 1, a)
            if style == 2 and chance() < 0.6:
                continue
            for dx in range(1, w - 1, 3):
                probability = chance()
                color = c if probability > 0.54 else b
                if probability < 0.1:
                    color = pick(LIGHTS)
                elif night and probability < 0.21:
                    color = LIGHTS[(j + dx) % len(LIGHTS)]
                elif probability < 0.37:
                    color = d
                if 0.38 < probability < 0.78:
                    continue
                rect(
                    x + dx, j + (style == 3), pick([1, 2, 2]), rand(1, step - 2), color
                )
            if chance() < 0.17:
                rect(x, j + step - 2, w, 1, pick([a, c]))
    rect(x, y, w, 1, d if style == 1 else c)
    rect(side, y, 1, height // 3, d)


def mast(x, y, height, width, color, light):
    for side in (-width, width):
        line(x, y, x + side, y + height, color)
    rect(x, y - 9, 1, height + 10, color)
    rect(x - 1, y - 4, 3, 7, color)
    for level in range(1, 8):
        w, v = round(width * level / 8), round(y + height * level / 8)
        rect(x - w - 1, v, 2 * w + 3, 1, color)
        line(x - w, v, x + w, v + height // 8, color)
        line(x + w, v, x - w, v + height // 8, color)
    rect(x - 3, y + 10, 2, 7, color)
    rect(x + 2, y + 10, 2, 7, color)
    rect(x - 3, y + 14, 1, 3, light)
    dot(x, y - 10, "ff413f")


def horizon():
    random.seed(4028)
    for base, color in [(195, "fb8256/805585"), (204, "de5c60/5f407d")]:
        jitter = 0
        for x in range(LEFT, RIGHT):
            jitter = 0.9 * jitter + rand(-1, 1)
            y = base + round(6 * sin(x * 0.053 + 1.5) + 2 * sin(x * 0.16) + jitter)
            rect(x, y, 1, 244 - y, color)
    x = LEFT
    while x < RIGHT:
        w = rand(2, 6)
        h = rand(7, 22)
        y = 217 - h + max(0, 10 - abs(x) // 4)
        tint = mix("ba4564/402861", "ffa658/b36396", max(0, 1 - abs(x) / 99))
        rect(x, y, w, h + 30, tint)
        rect(x + 1, y - 2, w // 2, 2, tint)
        if chance() < 0.25:
            rect(x + 1, y - 6, 1, 6, tint)
        for _ in range(5):
            dot(
                x + rand(0, w), y + rand(1, h), pick(["ff9a57/ffaa7b", "e56365/ad6991"])
            )
        x += w + rand(-1, 2)

    for depth in range(2):
        x = LEFT
        while x < RIGHT:
            w = rand(5, 12)
            y = rand(168, 207) + max(0, 26 - abs(x) // 3) + depth * 15
            tower(x, min(y, 227), w, depth, rand(0, 2))
            x += w + rand(-2, 2)
    for x, y, w, style in [
        (-169, 142, 21, 1),
        (-150, 165, 14, 3),
        (-139, 152, 16, 2),
        (-87, 172, 16, 1),
        (-64, 166, 13, 3),
        (-52, 182, 12, 1),
        (23, 188, 14, 0),
        (39, 173, 18, 3),
        (60, 150, 16, 1),
        (89, 156, 21, 2),
        (112, 148, 13, 1),
        (143, 142, 17, 1),
        (168, 119, 19, 0),
    ]:
        tower(x, y, w, 1, style)
    shine(0, 198, 105, "ff9845/c156ba", 0.89, 0.7)


def monas(x):
    a, b, c = "772f4b/493262", "ac4150/92508f", "ff9951/f1945d"
    rect(x - 2, 163, 5, 51, a)
    rect(x + 1, 163, 2, 51, b)
    for side in (-1, 1):
        t = side * 2 + x
        line(t, 179, t + side, 197, a)
        line(t, 196, t + 2 * side, 213, a, 2)
    rect(x + 2, 169, 1, 18, c)
    line(x + 2, 186, x + 4, 211, c)
    for y, w in [(163, 8), (164, 8), (165, 6), (166, 5), (167, 4), (168, 3)]:
        rect(x - w, y, 2 * w + 1, 1, b if y == 163 else a)
    rect(x - 6, 162, 13, 1, b)
    rect(x - 5, 160, 11, 2, a)
    rect(x - 4, 159, 9, 1, b)
    path(
        [
            (x - 3, 158),
            (x - 3, 155),
            (x - 2, 156),
            (x, 151),
            (x + 1, 149),
            (x + 1, 154),
            (x + 2, 153),
            (x + 3, 156),
            (x + 2, 158),
        ],
        "da5c23/ffc252",
    )
    rect(x - 1, 155, 1, 3, "ef8423/fff3a7")
    for j in range(6):
        w = 15 - j
        rect(x - w, 211 + j, 2 * w + 1, 1, a if j else c)
    rect(x - 11, 217, 23, 6, a)
    rect(x - 7, 217, 15, 1, b)
    for dx in range(-8, 10, 3):
        rect(x + dx, 219, 2, 2, c)
    if night:
        shine(x, 155, 11, "ffbf47", 0.4)


def wisma(x):
    a, b, c, d = DEPTH[2]
    tower(x, 138, 22, 2, 1, False)
    path(
        [
            (x, 139),
            (x + 3, 130),
            (x + 7, 123),
            (x + 18, 109),
            (x + 18, 120),
            (x + 21, 138),
        ],
        a,
    )
    for dx in range(3, 19, 3):
        top = 135 - round(dx * 1.3)
        rect(x + dx, top, 1, 138 - top, c)
    line(x + 18, 110, x + 21, 140, d)
    line(x + 3, 130, x + 17, 109, b)
    rect(x + 17, 100, 1, 14, a)
    rect(x + 12, 120, 1, 71, c)
    rect(x + 17, 116, 1, 86, d)
    dot(x + 17, 99, "ff633a")


def crown(x):
    a, b, c, d = DEPTH[2]
    tower(x, 123, 25, 2, 2, False)
    rect(x + 1, 119, 23, 4, a)
    rect(x + 4, 115, 15, 4, a)
    rect(x + 7, 110, 10, 7, b)
    rect(x + 3, 115, 1, 4, d)
    rect(x + 12, 100, 1, 15, a)
    rect(x + 4, 110, 1, 6, c)
    rect(x + 1, 119, 23, 1, "ff8464/f7ac78")
    rect(x, 121, 18, 1, d)
    rect(x + 6, 123, 1, 81, d)
    rect(x + 8, 123, 2, 82, c)
    rect(x + 18, 122, 1, 68, c)
    dot(x + 12, 99, "ff533e")
    for y in (125, 146, 167):
        rect(x, y, 25, 1, c)
    shine(x + 5, 125, 24, "ff735b/ff26e3", 0.33)


def skyline():
    horizon()
    random.seed(472)
    monas(-30)
    wisma(-111)
    crown(73)
    mast(-71, 145, 83, 6, "502451/201842", "bf4871/a94ba5")
    mast(45, 151, 70, 5, "49214a/1c1646", "e54c66/c448af")
    for x, y, w, style in [
        (-214, 141, 32, 0),
        (-196, 139, 18, 1),
        (-178, 171, 25, 3),
        (-155, 161, 27, 0),
        (-120, 161, 16, 2),
        (-98, 177, 15, 3),
        (-81, 190, 12, 2),
        (-61, 197, 11, 0),
        (-54, 187, 14, 1),
        (-21, 207, 10, 1),
        (14, 206, 11, 0),
        (29, 181, 13, 2),
        (53, 159, 14, 1),
        (64, 191, 15, 3),
        (91, 145, 18, 3),
        (131, 159, 24, 1),
        (152, 139, 20, 3),
        (185, 121, 28, 1),
        (225, 153, 18, 3),
    ]:
        tower(x, y, w, 2, style)
    for x, y, w, style in [
        (-171, 125, 20, 2),
        (-158, 183, 22, 1),
        (-143, 167, 21, 3),
        (-126, 188, 25, 0),
        (-94, 199, 19, 1),
        (-64, 212, 13, 0),
        (40, 205, 18, 1),
        (59, 201, 17, 0),
        (76, 173, 22, 3),
        (105, 141, 27, 1),
        (139, 156, 15, 0),
        (172, 111, 30, 2),
    ]:
        tower(x, y, w, 3, style)
    for x in [-167, -162, -157]:
        rect(x, 123, 1, 44, "fe7472/ea55af")
    rect(104, 140, 28, 2, "d44c86/fa408d")
    rect(105, 139, 25, 1, "ffb28d/ffe9a9")
    shine(117, 140, 26, "ff1f84", 0.6)
    shine(-157, 125, 18, "eb3671", 0.5)
    for x in range(LEFT, RIGHT):
        height = rand(1, 5) + round(1.5 * sin(x * 0.29))
        rect(x, 224 - height, 1, 14, "40204a/161640")
        rect(x, 224 - height, 1, 2, "6a2651/2e1c4b")
        rect(x, 234, 1, 10, "321e47/181739")
        if chance() < 0.3:
            dot(x, 224 - height + rand(0, 5), pick(LIGHTS))
    for x in range(LEFT, RIGHT, 12):
        rect(x, 219, 1, 9, "401c3c/171632")
        rect(x, 219, 2, 1, "ffe785")
        shine(x, 219, 5, "ffa542", 0.7)
    shine(0, 224, 91, "f97637/7843b7", 0.55, 0.4)


def water():
    random.seed(903)
    px = layer.load()
    for y in range(244, 348):
        depth = y - 244
        for x in range(LEFT, RIGHT):
            if x == LEFT or chance() < 0.3:
                dx = round(random.gauss(0, 2 + depth * 0.12))
                dy = round(random.gauss(0, 2 + depth * 0.3))
                tint = random.uniform(0.1, 0.93)
            source = px[
                max(0, min(WIDTH - 1, x + CENTER + dx)),
                min(239, max(0, 222 - depth + dy)),
            ]
            color = source[:3] if source[3] else rgb("cf4b80/29407a")
            fade = mix("732b5e/2c2258", "191633/111634", depth / 66)
            px[x + CENTER, y] = mix(fade, color, tint * 0.7)
    shine(0, 245, 50, "ff7a46/5179dc", 0.68, 1.7)
    for _ in range(2900):
        x = rand(-260, 250)
        y = rand(244, 319)
        rect(
            x,
            y,
            rand(1, 7),
            1,
            pick(
                [
                    "321c47/1a1644",
                    "2a1945/291c49",
                    "5b2956/202457",
                    "67305f/223366",
                    "351940/171934",
                ]
            ),
        )
    for x, palette in [
        (
            0,
            [
                "ffdc78/a7efff",
                "ffb554/73baf5",
                "ff7550/7571e4",
                "ff9557/8586ff",
                "f85f54/787eff",
            ],
        ),
        (-43, ["ed5081/df5eac", "cc3562/ad48bd"]),
        (-86, ["e76188/8a8efb", "8d4176/6187f6"]),
        (49, ["f57159/ef5674", "ed4982/d54183"]),
    ]:
        for _ in range(210 if not x else 38):
            y = rand(244, 325 if not x else 286)
            w = rand(1, 12 if not x else 5)
            dx = int(random.gauss(0, (9 if not x else 2) + (y - 244) * 0.13))
            hue = pick(palette)
            color = mix(hue, "251536/171833", (y - 242) / 115 + abs(dx) * 0.012)
            rect(x + dx - w // 2, y, w, 1, color)


def bay():
    skyline()
    water()


def bridge():
    random.seed(444)
    a, b, c = "211836/10102b", "3d2042/21193a", "803054/37245c"
    rect(LEFT, 232, WIDTH, 13, a)
    rect(LEFT, 232, WIDTH, 1, "ff975e/d66bad")
    rect(LEFT, 234, WIDTH, 1, c)
    rect(LEFT, 241, WIDTH, 1, b)
    for x in range(-378, RIGHT, 68):
        path(
            [
                (x - 11, 244),
                (x + 11, 244),
                (x + 5, 249),
                (x + 5, 253),
                (x - 5, 253),
                (x - 5, 249),
            ],
            a,
        )
        rect(x - 7, 252, 15, 2, b)
        rect(x + 3, 248, 2, 5, b)
        rect(x - 7, 254, 17, 1, a)
        for i in range(11):
            rect(x + rand(-10, 6), 255 + i, rand(2, 8), 1, pick([a, b]))
        rect(x, 211, 1, 23, a)
        rect(x - 1, 211, 3, 1, c)
        wire(x, 213, x + 68, 213, 2, b)
        for i in range(0, 68, 4):
            rect(x + i, 235, 1, 7, b)
            if i % 8 == 0:
                line(x + i, 236, x + i + 4, 240, c)
                line(x + i + 4, 240, x + i + 8, 236, c)
        for i in range(0, 68, 17):
            rect(x + i, 235, 2, 1, "ffcd67")
            shine(x + i, 235, 6, "ff6938", 0.65)


def metro():
    random.seed(35)
    a, b = "351534/24142e", "884157/533163"
    for i in range(4):
        x = LEFT + 50 * i
        rect(x, 8, 50, 5, a)
        rect(x, 3, 49, 10, a)
        rect(x + 1, 3, 47, 9, "ff8c5a/c36470")
        rect(x + 1, 3, 47, 2, "ffc683/d59d93")
        rect(x + 1, 4, 47, 1, "c9484c/b23858")
        rect(x + 1, 5, 47, 5, b)
        rect(x + 1, 10, 47, 1, "ec4141")
        rect(x + 4, 13, 6, 1, a)
        rect(x + 36, 13, 6, 1, a)
        rect(x + 6, 2, 11, 1, b)
        rect(x + 21, 2, 15, 1, b)
        rect(x + 5, 1, 9, 1, a)
        for dx in range(2, 47, 4):
            rect(x + dx, 6, 3, 3, pick(["fff8a8", "ffdf73", "ffbf5d"]))
            if chance() < 0.55:
                rect(x + dx, 8, rand(1, 2), 1, b)
        for dx in (7, 23, 39):
            rect(x + dx, 5, 4, 7, a)
            rect(x + dx + 1, 6, 2, 3, "fff1a1")
    rect(LEFT + 194, 4, 5, 6, a)
    rect(LEFT + 196, 5, 3, 3, "7b659a")
    rect(LEFT + 197, 10, 3, 2, "ffffc7")
    rect(LEFT + 1, 10, 2, 2, "ff4133")


def rail(x, y, width):
    rect(x, y, width, 2, "201636")
    rect(x, y + 4, width, 1, "121127")
    for i in range(x, x + width, 8):
        rect(i, y, 1, 14, "171024")


def fan(x, y, base, face, shade):
    rect(x, y, 22, 13, base)
    rect(x, y, 22, 1, shade)
    rect(x + 1, y + 2, 10, 10, face)
    oval(x + 6, y + 7, 4, 4, base)
    oval(x + 6, y + 7, 1, 1, face)
    for i in range(4):
        rect(x + 13, y + 3 + i * 2, 7, 1, face)


def palm(x, y, h, shade, light):
    line(x + 6, y + h, x + 1, y + h // 3, shade, 3)
    line(x + 1, y + h // 3, x, y, shade, 2)
    for dx, dy, sag in [
        (-27, 8, 13),
        (-21, 18, 9),
        (-14, 22, 6),
        (-5, 16, 6),
        (-18, -9, 6),
        (-7, -13, 2),
        (16, -11, 5),
        (29, 3, 10),
        (25, 13, 13),
        (16, 18, 8),
        (5, 19, 4),
    ]:
        for i in range(22):
            t = i / 22
            u, v = x + t * dx, y + t * (dy - 4 * sag * (1 - t))
            length = rand(2, 5) * (1 - t * t)
            line(u, v, u + length * (1 if dx > 0 else -1), v + length, shade)
            dot(u, v, light if chance() < 0.34 else shade)


def leaves(x, y, size, colors):
    a, b, c, bright = colors
    for i in range(23):
        angle = random.uniform(-1.55, 1.55)
        length = rand(4, size)
        dx, dy = sin(angle) * length, cos(angle) * length
        color = pick([a, a, a, b, b, c])
        tip_x, tip_y = x + dx, y - dy
        line(x, y, tip_x, tip_y, color)
        for j in range(1, 5):
            u, v = x + dx * j / 5, y - dy * j / 5
            for side in (1, -1):
                vx, vy = round(u + rand(1, 4) * side), round(v - rand(1, 5))
                line(u, v, vx, vy, color)
                rect(vx, vy, 2, 1, bright if chance() < 0.08 else color)


def coffee(x, y):
    red = "ff4584/ff448c"
    rect(x - 2, y - 2, 29, 31, "0e1026")
    rect(x, y, 25, 27, red)
    rect(x + 1, y + 1, 23, 25, "441335")
    rect(x + 5, y + 8, 13, 2, "ff9d7d")
    rect(x + 5, y + 9, 2, 4, red)
    rect(x + 7, y + 13, 9, 2, red)
    rect(x + 16, y + 9, 2, 4, red)
    rect(x + 18, y + 9, 3, 3, red)
    dot(x + 18, y + 10, "451d48")
    for j in range(3):
        rect(x + 7 + j * 4, y + 3, 1, 2, "ffbfa3")
        rect(x + 8 + j * 4, y + 5, 1, 2, "ff797b")
    letters = [
        "100110101100110010101001",
        "011010011001100110010110",
        "111010011001111010001000",
        "111001000100010001001110",
    ]
    for i, letter in enumerate(letters):
        for j, on in enumerate(letter):
            if on == "1":
                dot(x + 3 + i * 5 + j % 4, y + 18 + j // 4, "fff0bb")
    shine(x + 12, y + 13, 42, "ff0f5b", 0.43)


def riverside():
    random.seed(495)
    a, b, c = "13122b/0d0e23", "241638/161532", "693255/312354"
    for x, y, w, kind in [
        (-359, 175, 44, 2),
        (-315, 214, 27, 1),
        (-287, 162, 42, 0),
        (-251, 190, 36, 1),
        (-224, 168, 43, 2),
        (-190, 190, 31, 3),
        (-165, 224, 34, 1),
        (-135, 251, 31, 0),
        (109, 193, 35, 1),
        (144, 155, 55, 2),
        (163, 174, 52, 0),
        (213, 201, 44, 3),
    ]:
        tower(x, y, w, 4, kind)
        rect(x, 242, w, 125, a)
    mast(-179, 108, 98, 10, "14142e", "923861")
    rect(-200, 190, 21, 3, "ea3e87")
    rect(-199, 190, 17, 1, "ffa670")
    shine(-185, 191, 26, "f22078", 0.68)
    rect(-147, 210, 5, 60, a)
    rect(-150, 210, 19, 2, b)
    rect(-139, 193, 1, 22, a)
    for j in (195, 199, 202):
        rect(-146, j, 12, 1, a)
    rect(-167, 225, 24, 1, "a96bf5/b564fb")
    rect(-166, 228, 14, 1, "ffa776")
    rect(-143, 228, 14, 1, "ffa776")
    shine(-160, 222, 28, "983afa", 0.55)
    fan(-142, 239, b, a, c)
    rail(-219, 236, 86)
    palm(-99, 222, 75, "1c1534/12132d", "773255/562b69")
    palm(-70, 251, 46, "191631/11122b", "57244b/311943")
    rect(LEFT, 255, CENTER - 106, 110, a)
    for left, top, width in [
        (-360, 251, 51),
        (-304, 226, 33),
        (-270, 259, 48),
        (-226, 238, 36),
        (-190, 251, 42),
    ]:
        rect(left, top, width, 63, b)
        rect(left - 2, top - 2, width + 3, 3, c)
        rect(left, top - 2, width, 1, "e8527a/6f65ad")
        rail(left, top - 15, width)
        fan(left + 6, top - 14, b, a, c)
        for j in range(top + 6, 290, 14):
            for dx in range(3, width - 5, 7):
                rect(left + dx, j, 5, 8, a)
                if (j + dx) % 5 in (0, 1):
                    rect(left + dx, j, 5, 6, "ef7956/775bb9")
                    rect(left + dx, j + 2, 5, 1, c)
            rect(left, j + 8, width, 1, c)
    rect(-233, 244, 7, 29, "402046")
    rect(-232, 245, 5, 27, "d53867")
    for j in range(247, 272, 6):
        rect(-231, j, 3, 4, "ffa690")
    shine(-228, 258, 30, "ff1d68", 0.6)
    wire(-326, 220, -151, 247, 32, a, 2)
    wire(-314, 208, -151, 241, 37, a)
    rect(-160, 256, 64, 4, c)
    rect(-160, 256, 64, 1, "ca5364/612e68")
    rect(-170, 260, 72, 59, b)
    rect(-145, 267, 41, 25, a)
    for i in range(-141, -110, 9):
        rect(i, 269, 7, 14, pick(["ffa14e", "9f4058", "ee525f"]))
        rect(i, 269, 7, 4, "802646")
        rect(i, 276, 7, 1, c)
    rect(-147, 285, 44, 2, "ff6367")
    shine(-124, 281, 31, "f53574", 0.45)
    rect(-108, 242, 20, 2, a)
    rect(-108, 272, 20, 2, a)
    rect(-81, 277, 6, 18, b)
    rect(-80, 278, 3, 1, "ff7b67")
    rect(LEFT, 292, CENTER - 46, 68, "15112b")
    rail(-116, 280, 67)
    rect(-113, 292, 73, 3, c)
    rect(-72, 295, 24, 16, "321637")
    rect(-70, 298, 22, 2, "c83d61")
    for i in range(-82, -51, 3):
        leaves(i, 288, rand(7, 14), ("15102c", "201433", "34193f", "8d2f51"))
    for x in range(-200, -125, 5):
        leaves(x, 291, rand(10, 26), ("18132d", "121124", "211635", "723057"))
    line(-154, 224, -151, 264, a, 3)
    for y in [217, 221, 229, 231]:
        wire(-240, y - 50, -154, y, rand(7, 26), a)
        wire(-154, y, -48, 287, rand(11, 24), a)
    coffee(-104, 245)
    for x, y in [(172, 219), (157, 255), (125, 264)]:
        palm(x, y, 60, a, c)
    rect(98, 267, RIGHT - 98, 92, a)
    rail(101, 255, 51)
    rect(96, 266, 50, 3, b)
    rect(96, 266, 42, 1, "d64a5e/643c95")
    fan(145, 245, b, a, c)


def pole(x, y):
    a, b, c, d = "0f0c20/0a0c1c", "241331/14122d", "462046/271a45", "a53450/66316e"
    rect(x - 3, y, 7, 290, a)
    rect(x - 3, y, 2, 272, b)
    rect(x - 3, y + 3, 1, 178, c)
    rect(x - 4, y, 9, 2, a)
    for j, w in [(10, 16), (21, 11), (34, 19)]:
        rect(x - w, y + j, 2 * w + 1, 3, a)
        rect(x - w, y + j, w - 4, 1, c)
        for side in (-1, 1):
            line(x + side * (w - 3), y + j + 1, x + side * 3, y + j + 11, a)
            for k in [w - 1, 6]:
                u = x + side * k
                rect(u - 1, y + j - 5, 2, 5, a)
                for n in [3, 5]:
                    rect(u - 2, y + j - n, 4, 1, a)
    for j in (42, 55, 64, 69, 74, 93, 116, 119, 157):
        rect(x - 5, y + j, 11, 3, a)
        rect(x - 5, y + j, 2, 1, d)
    rect(x - 18, y + 52, 11, 21, a)
    rect(x - 18, y + 53, 2, 16, c)
    for i in [52, 57, 66, 71]:
        rect(x - 19, y + i, 13, 2, a)
        dot(x - 19, y + i, d)
    rect(x - 15, y + 48, 2, 6, a)
    rect(x - 10, y + 48, 2, 6, a)
    rect(x - 21, y + 73, 31, 2, a)
    line(x - 17, y + 73, x, y + 87, a, 2)
    rect(x + 6, y + 55, 7, 11, a)
    rect(x + 5, y + 84, 7, 15, a)
    for i in range(3):
        wire(x - 17, y + 34, x - 10 + i * 4, y + 51, 8 + i * 2, a)
        wire(x + 4, y + 15, x + 11, y + 55, 12 + i * 4, a)
        wire(x + 1, y + 84, x + 16 + i * 2, y + 31, 22 + i * 4, a)
    for sx, sy, ex, ey, sag, width in [
        (-253, -176, -15, 5, 88, 1),
        (-204, -131, -6, 5, 76, 2),
        (-179, -157, 6, 5, 83, 1),
        (-186, -127, -9, 17, 54, 1),
        (-111, -78, -16, 29, 31, 1),
        (-135, -123, -6, 28, 57, 2),
    ]:
        wire(sx, sy, x + ex, y + ey, sag, a, width)
        wire(x + ex, y + ey, RIGHT, sy + 55, sag * 0.56, a, width)


def rooftop():
    random.seed(666)
    pole(130, 42)
    a, b, c, rim = "0c0b1b/090b1b", "1e142e/111125", "4e1f3d/1d1c3d", "ff8350/a894f6"
    for j in (75, 78, 83):
        wire(132, j + 36, RIGHT + 110, j - 166, 99, a, 2 if j == 78 else 1)
    wire(-262, 211, -53, 310, 29, a, 2)
    wire(-268, 211, -53, 310, 36, a)
    rect(-57, 300, 4, 38, a)
    rect(-63, 305, 17, 2, a)
    for u in (-60, -57, -53, -50):
        rect(u, 302, 1, 5, a)
    for j in (118, 127, 132):
        wire(128, j, RIGHT, j - 11, rand(22, 43), a)
    rect(LEFT, 318, CENTER - 28, 54, a)
    rect(LEFT, 316, CENTER - 25, 4, b)
    rect(LEFT, 316, CENTER - 25, 1, c)
    rect(-54, 316, 29, 1, "ac384f/74479c")
    rect(LEFT, 336, WIDTH, 24, a)
    for x in range(-217, -53, 7):
        leaves(x, 323, rand(11, 46), (a, "101024", b, c))
    fan(-54, 303, b, a, c)
    rect(25, 306, 306, 65, a)
    rect(21, 301, 307, 6, c)
    rect(19, 302, 310, 6, b)
    rect(19, 301, 70, 1, rim)
    rect(19, 302, 45, 1, "bf4155/6257a9")
    rect(20, 303, 40, 2, "84314d/402b72")
    rect(18, 306, 141, 3, a)
    rect(24, 309, 3, 36, b)
    rect(26, 310, 1, 14, c)
    rect(25, 309, 23, 1, "572043/272153")
    for _ in range(120):
        u, v = rand(21, 145), rand(301, 305)
        color = pick([a, c, c, b]) if u > 44 else pick([b, c, rim])
        rect(u, v, rand(1, 5), 1, color)
    for i in range(27, 142, 24):
        rect(i, 308, 1, 31, "1f112d/191431")
        dot(i + 2, 313, "4d2042/241742")
        dot(i + 2, 315, "291739/18112e")
    fan(33, 320, b, a, c)
    fan(58, 320, b, a, c)
    for i in (0, 5, 7):
        wire(92 + i, 307, 143, 310, 12 + i, "070919", 2)
        rect(90 + i, 307, 3, 6, b)
    rect(124, 263, RIGHT - 124, 41, a)
    rect(123, 260, RIGHT - 123, 3, b)
    rect(123, 260, 19, 1, c)
    colors = (a, "141029/0c1124", "2b1534/181435", "682847/38205e")
    for x in range(120, 298, 6):
        leaves(x, 268, rand(14, 40), colors)
    rect(98, 286, 23, 15, b)
    rect(97, 285, 25, 4, "632345/341b52")
    rect(97, 285, 12, 1, rim)
    rect(97, 289, 3, 12, "542443/251740")
    for x in (104, 107, 110, 113):
        leaves(x, 286, rand(10, 20), (a, b, "472047/221a40", "a23a54/563273"))
    for _ in range(11):
        x = rand(94, 119)
        y = rand(267, 278)
        rect(x, y + 1, 4, 1, "c33664/8d3ca0")
        rect(x + 1, y, 2, 1, "ff8562/d67deb")
        dot(x + 1, y + 2, "ff4368/da458e")
    for x in range(126, 276, 6):
        leaves(x, 298, rand(7, 23), colors)
    for y in range(300, 361, 4):
        leaves(125, y, rand(7, 16), (a, "140f25", b, c))


def tabby(cx, cy, frame, pose=None, turn=0):
    wave = 2 * pi * frame / 12
    outline, dark, cocoa, rust, ginger, honey, cream = TABBY

    def lean(y):
        return round(turn * min(1, max(0, (-y - 5) / 15)))

    def box(x, y, w, h, color):
        for row in range(y, y + h):
            rect(cx + x + lean(row), cy + row, w, 1, color)

    def shape(points, color):
        path([(cx + x + lean(y), cy + y) for x, y in points], color)

    tail = []
    for i in range(46):
        t = i / 45
        x = 10 + 28 * sin(1.48 * t) + (5 * sin(wave + t * 3) - 2) * t**2
        y = -3 + sin(t * 12) + 17 * sin(t * 0.95 * pi) ** 2 * t**2 - 12 * t**4
        y += (8 * cos(wave) + 11) * t**3
        tail.append((round(cx + x), round(cy + y)))
    for x, y in tail:
        oval(x, y, 4, 4, outline)
    for i, (x, y) in enumerate(tail):
        shade = rust if i % 12 < 8 else cocoa
        if i > 39:
            shade = honey
        oval(x, y, 3, 3, shade)
        oval(x - 1, y - 1, 2, 2, cream if i > 39 else ginger if i % 12 < 8 else dark)

    body = [
        (-11, 0),
        (-11, -3),
        (-8, -5),
        (-8, -15),
        (-6, -25),
        (5, -27),
        (10, -19),
        (12, -14),
        (15, -11),
        (16, -6),
        (15, -2),
        (12, 0),
    ]
    shape(body, outline)
    shape(
        [
            (-7, -4),
            (-7, -15),
            (-6, -22),
            (6, -22),
            (11, -13),
            (14, -10),
            (15, -5),
            (13, -2),
            (8, -1),
            (-4, -1),
        ],
        rust,
    )
    shape(
        [(-8, -3), (-8, -15), (-6, -23), (2, -21), (0, -13), (-2, -8), (-2, -3)], honey
    )
    shape([(-7, -11), (-8, -15), (-6, -20), (-4, -17), (-3, -11), (-4, -9)], cream)
    shape(
        [
            (2, -19),
            (8, -19),
            (11, -12),
            (13, -11),
            (15, -8),
            (15, -5),
            (12, -2),
            (4, -2),
            (2, -4),
            (5, -14),
        ],
        cocoa,
    )
    shape([(5, -4), (6, -10), (9, -13), (12, -11), (13, -8), (12, -4)], rust)
    for i in range(3):
        box(6 + 2 * i, -17 + 4 * i, 5, 2, dark)
        box(5 + 2 * i, -17 + 4 * i, 1, 1, cocoa)
    box(-3, -10, 1, 8, cocoa)
    box(-5, -8, 1, 6, ginger)
    box(-8, -4, 5, 3, honey)
    box(-10, -3, 5, 2, cream)
    box(-2, -3, 5, 2, honey)
    box(2, -3, 2, 2, cocoa)
    box(4, -1, 8, 1, dark)
    box(-8, -13, 1, 9, "ffda74/a5cfff")

    fold = round(2 * sin(wave))
    tip = round(3 * cos(wave))
    shape(
        [
            (4, -22),
            (12, -24),
            (18, -22 + fold),
            (23, -23 + tip),
            (20, -20 + tip),
            (21, -19 + tip),
            (17, -18 + fold),
            (8, -20),
        ],
        outline,
    )
    shape(
        [
            (4, -22),
            (12, -23),
            (18, -21 + fold),
            (21, -22 + tip),
            (19, -20 + tip),
            (17, -19 + fold),
            (8, -21),
        ],
        "ee2446",
    )
    box(5, -23, 6, 5, "991531")
    box(6, -23, 4, 2, "ff5845")
    box(-7, -24, 14, 5, "661630")
    box(-8, -23, 15, 3, "e82347")
    box(-8, -21, 7, 1, "ff9543")
    box(-4, -20, 2, 2, outline)
    box(-4, -19, 2, 2, honey)
    box(-4, -19, 1, 1, cream)

    if pose is None:
        return

    cy += round(sin(wave)) + (1 if pose == 3 else 0)
    ear = 2 if frame == 4 else 0
    head = [
        (-12, -30),
        (-11, -33),
        (-10, -35),
        (-11, -45),
        (-10, -47),
        (-7, -46),
        (-3, -41),
        (3, -41),
        (9 + ear, -47 + ear),
        (11 + ear, -46 + ear),
        (10, -36),
        (12, -32),
        (11, -28),
        (9, -25),
        (6, -23),
        (-2, -22),
        (-8, -24),
        (-11, -27),
    ]
    shape(head, outline)
    shape(
        [
            (-11, -31),
            (-9, -35),
            (-10, -45),
            (-8, -45),
            (-3, -40),
            (4, -40),
            (10 + ear, -45 + ear),
            (9, -36),
            (11, -32),
            (10, -28),
            (6, -24),
            (-2, -23),
            (-8, -25),
            (-11, -28),
        ],
        ginger,
    )
    shape(
        [
            (-10, -29),
            (-9, -35),
            (-10, -44),
            (-3, -39),
            (2, -40),
            (4, -38),
            (1, -30),
            (-3, -24),
            (-8, -25),
        ],
        honey,
    )
    shape([(5, -38), (10, -37), (11, -32), (10, -28), (6, -24), (1, -24)], rust)
    shape([(-9, -43), (-5, -39), (-8, -36)], "ad3541")
    shape([(9 + ear, -43 + ear), (5, -38), (8, -36)], cocoa)
    box(-10, -46, 2, 1, cream)
    box(-11, -45, 1, 8, "fff7a7/d1eaff")
    box(-11, -34, 1, 4, "fff4a8/a1eaff")
    box(-3, -41, 7, 1, "ffdb89/c4e7ff")
    for i in (-3, 0, 3):
        box(i, -40, 2, 5 if not i else 3, rust if i <= 0 else cocoa)
    for i in (0, 3):
        box(7, -34 + i, 4, 2, cocoa)
    if pose < 2:
        shape(
            [
                (-12, -31),
                (-8, -31),
                (-5, -28),
                (1, -27),
                (-3, -24),
                (-7, -24),
                (-12, -27),
            ],
            cream,
        )
        box(-13, -31, 2, 2, dark)
        box(-10, -27, 1, 1, cocoa)
        box(-9, -28, 2, 1, cocoa)
        if pose == 0:
            box(-8, -35, 3, 5, outline)
            box(-7, -34, 1, 1, "ffffff")
        else:
            box(-9, -32, 4, 1, outline)
        box(-16, -29, 7, 1, "5a2735")
        box(-15, -27, 5, 1, "5a2735")
        box(-3, -29, 7, 1, cocoa)
        box(-2, -27, 5, 1, cocoa)
    else:
        shape(
            [
                (-10, -29),
                (-5, -29),
                (-1, -32),
                (1, -30),
                (4, -29),
                (9, -29),
                (6, -25),
                (1, -24),
                (-4, -24),
                (-8, -26),
            ],
            cream,
        )
        box(-2, -30, 3, 2, dark)
        box(-1, -28, 1, 1, cocoa)
        box(-3, -27, 2, 1, cocoa)
        box(0, -27, 2, 1, cocoa)
        for eye in (-6, 4):
            if pose == 2:
                box(eye - 1, -35, 3, 5, outline)
                box(eye - 1, -34, 1, 1, "ffffff")
            else:
                box(eye - 1, -33, 3, 1, outline)
                box(eye - 2, -32, 1, 1, outline)
                box(eye + 2, -32, 1, 1, outline)
                box(eye - 1, -30, 3, 1, "ff6959")
            box(eye - 9 if eye < 0 else eye + 3, -28, 6, 1, cocoa)
            box(eye - 8 if eye < 0 else eye + 4, -26, 5, 1, cocoa)


def looking(cx, cy, turn, tilt, blink):
    outline, dark, cocoa, rust, ginger, honey, cream = TABBY
    light = "fff7a7/d1eaff"
    profile = abs(turn) == 2
    side = -1 if turn < 0 else 1

    def box(x, y, w, h, color):
        rect(cx + x, cy + y, w, h, color)

    def shape(points, color):
        path([(cx + x, cy + y) for x, y in points], color)

    def cheek(points, color):
        path([(cx + x * side, cy + y) for x, y in points], color)

    for ear in (-1, 1):
        far = max(0, turn * ear)
        tip = ear * (11 - far // 2 + tilt // 2)
        top = -16 + far
        shape(
            [
                (ear * 12, -2),
                (tip + ear, top + 2),
                (tip, top),
                (tip - ear * 2, top),
                (ear, -6),
            ],
            outline,
        )
        shape(
            [(ear * 11, -3), (tip, top + 2), (tip - ear, top + 1), (2 * ear, -5)],
            honey if ear < 0 else ginger,
        )
        shape(
            [(ear * 9, -4), (tip - ear, top + 4), (ear * 4, -6)],
            "b83c48" if ear < 0 else cocoa,
        )
        if ear < 0:
            box(tip - 1, top + 2, 1, 5, light)
            box(tip, top + 1, 2, 1, cream)

    jaw = 11 - max(0, tilt - 1)
    crown = -8 + min(tilt, 0)
    shape(
        [
            (-12, -3),
            (-8, crown + 2),
            (-4, crown - 1),
            (4, crown - 1),
            (8, crown + 2),
            (12, -3),
            (13, 3),
            (9, 8),
            (4, jaw),
            (-4, jaw),
            (-10, 8),
            (-13, 3),
        ],
        outline,
    )
    shape(
        [
            (-11, -3),
            (-7, crown + 2),
            (-4, crown),
            (4, crown),
            (8, crown + 3),
            (11, -3),
            (12, 3),
            (8, 8),
            (4, jaw - 1),
            (-4, jaw - 1),
            (-9, 7),
            (-12, 3),
        ],
        ginger,
    )
    shape(
        [
            (-11, -3),
            (-6, crown + 2),
            (-4, crown),
            (3, crown),
            (5, -4),
            (0, 5),
            (-2, 8),
            (-8, 7),
            (-12, 3),
        ],
        honey,
    )
    shape([(6, -6), (11, -3), (12, 3), (8, 8), (4, jaw - 1), (1, 8), (6, 1)], rust)
    box(-11, -3, 1, 5, light)
    box(-12, 1, 1, 3, cream)
    box(-4, crown, 8, 1, "ffde83/c4e7ff")
    for i in (-1, 0, 1):
        sx = turn + 3 * i - 1
        depth = 4 + max(tilt, 0) - abs(i) * 2
        box(sx, crown + 1 + abs(i), 2, depth, rust if sx < 2 else cocoa)
    for edge in (-1, 1):
        if edge * turn > 0:
            continue
        for y in (-2, 1):
            box(8 if edge > 0 else -11, y, 4, 2, cocoa if edge > 0 else rust)

    snout = 3 + round(1.5 * tilt)
    if profile:
        cheek(
            [
                (10, snout),
                (14, snout - 1),
                (14, snout + 2),
                (11, snout + 5),
                (5, jaw),
                (4, 8),
            ],
            outline,
        )
        cheek(
            [
                (8, snout),
                (12, snout - 1),
                (13, snout + 2),
                (10, snout + 4),
                (5, jaw - 1),
                (0, jaw - 1),
                (-2, 6),
                (3, snout + 2),
            ],
            cream,
        )
        box(13 * side - 1, snout - 1, 3, 2, dark)
        box(13 * side, snout - 1, 1, 1, "ff9277")
        box(10 * side - 1, snout + 2, 2, 1, cocoa)
        box(8 * side - 1, snout + 3, 2, 1, cocoa)
        for i in range(2):
            y = cy + snout + i * 2
            line(cx + side * 3, y + 1, cx - side * (6 - i), y + 1 + i - tilt, cocoa)
            line(cx + side * 12, y + 1, cx + side * (17 - i), y + tilt // 2, "ffbd76")
    else:
        nose = abs(turn) * 5
        cheek(
            [
                (nose - 10, snout + 1),
                (nose - 4, snout),
                (nose, snout - 2),
                (nose + 3, snout),
                (10, snout + 1),
                (7, jaw - 2),
                (4, jaw - 1),
                (-4, jaw - 1),
                (-8, jaw - 3),
            ],
            cream,
        )
        nx = nose * side
        box(nx - 1, snout - 1, 3, 2, dark)
        box(nx, snout + 1, 1, 1, cocoa)
        box(nx - 2, snout + 2, 2, 1, cocoa)
        box(nx + 1, snout + 2, 2, 1, cocoa)
        for i in range(2):
            box(-16 + i, snout + i * 2, 8 + turn - i, 1, cocoa)
            box(8 + turn, snout + i * 2, 8 - turn - i, 1, cocoa)

    eyes = [6 * side] if profile else [-5 + turn * 3, 5 + turn * 3]
    for eye in eyes:
        narrow = not profile and eye * turn > 0
        y = tilt - 1
        if blink:
            box(eye - 2, y + 1, 5, 1, outline)
        else:
            pupil = eye + (side if turn and not narrow else 0)
            box(eye - 2, y - 2, 5, 5, cream)
            box(pupil - 1, y - 2, 2 if narrow else 3, 5, outline)
            box(pupil, y - 1, 1, 1, "ffffff")


def sprites():
    metro()
    for pose in range(4):
        for frame in range(12):
            tabby(LEFT + frame * 72 + 21, 72 + pose * 76, frame, pose)
    for turn in range(-2, 3):
        for frame in range(12):
            tabby(LEFT + frame * 72 + 21, 72 + (6 + turn) * 76, frame, turn=turn)
        for tilt in range(-2, 3):
            column = (tilt + 2) * 5 + turn + 2
            for blink in (False, True):
                looking(
                    LEFT + column * 40 + 20, HEADS + blink * 40 + 20, turn, tilt, blink
                )


def render(after_hours):
    global night, layer, draw
    night = after_hours
    rgb.cache_clear()
    sprite_height = HEADS + 80
    atlas = Image.new("RGBA", (WIDTH, 6 * HEIGHT + sprite_height))
    poster = Image.new("RGBA", (WIDTH, HEIGHT), "#0c0d18")
    for i, paint in enumerate(
        (firmament, clouds, bay, bridge, riverside, rooftop, sprites)
    ):
        layer = Image.new(
            "RGBA", (WIDTH, sprite_height if paint == sprites else HEIGHT)
        )
        draw = ImageDraw.Draw(layer)
        paint()
        atlas.paste(layer, (0, i * HEIGHT))
        if paint == bay:
            metro_atlas = Image.new("RGBA", poster.size)
            draw = ImageDraw.Draw(metro_atlas)
            metro()
            layer.alpha_composite(metro_atlas, (CENTER - 148, 218))
        if paint == sprites:
            poster.alpha_composite(layer.crop((0, 18, 72, 94)), (CENTER + 32, 247))
        else:
            poster.alpha_composite(layer)
    name = "night" if night else "sunset"
    atlas.save(OUT / f"{name}.webp", lossless=True)
    if not night:
        poster.convert("RGB").save(OUT / "poster.webp", lossless=True)


if __name__ == "__main__":
    render(False)
    render(True)

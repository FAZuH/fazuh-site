from math import cos, pi, sin, sqrt
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[2] / "public/art/agents"
W, H = 528, 220
ink, shadow, steel = "#100f22", "#201935", "#504264"
copper, rose, gold, cream = "#8d4352", "#e57458", "#ffb461", "#fff4bb"
mint = "#83fee0"
random = Random(163)
pick, rand = random.choice, random.randrange


def paint(image):
    global art, d
    art = image
    d = ImageDraw.Draw(image)


def box(x, y, w, h, color, border=None, radius=0):
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius, color, border)


def dot(x, y, size, color, edge=None):
    d.ellipse((x - size, y - size, x + size, y + size), color, edge)


def line(points, color, width=1):
    d.line(points, color, width, joint="curve")


def path(points, color, edge=None):
    d.polygon(points, color, edge)


def mix(a, b, amount):
    return tuple(round(a1 + (b1 - a1) * amount) for a1, b1 in zip(a, b))


def fade(x, y, w, h, a, b):
    a, b = ImageColor.getrgb(a), ImageColor.getrgb(b)
    for row in range(h):
        box(x, y + row, w, 1, mix(a, b, row / h))


def glow(x, y, a, b, tint, power=1):
    color = ImageColor.getrgb(tint)
    for j in range(max(0, y - b), min(y + b + 1, art.height)):
        for i in range(max(0, x - a), min(x + a + 1, art.width)):
            f = max(0, 1 - sqrt(((i - x) / a) ** 2 + ((j - y) / b) ** 2))
            if f:
                base = art.getpixel((i, j))
                art.putpixel(
                    (i, j),
                    tuple(
                        min(255, round(c + l * f * f * power))
                        for c, l in zip(base, color)
                    ),
                )


def cable(x, y, x2, y2, drop, c=ink, width=1):
    points = []
    for i in range(x2 - x + 1):
        t = i / (x2 - x)
        points.append((i + x, round(y + (y2 - y) * t + 4 * drop * t * (1 - t))))
    line(points, c, width)


def rivet(x, y):
    box(x - 1, y - 1, 3, 3, ink, radius=1)
    box(x - 1, y - 1, 2, 1, "#cf806d")
    box(x, y, 1, 1, copper)


def pipe(x, y, length, width=8, vertical=False, cool=False):
    colors = (
        [ink, steel, "#997a91", "#5c5374", "#40375d", "#29213f"]
        if cool
        else [ink, copper, "#f98860", "#be5652", "#853e51", "#452441"]
    )
    for offset, c in zip([0, 1, 2, 3, width // 2 + 1, width - 2], colors):
        if vertical:
            box(x + offset, y, width - offset, length, c)
        else:
            box(x, y + offset, length, width - offset, c)
    for j in range(6, length - 5, 39):
        if vertical:
            box(x - 2, y + j, width + 4, 6, shadow, ink, 1)
            box(x - 1, y + j + 1, width + 2, 1, colors[2])
            box(x + 1, y + j + 2, 3, 3, colors[4])
        else:
            box(x + j, y - 2, 6, width + 4, shadow, ink, 1)
            box(x + j + 1, y - 1, 1, width + 2, colors[2])
            box(x + j + 2, y + 1, 3, 3, colors[4])


def bricks():
    fade(0, 0, W, 150, "#231a36", "#533049")
    for j in range(0, 155, 7):
        for i in range(-14 + (7 if j % 2 else 0), W, 15):
            c = pick(["#542941", "#492544", "#492540", "#5c2f4a", "#452240"])
            box(i, j, 14, 6, c)
            box(i + rand(5), j + rand(4), rand(3, 10), 1, pick(["#602f47", c, shadow]))
    for x in [0, 103, 385, 495]:
        box(x, 0, 25, 128, "#2a1c37", ink)
        box(x + 2, 0, 3, 126, "#633145")
        box(x + 20, 0, 2, 126, copper)
        for y in range(8, 126, 24):
            rivet(x + 4, y)
            rivet(x + 21, y)


def skyline():
    sky = Image.new("RGB", (W, H))
    paint(sky)
    fade(0, 0, W, 81, "#181646", "#6656ac")
    fade(0, 81, W, 42, "#6854a1", "#fc7d8a")
    glow(267, 28, 77, 55, "#664b94")
    for i in range(100):
        x, y = rand(145, 384), rand(2, 85)
        if i % 13 == 1:
            box(x - 1, y, 3, 1, "#a696df")
            box(x, y - 1, 1, 3, "#a696df")
        box(x, y, 1, 1, pick(["#ad95e5", "#ffc09d", "#e9c2de"]))
    dot(252, 32, 15, "#ffe89e")
    dot(257, 26, 14, "#655499")
    glow(249, 39, 35, 28, "#563326")
    for x, y, w in [
        (167, 56, 43),
        (218, 64, 40),
        (275, 42, 53),
        (199, 30, 28),
        (321, 65, 50),
        (164, 77, 84),
    ]:
        for _ in range(9):
            i = rand(w)
            h = round(6 * sin(pi * i / w))
            box(
                x + i - 7,
                y - rand(h + 1),
                rand(8, 20),
                2,
                pick(["#755cba", "#835da8", "#685698"]),
            )
        box(x - 3, y + 1, w, 1, "#c780b3")
        box(x + 8, y + 4, w // 2, 1, "#ac70b0")
    for layer, tone in enumerate(["#5e437d", "#3d306c", "#25234e"]):
        x = 140
        while x < 390:
            w, h = rand(5, 16), rand(5, 37) + 14 + layer * 4
            y = rand(116, 144) - h + layer * 6
            box(x, y, w, h + 15, tone)
            box(x + 1, y - rand(1, 4), w - 4, 4, tone)
            box(x, y, 1, h, "#945898")
            if rand(3) == 1:
                box(x + w // 2, y - 9, 1, 9, tone)
                box(x + w // 2, y - 9, 1, 1, "#fd8788")
            for i in range(x + 2, x + w - 1, 3):
                for j in range(y + 2, y + h - 2, 4):
                    if rand(5) > 1:
                        box(
                            i,
                            j,
                            1,
                            2,
                            pick(["#9165a5", "#d487a8", "#ffb780", "#7164aa"]),
                        )
            x += w + rand(0, 3)
    for x, base in [(224, 64), (327, 71)]:
        path([(x - 5, 113), (x, base), (x + 5, 113)], "#2d2659")
        box(x, base - 16, 1, 22, "#352657")
        box(x - 3, base - 3, 7, 3, "#362655")
        box(x, base - 16, 1, 2, "#ff7286")
        box(x - 2, base, 5, 1, rose)
    for x in range(170, 375, 49):
        box(x, 0, 5, 127, shadow)
        box(x + 1, 0, 1, 127, "#67385c")
        box(x + 5, 0, 1, 127, "#925584")
        for y in [10, 65]:
            box(x - 1, y, 7, 6, shadow)
    box(145, 66, 240, 4, shadow)
    box(145, 65, 240, 1, "#cd7190")
    for i in [136, 392]:
        line([(264, 67), (i, -9)], shadow, 4)
    for r, c in [(67, shadow), (63, "#8d5588"), (62, shadow), (60, "#312451")]:
        d.arc((264 - r, 67 - r, 264 + r, 67 + r), 180, 360, c, 2)
    return sky


def window(scene):
    sky = skyline()
    paint(scene)
    for r, c in [
        (120, ink),
        (118, "#45213e"),
        (115, "#884253"),
        (112, "#5e2844"),
        (110, ink),
        (105, "#965275"),
        (102, "#38254d"),
    ]:
        box(264 - r, 95, 2 * r, 36, c)
        dot(264, 95, r, c)
    mask = Image.new("1", (W, H))
    m = ImageDraw.Draw(mask)
    m.ellipse((164, -5, 364, 195), 1)
    m.rectangle((164, 94, 364, 140), 1)
    scene.paste(sky, (0, 0), mask)
    for a in range(8, 173, 12):
        t = -pi * a / 180
        rivet(round(264 + 115 * cos(t)), round(95 + 115 * sin(t)))
    for x in [145, 370]:
        pipe(x, 61, 77, 11, True, True)
    box(151, 125, 230, 9, ink)
    box(151, 125, 230, 2, "#875173")
    box(162, 127, 200, 1, "#f99b85")


def books(x, y, width, light):
    end = x + width
    colors = [
        ("#ad4651", "#ffa56d"),
        ("#a86345", "#f9c587"),
        ("#295466", "#69b594"),
        ("#623556", "#ce6981"),
        ("#345776", "#589cb4"),
    ]
    if not light:
        colors = [
            ("#492545", "#854257"),
            ("#58273c", "#b15c5b"),
            ("#262344", "#585687"),
            ("#254052", "#498283"),
        ]
    while x < end - 4:
        w, h = rand(3, 8), rand(8, 21)
        base, edge = pick(colors)
        box(x, y - h, w, h, base, ink)
        box(x + 1, y - h + 1, 1, h - 2, edge)
        box(x + 1, y - h + 3, w - 2, 1, edge)
        if w >= 5:
            box(x + 1, y - 4, w - 2, 1, edge)
            box(x + 1, y - 6, w - 2, 1, edge)
        x += w


def papers(x, y, w, h):
    for j in range(0, h, 4):
        i = x + rand(-3, 3)
        box(i, y - j - 4, w, 6, "#703c51", ink, 1)
        box(i + 1, y - j - 3, w - 2, 3, "#cd826b")
        box(i + 1, y - j - 3, rand(8, w), 1, "#ffcf87")
        box(i + rand(1, w - 6), y - j - 1, 4, 1, "#a6595b")


def plant(x, y, w=16):
    for j in range(12):
        end = rand(-12, 14)
        h = rand(8, 23)
        path(
            [
                (x, y),
                (x + end - 3, y - h + 4),
                (x + end, y - h),
                (x + end + 3, y - h + 7),
            ],
            pick(["#15344a", "#20545c", "#27615e", "#237c69"]),
        )
        line(
            [(x, y - 3), (x + end, y - h + 1)], pick(["#59b479", "#389371", "#419c73"])
        )
    box(x - w // 2, y, w, 9, "#934454", ink, 1)
    box(x - w // 2 - 1, y - 2, w + 2, 4, "#c56153", ink, 1)
    box(x - w // 2 + 1, y + 2, 2, 6, "#e17f59")
    box(x - w // 2 + 1, y - 1, w - 5, 1, "#fbad6f")


def vines(x, y, n, height):
    for i in range(n):
        u = x + rand(-13, 14)
        for j in range(0, rand(12, height), 4):
            v = y + j
            u += rand(-2, 3)
            s = pick([-1, 1])
            box(u, v, 1, 6, "#19514f")
            path(
                [(u, v), (u + 5 * s, v + 1), (u + 4 * s, v + 6), (u, v + 3)],
                pick(["#133346", "#165358", "#1f6257", "#1a454d"]),
            )
            line([(u, v), (u + 3 * s, v + 3)], pick(["#43916e", "#277963", "#255b5a"]))


def balcony(x, end, y):
    box(x, y, end - x, 13, "#231731", ink)
    box(x, y + 1, end - x, 2, "#9d5150")
    box(x, y + 3, end - x, 3, "#5c2e46")
    box(x + 1, y + 8, end - x - 3, 4, "#111027")
    box(x, y - 12, end - x, 3, "#422942", ink)
    box(x, y - 12, end - x, 1, "#a35457")
    box(x, y - 6, end - x, 1, shadow)
    for i in range(x + 2, end - 1, 17):
        box(i, y - 14, 3, 15, "#2f1f38", ink)
        box(i, y - 13, 1, 13, "#774057")
        rivet(i + 1, y + 4)


def loft():
    for x, w in [(0, 72), (82, 65)]:
        box(x, 7, w, 64, "#251933", ink)
        for j in [34, 60]:
            books(x + 4, j, w - 5, j == 60)
            box(x, j, w, 6, "#603047", ink)
            box(x, j, w, 1, "#d96b57")
            box(x + 3, j + 2, w - 6, 2, copper)
        for i in [x, x + w - 4]:
            box(i, 8, 5, 56, "#633048", ink)
    balcony(-2, 153, 66)
    pipe(0, 9, 152, 8)
    for x in [399, 424, 449, 474, 499]:
        box(x, 15, 24, 38, "#602e44", ink)
        for j in [18, 35]:
            box(x + 1, j, 21, 14, "#844153", shadow)
            box(x + 2, j + 1, 18, 1, "#b45d56")
            box(x + 6, j + 4, 10, 6, "#b06356", shadow)
            box(x + 8, j + 5, 6, 3, "#ffb771" if rand(2) else "#8a554f")
    balcony(385, 535, 54)
    pipe(376, 7, 156, 8, False, True)
    box(0, 75, 146, 10, "#1a132b")
    box(390, 63, 138, 10, "#20152e")
    for x in [36, 68, 127]:
        line([(x, 4), (x - 7, 14), (x - 7, 29)], ink, 2)
    for x, y in [(9, 85), (126, 86), (498, 75), (388, 69)]:
        box(x, y, 23, 36, "#693e55", ink)
        for i in range(6):
            u, v = x + rand(1, 13), y + rand(1, 24)
            box(u, v, 9, 10, pick(["#db9066", "#9a5a67", "#bc6866", "#5f8380"]), shadow)
            box(u + 4, v, 1, 2, rose)
            box(u + 2, v + 4, 4, 1, copper)
            box(u + 2, v + 6, 5, 1, copper)
    for x, w in [(17, 8), (49, 5), (113, 5), (378, 6), (471, 9), (489, 10), (508, 7)]:
        pipe(x, 69, 80, w, True, x in [17, 378, 471])
    for x in [22, 47, 371, 480, 506]:
        box(x, 0, 5, 20, ink)
        box(x, 0, 1, 19, steel)
    for x, y in [(400, 58), (142, 72)]:
        line([(x, y), (x + (39 if x > 300 else -39), y + 37)], shadow, 5)
    for x in [11, 133, 406, 516]:
        vines(x, 8, 6, 45)
    vines(374, 51, 4, 49)
    plant(390, 44)
    plant(32, 56)
    for a, b, c, e, f in [
        (-4, 20, 170, -4, 16),
        (21, 0, 182, 3, 29),
        (152, -6, 280, -12, 27),
        (150, -5, 234, -2, 34),
        (147, 4, 204, -2, 31),
        (262, -5, 399, -1, 24),
        (293, 0, 476, 0, 35),
        (358, -3, 528, 5, 18),
    ]:
        cable(a, b, c, e, f, ink, 2)
        cable(a, b + 2, c, e + 4, f + 3, "#452542")
    cable(401, 0, 537, 7, 33)
    cable(37, 0, 100, -8, 19)
    for x, w in [(-2, 18), (519, 12)]:
        pipe(x, -5, 174, w, True, True)
    for x in [171, 347]:
        box(x, 13, 3, 13, ink)
        box(x - 1, 24, 5, 4, "#804354", ink)
        box(x - 1, 27, 5, 7, gold, ink, 2)
        box(x, 28, 3, 4, cream)
        glow(x, 31, 22, 21, "#feb23b", 0.6)


def lamp(x, y):
    box(x - 2, -1, 5, y - 8, ink)
    box(x - 1, 0, 1, y - 12, "#703249")
    box(x - 4, y - 13, 9, 11, copper, ink, 2)
    box(x - 3, y - 11, 2, 8, rose)
    box(x - 14, y, 29, 7, "#ff602f", ink, 3)
    path(
        [
            (x - 19, y + 2),
            (x - 15, y - 4),
            (x - 4, y - 10),
            (x + 5, y - 10),
            (x + 15, y - 4),
            (x + 19, y + 2),
        ],
        "#bc3a38",
        ink,
    )
    path([(x - 16, y), (x - 11, y - 5), (x - 3, y - 8), (x - 7, y)], "#ff7950")
    path([(x + 6, y - 7), (x + 14, y - 3), (x + 16, y), (x + 9, y)], "#742343")
    box(x - 19, y + 1, 39, 4, "#de4940", ink, 1)
    box(x - 16, y + 3, 33, 2, gold)
    box(x - 12, y + 4, 25, 2, cream)
    box(x - 6, y + 5, 13, 3, cream, radius=1)
    glow(x, y + 7, 43, 43, "#fa7024", 0.95)
    glow(x, y + 32, 70, 68, "#ab4918", 0.63)
    for v in range(80):
        for u in range(-12 - v // 2, 13 + v // 2):
            strength = 0.088 * (1 - v / 81) * (1 - abs(u) / (23 + v // 2))
            art.putpixel(
                (x + u, y + 7 + v),
                mix(art.getpixel((x + u, y + 7 + v)), (255, 162, 53), strength),
            )


def screen():
    box(18, 97, 53, 48, "#2e1e39", ink, 5)
    box(18, 96, 48, 45, copper, ink, 5)
    box(20, 97, 45, 42, "#d96350", ink, 4)
    box(21, 98, 42, 3, "#ffb068", radius=1)
    for y in range(102, 134, 3):
        box(66, y, 3, 2, ink)
    box(22, 100, 41, 32, "#82394a", radius=4)
    box(23, 101, 39, 30, shadow, ink, 4)
    box(25, 103, 35, 26, "#14354b", ink, 4)
    box(26, 104, 33, 24, "#1e5258", radius=4)
    box(28, 104, 29, 1, "#308e85")
    for y in range(106, 128, 3):
        box(27, y, 31, 1, "#204653")
    for dx, h in [(31, 9), (33, 7), (35, 6), (38, 5), (41, 4), (44, 6)]:
        box(dx, 106, 1, h, "#357777")
    for i in [27, 32, 37, 42]:
        box(i, 133, 3, 2, shadow)
    dot(57, 134, 3, shadow, ink)
    box(57, 132, 1, 2, cream)
    box(49, 133, 3, 2, mint)
    glow(42, 117, 49, 41, "#084b35", 0.8)
    box(26, 140, 32, 5, copper, ink)
    box(18, 143, 51, 7, "#b05958", ink, 1)
    for j in range(3):
        for i in range(19 + j, 63, 4):
            box(i, 144 + j * 2, 3, 1, "#ffb377" if rand(5) else "#c47162")
    books(114, 149, 32, True)
    papers(134, 146, 21, 10)
    papers(20, 95, 31, 8)
    box(49, 84, 10, 6, copper, cream, 2)
    box(48, 85, 10, 5, "#914053")
    box(41, 80, 13, 15, "#d37042", ink, 3)
    box(41, 80, 13, 4, "#f7be7b", ink, 2)
    box(43, 81, 9, 2, shadow)
    box(43, 85, 2, 7, "#ffd392")
    box(46, 93, 5, 1, gold)
    glow(90, 132, 98, 61, "#953b0d", 0.75)


def dial(x, y):
    box(x - 19, y + 9, 45, 43, "#553149", ink, 6)
    box(x - 10, y + 23, 29, 24, "#c55544", ink)
    box(x - 17, y + 35, 44, 9, steel, ink, 2)
    box(x - 14, y + 36, 37, 1, "#d18572")
    for i in range(x - 12, x + 17, 5):
        box(i, y + 40, 2, 2, gold)
    for r, c in [
        (36, ink),
        (34, "#58334e"),
        (33, "#9b4e4d"),
        (32, "#da7358"),
        (31, "#7d3442"),
        (28, "#ee7958"),
        (27, ink),
        (25, "#143146"),
    ]:
        dot(x, y, r, c)
    for r, c in [
        (34, "#c77660"),
        (32, "#ffd085"),
        (30, "#ca6554"),
        (29, "#b15147"),
        (26, "#773d50"),
    ]:
        d.arc((x - r, y - r, x + r, y + r), 203, 302, c)
    for j in range(0, 360, 45):
        angle = j * pi / 180
        rivet(round(x + 30 * cos(angle)), round(y + 30 * sin(angle)))
    glow(x, y - 3, 26, 25, "#1a7971")
    for i in range(27):
        a = (158 + 8.6 * i) * pi / 180
        b = 13 if i % 3 == 1 else 17
        col = "#ff7962" if i > 20 else gold if i > 16 else mint
        line(
            [
                (round(x + b * cos(a)), round(y + b * sin(a))),
                (round(x + 21 * cos(a)), round(y + 21 * sin(a))),
            ],
            col,
            2 if i % 3 == 1 else 1,
        )
    d.arc((x - 23, y - 23, x + 23, y + 23), 162, 299, "#43d8c3")
    d.arc((x - 23, y - 23, x + 23, y + 23), 304, 330, gold)
    d.arc((x - 23, y - 23, x + 23, y + 23), 335, 20, "#ff6e64")
    box(x - 12, y + 9, 25, 9, shadow, ink, 2)
    for i in range(6):
        box(x - 10 + i * 4, y + 11, 2, 5, "#336877")
    d.arc((x - 24, y - 24, x + 24, y + 24), 194, 230, "#d4ffff", 2)
    glow(x, y - 1, 65, 62, "#0a795f", 0.44)


def tank(x, y):
    pipe(x - 5, y - 40, 94, 10, True)
    for j in [-35, -27, 35]:
        box(x - 9, y + j, 19, 7, copper, ink, 2)
        box(x - 6, y + j + 1, 10, 1, gold)
    box(x - 13, y - 24, 27, 56, "#2e334b", ink, 5)
    box(x - 10, y - 20, 21, 48, "#155370", ink, 3)
    fade(x - 8, y - 17, 17, 39, "#245875", "#307d81")
    box(x - 8, y - 11, 17, 2, mint)
    fade(x - 8, y - 9, 17, 30, "#35c4b2", "#1a9095")
    box(x - 6, y - 16, 2, 35, "#beffce")
    box(x + 6, y - 13, 1, 28, "#54f6c9")
    for j in [-23, 21]:
        box(x - 15, y + j, 31, 8, copper, ink, 2)
        box(x - 12, y + j + 1, 25, 1, gold)
        box(x - 8, y + j + 2, 2, 4, rose)
        for i in [-10, 10]:
            rivet(x + i, y + j + 4)
    glow(x, y, 41, 54, "#0b9768", 0.6)


def pressure():
    for x in [211, 319, 336]:
        pipe(x, 116, 39, 8, True)
        pipe(x - 6, 137, 20, 6)
    for x, y in [(210, 129), (324, 119), (339, 105)]:
        dot(x, y, 9, copper, ink)
        dot(x, y, 7, "#ffc56d", shadow)
        line([(x, y + 2), (x + 3, y - 5)], "#a32e37", 2)
        dot(x, y, 2, shadow)
    pipe(171, 141, 177)
    tank(186, 102)
    tank(357, 106)
    dial(293, 102)
    plant(330, 140)


def arch(x, y, r, h, color):
    dot(x, y, r, color)
    box(x - r, y, 2 * r + 1, h, color)


def bug(x, y, light, mid, dark, step=0):
    for s in [-1, 1]:
        for i, v in enumerate([-2, 1, 4]):
            reach = 5 + (i + step) % 2
            line(
                [
                    (x + s * 2, y + v - 1),
                    (x + s * 5, y + v),
                    (x + s * reach, y + v + 2),
                ],
                mid,
            )
        line([(x + s, y - 4), (x + s * 3, y - 7)], mid)
    path([(x, y - 5), (x + 5, y), (x, y + 5), (x - 5, y)], ink)
    path([(x, y - 4), (x + 4, y), (x, y + 4), (x - 4, y)], dark)
    path([(x, y - 4), (x + 3, y - 1), (x, y + 2), (x - 4, y)], mid)
    box(x - 1, y - 2, 2, 2, light)


def jar(x, y, lid=True):
    box(x - 8, y - 18, 17, 18, "#3c5a68", ink, 5)
    box(x - 7, y - 17, 15, 16, "#1b2a42", radius=4)
    box(x - 6, y - 4, 13, 2, "#2f5563", radius=1)
    box(x - 6, y - 15, 2, 9, "#d4ffff")
    box(x - 6, y - 5, 2, 1, "#8fd8d0")
    box(x + 5, y - 14, 1, 8, "#5c98a0")
    if lid:
        box(x - 7, y - 22, 15, 5, copper, ink, 1)
        box(x - 6, y - 21, 12, 1, gold)
        box(x - 5, y - 20, 2, 2, rose)
    else:
        box(x - 7, y - 19, 15, 3, "#5c98a0", ink, 1)
        box(x - 5, y - 18, 11, 1, "#0f1a2e")


def cards(x, y):
    for i in [x + 4, x + 18]:
        line([(i, y - 9), (i, y)], ink)
    box(x, y, 23, 27, "#693e55", ink)
    box(x + 1, y + 1, 21, 1, "#9d5e6b")
    for u, v, paper, color in [
        (x + 2, y + 3, "#ffe2a8", "#148a6b"),
        (x + 12, y + 6, "#f3b482", "#a23d43"),
        (x + 5, y + 14, "#ffe2a8", "#b0532f"),
    ]:
        box(u, v, 9, 11, paper, shadow)
        box(u + 4, v, 1, 2, rose)
        path([(u + 4, v + 3), (u + 6, v + 5), (u + 4, v + 7), (u + 2, v + 5)], color)
        box(u + 2, v + 9, 5, 1, copper)


def scope(x, y):
    arch(x + 3, y + 1, 25, 47, ink)
    arch(x + 3, y + 1, 24, 47, "#592544")
    for r, c in [(25, ink), (24, "#c43948"), (23, "#ac2d43"), (22, "#e84443")]:
        arch(x, y, r, 47, c)
    d.arc((x - 23, y - 23, x + 23, y + 23), 188, 300, "#ff8550", 2)
    d.arc((x - 22, y - 22, x + 22, y + 22), 215, 275, "#ffc667")
    box(x - 23, y, 2, 45, "#ff8550")
    box(x + 19, y + 2, 4, 43, "#a62c44")
    for r, c in [
        (21, "#ac2d43"),
        (20, ink),
        (19, "#58334e"),
        (18, "#da7358"),
        (17, ink),
        (16, "#0e2f33"),
    ]:
        dot(x, y, r, c)
    d.arc((x - 19, y - 19, x + 19, y + 19), 195, 300, "#ffd085")
    for r in [15, 8]:
        d.arc((x - r, y - r, x + r, y + r), 0, 360, "#1d5a50")
    box(x - 15, y, 31, 1, "#1d5a50")
    box(x, y - 15, 1, 31, "#1d5a50")
    glow(x, y, 24, 24, "#0d5a42")
    box(x - 21, y + 22, 43, 24, ink, radius=2)
    box(x - 20, y + 23, 41, 22, "#2a1532", radius=1)
    box(x - 20, y + 23, 41, 3, "#160f24")
    box(x - 20, y + 43, 41, 2, copper)
    box(x - 20, y + 43, 41, 1, "#ff9151")


BUGS = [
    ("#fff4bb", "#ffb461", "#b0532f"),
    ("#ffe0ea", "#ff7fa0", "#96305e"),
    ("#eafff5", "#34d399", "#0f7a5c"),
]


def bench():
    papers(444, 149, 27, 10)
    papers(424, 148, 23, 11)
    papers(370, 149, 24, 18)
    cards(370, 78)
    scope(490, 102)
    jar(480, 146)
    jar(500, 146)
    glow(437, 127, 66, 56, "#cb4015", 0.65)
    jar(456, 138, False)


def small(sheet, x, y):
    for i, colors in enumerate(BUGS):
        for step in range(2):
            image = Image.new("RGBA", (17, 17))
            paint(image)
            bug(8, 8, *colors, step)
            sheet.paste(image, (x + i * 34 + step * 17, y))
    paint(sheet)
    upper = [
        (0, 0),
        (20, 0),
        (20, 4),
        (15, 9),
        (12, 6),
        (14, 4),
        (4, 4),
        (4, 9),
        (0, 9),
    ]
    for u, points in [(x, upper), (x + 24, [(20 - i, 22 - j) for i, j in upper])]:
        mask = Image.new("1", (20, 22))
        ImageDraw.Draw(mask).polygon(
            [(i - (i > 10), j - (j > 11)) for i, j in points], 1
        )
        sheet.paste("#fafafa", (u, y + 20), mask)
    for i, w in enumerate([2, 4, 6, 8, 8, 6, 4, 2]):
        box(x + 52 - w // 2, y + 27 + i, w, 1, "#34d399")
    for u, v, w, h in [
        (0, 0, 12, 2),
        (0, 2, 2, 3),
        (10, 2, 2, 2),
        (0, 11, 12, 2),
        (10, 8, 2, 3),
        (0, 9, 2, 2),
    ]:
        box(x + 60 + u, y + 20 + v, w, h, "#0f7a5c")
    path(
        [(x + 65, y + 23), (x + 68, y + 26), (x + 65, y + 29), (x + 62, y + 26)],
        "#1fae7e",
    )


def track():
    fade(0, 149, W, 71, "#48273b", "#1a162c")
    for x in range(6, W, 31):
        box(x, 181, 8, 40, shadow, ink)
        box(x + 1, 182, 2, 33, "#8b4f56")
    for x in [0, 167, 369]:
        w = 149 if x != 167 else 195
        box(x, 148, w, 35, "#5b2b42", ink)
        box(x, 148, w, 8, "#8d3b48", ink, 1)
        box(x + 1, 149, w - 2, 2, "#ffaa69")
        box(x + 3, 151, w - 6, 1, "#d06049")
        box(x + 2, 156, w - 4, 4, "#381d36")
        for i in range(x + 4, x + w - 28, 28):
            box(i, 159, 27, 21, "#6b2e44", ink)
            box(i + 1, 160, 25, 1, "#af5150")
            box(i + 7, 163, 13, 4, "#38213a", ink, 1)
            box(i + 8, 164, 10, 1, "#d3795b")
            box(i + 7, 170, 13, 4, "#38213a", ink, 1)
    pipe(148, 149, 38, 12, True)
    pipe(363, 144, 39, 10, True, True)
    box(0, 179, W, 30, ink)
    box(0, 182, W, 2, "#cd715a")
    box(0, 185, W, 5, "#5b3f59")
    box(0, 188, W, 1, "#d58975")
    box(0, 190, W, 13, "#322641")
    for x in range(1, W, 16):
        dot(x, 196, 6, "#75617c", ink)
        dot(x, 197, 5, "#48395c", shadow)
        dot(x, 196, 3, shadow, ink)
        box(x - 1, 194, 3, 2, "#ae675e")
        box(x + 7, 193, 2, 5, "#a45452")
    box(0, 204, W, 7, "#623953")
    box(0, 204, W, 1, "#d68265")
    box(0, 208, W, 3, "#261936")
    for x in range(0, W, 31):
        rivet(x, 206)
    pipe(-9, 213, 552, 8, False, True)
    for x in [88, 264, 440]:
        box(x - 31, 188, 62, 23, shadow, ink, 3)
        box(x - 30, 189, 60, 21, "#34243d", "#8f5155", 3)
        box(x - 26, 192, 52, 14, ink, shadow, 3)
        for j in range(-22, 22, 5):
            box(x + j, 195, 4, 8, "#743b4c")
        box(x - 20, 211, 40, 5, "#4e2d46", ink)
        for u in [-28, 27]:
            rivet(x + u, 191)
            rivet(x + u, 207)
    for x in [4, 167, 345, 520]:
        cable(x - 53, 207, x + 50, 211, 21, ink, 4)
        cable(x - 46, 205, x + 42, 210, 14, "#291835", 3)
    for x in [1, 512]:
        plant(x + 4, 174, 19)
        vines(x, 174, 10, 56)


def tabby(frame):
    cat = Image.new("RGBA", (56, 56))
    paint(cat)
    orange, stripe, shade = "#fc9445", "#c34332", "#982f35"
    tail = [
        (37, 27),
        (43, 30),
        (46, 33),
        (46, 39),
        (46 - frame, 46),
        (44 - 2 * frame, 49),
        (42 - 2 * frame, 48),
    ]
    line(tail, ink, 7)
    line(tail, orange, 4)
    for x, y in tail[1:-2]:
        box(x - 2, y, 4, 2, stripe)
    dot(*tail[-1], 2, cream)
    box(11, 13, 31, 17, shade, ink, 6)
    box(12, 14, 28, 14, orange, radius=6)
    box(21, 13, 15, 3, gold, radius=2)
    for x in [27, 32, 37]:
        box(x, 15, 2, 5, stripe)
    box(29, 24, 10, 5, stripe, radius=2)
    for i in [12, 21]:
        box(i, 25, 7, 8, orange, ink, 2)
        box(i + 1, 29, 5, 3, cream, radius=1)
    path([(6, 15), (6, 3), (9, 3), (14, 8), (21, 8), (28, 2), (28, 16)], orange, ink)
    path([(8, 7), (8, 12), (12, 10)], stripe)
    path([(26, 6), (26, 12), (23, 10)], stripe)
    box(5, 10, 25, 16, shade, ink, 5)
    box(6, 10, 23, 14, orange, radius=5)
    box(9, 9, 16, 5, orange, radius=2)
    for x in [13, 17, 21]:
        box(x, 9, 2, 4 if x != 17 else 6, stripe)
    for x in [6, 26]:
        box(x, 16, 3, 2, stripe)
        box(x, 19, 3, 1, stripe)
    box(12, 18, 12, 6, cream, radius=3)
    for x in [11, 22]:
        if frame == 3:
            box(x - 1, 18, 4, 1, ink)
        else:
            box(x, 15, 3, 5, ink, radius=1)
            box(x + 1, 15, 1, 1, cream)
    box(16, 18, 3, 2, shade, radius=1)
    box(17, 20, 1, 1, ink)
    for x in [15, 18]:
        box(x, 21, 2, 1, ink)
    return cat


LENS = [
    (9, 50),
    (9, 50),
    (9, 49),
    (8, 45),
    (9, 55),
    (9, 47),
    (15, 50),
    (10, 54),
    (9, 52),
    (10, 50),
    (12, 52),
]
GRIP = [
    (57, 50),
    (57, 50),
    (58, 46),
    (58, 37),
    (57, 56),
    (57, 43),
    (57, 50),
    (55, 33),
    (61, 36),
    (62, 40),
    (56, 57),
]
POLE = [
    (60, 73, 65, 21),
    (60, 73, 65, 21),
    (61, 69, 66, 17),
    (61, 60, 66, 8),
    (60, 80, 65, 28),
    (60, 66, 65, 14),
    (60, 73, 65, 21),
    (77, 49, 38, 3),
    (50, 48, 81, 7),
    (50, 46, 91, 16),
    (59, 89, 64, 37),
]
BAG = [
    (5, 17),
    (5, 17),
    (5, 17),
    (4, 18),
    (5, 17),
    (5, 17),
    (5, 17),
    (4, 14),
    (-16, 8),
    (4, -11),
    (5, 17),
]


def helmet(x, y):
    sand, light, shade = "#efae67", "#ffe0a0", "#a9604b"
    box(x - 2, y - 30, 5, 5, copper, ink, 1)
    d.chord((x - 18, y - 28, x + 18, y - 1), 180, 360, sand, ink)
    d.ellipse((x - 14, y - 26, x + 7, y - 12), light)
    d.ellipse((x - 10, y - 24, x + 13, y - 11), sand)
    path(
        [(x + 12, y - 23), (x + 16, y - 18), (x + 16, y - 13), (x + 11, y - 13)], shade
    )
    line([(x + 5, y - 26), (x + 9, y - 21), (x + 10, y - 14)], shade)
    box(x - 17, y - 16, 35, 5, "#8a304d", ink)
    box(x - 16, y - 15, 30, 1, "#eb4761")
    path(
        [
            (x - 26, y - 6),
            (x - 20, y - 11),
            (x - 11, y - 13),
            (x + 11, y - 13),
            (x + 20, y - 11),
            (x + 26, y - 6),
            (x + 21, y - 5),
            (x + 12, y - 8),
            (x - 12, y - 8),
            (x - 21, y - 5),
        ],
        sand,
        ink,
    )
    line([(x - 21, y - 8), (x - 11, y - 11), (x + 9, y - 11)], light)
    line([(x + 13, y - 10), (x + 21, y - 7)], shade)
    gem(x, y - 17, 5)


def hard_hat(x, y):
    d.chord((x - 20, y - 28, x + 20, y + 2), 180, 360, gold, ink)
    d.chord((x - 17, y - 26, x + 3, y), 180, 360, "#ffd68c")
    path([(x + 12, y - 23), (x + 18, y - 16), (x + 9, y - 16)], "#d9823f")
    box(x - 4, y - 28, 9, 13, "#ffd68c", ink, 2)
    box(x - 2, y - 27, 3, 11, cream)
    box(x - 24, y - 17, 49, 6, "#e88f45", ink, 2)
    box(x - 22, y - 16, 38, 1, cream)


def wrench(u, v):
    line([(u - 3, v + 8), (u + 2, v - 10)], ink, 7)
    line([(u - 3, v + 8), (u + 2, v - 10)], "#8f96c9", 3)
    dot(u + 3, v - 13, 6, "#c3c9f2", ink)
    box(u + 1, v - 15, 1, 5, cream)
    box(u + 2, v - 20, 4, 7, (0, 0, 0, 0))
    dot(u, v + 1, 5, "#ebae83", ink)
    dot(u - 1, v, 3, "#fff2ce")
    box(u - 2, v + 2, 5, 1, "#eaa074")


def gem(x, y, r):
    for size, color in [(r + 1, ink), (r, "#0f7a5c"), (r - 1, "#34d399")]:
        path([(x, y - size), (x + size, y), (x, y + size), (x - size, y)], color)
    path([(x, y - r + 1), (x, y), (x - r + 1, y)], "#7df0c4")
    box(x - 1, y - 2, 1, 2, "#eafff5")


def magnifier(u, v, x, y, frame):
    lens = Image.new("RGBA", (68, 74))
    sheet = art
    paint(lens)
    if frame == 6:
        cx, cy, r = x - 7, y + 1, 10
        line([(u, v + 4), (cx - 5, cy + 8)], ink, 5)
        line([(u, v + 4), (cx - 5, cy + 8)], "#c9574a", 3)
        dot(cx, cy, r + 1, ink)
        dot(cx, cy, r, gold)
        dot(cx, cy, r - 2, ink)
        dot(cx, cy, r - 3, "#26405c")
        box(cx - 3, cy - 6, 8, 12, "#ffb999", radius=3)
        box(cx - 1, cy - 4, 3, 5, "#fffada", radius=1)
        d.arc((cx - 7, cy - 7, cx + 7, cy + 7), 190, 250, "#d4ffff")
    else:
        cx, cy, r = u - 2, v - 15, 7
        line([(u, v + 1), (cx, cy + 6)], ink, 5)
        line([(u, v + 1), (cx, cy + 6)], "#c9574a", 3)
        dot(cx, cy, r, ink)
        dot(cx, cy, r - 1, gold)
        dot(cx, cy, r - 2, ink)
        dot(cx, cy, r - 3, (166, 245, 226, 150))
        box(cx - 2, cy - 3, 2, 3, "#f4fffb")
    sheet.alpha_composite(lens)
    paint(sheet)
    if frame != 6:
        dot(u, v + 1, 5, "#ebae83", ink)
        dot(u - 1, v, 3, "#fff2ce")
        box(u - 2, v + 2, 5, 1, "#eaa074")


def net(frame):
    layer = Image.new("RGBA", (120, 112))
    paint(layer)
    hx, hy = GRIP[frame][0], GRIP[frame][1] + 19
    fx, fy, px, py = POLE[frame]
    fy, py = fy + 19, py + 19
    length = sqrt((px - fx) ** 2 + (py - fy) ** 2)
    ux, uy = (px - fx) / length, (py - fy) / length
    cx, cy = px + ux * 9, py + uy * 9
    bx, by = BAG[frame]
    rim = [
        (cx + 9 * cos(a) * ux - 6 * sin(a) * uy, cy + 9 * cos(a) * uy + 6 * sin(a) * ux)
        for a in [i * pi / 12 for i in range(24)]
    ]
    bag = Image.new("L", layer.size)
    m = ImageDraw.Draw(bag)
    for i in range(9):
        t = i / 8
        shrink = 1 - 0.55 * t * t
        m.polygon(
            [
                (cx + bx * t + (x - cx) * shrink, cy + by * t + (y - cy) * shrink)
                for x, y in rim
            ],
            255,
        )
    grown = bag.filter(ImageFilter.MaxFilter(3))
    for j in range(layer.height):
        for i in range(layer.width):
            if bag.getpixel((i, j)):
                mesh = (i + j) % 4 == 0 or (i - j) % 4 == 0
                layer.putpixel((i, j), (255, 242, 206, 235 if mesh else 90))
            elif grown.getpixel((i, j)):
                layer.putpixel((i, j), (16, 15, 34, 255))
    line([(fx, fy), (px, py)], ink, 5)
    line([(fx, fy), (px, py)], "#b0573f", 3)
    line([(fx - 1, fy), (px - 1, py)], gold)
    line(rim + rim[:2], ink, 4)
    line(rim + rim[:2], gold, 2)
    box(fx - 5, fy - 3, 11, 6, "#1c8a68", ink, 1)
    box(fx - 4, fy - 2, 7, 1, "#7df0c4")
    dot(hx, hy + 2, 6, "#8a304d", ink)
    dot(hx, hy, 6, "#ebae83", ink)
    dot(hx - 1, hy - 1, 4, "#fff2ce")
    for i in range(3):
        box(hx + 1, hy - 2 + i * 2, 4, 1, "#eaa074")
    return layer


def hunter(frame):
    cell = Image.new("RGBA", (120, 112))
    cell.alpha_composite(helper(2, frame), (0, 19))
    cell.alpha_composite(net(frame))
    return cell


def helper(which, frame):
    image = Image.new("RGBA", (68, 74))
    paint(image)
    light, mid, dark = [
        ("#ffce71", "#ed7844", "#a23d43"),
        ("#89f4d4", "#36afa9", "#346085"),
        ("#ffa086", "#eb4761", "#8a304d"),
        ("#b9bcff", "#6f70de", "#3d3a86"),
        ("#cdf08c", "#6cae4c", "#2f6148"),
    ][which]
    x = 34 + [-1, 0, 1, 2, 0, -1, -1, -2, 1, 2, 0][frame]
    y = [32, 34, 30, 28, 34, 31, 33, 31, 32, 34, 37][frame]
    box(17, 69, 34, 6, "#341829", radius=3)
    for foot in [21, 36]:
        box(foot, 64, 12, 9, "#6e5361", ink, 3)
        box(foot + 2, 66, 8, 4, "#e99e77", radius=1)
        box(foot + 2, 66, 6, 1, cream)
    box(20, y + 10, 28, 69 - y - 10, dark, ink, 5)
    box(22, y + 12, 24, 53 - y, mid, radius=4)
    box(22, y + 15, 5, 46 - y, light, radius=2)
    box(20, y + 12, 28, 5, dark, ink, 1)
    box(23, y + 13, 21, 1, light)
    box(29, y + 18, 11, 8, "#4b3e52", ink, 2)
    box(31, y + 20, 7, 3, cream)
    box(32, y + 20, 2, 2, gold)
    if which < 2:
        a = x + [1, 3, 0, -2, 2, 0][frame]
        line([(x, y - 14), (x, y - 19), (a, y - 23)], ink, 3)
        dot(a, y - 23, 4, mid, ink)
        dot(a - 1, y - 24, 2, light)
        box(a - 2, y - 25, 2, 2, cream)
    box(x - 21, y - 16, 43, 32, "#894652", ink, 9)
    box(x - 20, y - 15, 41, 29, "#f3b482", radius=8)
    box(x - 19, y - 15, 37, 25, "#ffe5ae", radius=7)
    box(x - 15, y - 14, 25, 3, "#fff9de", radius=1)
    for s in [-1, 1]:
        box(x + s * 21 - 3, y - 6, 7, 17, dark, ink, 3)
        box(x + s * 21 - 2, y - 5, 5, 12, mid, radius=2)
        box(x + s * 21 - 2, y - 4, 2, 8, light, radius=1)
    box(x - 18, y - 9, 37, 23, "#b46156", radius=6)
    box(x - 17, y - 9, 35, 21, "#1c1d38", ink, 6)
    box(x - 14, y - 8, 26, 2, "#5a4968", radius=1)
    box(x - 15, y + 7, 30, 2, "#293355", radius=1)
    box(x - 15, y - 6, 3, 4, "#423d5d", radius=1)
    box(x - 14, y - 6, 2, 1, "#8c7692")
    gaze = [-2, 0, 2, 0, 1, 0, 0, -2, -3, 0, -1][frame] * (1 if which == 0 else -1)
    eye = [mint, "#ffda74", "#ffb999", "#a5dcff", "#e0ff9e"][which]
    blush = ["#a55259", "#a75a5e", "#ac4e64", "#5b549e", "#5b7d4e"][which]
    for i in [-7, 7]:
        u = x + i + gaze
        box(u - 4, y + 5, 6, 2, blush, radius=1)
        if frame == 1:
            box(u - 2, y + 2, 5, 2, eye)
        elif frame == 3:
            line(
                [(u - 3, y + 2), (u - 1, y - 1), (u + 1, y - 1), (u + 3, y + 2)], eye, 2
            )
        else:
            box(u - 2, y - 4, 5, 9, eye, radius=2)
            box(u - 1, y - 3, 2, 3, "#fffada")
    if which == 0:
        d.arc((x - 22, y - 19, x + 22, y + 17), 180, 360, ink, 3)
        d.arc((x - 22, y - 18, x + 22, y + 17), 184, 301, "#b24845", 2)
        line([(x - 22, y + 9), (x - 18, y + 14), (x - 12, y + 14)], ink, 2)
        box(x - 13, y + 12, 7, 5, mid, ink, 2)
    elif which == 1:
        box(x - 19, y - 12, 39, 6, dark, ink, 1)
        for i in [-8, 8]:
            dot(x + i, y - 13, 8, light, ink)
            dot(x + i, y - 13, 6, "#1c4455", dark)
            dot(x + i, y - 13, 4, "#299191")
            box(x + i - 3, y - 16, 3, 3, "#9bffe7")
            box(x + i + 1, y - 13, 2, 1, mint)
    elif which == 2:
        helmet(x, y)
    else:
        hard_hat(x, y)
    left, right = 49, 50
    if frame in [2, 3, 4, 5]:
        left, right = [(50, 46), (47, 28), (57, 58), (46, 41)][frame - 2]
    hands = [(10, left, 21), (57, right, 47)]
    if which == 2:
        hands = [(*LENS[frame], 21), (*GRIP[frame], 47)]
    for u, v, dx in hands:
        line([(dx, 54), (u, v + 3)], ink, 9)
        line([(dx, 54), (u, v + 3)], "#745369", 6)
        line([(dx, 53), (u, v + 1)], "#d3816a", 2)
        dot(u, v + 2, 6, dark, ink)
        dot(u, v, 6, "#ebae83", ink)
        dot(u - 1, v - 1, 4, "#fff2ce")
        box(u - 2, v + 1, 5, 1, "#eaa074")
    if which == 0:
        v = left + 3
        path(
            [
                (8, v),
                (19, v - 2),
                (25, v),
                (32, v - 2),
                (42, v),
                (40, v + 14),
                (25, v + 16),
                (10, v + 14),
            ],
            "#248776",
            ink,
        )
        path(
            [
                (9, v + 1),
                (18, v),
                (25, v + 2),
                (32, v),
                (40, v + 1),
                (40, v + 4),
                (31, v + 3),
                (25, v + 5),
                (19, v + 3),
                (10, v + 4),
            ],
            cream,
        )
        box(24, v + 4, 3, 10, "#16515f")
        box(13, v + 6, 8, 2, gold)
        box(13, v + 9, 6, 1, gold)
        box(30, v + 5, 3, 6, "#df5458")
    elif which == 1:
        line([(55, right + 6), (59, right - 8)], ink, 4)
        dot(59, right - 8, 6, mid, ink)
        dot(58, right - 9, 3, light)
        box(57, right - 10, 2, 2, cream)
    elif which == 2:
        magnifier(*LENS[frame], x, y, frame)
    else:
        wrench(57, right)
    return image


def trolley():
    image = Image.new("RGBA", (48, 38))
    paint(image)
    for i in [10, 37]:
        dot(i, 33, 4, "#a06452", ink)
        dot(i, 33, 2, "#30243c")
        box(i - 1, 32, 2, 1, cream)
    path([(11, 1), (31, 1), (37, 7), (37, 27), (11, 27)], gold, ink)
    path([(13, 2), (30, 2), (36, 8), (36, 24), (13, 24)], "#fff0b9")
    path([(30, 2), (30, 8), (36, 8)], "#e27c43", copper)
    box(14, 5, 10, 3, "#ab3844")
    for j in [11, 14, 17]:
        box(15, j, 10 if j == 17 else 14, 1, "#c65a42")
    dot(31, 18, 4, "#e9383d", "#963241")
    box(29, 17, 2, 1, cream)
    box(4, 22, 40, 12, copper, ink, 2)
    box(5, 23, 38, 7, "#ed673a", radius=1)
    box(6, 23, 36, 2, "#ffc46f")
    for i in [7, 37]:
        box(i, 26, 4, 4, cream, radius=1)
    box(15, 26, 18, 5, "#6b3140", ink, 1)
    box(18, 27, 12, 2, "#ffd462")
    return image


def workshop():
    scene = Image.new("RGB", (W, H), ink)
    paint(scene)
    bricks()
    window(scene)
    loft()
    lamp(89, 53)
    lamp(438, 43)
    screen()
    pressure()
    bench()
    track()
    for x in [66, 240, 416]:
        box(x, 177, 45, 2, rose)
        box(x + 1, 176, 43, 1, gold)
    for _ in range(260):
        x, y = rand(W), rand(H)
        if y < 70 or y > 150:
            color = art.getpixel((x, y))
            box(
                x,
                y,
                rand(1, 4),
                1,
                mix(color, pick([(255, 177, 102), (23, 13, 39)]), 0.24),
            )
    glow(89, 150, 78, 66, "#9a401d", 0.69)
    glow(252, 140, 70, 69, "#0f6c67", 0.62)
    glow(426, 134, 67, 74, "#9a3121", 0.87)
    return scene


def sprites(scene):
    sheet = Image.new("RGBA", (W, 678))
    for rect in [
        (18, 100, 65, 133),
        (112, 36, 168, 92),
        (277, 85, 310, 121),
        (57, 149, 119, 186),
        (376, 56, 519, 149),
    ]:
        sheet.paste(scene.crop(rect), rect)
    for i, x in enumerate([94, 236]):
        rect = (x - 34, 75, x + 34, 149)
        sheet.paste(scene.crop(rect), rect)
        for f in range(6):
            sprite = helper(i, f)
            sheet.paste(sprite, (68 * f, 188 + i * 74))
            if f == 0:
                scene.paste(sprite, rect[:2], sprite)
    for f in range(4):
        cat = tabby(f)
        sheet.paste(cat, (412 + (f % 2) * 56, 230 + (f // 2) * 56))
        if f == 0:
            scene.paste(cat, (112, 36), cat)
    cart = trolley()
    sheet.paste(cart, (410, 188))
    scene.paste(cart, (64, 148), cart)
    paint(scene)
    bug(480, 137, *BUGS[0])
    bug(500, 137, *BUGS[1])
    bug(492, 72, *BUGS[2])
    for f in range(len(GRIP)):
        sprite = hunter(f)
        sheet.paste(sprite, (f % 4 * 120, 342 + f // 4 * 112))
        if f == 0:
            scene.paste(sprite, (376, 56), sprite)
    small(sheet, 362, 568)
    paint(scene)
    for n in range(9):
        box(66 + n * 5, 195, 4, 8, gold if n % 2 == 0 else rose)
    line([(281, 93), (293, 102), (296, 105)], "#ff7956", 2)
    dot(293, 102, 3, gold, ink)
    line([(38, 111), (33, 116), (38, 121)], mint, 2)
    line([(47, 111), (52, 116), (47, 121)], mint, 2)
    line([(44, 110), (41, 122)], cream, 2)
    return sheet


if __name__ == "__main__":
    scene = workshop()
    OUT.mkdir(exist_ok=True, parents=True)
    sprites(scene).save(OUT / "parts.webp", lossless=True)
    scene.save(OUT / "workshop.webp", lossless=True)

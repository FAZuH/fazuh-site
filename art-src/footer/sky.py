import itertools
from math import cos, hypot, pi, sin, sqrt
from random import Random

from city import Cutout, city, glaze
from paint import NIGHT, Painting, W, mix, rgb
from PIL import Image, ImageChops
from station import paving

ROOFS = 168
CEILING = 152
MOON = 447, 63
REACH = 230

FAR = (
    ("3d3d7b", "494689", "5d5094", "755d9d", "9068a1"),
    ("5474b4", "5f7dba", "6d82bc", "7f86bc", "9389ba"),
    ("a98ac8", "7f97d8", "a5bdf0", "cfe3fc"),
)
MIDDLE = (
    ("302d62", "3c366f", "4e4080", "654f8c", "835a94", "a26398"),
    ("38508f", "425899", "5060a2", "6569a8", "7f71aa", "9c77a8"),
    ("bb8abc", "6884cc", "9cb8f0", "dcecff"),
)
NEAR = (
    ("272350", "362c63", "4a3774", "674686", "8a558f", "b06493", "d67b93"),
    ("26306b", "303a7b", "42468e", "5c539a", "7a5f9f", "a26c9e", "c9809e"),
    ("d68ab0", "5a6fb8", "9cb8f2", "eef8ff"),
)


def heaven():
    p = Painting()
    r = Random(2400)
    tones = [
        (0, NIGHT),
        (15, NIGHT),
        (50, "181939"),
        (78, "2a3066"),
        (111, "655099"),
        (135, "b2649c"),
        (161, "fe967e"),
        (184, "ffcf92"),
        (203, "cd6483"),
    ]
    for (y0, a), (y1, b) in itertools.pairwise(tones):
        p.wash(0, y0, W, y1 - y0 + 1, a, b)
    p.light(446, 86, 217, 80, "437cc1", 0.5)
    p.light(449, 66, 93, 74, "61affc", 0.61)
    p.light(408, 142, 116, 48, "fa6e92", 0.59)
    for _ in range(840):
        x, y = r.randrange(W), r.randrange(18, 124)
        if r.random() < 0.27:
            p.dot(x, y, r.choice(["5d6186", "8ea1cf", "a7c7ed", "eec9c5"]))
        else:
            p.dot(x, y, mix(p.image.getpixel((x, y)), "9fb0ef", r.random() * 0.4))
    for x, y in [
        (155, 35),
        (247, 67),
        (292, 35),
        (351, 46),
        (393, 76),
        (479, 27),
        (511, 51),
        (637, 23),
        (695, 62),
    ]:
        p.light(x, y, 9, 9, "9ad5ff", 0.59)
        p.line("b7e1ff", x - 1, y, x + 1, y)
        p.line("9abeea", x, y - 2, x, y + 2)
        p.dot(x, y, "ffedcf")
    p.light(447, 63, 57, 57, "a9dcff", 0.61)
    p.oval(447, 63, 21, 21, "addbf8")
    p.oval(447, 63, 20, 20, "eafaff")
    p.oval(450, 61, 18, 18, "fffce5")
    for x, y, w, h, c in [
        (432, 62, 3, 4, "e5f6f4"),
        (435, 67, 3, 4, "e5f6f4"),
        (440, 72, 4, 5, "e5f6f4"),
        (447, 76, 3, 4, "cdecf9"),
        (455, 69, 3, 2, "d3f1fb"),
        (456, 49, 2, 1, "d3f1fb"),
        (458, 55, 1, 1, "cdecf9"),
        (440, 50, 2, 2, "d3f1fb"),
        (432, 57, 1, 1, "d3f1fb"),
        (452, 62, 1, 1, "d3f1fb"),
        (450, 74, 2, 1, "cdecf9"),
        (440, 65, 1, 2, "cdecf9"),
        (446, 56, 1, 1, "e5f6f4"),
    ]:
        p.oval(x, y, w, h, c)
    p.light(447, 63, 46, 46, "fffff0", 0.34)
    return p.image


def dome(r, x, y, z, radius):
    yield x, y, z, radius
    turn = r.uniform(-1.9, -1.6)
    while turn < 1.9:
        bump = max(2.2, radius * r.uniform(0.2, 0.42))
        yield x + sin(turn) * radius * 0.9, y + cos(turn) * radius * 0.9, z + radius * r.uniform(0, 0.16), bump
        turn += bump / radius * r.uniform(1.3, 2)


def tower(r, x, height, radius):
    y, z, count = height - radius, 0, 1
    while y + radius > 2:
        for i in range(count):
            aside = (i - (count - 1) / 2) * radius * r.uniform(1, 1.25)
            yield from dome(
                r,
                x + aside + r.uniform(-1.5, 1.5),
                y - abs(aside) * 0.22 + r.uniform(-2, 1),
                z - abs(aside) * 0.2 + r.uniform(-1, 1),
                radius * r.uniform(0.86, 1.1),
            )
        y -= radius * r.uniform(0.8, 1)
        z += radius * 0.55
        radius *= r.uniform(0.92, 1.12)
        count += 1


def relief(domes, span):
    front = {}
    for cx, cy, cz, radius in domes:
        for y in range(max(0, round(cy - radius)), round(cy + radius) + 1):
            half = radius**2 - (y - cy) ** 2
            if half <= 0:
                continue
            for x in range(round(cx - sqrt(half)), round(cx + sqrt(half)) + 1):
                z = cz + sqrt(max(0, half - (x - cx) ** 2))
                spot = x % span, y
                if spot not in front or z > front[spot][0]:
                    front[spot] = z, (x - cx) / radius, (y - cy) / radius, radius
    return front


def settle(levels, span, rounds):
    for _ in range(rounds):
        calm = dict(levels)
        for (x, y), level in levels.items():
            near = [levels.get(((x + i) % span, y + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            near = [n for n in near if n is not None]
            if near.count(level) < 2 and len(near) > 2:
                calm[x, y] = max(near, key=near.count)
        levels = calm
    return levels


def streak(strip, x, y, w, color, strength):
    pixels = strip.load()
    for i in range(round(x), round(x) + w):
        pixels[i % strip.width, y] = glaze(pixels[i % strip.width, y], color, strength)


def bank(seed, span, top, base, towers, colors, contrast, tall):
    r = Random(seed)
    tones, moonlit, (glow, *rims) = colors
    front = relief([part for spot in towers for part in tower(r, *spot)], span)
    turn = 2 * pi / span
    body, shine = {}, ({}, {})
    for (x, y), (_, dx, dy, radius) in front.items():
        roll = sin(x * turn * 23 - y * 0.17) + 0.6 * sin(x * turn * 61 + y * 0.27) + 0.35 * sin(x * turn * 131)
        low = max(0, 1 - y / tall)
        warmth = 0.1 + 0.6 * low**1.5 - contrast * dy * (0.4 + 0.6 * low) + 0.05 * roll
        body[x, y] = max(0, min(len(tones) - 1, int(warmth * len(tones))))
        for side, lit in zip((-1, 1), shine):
            facing = dx * side * 0.78 + dy * 0.62
            depth = radius * (1 - facing) + 0.5 * roll
            level = 0 if facing < 0.45 else 3 if depth < 1.3 else 2 if depth < 3.2 else 1 if depth < 6 else 0
            lit[x, y] = max(0, level - (low > 0.72) - (low > 0.9) - (radius < 5))
    body = settle(body, span, 3)
    shine = [settle(lit, span, 2) for lit in shine]
    strips = [Image.new("RGBA", (span, CEILING - top)) for _ in range(3)]
    dark, *lights = [strip.load() for strip in strips]
    for (x, y), tone in body.items():
        row = base - top - y
        crest = (x, y + 1) not in front
        dark[x, row] = (*(mix(tones[tone], glow, 0.5) if crest else rgb(tones[tone])), 255)
        _, dx, dy, _ = front[x, y]
        for side, lit, pixels in zip((-1, 1), shine, lights):
            level = lit[x, y]
            if crest or ((x + side) % span, y) not in front:
                facing = dx * side * 0.78 + dy * 0.62
                color = mix(moonlit[tone], rims[2], 1 if facing > 0.6 else 0.7 if facing > 0.25 else 0.3)
            else:
                color = mix(moonlit[tone], rims[level - 1], (0, 0.5, 0.62, 0.7)[level])
            pixels[x, row] = (*color, 255)
    for _ in range(span // 2):
        x, y, w = r.randrange(span), base - top + round(r.gauss(0, 2.4)), r.randint(4, 30)
        color, strength = r.choice(tones[-3:]), r.uniform(0.5, 1) if y <= base - top else r.uniform(0.2, 0.6)
        for strip, warm in zip(strips, (0, 0.25, 0.25)):
            streak(strip, x, y, w, mix(color, rims[0], warm), strength)
    for _ in range(span // 9):
        x, y, w = r.randrange(span), r.randrange(base - top - 12, min(base - top + 28, CEILING - top)), r.randint(3, 43)
        color, strength = r.choice(["feb4ca", "ef84ad", "39396d"]), r.uniform(0.05, 0.6)
        for strip in strips:
            streak(strip, x, y, w, color, strength)
    return strips


def far():
    r = Random(4)
    towers = []
    for i in range(42):
        height = 16 + 8 * sin(i * 0.75 + 3.4) + 5 * sin(i * 0.3 + 2.6) + r.uniform(-3, 3)
        towers.append((12 + i * 24 + r.randint(-5, 5), max(8, height), max(7, height * 0.42)))
    return bank(4, 1008, 60, 106, towers, FAR, 0.16, 40)


def middle():
    towers = [
        (20, 28, 12), (62, 34, 14), (108, 24, 11), (150, 14, 9), (214, 22, 11), (252, 32, 13), (296, 22, 11), (338, 13, 9),
        (400, 10, 8), (452, 12, 8), (500, 24, 11), (545, 35, 14), (590, 27, 12), (636, 18, 10), (690, 30, 13), (736, 36, 14),
        (782, 26, 12), (826, 15, 9), (886, 24, 11), (930, 34, 14), (976, 24, 11), (1018, 14, 9), (1066, 20, 11),
    ]
    return bank(12, 1104, 58, 114, towers, MIDDLE, 0.26, 50)


def near():
    towers = [
        (36, 34, 15), (84, 18, 10), (134, 42, 17), (182, 26, 13), (236, 46, 17), (284, 30, 13), (328, 15, 9),
        (510, 14, 9), (544, 28, 13), (584, 45, 16), (630, 62, 19), (678, 48, 16), (724, 30, 13), (770, 16, 10),
        (852, 26, 13), (900, 44, 16), (948, 57, 18), (996, 38, 15), (1040, 20, 11), (1100, 40, 16), (1150, 24, 12),
    ]
    return bank(4, 1200, 52, 124, towers, NEAR, 0.34, 76)


def wisps():
    r = Random(21)
    dark, lit = (Image.new("RGBA", (1344, 78)) for _ in range(2))
    dashes = [
        (412, 69, 21, 0.95), (407, 71, 36, 0.95), (426, 72, 12, 0.95), (417, 73, 6, 0.95), (434, 80, 15, 0.95), (398, 74, 5, 0.95),
        (458, 56, 23, 0.95), (469, 55, 7, 0.95), (466, 57, 29, 0.95), (451, 58, 5, 0.95), (462, 59, 12, 0.95),
    ]
    for x, y, w, rows in [
        (612, 52, 96, 3), (742, 76, 72, 2), (872, 40, 118, 3), (1020, 62, 104, 4), (1172, 48, 80, 2), (1290, 72, 110, 3), (208, 34, 96, 3), (300, 60, 60, 2),
    ]:
        for tall in range(26, 0, -2):
            for row in range(max(-tall, 18 - y), min(tall, 95 - y) + 1):
                reach = round(w * tall / 30 * sqrt(1 - (row / (tall + 1)) ** 2))
                streak(lit, x - reach, y + row - 18, 2 * reach, "3f5ba8", 0.018)
        for row in range(-rows, rows + 1):
            fade = 1 - abs(row) / (rows + 1)
            reach = w * sqrt(fade) * r.uniform(0.5, 1) / 2
            start = x - reach + row * 5 + r.uniform(-w / 9, w / 9)
            end = start + 2 * reach
            while start < end:
                size = min(r.randint(6, 40), max(3, round(end - start)))
                if r.random() < 0.45 + 0.5 * fade:
                    dashes.append((round(start), y + row, size, 0.35 + 0.55 * fade * r.uniform(0.7, 1)))
                start += size + r.choice([2, 3, 5, 9])
    for x, y, w, strength in dashes:
        streak(dark, x, y - 18, w, "8088cc", strength * 0.36)
        streak(lit, x, y - 18, w, "a2cff0", strength)
    return dark, lit, lit


SKY = [(60, 1.5, far), (58, 2.2, middle), (52, 3, near), (18, 5, wisps)]


def moonlight(side):
    mask = Image.new("RGBA", (2 * REACH, CEILING))
    pixels = mask.load()
    for y in range(mask.height):
        for x in range(mask.width):
            power = max(0, 1 - hypot(x - REACH, y - MOON[1]) / REACH) ** 1.3
            power *= min(1, max(0, 0.5 + side * (x - REACH) / 60))
            pixels[x, y] = 255, 255, 255, round(power * 32) * 255 // 32
    return mask


def clouds(strips):
    scene = Image.new("RGBA", (W, CEILING))
    for light in range(3):
        layer = Image.new("RGBA", scene.size)
        for (top, _, _), strip in zip(SKY, strips):
            layer.alpha_composite(strip[light].crop((0, 0, W, strip[light].height)), (0, top))
        if light:
            mask = Image.new("L", scene.size)
            mask.paste(moonlight((0, 1, -1)[light]).getchannel("A"), (MOON[0] - REACH, 0))
            layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
        scene.alpha_composite(layer)
    return scene


def background():
    p = Painting()
    p.image.paste(heaven())
    p.image.alpha_composite(clouds([paint() for _, _, paint in SKY]))
    p.image.alpha_composite(city().image)
    return p


def atlas():
    front = city()
    paving(front, Random(13))
    strips = [strip for _, _, paint in SKY for strip in paint()]
    sheet = Image.new("RGBA", (max(strip.width for strip in strips), ROOFS + 224 + sum(strip.height for strip in strips)))
    sheet.paste(heaven().crop((0, 0, W, ROOFS)))
    sheet.paste(front.image.crop((0, 0, W, 224)), (0, ROOFS))
    sheet.paste(moonlight(1), (W, 0))
    sheet.paste(moonlight(-1), (W, CEILING))
    y = ROOFS + 224
    for strip in strips:
        sheet.paste(strip, (0, y))
        y += strip.height
    return sheet

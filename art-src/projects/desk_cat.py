from itertools import pairwise
from math import hypot

from PIL import Image, ImageChops, ImageDraw

from bench import INK, PAPER, ROOT, H, W, box, image, oval, path, point, poly, rgb, rim, tint

FINE = 8
COAT = ["fff0b4", "ffcb74", "f99b48", "de6a3b", "a5434a", "743355"]
BAND = ["f3a25c", "dd6f3d", "b84a37", "93383f", "6e2a45", "4d2249"]
SOCK = ["fffbe2", "fff3ca", "ffe0ab", "dda3ac", "a878ae", "7f4f7d"]

REACH = {
    "rest": ((243, 80), (247, 94), (234, 102), (229, 106)),
    "lift": ((243, 79), (245, 93), (232, 90), (226, 93)),
    "slap": ((241, 80), (240, 94), (224, 109), (217, 114)),
    "return": ((243, 79), (245, 94), (231, 98), (225, 102)),
}
TAP = (204, 68, 60, 56)


def curve(coords):
    pts = list(zip(coords[::2], coords[1::2]))
    for i in range(len(pts)):
        a, b, c, d = (pts[(i + k) % len(pts)] for k in (-1, 0, 1, 2))
        for t in (n / FINE for n in range(FINE)):
            yield tuple(
                FINE
                * 0.5
                * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t**3)
                for p, q, r, s in zip(a, b, c, d)
            )


def blob(*coords, within=None):
    fine = Image.new("L", (W * FINE, H * FINE))
    ImageDraw.Draw(fine).polygon(list(curve(coords)), 255)
    mask = fine.resize((W, H), Image.BOX).point(lambda v: 255 * (v > 127))
    return ImageChops.multiply(mask, within) if within else mask


def cut(*coords, within=None):
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).polygon(coords, 255)
    return ImageChops.multiply(mask, within) if within else mask


def fill(c, mask):
    image.paste(tuple(rgb(c)), (0, 0, W, H), mask)


def shift(mask, dx, dy):
    moved = Image.new("L", (W, H))
    moved.paste(mask, (dx, dy))
    return moved


def ink(mask, c=INK):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        fill(c, shift(mask, dx, dy))


def limb(joints, bands, coat=COAT):
    pixels = {}
    lengths = [0]
    for (x0, y0, _), (x1, y1, _) in pairwise(joints):
        lengths.append(lengths[-1] + hypot(x1 - x0, y1 - y0))
    left, right = min(x - r for x, _, r in joints), max(x + r for x, _, r in joints)
    top, low = min(y - r for _, y, r in joints), max(y + r for _, y, r in joints)
    for y in range(int(top) - 1, int(low) + 2):
        for x in range(int(left) - 1, min(W, int(right) + 2)):
            best = None
            for (x0, y0, r0), (x1, y1, r1), start, end in zip(joints, joints[1:], lengths, lengths[1:]):
                dx, dy, px, py = x1 - x0, y1 - y0, x + 0.5 - x0, y + 0.5 - y0
                u = min(1, max(0, (px * dx + py * dy) / (end - start) ** 2))
                ox, oy, r = px - u * dx, py - u * dy, r0 + u * (r1 - r0)
                d = hypot(ox, oy) / r
                if best is None or d < best[0]:
                    best = d, ox / r, oy / r, start + u * (end - start)
            d, nx, ny, along = best
            if d > 1:
                continue
            facing = -0.62 * nx - 0.6 * ny + 0.5 * (1 - d * d) ** 0.5
            shade = sum(facing < n for n in (0.86, 0.52, 0.06, -0.38, -0.72))
            ring = any(a <= along + 2.2 * d * d <= b for a, b in bands)
            pixels[x, y] = (BAND if ring else coat)[shade]
    return pixels


def stamp(pixels, body=None, shoulder=0):
    for x, y in pixels:
        for i, j in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (i, j) in pixels or not 0 <= i < W:
                continue
            if not body or not body.getpixel((i, j)):
                point(i, j, INK)
            elif j > shoulder:
                point(i, j, BAND[4])
    for (x, y), tone in pixels.items():
        point(x, y, tone)


def trunk():
    return blob(
        241,
        64,
        240,
        73,
        237,
        82,
        240,
        92,
        245,
        100,
        252,
        107,
        262,
        111,
        272,
        113,
        290,
        113,
        294,
        101,
        288,
        88,
        280,
        77,
        272,
        68,
        264,
        62,
        252,
        60,
    )


def body():
    torso = trunk()
    ink(torso)
    fill(COAT[3], torso)
    fill(
        COAT[2],
        blob(
            240, 64, 237, 82, 244, 100, 257, 109, 268, 107, 280, 99, 281, 86, 270, 71, 256, 62, within=torso
        ),
    )
    fill(COAT[1], blob(262, 64, 270, 72, 279, 82, 285, 92, 281, 90, 272, 80, 264, 72, within=torso))
    for a in (
        (266, 69, 272, 70, 266, 78, 263, 82, 263, 76),
        (273, 75, 279, 78, 272, 87, 268, 93, 269, 84),
        (281, 82, 288, 90, 279, 97, 275, 101, 276, 91),
    ):
        fill(BAND[2], cut(*a, within=torso))
    haunch = blob(265, 101, 269, 91, 278, 87, 288, 91, 294, 103, 288, 114, 274, 115, 266, 111)
    ink(haunch, BAND[4])
    fill(COAT[2], haunch)
    fill(COAT[1], blob(267, 100, 271, 92, 278, 89, 285, 91, 277, 94, 271, 102, within=haunch))
    fill(COAT[3], blob(270, 113, 281, 108, 290, 100, 295, 115, within=haunch))
    fill(BAND[2], cut(273, 97, 283, 91, 287, 92, 278, 100, within=haunch))
    fill(BAND[2], cut(273, 106, 285, 98, 287, 101, 277, 109, within=haunch))
    foot(271, 113)
    fill(COAT[4], blob(243, 93, 257, 92, 260, 109, 250, 106, within=torso))


def bib():
    chest = cut(
        241,
        67,
        239,
        73,
        241,
        74,
        238,
        80,
        241,
        81,
        239,
        87,
        243,
        87,
        242,
        93,
        246,
        92,
        248,
        99,
        251,
        94,
        254,
        95,
        254,
        88,
        257,
        87,
        255,
        81,
        258,
        79,
        256,
        73,
        257,
        67,
    )
    fill(SOCK[2], chest)
    fill(SOCK[1], blob(240, 66, 237, 80, 241, 90, 247, 93, 250, 84, 250, 66, within=chest))
    fill(SOCK[0], blob(240, 72, 239, 82, 243, 84, 245, 74, within=chest))
    path(SOCK[3], 1, 252, 80, 251, 84)
    path(SOCK[3], 1, 247, 87, 246, 91)


def foot(x, y):
    paw = blob(x - 7, y, x - 5, y - 4, x, y - 5, x + 5, y - 3, x + 7, y + 1, x + 4, y + 4, x - 3, y + 4)
    ink(paw)
    fill(SOCK[3], paw)
    fill(SOCK[2], ImageChops.multiply(paw, shift(paw, 0, -1)))
    fill(SOCK[1], ImageChops.multiply(paw, shift(paw, -1, -2)))
    for i in (-3, 1):
        path("b0607a", 1, x + i, y + 3, x + i, y + 1)


def tail():
    stamp(
        limb([(294, 114, 4.4), (282, 121, 4.2), (270, 122, 3.8), (260, 118, 3)], [(6, 9), (13, 16), (20, 22)])
    )


def collar():
    path(INK, 5, 241, 66, 246, 69, 253, 70, 260, 69, 266, 65)
    path("c2503a", 3, 241, 66, 246, 69, 253, 70, 260, 69, 266, 65)
    path("ee7d52", 1, 241, 65, 246, 68, 252, 69)
    oval(246, 75, 4, 4, INK)
    oval(246, 75, 3, 3, "ffbe40")
    box(244, 73, 3, 1, PAPER)
    box(246, 76, 2, 2, "ac5731")


def head(x, y):
    skull = blob(
        x - 23,
        y,
        x - 21,
        y - 9,
        x - 13,
        y - 16,
        x,
        y - 18,
        x + 13,
        y - 16,
        x + 21,
        y - 9,
        x + 23,
        y,
        x + 20,
        y + 9,
        x + 11,
        y + 16,
        x - 1,
        y + 18,
        x - 13,
        y + 16,
        x - 21,
        y + 9,
    )
    left = cut(x - 22, y - 6, x - 20, y - 25, x - 18, y - 26, x - 7, y - 16)
    right = cut(x + 21, y - 6, x + 20, y - 25, x + 18, y - 26, x + 7, y - 16)
    whole = ImageChops.lighter(skull, ImageChops.lighter(left, right))
    ink(whole)
    fill(COAT[3], whole)
    fill(
        COAT[2],
        blob(
            x - 23,
            y - 26,
            x - 24,
            y,
            x - 18,
            y + 12,
            x - 4,
            y + 17,
            x + 12,
            y + 12,
            x + 18,
            y,
            x + 15,
            y - 12,
            x + 20,
            y - 26,
            within=whole,
        ),
    )
    fill(
        COAT[1],
        blob(
            x - 22,
            y - 2,
            x - 19,
            y - 10,
            x - 10,
            y - 16,
            x + 4,
            y - 17,
            x + 10,
            y - 13,
            x + 2,
            y - 8,
            x - 12,
            y - 6,
            x - 18,
            y + 4,
            within=skull,
        ),
    )
    fill(BAND[3], cut(x - 19, y - 11, x - 18, y - 21, x - 11, y - 15))
    fill("fd8881", cut(x - 18, y - 11, x - 17, y - 18, x - 13, y - 14))
    fill(BAND[3], cut(x + 18, y - 10, x + 18, y - 21, x + 11, y - 15))
    fill("e8686f", cut(x + 17, y - 11, x + 17, y - 18, x + 13, y - 14))
    path(PAPER, 1, x - 21, y - 8, x - 20, y - 24, x - 18, y - 26)
    for i, n in ((-9, 5), (-4, 8), (1, 5)):
        fill(
            BAND[2],
            cut(x + i, y - 18, x + i + 3, y - 18, x + i + 2, y - 18 + n, x + i, y - 17 + n, within=skull),
        )
    for j in (-2, 3):
        fill(BAND[2], cut(x - 24, y + j, x - 17, y + j + 1, x - 24, y + j + 2, within=skull))
        fill(BAND[3], cut(x + 24, y + j - 1, x + 15, y + j + 1, x + 24, y + j + 2, within=skull))
    oval(x - 4, y + 10, 12, 6, SOCK[2])
    oval(x - 8, y + 8, 5, 4, SOCK[1])
    oval(x, y + 8, 5, 4, SOCK[1])
    for i in (-13, 5):
        box(x + i - 3, y + 6, 6, 2, "f3845b")
        rim(x + i - 2, y - 1, 5, 6, 1, INK)
        box(x + i - 2, y - 1, 2, 2, PAPER)
        point(x + i + 1, y + 3, "a05569")
    poly(BAND[3], x - 6, y + 5, x - 2, y + 5, x - 4, y + 7)
    path(INK, 1, x - 8, y + 8, x - 7, y + 9, x - 6, y + 9, x - 4, y + 7, x - 2, y + 9, x - 1, y + 9, x, y + 8)
    for a, b in ((5, 3), (8, 10)):
        path(COAT[2], 1, x + 14, y + a, x + 26, y + b)
        path(SOCK[1], 1, x - 17, y + a, x - 27, y + b)


def cat_back():
    tint("241031", 0.55, 237, 112, 246, 107, 280, 107, 280, 127, 262, 127, 246, 120)
    tint("241031", 0.4, 235, 113, 244, 105, 249, 107, 246, 114, 238, 118)
    body()
    tail()
    stamp(limb([(260, 83, 7), (262, 96, 5.2), (258, 108, 4)], [(12, 14.5), (18, 20.5)]), trunk(), 86)
    foot(255, 112)
    bib()
    collar()
    head(250, 50)


def cat_front(pose="rest"):
    shoulder, elbow, wrist, paw = REACH[pose]
    arm = [(*shoulder, 7), (*elbow, 5.2), (*wrist, 4), (*paw, 4)]
    stamp(limb(arm, [(11, 13.5), (18, 20.5), (24, 26)]), trunk(), 86)
    foot(*paw)
    bib()
    collar()
    head(250, 50)


def tap_atlas(finish):
    x, y, w, h = TAP
    spot = (x, y, x + w, y + h)
    bare = image.copy()

    def shot(pose=None):
        image.paste(bare)
        if pose:
            cat_front(pose)
        leg = ImageChops.difference(bare, image).convert("L").point(lambda v: 255 * (v > 0))
        finish()
        return leg.crop(spot), image.crop(spot)

    _, ground = shot()
    legs = [shot(pose) for pose in REACH]
    sheet = Image.new("RGBA", (w, h * len(legs)))
    for i, (leg, scene) in enumerate(legs):
        sheet.paste(ground, (0, h * i), legs[0][0])
        sheet.paste(scene, (0, h * i), leg)
    sheet.save(ROOT / "hypr-cat.webp", lossless=True, method=6)
    image.paste(bare)

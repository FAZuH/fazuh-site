import json
from functools import partial

from PIL import Image, ImageChops, ImageOps

from bench import (
    INK,
    PAPER,
    ROOT,
    H,
    W,
    box,
    desk,
    image,
    light,
    mix,
    oval,
    path,
    point,
    poly,
    rim,
    rng,
    save,
    tint,
    wash,
    windows,
)
from desk_cat import TAP, cat_back, cat_front, tap_atlas
from hypr_type import LEGENDS, TYPE, cut

type_face = cut(TYPE, 9)
legend_face = cut(LEGENDS, 5)


def apartment():
    wash(0, 0, 280, 82, "7d5287", "482c59")
    wash(0, 0, 103, 75, "ff8279", "ffd577")
    light(32, 24, 50, 48, "ffed99", 1)
    oval(40, 28, 16, 16, "ffefaa")
    windows(0, 94, 69, (26, 42), ["cf5f66", "f27463"], ["ffb162", "ffde7f"])
    windows(0, 94, 69, (10, 29), ["76395b", "9a4561"], ["ffa662", "ff755e"])
    box(0, 68, 113, 5, "6a3051")
    for x in (6, 58):
        box(x, 0, 4, 70, "8a3e52")
        box(x + 4, 0, 1, 70, "ffbe76")
    for j in (2, 13, 24, 35):
        box(0, j, 78, 4, "b74c55")
        box(0, j, 78, 1, "592b51")
        box(0, j + 4, 78, 1, PAPER)
    path("8a3e52", 1, 48, 0, 48, 45)
    oval(48, 46, 1, 2, "f79457")
    box(205, 0, 75, 77, "241937")
    for i, x in enumerate(range(222, 286, 9)):
        y = rng.randrange(15, 32)
        c = ["975978", "744569", "50345a", "4d5578"][i % 4]
        box(x, 0, 8, y, c)
        box(x + 1, 0, 1, y, "cc7280")
        box(x, y - 3, 8, 1, mix(c, "ffbc76", 0.5))
        box(x + 3, y - 10, 3, 5, "e69a85")
    box(209, 30, 72, 5, "63304b")
    box(215, 30, 65, 1, "e37860")
    path("312035", 1, 213, 2, 240, 11, 258, 11, 280, 6)
    for x, y in [(228, 7), (244, 11), (262, 10), (276, 7)]:
        box(x - 1, y, 3, 3, "311733")
        oval(x, y + 4, 2, 2, "ff963c")
        oval(x - 1, y + 4, 1, 1, PAPER)
        light(x, y + 5, 11, 12, "ffad4a", 0.52)
    desk(73, ["8a4352", "452042", "f08d61", "512338"])
    for y in (74, 87, 102, 121):
        tint("ff9452", 0.5, 0, y, 102, y, 156, y + 8, 0, y + 8)
    light(25, 84, 104, 45, "ffc267", 0.55)
    light(200, 122, 110, 65, "844ba5", 0.42)


def monitor():
    oval(137, 89, 66, 6, "45203e")
    rim(95, 81, 85, 11, 3, INK)
    rim(96, 81, 82, 9, 3, "703c65")
    rim(97, 79, 78, 8, 2, "d38b8a")
    box(100, 86, 67, 1, "ffb288")
    poly("43224c", 115, 70, 150, 70, 159, 85, 108, 85)
    poly("865273", 117, 72, 145, 72, 150, 84, 112, 84)
    path("ef9379", 1, 115, 71, 110, 84, 150, 84)
    rim(50, -13, 181, 92, 8, INK)
    rim(51, -14, 179, 91, 8, "4f2c56")
    rim(51, -15, 173, 91, 7, "9e5674")
    rim(52, -16, 167, 90, 6, "ee9d8a")
    rim(52, -17, 164, 89, 5, "ffc497")
    box(52, 0, 2, 67, PAPER)
    box(54, 0, 1, 69, "ffe0a3")
    box(219, 0, 2, 71, "b66a7c")
    for i in range(226, 230, 2):
        box(i, 28, 1, 23, "281e3c")
    rim(56, -12, 155, 78, 4, "94546e")
    rim(58, -12, 152, 77, 4, INK)
    wallpaper()
    terminal()
    tint("ffd4cb", 0.12, 146, 0, 164, 0, 128, 62, 111, 62)
    tint("ffd4cb", 0.07, 166, 0, 171, 0, 136, 62, 130, 62)
    path("534177", 1, 60, 61, 62, 63, 206, 63, 208, 61)
    box(66, 68, 3, 2, "9d5769")
    box(71, 68, 6, 2, "da776d")
    for i in range(5):
        box(152 + 5 * i, 69, 4, 2, "804259")
        box(152 + 5 * i, 68, 4, 1, "e89774")
    box(179, 68, 4, 2, "188980")
    box(179, 68, 3, 1, "83ffe1")


def wallpaper():
    wash(60, 0, 149, 56, "573578", "ec6997")
    light(118, 22, 62, 52, "ff746d", 0.92)
    oval(117, 21, 16, 16, "ffb369")
    oval(117, 20, 15, 15, "fff199")
    for _ in range(59):
        x, y = rng.randrange(61, 204), rng.randrange(24)
        point(x, y, rng.choice(["e8a0d3", "ffedd7", "a067b3"]))
    for j in (18, 22, 26, 27):
        box(99, j, 36, 1, "ff9579")
    for j, shade in [(32, "b360ad"), (37, "774799"), (44, "432e77")]:
        heights = [rng.randrange(j - 17, j + 1) for i in range(17)]
        poly(shade, 60, 48, *(n for i, k in enumerate(heights) for n in (60 + i * 9, k)), 208, j, 208, 48)
    wash(60, 45, 149, 18, "d25eb0", "44326c")
    for _ in range(170):
        x, y = rng.randrange(60, 202), rng.randrange(45, 63)
        box(x, y, rng.randrange(1, 7), 1, rng.choice(["9b549d", "614697", "ee79ad"]))
    for y in range(46, 62, 2):
        box(116 - rng.randrange(3, 11), y, rng.randrange(9, 17), 1, "ffb16a")
    for x in [63, 67, 73, 80, 87, 182, 187, 194, 200, 205]:
        y = rng.randrange(16, 41)
        box(x, y, 1, 51 - y, "281f51")
        for dy in range(3, 24, 4):
            half = min(6, dy // 3)
            poly("281f51", x, y + dy - 3, x - half, min(y + dy + 3, 53), x + half, min(y + dy + 2, 53))


def terminal():
    glass = image.crop((62, 0, 207, 61))
    rim(62, -9, 145, 70, 3, "8a63a6")
    pane = ImageOps.colorize(glass.convert("L"), "#130c29", "#7d3b68")
    corners = Image.new("L", glass.size)
    corners.paste(255, (1, 0, 144, 60))
    for x, y in ((1, 59), (143, 59)):
        corners.putpixel((x, y), 0)
    image.paste(pane, (62, 0), corners)


def note():
    poly("9d6449", 190, 62, 213, 60, 214, 84, 192, 88)
    poly("ffcf62", 189, 61, 212, 59, 213, 81, 191, 86)
    poly("fff598", 189, 60, 212, 58, 212, 63, 190, 65)
    path("cb5938", 2, 197, 71, 200, 68, 203, 70, 205, 68, 207, 69, 207, 72, 203, 77, 197, 71)
    poly("fa7859", 199, 70, 206, 69, 203, 75)


def fern():
    oval(19, 88, 28, 5, "853951")
    poly("3e203c", 0, 59, 37, 59, 32, 86, 29, 89, 0, 89)
    poly("da684e", 0, 61, 35, 61, 29, 87, 0, 87)
    poly("fe9c55", 9, 84, 15, 65, 29, 65, 24, 84)
    rim(-5, 56, 44, 10, 2, "563039")
    rim(-6, 56, 43, 8, 2, "f9864c")
    box(0, 56, 35, 2, "ffcc68")
    for x, y in [(38, 31), (30, 18), (9, 15), (19, 27), (-3, 21), (44, 48), (29, 44), (10, 32)]:
        path("453141", 2, 13, 59, x, y)
        sign = 1 if x > 17 else -1
        for dx, dy, c in [(0, 1, "22223b"), (0, 0, "155169"), (1, -1, "318476"), (3, -2, "89ab68")]:
            poly(
                c,
                x + sign * dx,
                y + dy,
                x + sign * (8 + dx),
                y + dy + 3,
                x + sign * (12 + dx),
                y + dy + 12,
                x + sign * 4,
                y + dy + 8,
                x,
                y + dy + 4,
            )
        path("fda764", 1, x - 1, y - 2, x + sign * 4, y - 2, x + sign * 10, y + 1)
        poly("263251", x, y, x - sign * 7, y + 5, x - sign * 9, y + 13, x - 1, y + 8)
        path("32766a", 1, x, y, x - sign * 5, y + 6, x - sign * 7, y + 9)
    path("487166", 2, 27, 45, 27, 60, 31, 71)
    for x, y in [(26, 49), (29, 56), (30, 66)]:
        oval(x, y, 3, 5, "266361")
        oval(x - 2, y, 2, 4, "51836a")


def mug():
    oval(22, 124, 27, 7, "472039")
    oval(16, 120, 25, 8, "b65e66")
    oval(16, 119, 24, 7, "ffad72")
    oval(16, 119, 19, 6, "85425a")
    rim(20, 96, 23, 19, 6, INK)
    rim(22, 97, 20, 17, 5, "d57665")
    rim(25, 98, 16, 14, 4, "ffe593")
    rim(27, 100, 12, 10, 4, "974652")
    rim(0, 89, 33, 34, 7, "381d3a")
    rim(1, 89, 31, 32, 7, "ba6365")
    rim(2, 89, 27, 30, 6, "f3a77d")
    rim(4, 89, 21, 28, 4, "ffdc96")
    oval(16, 91, 16, 6, "e57b5a")
    oval(16, 90, 16, 6, "fff5bc")
    oval(16, 90, 14, 5, "763546")
    oval(16, 91, 13, 4, "401b2f")
    box(5, 92, 7, 1, "f78451")
    box(7, 93, 8, 1, "a9483a")
    box(3, 97, 2, 16, "fff2bf")
    for x, y in [(11, 104), (15, 102), (19, 103), (22, 106)]:
        oval(x, y, 1, 2, "be5951")
    oval(16, 110, 4, 3, "be5951")


# code, name, overlay label, legend, plain and shifted character, width
def letters(row):
    return [(f"Key{c}", c, c, c, c.lower() + c, 12) for c in row]


def marks(**codes):
    return [(code, pair[0], pair[0], pair[0], pair, 12) for code, pair in codes.items()]


BOARD = [
    [
        ("Escape", "Esc", "ESC", "ᓚ", "", 12),
        *((f"Digit{c}", c, c, c, c + s, 12) for c, s in zip("1234567890", "!@#$%^&*()")),
        *marks(Minus="-_", Equal="=+"),
        ("Backspace", "Backspace", "⌫", "BKSP", "", 24),
    ],
    [
        ("Tab", "Tab", "⇥", "TAB", "", 18),
        *letters("QWERTYUIOP"),
        *marks(BracketLeft="[{", BracketRight="]}"),
        ("Backslash", "\\", "\\", "\\", "\\|", 18),
    ],
    [
        ("CapsLock", "Caps Lock", "CAPS", "CAPS", "", 21),
        *letters("ASDFGHJKL"),
        *marks(Semicolon=";:", Quote="'\""),
        ("Enter", "Enter", "↵", "ENTER", "", 27),
    ],
    [
        ("ShiftLeft", "Shift", "SHIFT", "SHIFT", "", 27),
        *letters("ZXCVBNM"),
        *marks(Comma=",<", Period=".>", Slash="/?"),
        ("ShiftRight", "Shift", "SHIFT", "SHIFT", "", 33),
    ],
    [
        ("ControlLeft", "Ctrl", "CTRL", "CTL", "", 16),
        ("MetaLeft", "Super", "SUPER", "◆", "", 16),
        ("AltLeft", "Alt", "ALT", "ALT", "", 16),
        ("Space", "Space", "␣", "HYPRSTROKE", "  ", 73),
        ("ArrowLeft", "Left", "←", "←", "", 15),
        ("ArrowDown", "Down", "↓", "↓", "", 15),
        ("ArrowUp", "Up", "↑", "↑", "", 15),
        ("ArrowRight", "Right", "→", "→", "", 14),
    ],
]

BASE = ("ffddbe", "dc938a", "b7657e", "fffbdb", "7a3f56")
SHADOW = ("c7b6ec", "9d7fcd", "604781", "f8e2fe", "533a6e")
PLUM = ("786299", "543c74", "382a58", "c49bd6", "ffdcc6")
ROSE = ("fc745c", "c14952", "902c4c", "ffc083", "fff2b3")
LILAC = ("af8ad2", "8063ae", "583c7f", "edd1f7", "fff0ff")


def project(x, y, z):
    return round(24 + x + 0.7 * y), round(133 - 0.185 * x + y - z)


def slab(x, y, w, h, z0, z1, top, left, front):
    a, b, c, d = [project(u, v, z1) for u, v in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))]
    a0, c0, d0 = project(x, y, z0), project(x + w, y + h, z0), project(x, y + h, z0)
    poly(left, *a, *d, *d0, *a0)
    poly(front, *d, *c, *c0, *d0)
    poly(top, *a, *b, *c, *d)


def edge(x0, y0, x1, y1, z, c):
    path(c, 1, *project(x0, y0, z), *project(x1, y1, z))


def case():
    slab(-2, -2, 191, 61, -10, 5, INK, INK, INK)
    slab(0, 0, 187, 57, -8, 6, "fed59c", "ab5673", "744378")
    slab(0, 0, 187, 57, -5, 4, "ffd2a0", "e07d74", "c16278")
    edge(1, 57, 186, 57, -3, "ff9671")
    edge(0, 0, 0, 57, 5, PAPER)
    edge(1, 56, 185, 56, 4, "fff3ce")
    slab(3, 2, 181, 52, 2, 6, "261738", "82416a", "b47c87")


def caps():
    """Every key with its place on the board and its colors, back to front."""
    for j, row in enumerate(BOARD):
        x, y = 4, 3 + j * 10
        for i, (*key, w) in enumerate(row):
            colors = BASE if x < 100 - j * 5 else SHADOW
            if j == 0 or w > 12:
                colors = PLUM if i % 3 else LILAC
            if key[0] in ("Escape", "Enter", "Space", "ControlLeft"):
                colors = ROSE
            yield key, x, y, w, colors
            x += w


def cap(key, x, y, w, colors, drop=0, warmth=0, ring=None):
    legend = key[3]
    a, b, c, d, e = colors
    if legend == "HYPRSTROKE":
        e = "d95046"
    if warmth:
        a, b, c = mix(a, "ffc34f", warmth), mix(b, "f0702f", warmth), mix(c, "b03c35", warmth)
        d, e = "fff8d2", "54203d"
    slab(x, y, w - 2, 8, 6, 10 - drop, b, b, c)
    slab(x + 1, y, w - 4, 7, max(6, 8 - drop), 13 - drop, a, b, c)
    edge(x + 1, y, x + w - 3, y, 13 - drop, d)
    edge(x + 1, y + 1, x + 1, y + 5, 13 - drop, d)
    if ring:
        path(ring, 1, *top(x, y, w), *top(x, y, w)[:2])
    glyphs = [legend_face[c] for c in legend]
    x += w / 2 - sum(len(rows[0]) + 1 for rows in glyphs) / 2
    for rows in glyphs:
        half = len(rows[0]) // 2
        u, v = project(x + half, y + 3.5, 13 - drop)
        stamp(rows, u - half, v - 2, e)
        x += len(rows[0]) + 1


def top(x, y, w):
    """The four corners of a cap's top face: what you aim at."""
    corners = (x + 1, y), (x + w - 3, y), (x + w - 3, y + 7), (x + 1, y + 7)
    return [n for corner in corners for n in project(*corner, 13)]


def stamp(rows, x, y, c):
    for j, row in enumerate(rows):
        for i, bit in enumerate(row):
            if bit == "#":
                point(x + i, y + j, c)


def say(row, text, c, column=0):
    for i, letter in enumerate(text):
        if letter != " ":
            stamp(type_face[letter], 66 + 6 * (column + i), 4 + 9 * row, c)


def bubble(x, label, face):
    """One key of the overlay. x is its right edge; returns where the next one ends."""
    rows = [type_face[c] for c in label]
    w = sum(max(5, len(r[0])) + 1 for r in rows) + 7
    x -= w
    box(x - 1, 4, w + 2, 15, INK)
    box(x, 3, w, 17, INK)
    box(x, 6, w, 13, "a46575")
    box(x, 4, w, 12, face)
    box(x + 1, 4, w - 2, 1, "fff9d8")
    at = x + 4
    for r in rows:
        stamp(r, at, 7, INK)
        at += max(5, len(r[0])) + 1
    return x - 3


def mouse():
    cable = (165, 82, 183, 87, 200, 85, 206, 89, 210, 99, 224, 116, 243, 119, 255, 134)
    path(INK, 4, *cable)
    path("b36b91", 1, *cable)
    oval(267, 157, 20, 25, INK)
    oval(265, 155, 19, 24, "663464")
    oval(264, 152, 18, 23, "a66393")
    oval(264, 150, 17, 22, "db8fa4")
    oval(262, 149, 14, 20, "fabb9e")
    path("ffe7b7", 2, 248, 144, 250, 138, 255, 133, 260, 131)
    path("8b4e78", 1, 262, 129, 265, 145)
    rim(260, 134, 5, 9, 2, INK)
    box(261, 135, 3, 5, "e45267")
    box(261, 135, 1, 4, "ff9e78")
    path("ae546d", 1, 260, 158, 264, 161, 268, 156)


def cord():
    line = (72, 78, 63, 79, 54, 87, 54, 92, 62, 96, 90, 95, 110, 101, 118, 114)
    path(INK, 6, *line)
    path("c85960", 3, *line)
    path("ffb470", 1, *line)
    for i in range(7):
        x = 65 + i * 4
        path(INK, 4, x, 92, x + 3, 98)
        path("e36c68", 3, x, 92, x + 3, 98)
        point(x, 92, PAPER)


def evening():
    tint("ffb05e", 0.1, 0, 113, 53, 113, 211, 204, 141, 204)
    tint("ffb05e", 0.13, 0, 96, 15, 96, 200, 204, 180, 204)
    light(10, 40, 98, 114, "ff9153", 0.28)
    light(56, 126, 78, 42, "ffa052", 0.24)
    light(224, 159, 90, 56, "7e5de9", 0.27)
    light(274, 0, 113, 132, "73358c", 0.17)
    light(0, 203, 170, 55, "21112f", 0.78)


def lamplight():
    """evening() as one gain and one offset, so a single key gets exactly the light of the whole scene."""
    scene = image.copy()
    tones = []
    for c in ("black", "white"):
        image.paste(c, (0, 0, W, H))
        evening()
        tones.append(image.copy())
    image.paste(scene)
    low, gain = tones[0], ImageChops.subtract(tones[1], tones[0])
    return lambda picture, area=(0, 0, W, H): ImageChops.add(
        ImageChops.multiply(picture.crop(area), gain.crop(area)), low.crop(area)
    )


def different(a, b):
    r, g, b = ImageChops.difference(a, b).split()
    return ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v else 0)


# up, halfway, down, under the pointer
POSES = [{}, {"drop": 2}, {"drop": 4, "warmth": 0.62}, {"warmth": 0.22, "ring": "fffbe4"}]


def sprites(lit, bare, paw):
    """The atlas: a clean screen, the board without caps, and every key in its four poses."""
    atlas = Image.new("RGBA", (512, 420))
    screen = (62, 0, 207, 61)
    atlas.paste(bare.crop(screen), (0, 0))
    blank = Image.new("RGB", (W, H), "magenta")
    socket = Image.new("L", (W, H))
    u, v, shelf = 0, 172, 0
    table = []
    for key, x, y, w, colors in caps():
        area = (project(x, y, 10)[0], project(x + w - 3, y, 13)[1], project(x + w - 2, y + 8, 6)[0] + 1, project(x, y + 8, 6)[1] + 1)
        size = area[2] - area[0], area[3] - area[1]
        if u + 4 * size[0] > atlas.width:
            u, v, shelf = 0, v + shelf, 0
        shelf = max(shelf, size[1])
        table.append((key, top(x, y, w), (*area[:2], *size, u, v)))
        for pose in POSES:
            image.paste(blank)
            cap(key, x, y, w, colors, **pose)
            shape = different(image, blank)
            if not pose:
                socket = ImageChops.lighter(socket, shape)
            shape = ImageChops.subtract(shape, paw)
            atlas.paste(lit(image, area), (u, v), shape.crop(area))
            u += size[0]
    plate = socket.getbbox()
    atlas.paste(bare.crop(plate), (0, 64), ImageChops.subtract(socket, paw).crop(plate))
    atlas = atlas.crop((0, 0, atlas.width, v + shelf))
    atlas.save(ROOT / "hypr-keys.webp", lossless=True, method=6)
    return (*screen[:2], 145, 61, 0, 0), (*plate[:2], plate[2] - plate[0], plate[3] - plate[1], 0, 64), table


def publish(screen, plate, table):
    dump = partial(json.dumps, ensure_ascii=False, separators=(", ", ": "))
    lines = [
        "// Written by art-src/projects/hyprstroke.py: change the board there, not here.",
        "// Patches and sprites are [x, y, w, h, u, v]: a place in the scene, then one in art/projects/hypr-keys.webp.",
        f"export const screen = {dump(screen)};",
        f"export const plate = {dump(plate)};",
        "// The cat's foreleg in art/projects/hypr-cat.webp: rest, lift, slap, return, one below the other.",
        f"export const tap = {dump(TAP)};",
        "",
        "export const keys = [",
    ]
    for (code, name, label, _, chars), quad, sprite in table:
        fields = {"code": code, "name": name, "label": label, "chars": chars, "quad": quad, "sprite": sprite}
        lines.append("  { " + ", ".join(f"{k}: {dump(v)}" for k, v in fields.items()) + " },")
    lines += ["];", "", "export const glyphs = {"]
    for name, rows in type_face.items():
        width = max(5, len(rows[0]))
        bits = [int(row.ljust(width).replace(" ", "0").replace("#", "1"), 2) for row in rows]
        lines.append(f"  {dump(name)}: {dump([width, *bits])},")
    lines.append("};")
    (ROOT.parents[1] / "hyprstroke-keys.js").write_text("\n".join(lines) + "\n")


apartment()
monitor()
note()
fern()
mug()
cat_back()
mouse()
cord()
case()
bare = image.copy()
for key in caps():
    cap(*key)
lit = lamplight()
tap_atlas(lambda: image.paste(lit(image)))
unhidden = image.copy()
cat_front()
paw = different(image, unhidden)
image.paste(lit(image))
finished = image.copy()
publish(*sprites(lit, lit(bare), paw))
image.paste(finished)
say(1, "❯", "85ded1")
say(1, "cat", "fff3de", 2)
say(2, " /\\_/\\", "d6c4ea")
say(3, "( o.o )", "d6c4ea")
say(4, " > ^ <", "d6c4ea")
say(5, "❯", "85ded1")
box(78, 49, 5, 8, "ffb570")
at = 202
for label in "↵TAC":
    at = bubble(at, label, "ffb374" if label == "↵" else "fff3cc")
save("hyprstroke")

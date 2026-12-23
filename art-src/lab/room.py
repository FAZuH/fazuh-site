from math import cos, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageChops, ImageDraw

out = Path(__file__).resolve().parents[2] / "public/art/lab"
out.mkdir(exist_ok=True, parents=True)
rng = Random(76)
room = Image.new("RGB", (280, 280), "#251d39")
draw = ImageDraw.Draw(room, "RGBA")


def rgb(c):
    return tuple(bytes.fromhex(c))


def mix(c, d, t):
    return bytes(round(a + (b - a) * t) for a, b in zip(rgb(c), rgb(d))).hex()


def box(x, y, r, b, c):
    draw.rectangle((x, y, r, b), "#" + c)


def path(c, *points, w=1):
    draw.line(points, "#" + c, width=w, joint="curve")


def poly(c, *points):
    draw.polygon(points, "#" + c)


def oval(x, y, w, h, c):
    draw.ellipse((x - w, y - h, x + w, y + h), "#" + c)


def ramp(x, y, r, b, *colors):
    for j in range(y, b + 1):
        t = ((j - y) / (b - y)) * (len(colors) - 1)
        i = min(int(t), len(colors) - 2)
        path(mix(colors[i], colors[i + 1], t - i), (x, j), (r, j))


def glow(x, y, rx, ry, c):
    mask = Image.new("L", room.size)
    p = mask.load()
    for i in range(max(0, x - rx), min(280, x + rx + 1)):
        for j in range(max(0, y - ry), min(280, y + ry + 1)):
            t = max(0, 1 - ((i - x) / rx) ** 2 - ((j - y) / ry) ** 2)
            p[i, j] = round(255 * t**3)
    light = Image.new("RGB", room.size, "#" + c)
    room.paste(ImageChops.add(room, light), (0, 0), mask)


def cable(color, start, a, b, end, w=1):
    def point(t):
        s = 1 - t
        return tuple(
            round(s**3 * v + 3 * s**2 * t * l + 3 * s * t**2 * r + t**3 * z)
            for v, l, r, z in zip(start, a, b, end)
        )

    path(color, *(point(i / 96) for i in range(97)), w=w)


def skyline():
    ramp(0, 0, 108, 133, "3a2961", "a54e88", "f97676", "ffb265", "ffdda0")
    glow(43, 64, 63, 50, "592f13")
    oval(43, 65, 15, 15, "ffed99")
    oval(43, 64, 14, 14, "fff9c1")
    for x, y, length in [
        (-6, 20, 64),
        (53, 34, 55),
        (-8, 46, 43),
        (61, 59, 50),
        (-13, 71, 52),
        (27, 77, 64),
    ]:
        for _ in range(26):
            dx = rng.randrange(length)
            dy = round((dx / length) * 3 + rng.uniform(-1, 1))
            h = rng.randrange(1, 3 + round(4 * sin(dx / length * pi)))
            top = y + dy - h
            edge = x + dx
            box(edge, top, edge + 7, y + dy, "68255660")
            path("ffb271b0", (edge, top), (edge + 5, top))
        path("ffe49385", (x + 6, y + 4), (x + length + 9, y + 4))
    path("fff3a2", (28, 57), (43, 57))
    path("ffb879", (32, 69), (68, 69))
    path("ffde8a", (37, 72), (67, 72))
    for light, dark, y, h in [
        ("e98077", "a55a7b", 100, 23),
        ("ab5471", "633861", 109, 32),
        ("713858", "372841", 128, 38),
    ]:
        x = -4
        while x < 108:
            top, width = y - rng.randint(h // 2, h), rng.randint(3, 9)
            box(x, top, x + width, y + 9, dark)
            box(x, top, x + 1, y + 9, light)
            box(x + 1, top - 2, x + 3, top, dark)
            if rng.random() < 0.45:
                path(dark, (x + 2, top), (x + 2, top - 8))
            for i in range(x + 2, x + width, 2):
                for j in range(top + 2, y, 3):
                    if rng.random() < 0.3:
                        box(i, j, i, j + 1, rng.choice([light, "ffb175", "df6d72"]))
            x += width + 1
    for x, y, width in [(19, 68, 8), (71, 57, 10), (86, 71, 8)]:
        box(x, y, x + width, 119, "412743")
        box(x + 1, y - 3, x + width - 2, y, "4d2b48")
        path("4d2b48", (x + 3, y - 2), (x + 3, y - 11))
        path("ec976e", (x - 1, y), (x - 1, y + 26))
        for j in range(y + 2, 116, 3):
            path("76395b", (x, j), (x + width - 2, j))
            for i in range(x + 1, x + width - 1, 2):
                if rng.random() < 0.3:
                    box(i, j, i, j, "ffb373")
    for i in range(3):
        cable(
            "38233d",
            (-2, 42 + i * 4),
            (36, 64 + i * 2),
            (73, 57 + i * 3),
            (107, 31 + i * 5),
        )
    for x, y in [(52, 41), (57, 44), (45, 38)]:
        path("623252", (x - 2, y - 1), (x, y), (x + 1, y - 1))


def window():
    skyline()
    for x in [3, 64, 100]:
        box(x - 1, 0, x + 4, 126, "301931")
        box(x + 1, 0, x + 3, 124, "56203d")
        path("e65f47", (x, 23), (x, 125))
        path("ffac55", (x + 5, 0), (x + 5, 112))
    for y in [-24, -16, -8, 0, 8, 16, 24]:
        poly("321831", (0, y), (103, y + 20), (103, y + 25), (0, y + 5))
        path("73314b", (0, y + 1), (103, y + 21))
        path("e56553", (0, y + 5), (103, y + 25))
        path("ffbd79a6", (20, y + 9), (63, y + 17))
    for x in [14, 57, 85]:
        path("381732", (x, 0), (x, 27 + x // 5))
    path("2b172d", (85, 38), (85, 78))
    box(84, 78, 86, 82, "2d172e")
    path("f79b69", (84, 78), (84, 82))
    for y, c, w in [(108, "301731", 7), (108, "9e4150", 2), (106, "ff9760", 1)]:
        path(c, (0, y), (107, y + 19), w=w)
    glow(41, 67, 64, 70, "371607")


def walls():
    ramp(0, 0, 279, 232, "101025", "663450", "2b1f40", "1c182c")
    for i in range(111, 281, 24):
        box(i, 1, i + 1, 164, "211329")
        box(i + 2, 1, i + 3, 164, "773952")
    for h in (5, 12, 34, 41, 77):
        path("151325", (100, h + 18), (285, h - 16), w=4)
        path("7e435c", (100, h + 16), (285, h - 18))
    window()
    box(106, 0, 115, 157, "25162b")
    box(107, 0, 110, 140, "743748")
    box(110, 7, 111, 134, "9d4350")
    for x, w in [(116, 5), (266, 4), (275, 2)]:
        box(x, 0, x + w, 225, "191328")
        box(x + 1, 0, x + w - 1, 225, "4a3452")
        path("b45259", (x + 1, 0), (x + 1, 106))
        for y in range(8, 210, 29):
            box(x - 1, y, x + w + 1, y + 4, "110c22")
            box(x, y + 1, x + w, y + 2, "83607a")
    for i in range(8):
        start = (rng.randint(72, 135), -12)
        end = (rng.randint(180, 260), -4)
        depth = rng.randint(10, 55)
        cable("130f21", start, (168, depth), (187, depth), end, rng.randint(1, 3))
        cable("893b4e", start, (168, depth - 2), (187, depth - 2), end)
    for i in range(3):
        cable("0b0b1c", (235 + i * 5, -3), (222, 57), (278, 34), (283, 63 + i * 14), 3)
    box(104, 92, 122, 116, "120f20")
    box(105, 93, 119, 113, "6f3551")
    box(105, 93, 116, 112, "ae5457")
    box(107, 96, 114, 104, "4a2237")
    for x in [108, 112]:
        box(x, 98, x + 1, 100, "ffba6c")
        box(x, 106, x + 1, 110, "3f203b")
    for y in range(88, 139, 8):
        box(118, y, 121, y + 3, "2b162b")


def floor():
    ramp(0, 185, 279, 279, "251729", "7a364b", "281837")
    for x in range(-240, 280, 35):
        path("311729", (x, 279), (x + 246, 192), w=2)
        path("be5e504d", (x, 277), (x + 246, 190))
    for _ in range(130):
        x = rng.randrange(280)
        y = rng.randint(208, 280)
        dx = rng.randint(3, 16)
        path(rng.choice(["180f233f", "ad485139"]), (x, y), (x + dx, y - dx // 3))
    for x in [0, 44, 68, 103]:
        poly("ff795324", (x, 212), (x + 12, 212), (x + 122, 280), (x + 95, 280))
    poly("120f21ce", (120, 136), (280, 131), (280, 231), (163, 261), (103, 241))
    for i in range(4):
        tint = ["683652", "384266", "e77651", "7461ac"][i]
        for c, w in [("140e22", 5), (tint, 2)]:
            cable(
                c,
                (263 + i * 3, 128),
                (272 + i * 7, 224),
                (276, 241 + i * 5),
                (205 + i * 6, 246 + i * 4),
                w,
            )
            cable(
                c,
                (205 + i * 6, 246 + i * 4),
                (146, 256 + 5 * i),
                (149, 286),
                (252, 286),
                w,
            )
    cable("151027", (244, 219), (261, 255), (262, 278), (286, 263), 4)
    cable("7b3c68", (243, 219), (260, 255), (261, 278), (286, 263), 2)
    cable("0e0d20", (145, 206), (148, 269), (170, 279), (103, 284), 5)


def lamp():
    x = 97
    path("170e1f", (x, -2), (x, 40), w=3)
    path("b44040", (x - 1, 0), (x - 1, 41))
    box(92, 39, 102, 48, "1b1125")
    for y in range(40, 47, 3):
        box(93, y, 100, y + 1, "9b3942")
        box(94, y, 96, y + 1, "ff9e52")
    poly(
        "27132e",
        (90, 45),
        (104, 45),
        (108, 53),
        (117, 59),
        (117, 63),
        (77, 63),
        (77, 59),
        (86, 53),
    )
    poly("892e40", (90, 46), (103, 46), (107, 54), (115, 59), (80, 59), (87, 53))
    poly("db4639", (91, 46), (97, 46), (97, 54), (92, 58), (81, 58), (87, 53))
    path("ffba5c", (83, 57), (90, 52), (92, 47), (96, 47), w=2)
    path("ff9855", (105, 51), (107, 55), (113, 59))
    oval(97, 63, 20, 4, "812237")
    oval(97, 63, 19, 3, "ffa044")
    oval(97, 64, 13, 2, "ffe77c")
    oval(97, 65, 5, 6, "fff8c0")
    path("ffb035", (78, 60), (115, 60))
    poly("ff7d1d21", (79, 65), (115, 65), (154, 153), (54, 146))
    glow(97, 66, 52, 44, "893711")
    glow(97, 67, 20, 20, "a3581d")
    glow(100, 89, 28, 52, "4a1d05")


symbols = [
    [
        " ######### ",
        "#         #",
        "# ##  # # #",
        "#         #",
        " ######### ",
        "           ",
        " ######### ",
        "#         #",
        "# ##  # # #",
        "#         #",
        " ######### ",
    ],
    [
        " ######### ",
        "#         #",
        "# # # #   #",
        "#         #",
        "###########",
        "#         #",
        "#  ###    #",
        "#         #",
        "#  #####  #",
        "#         #",
        " ######### ",
    ],
    [
        "           ",
        " ####      ",
        "#    #     ",
        "#     #### ",
        "#         #",
        "###########",
        "#         #",
        "#         #",
        "#         #",
        " ######### ",
        "           ",
    ],
    [
        "    ###    ",
        " ## ### ## ",
        " ######### ",
        "  ##   ##  ",
        "###     ###",
        "###  #  ###",
        "###     ###",
        "  ##   ##  ",
        " ######### ",
        " ## ### ## ",
        "    ###    ",
    ],
    [
        "           ",
        "   ####    ",
        "  #    #   ",
        " #      ## ",
        " #        #",
        "#         #",
        "#    #    #",
        "#   ###   #",
        " ### # ### ",
        "     #     ",
        "     #     ",
    ],
    [
        "  #     #  ",
        "   #   #   ",
        "   #####   ",
        "#  #####  #",
        " #       # ",
        "  ### ###  ",
        "##### #####",
        "  ### ###  ",
        " #### #### ",
        "#  ## ##  #",
        "    # #    ",
    ],
]


def glyph(i, x, y, tint):
    for j, row in enumerate(symbols[i]):
        for k, value in enumerate(row):
            if value == "#":
                box(x + k, y + j, x + k, y + j, tint)


def save_symbols():
    mask = Image.new("L", (11, 11 * len(symbols)))
    for i, shape in enumerate(symbols):
        for y, row in enumerate(shape):
            for x, c in enumerate(row):
                if c == "#":
                    mask.putpixel((x, y + 11 * i), 255)
    image = Image.new("RGBA", mask.size, "white")
    image.putalpha(mask)
    image.resize((22, 22 * len(symbols)), Image.Resampling.NEAREST).save(out / "symbols.png")


def face(x, y, width, height, slope, paint):
    global draw
    plate = Image.new("RGB", (width, height), "#161427")
    draw = ImageDraw.Draw(plate, "RGBA")
    paint()
    draw = ImageDraw.Draw(room, "RGBA")
    for i in range(width):
        room.paste(plate.crop((i, 0, i + 1, height)), (x + i, y + round(i / slope)))


def screw(x, y):
    box(x - 1, y - 1, x + 1, y + 1, "100f1b")
    box(x - 1, y - 1, x, y, "896783")
    box(x, y, x, y, "d19392")


def vents(x, y, n, h, step=3):
    for k in range(x, x + step * n, step):
        box(k - 1, y + 1, k, y + h, "524463")
        box(k, y, k + 1, y + h - 1, "0d0e21")


def fan(x, y):
    box(x - 15, y - 15, x + 15, y + 15, "18152c")
    for r, c in [
        (15, "5f5472"),
        (14, "111122"),
        (13, "257591"),
        (12, "4ac5ca"),
        (11, "0b1220"),
    ]:
        oval(x, y, r, r, c)
    for n in range(7):
        a = n * 2 * pi / 7
        points = [
            (x + round(r * cos(a + b)), y + round(r * sin(a + b)))
            for r, b in [
                (3, 0),
                (6, 0.27),
                (10, 0.14),
                (10, -0.32),
                (8, -0.65),
                (6, -0.28),
            ]
        ]
        poly("324563", *points)
        path("38899c", *points[1:4])
    oval(x, y, 4, 4, "0a101d")
    oval(x, y, 3, 3, "328f9f")
    oval(x, y, 2, 2, "314765")
    box(x - 1, y - 2, x, y - 1, "76ffea")
    for i in (-14, 14):
        for j in (-14, 14):
            screw(x + i, y + j)


def disk(x, y):
    box(x, y, x + 12, y + 25, "0c0c1d")
    ramp(x + 1, y + 1, x + 10, y + 23, "504865", "2d2c4b", "242040")
    box(x + 1, y + 1, x + 9, y + 1, "867891")
    box(x + 2, y + 3, x + 9, y + 5, "12122b")
    box(x + 3, y + 3, x + 5, y + 4, "76efcb")
    for j in range(y + 7, y + 16, 3):
        path("121325", (x + 2, j), (x + 9, j))
        path("4f496c", (x + 2, j + 1), (x + 8, j + 1))
    box(x + 2, y + 17, x + 9, y + 21, "15152e")
    box(x + 2, y + 17, x + 8, y + 19, "746283")
    box(x + 3, y + 17, x + 6, y + 17, "bf9199")
    path("454361", (x + 1, y + 23), (x + 10, y + 23))


def patch_bay(y, count):
    box(9, y, 101, y + 8, "0a0b1b")
    box(12, y + 1, 100, y + 1, "37283e")
    for i in range(count):
        x = 13 + i * 8
        box(x, y + 2, x + 6, y + 6, "413853")
        box(x + 1, y + 3, x + 5, y + 5, "151020")
        box(x, y + 2, x + 1, y + 2, rng.choice(["554658", "fb7c57", "67e1bf"]))
    vents(16 + count * 8, y + 2, 27 - count * 8 // 3, 4)


def badge(i, x, y, c, tint):
    box(x - 18, y - 8, x + 10, y + 8, "111327")
    box(x - 9, y - 7, x + 8, y + 7, tint)
    glyph(i, x - 5, y - 5, c)
    box(x - 17, y - 2, x - 13, y + 2, "71627a")
    box(x - 16, y - 1, x - 14, y + 1, "232031")
    box(x - 16, y + 10, x + 9, y + 14, "141629")
    for led in (x - 14, x - 10, x - 6):
        box(led, y + 11, led + 1, y + 12, c)
    box(x - 1, y + 11, x + 7, y + 12, "5e526a")


def rack_front():
    ramp(0, 0, 111, 189, "96515c", "4b3451", "27253d", "44305a", "1a182c")
    box(7, 4, 104, 185, "090c1b")
    for x in [0, 104]:
        box(x + 1, 3, x + 5, 186, "3b3248")
        path("826079", (x + 1, 5), (x + 1, 178))
        path("120f23", (x + 6, 3), (x + 6, 184))
        for y in range(6, 186, 6):
            box(x + 3, y, x + 4, y + 2, "17132a")
        for y in [5, 37, 72, 99, 139, 183]:
            screw(x + 3, y)
    box(0, 0, 110, 1, "da746a")
    path("ffb470", (0, 0), (69, 0))
    path("ffc184", (1, 1), (1, 39))
    box(5, 184, 106, 188, "292339")
    path("62516b", (5, 184), (100, 184))
    for x in range(13, 94, 4):
        box(x, 186, x + 2, 187, "121124")
    for y, n in [(4, 7), (48, 5), (92, 8), (136, 5)]:
        patch_bay(y, n)
    for i, y, c in [
        (1, 27, "62ffe2"),
        (2, 71, "84d0ff"),
        (3, 115, "ffac65"),
        (0, 159, "7ffdec"),
    ]:
        ramp(9, y - 14, 101, y + 19, "493e5d", "23223a", "343350")
        path("857185", (9, y - 14), (100, y - 14))
        path("cd7871", (10, y - 14), (33, y - 14))
        badge(i, 28, y, c, "183142" if i != 3 else "462438")
        if i:
            box(11, y + 16, 97, y + 17, "151729")
            path("49415a", (13, y + 18), (97, y + 18))
    for y in [17, 30]:
        box(41, y, 99, y + 11, "141122")
        box(42, y + 1, 98, y + 9, "3b3449")
        box(42, y + 1, 96, y + 1, "706177")
        vents(45, y + 3, 11, 5)
        box(80, y + 2, 95, y + 8, "0d1421")
        for x in range(81, 94, 4):
            box(x, y + 3, x + 1, y + 4, rng.choice(["9efbe3", "43c78e", "267062"]))
            box(x, y + 6, x + 1, y + 6, "dca359")
    for x in range(43, 99, 14):
        disk(x, 60)
    box(42, 104, 73, 129, "0a0d19")
    box(44, 106, 71, 120, "462637")
    for j in range(108, 121, 3):
        path("6b3640", (44, j), (71, j))
    path(
        "ffdc83",
        (44, 115),
        (50, 115),
        (53, 110),
        (55, 118),
        (57, 113),
        (59, 115),
        (63, 115),
        (65, 111),
        (67, 115),
        (71, 115),
    )
    for x in range(45, 71, 5):
        box(x, 124, x + 2, 125, "f9775f")
    box(76, 104, 99, 129, "111124")
    for x in (76, 88):
        for y in (105, 117):
            box(x + 1, y, x + 10, y + 10, "5d4d63")
            box(x + 2, y + 1, x + 9, y + 6, "181329")
            box(x + 2, y + 8, x + 4, y + 9, "a3f1bb")
    for x, y, tint, end in [
        (88, 95, "cb664f", 83),
        (95, 96, "737de2", 94),
        (69, 95, "316889", 93),
    ]:
        cable("0e1023", (x, y), (107, y + 2), (107, 124), (end, 121), 4)
        cable(tint, (x, y - 1), (107, y), (107, 123), (end, 120), 2)
    fan(56, 163)
    fan(87, 163)
    for y in (14, 58, 102, 146):
        screw(12, y + 2)
        screw(36, y + 2)
    poly("ffa6710c", (2, 0), (47, 0), (11, 84), (2, 99))


beetle = [
    "  # # #   ",
    " #######  ",
    "####.####o",
    " #######  ",
    "  # # #   ",
]


def hunter_front():
    ramp(0, 0, 63, 27, "5a4a6e", "2a2740", "343350")
    path("857185", (0, 0), (63, 0))
    path("cd7871", (0, 0), (25, 0))
    badge(5, 20, 11, "c8f77a", "25401f")
    box(33, 2, 61, 18, "0a0d19")
    ramp(34, 3, 60, 17, "1a3d22", "0f2618")
    for x in range(38, 60, 6):
        path("24502c", (x, 3), (x, 17))
    for y in (6, 10, 14):
        path("24502c", (34, y), (60, y))
    for j, row in enumerate(beetle):
        for i, value in enumerate(row):
            if value != " ":
                tint = {"#": "b6f06a", ".": "3f7a2f", "o": "f4ffd0"}[value]
                box(42 + i, 8 + j, 42 + i, 8 + j, tint)
    for x, d in [(39, 1), (54, -1)]:
        for y, e in [(5, 1), (15, -1)]:
            path("ff9d57", (x + 3 * d, y), (x, y), (x, y + 2 * e))
    for x in range(34, 62, 3):
        box(x, 20, x, 20, rng.choice(["c8f77a", "2c4a2c", "ff9662"]))
    for x in range(34, 62):
        for y in range(22, 26):
            box(x, y, x, y, "ffb347" if (x + y) % 6 < 3 else "1b1125")
    path("ffad64", (0, 0), (0, 25))
    path("120f21", (0, 27), (63, 27))


def hunter_side():
    ramp(0, 0, 17, 27, "a04f62", "5e3552", "2f2140")
    for y in range(8, 20, 3):
        path("321d34", (4, y), (13, y))
        path("b4606480", (4, y + 1), (13, y + 1))


def hunter():
    for c, dy, w in [("101121", 1, 3), ("964b60", 0, 1)]:
        cable(c, (176, 36 + dy), (164, 36 + dy), (182, 50 + dy), (160, 49 + dy), w)
    poly("120c1dd0", (169, 43), (191, 55), (257, 44), (257, 38), (191, 50))
    for x, y in [(174, 42), (193, 51), (248, 42)]:
        box(x, y, x + 3, y + 2, "0c0a17")
    poly("60445e", (173, 14), (191, 24), (254, 13), (236, 3))
    for x in range(204, 236, 5):
        path("39273f", (x - 8, 17 - (x - 204) // 6), (x, 21 - (x - 204) // 6))
    face(173, 14, 18, 28, 1.8, hunter_side)
    face(191, 24, 64, 28, -6, hunter_front)
    path("ed805e", (173, 14), (191, 24), (254, 13))
    glow(211, 32, 20, 17, "1f3d08")
    glow(238, 25, 26, 20, "14300a")


def rack():
    for x, y in [(122, 217), (155, 245), (248, 227)]:
        box(x, y, x + 10, y + 9, "0b0c1d")
        box(x + 1, y + 5, x + 4, y + 7, "543149")
    poly("0d0b1d", (116, 42), (226, 22), (265, 41), (265, 231), (152, 253), (116, 232))
    poly("744357", (117, 43), (226, 23), (263, 42), (151, 61))
    path("f47958", (117, 43), (226, 23), (262, 42))
    for i in range(3, 28, 4):
        path("39273f", (123 + i, 44 + i // 2), (222 + i, 26 + i // 2), w=2)
    poly("372544", (118, 44), (151, 61), (151, 250), (118, 230))
    poly("85405a", (119, 46), (149, 62), (149, 188), (119, 142))
    poly("632f4b", (119, 65), (150, 79), (149, 144), (119, 100))
    for x in [120, 124, 143, 148]:
        path("2d2036", (x, 46 + (x - 119) // 2), (x, 230 + (x - 119) // 2))
        path("9d495c", (x - 1, 46 + (x - 119) // 2), (x - 1, 159))
    for y in range(63, 100, 5):
        path("f479583c", (126, y), (140, y + 7), w=2)
        path("321d34", (126, y + 1), (140, y + 8), w=2)
    path("ffad64", (117, 44), (150, 61), (150, 156))
    path("ffad64", (118, 44), (118, 117))
    path("e35a4a", (119, 47), (119, 118))
    face(151, 61, 112, 190, -6, rack_front)
    for x, y in [(179, 83), (179, 127), (179, 171), (179, 215)]:
        glow(x, y, 20, 17, "053c43" if y != 171 else "5f2305")
    glow(224, 212, 55, 37, "09334a")
    glow(139, 64, 51, 71, "562009")
    for x, y in [(111, -2), (129, 0), (140, -2)]:
        cable("170e24", (x, y), (136, 37), (201, -2), (213, 34), 3)
    hunter()


def singapore():
    ramp(0, 0, 73, 49, "b46360", "5d3847", "4b2b3e", "371d31")
    path("ffbc75", (0, 0), (73, 0))
    box(2, 2, 71, 47, "271e38")
    box(3, 3, 70, 46, "573348")
    box(4, 4, 69, 41, "16152c")
    box(5, 4, 68, 42, "19162c")
    ramp(6, 5, 67, 40, "102039", "384074", "e16d83", "2b325b")
    for i in range(20):
        x, y = rng.randint(6, 67), rng.randint(6, 27)
        box(x, y, x, y, "789ab0")
    oval(45, 14, 6, 6, "ffa46f")
    oval(45, 14, 5, 5, "ffce8d")
    for x in range(6, 67, 3):
        y = rng.randrange(23, 30) if x > 35 else rng.randrange(18, 30)
        box(x, y, x + 2, 32, "30244b")
        path("574567", (x, y + 1), (x, 31))
        for k in range(y + 2, 32, 3):
            box(x + 1, k, x + 1, k, rng.choice(["e1908f", "61e2e1", "3881a3"]))
    for x in (36, 45, 54):
        poly("131f3a", (x, 17), (x + 5, 17), (x + 5, 32), (x - 2, 32))
        path("6aeada", (x, 18), (x - 2, 32))
        path("0695b1", (x + 4, 17), (x + 4, 32))
        for k in range(20, 30, 2):
            path("69b0c9", (x + 1, k), (x + 2, k))
    poly("18203b", (31, 17), (60, 14), (63, 13), (61, 16), (56, 17), (35, 20))
    path("a0fff1", (31, 16), (58, 14), (63, 12))
    path("ffa472", (36, 18), (59, 16))
    path("7cefd6", (6, 33), (67, 33))
    ramp(6, 34, 67, 40, "273b63", "12364d")
    for i in range(55):
        x, y = rng.randint(7, 63), rng.randint(34, 39)
        path(rng.choice(["1e7da0", "6ab3bf", "805d85", "f29980"]), (x, y), (x + 2, y))
    glyph(4, 10, 7, "8dfde1")
    poly("a0eaff13", (6, 5), (35, 5), (7, 34), (6, 34))
    for x in [5, 9, 13]:
        box(x, 44, x + 1, 45, "a05a5b")
    box(60, 44, 65, 45, "1a1326")
    box(61, 44, 63, 45, "71ffca")
    box(5, 47, 68, 47, "79414e")
    path("d37757", (1, 1), (1, 44))


def desktop():
    poly("1d1125", (0, 155), (66, 170), (66, 256), (39, 265), (0, 256))
    for y in (169, 190, 211, 232):
        poly("512338", (0, y), (41, y + 10), (41, y + 29), (0, y + 19))
        path("7c3746", (0, y + 1), (40, y + 11))
        for dy in [5, 12, 16]:
            path("3e2133", (0, y + dy), (39, y + dy + 9))
        poly("29192d", (8, y + 8), (31, y + 13), (31, y + 18), (8, y + 14))
        path("bf574b", (10, y + 9), (29, y + 13), w=2)
        path("eb8554", (10, y + 8), (20, y + 10))
    poly("41213d", (44, 175), (64, 171), (64, 254), (44, 261))
    path("863c47", (43, 181), (43, 261))
    for x, c in [
        (47, "180f23"),
        (56, "25152e"),
        (67, "b84c44"),
        (78, "325367"),
        (89, "ff9851"),
    ]:
        cable("150f20", (x, 164), (x + 7, 228), (120, 190), (137, 232), 4)
        cable(c, (x, 164), (x + 8, 226), (120, 189), (137, 231), 2)
    poly("522639", (-4, 120), (130, 147), (130, 170), (54, 190), (0, 176))
    poly("281427", (55, 181), (130, 160), (130, 170), (55, 191))
    poly("99504f", (0, 120), (130, 148), (130, 160), (55, 181), (0, 168))
    for i in range(140):
        x, y = rng.randrange(3, 116), rng.randrange(126, 165)
        path(rng.choice(["ff915444", "411b2e54"]), (x, y), (x + 12, y + 3))
    for y in range(167, 176, 3):
        path("863442", (0, y), (54, y + 13))
    path("fe9255", (0, 167), (55, 180), (130, 160), w=2)
    path("ea6951", (0, 170), (55, 183), (130, 163))
    poly("382035", (6, 145), (81, 154), (115, 152), (71, 172), (0, 153))
    poly("1b162a", (11, 98), (30, 93), (101, 105), (101, 150), (84, 161), (9, 149))
    poly("d57b64", (10, 98), (32, 94), (101, 106), (82, 112))
    path("ffb85d", (12, 98), (31, 94), (101, 106))
    for i in range(8):
        path("683147", (39 + 4 * i, 97 + i), (31 + 4 * i, 100 + i))
    poly("45243c", (83, 112), (100, 107), (100, 149), (83, 159))
    for y in range(113, 132, 3):
        path("1f172e", (87, y), (98, y - 3))
    path("cc6550", (84, 110), (100, 106), (100, 144))
    face(9, 99, 74, 50, 6, singapore)
    glow(39, 132, 64, 52, "023946")
    poly("18152b", (14, 159), (36, 155), (84, 164), (85, 167), (61, 175), (14, 164))
    poly("75617a", (14, 159), (36, 155), (84, 164), (61, 171))
    for i in range(4):
        for j in range(11):
            x, y = 34 - 5 * i + 4 * j, 156 + 2 * i + j
            c = "7cd8d1" if j == 10 else "332338"
            path(c, (x, y), (x + 2, y))
    path("df936b", (28, 165), (43, 168))
    oval(99, 158, 12, 3, "4e2335")
    oval(108, 149, 5, 5, "351b30")
    oval(108, 149, 4, 4, "ffaa61")
    oval(108, 149, 2, 3, "512735")
    box(91, 144, 106, 156, "602034")
    oval(99, 156, 7, 2, "692337")
    box(92, 145, 100, 156, "cc4b40")
    box(92, 145, 94, 155, "ff8e4e")
    box(104, 144, 105, 155, "ea6746")
    oval(99, 143, 8, 3, "ffd083")
    oval(99, 143, 6, 2, "5f2632")
    path("ad4140", (94, 144), (101, 144))
    path("ffe0a0", (95, 149), (97, 151), (100, 148), w=2)
    glow(109, 130, 48, 57, "4a1e04")
    for x in (8, 15):
        cable("0e0d1f", (x, 164), (6, 196), (25, 202), (13, 245), 2)
    cable("0e0c1c", (-9, 180), (12, 149), (41, 176), (20, 209), 6)
    cable("754054", (-8, 181), (12, 151), (40, 174), (21, 209), 2)
    for x, y in [(4, 210), (21, 204)]:
        oval(x, y, 8, 14, "151021")
        oval(x + 3, y, 6, 12, "704061")
        oval(x + 4, y, 6, 10, "3b2848")
        oval(x + 3, y, 4, 7, "251f39")
        path("e37351", (x + 5, y - 6), (x + 8, y - 4), (x + 8, y + 2))


def switch():
    for y, c in [(119, "1e1b33"), (123, "793f4e"), (125, "b44f4a")]:
        cable("100f24", (113, y - 7), (115, 150), (146, 119), (116, 176), 4)
        cable(c, (113, y - 7), (115, 150), (146, 119), (116, 176), 2)
    poly("120e20", (98, 172), (130, 165), (146, 171), (146, 191), (108, 200), (97, 195))
    poly("6f4c60", (99, 172), (129, 166), (144, 171), (109, 179))
    poly("25213d", (109, 179), (144, 172), (144, 189), (109, 197))
    path("cf7661", (99, 172), (109, 179), (144, 171))
    for x in range(112, 142, 5):
        y = 184 - (x - 112) // 5
        box(x, y, x + 3, y + 5, "090e20")
        box(x, y + 2, x + 3, y + 4, "5e587c")
        box(x, y - 3, x + 1, y - 2, rng.choice(["77ffd5", "ff9353"]))
    for x in range(112, 144, 4):
        y = 193 - (x - 112) // 5
        box(x, y, x + 1, y + 1, "0e1322")


def leaf(x, y, dx, dy, shade):
    poly(
        "111626",
        (x, y),
        (x + dx // 2 - 3, y + dy // 2),
        (x + dx, y + dy),
        (x + dx // 2 + 3, y + dy // 2 + 1),
    )
    mid, tip = [
        ("24484b", "527156"),
        ("226160", "729761"),
        ("5c4c40", "de9951"),
        ("26374a", "3e6964"),
    ][shade]
    poly(
        mid,
        (x, y),
        (x + dx // 2 - 2, y + dy // 2),
        (x + dx, y + dy - 1),
        (x + dx // 2 + 2, y + dy // 2 + 1),
    )
    path(tip, (x, y), (x + dx // 2 - 1, y + dy // 2), (x + dx, y + dy - 1))


def vine(x, y, length, away):
    for j in range(length):
        nx = x + rng.randint(-4, 3) + away
        ny = y + rng.randint(3, 6)
        path("25303b", (x, y), (nx, ny), w=2)
        path("885445", (x, y), (nx, ny))
        leaf(
            x,
            y,
            rng.choice([-1, 1]) * rng.randint(4, 9),
            rng.randint(7, 14),
            rng.randrange(4),
        )
        x, y = nx, ny


def plants():
    poly("201a2c", (136, 29), (168, 29), (165, 45), (139, 43))
    poly("ab4343", (138, 30), (166, 30), (163, 43), (141, 42))
    box(134, 27, 168, 32, "ce5845")
    box(136, 29, 141, 31, "ff9c53")
    for x in range(141, 163, 6):
        path("672c38", (x, 34), (x + 1, 42))
    for i in range(14):
        x = rng.randint(127, 176)
        y = rng.randint(3, 21)
        path("3c3f44", (152, 29), (x, y), w=2)
        leaf(x, y, rng.randint(-7, 10), rng.randint(8, 15), rng.choice([0, 1, 3]))
    for x in range(133, 171, 4):
        leaf(
            x,
            rng.randint(15, 22),
            rng.randint(-9, 10),
            rng.randint(10, 18),
            rng.choice([0, 1, 2]),
        )
    vine(136, 24, 7, -1)
    vine(147, 25, 5, -1)
    vine(162, 23, 4, 0)
    vine(5, -2, 14, 1)
    vine(20, 1, 9, -1)
    vine(272, -6, 22, 1)
    vine(263, 0, 5, 0)
    for x, y in [(67, 53), (72, 52), (77, 51)]:
        cable("1e1225", (x, 50), (x - 3, 76), (x + 5, 91), (x, 108))


def wires():
    for x, y, dx, dy, c in [
        (116, 170, -6, 11, "2b626f"),
        (111, 171, 20, 8, "5e3354"),
        (82, 173, -25, 17, "5d3754"),
        (75, 174, 3, 16, "433568"),
    ]:
        cable("0f0c20", (x, y), (x + dx, 216), (99, 202 + dy), (153, 222 + dx), 4)
        cable(c, (x, y), (x + dx, 216), (99, 202 + dy), (153, 222 + dx), 2)
    for y in (137, 148, 162):
        box(119, y - 2, 141, y + 1, "312039")
        path("a35c62", (118, y - 2), (140, y - 2))
        screw(139, y)
    for x in (63, 72):
        cable("130e22", (x, 179), (x + 4, 204), (97, 189), (92, 228), 4)
        cable("50283c", (x, 179), (x + 4, 204), (97, 189), (92, 228))
    glow(124, 182, 26, 15, "08252d")
    for y in [111, 219]:
        box(267, y - 2, 277, y + 2, "211833")
        path("7e5368", (267, y - 2), (277, y - 2))
    path("ff865b65", (149, 121), (149, 210))
    for x, y in [(145, 67), (145, 118), (148, 219), (145, 234)]:
        screw(x, y)
    for x in range(215, 249, 5):
        path("844155", (x, 260), (x + 7, 258))
    for x, y, c in [(267, 49, "19172c"), (266, 123, "29213e")]:
        cable("0c0b1c", (x, y), (275, y), (270, y + 75), (279, y + 72), 5)
        cable(c, (x, y), (275, y), (270, y + 75), (279, y + 72), 3)


def cat():
    for color, w, h in [
        ("171122", 76, 25),
        ("672d43", 72, 23),
        ("a34246", 69, 22),
        ("452039", 65, 20),
        ("9a3943", 61, 18),
        ("e07450", 59, 17),
        ("5c2439", 55, 16),
    ]:
        oval(84, 251, w, h, color)
    for y in range(234, 270, 3):
        for side in (-1, 1):
            dx = round((1 - ((y - 251) / 23) ** 2) ** 0.5 * 65)
            x = 84 + dx * side
            path("da624d", (x - 1, y), (x + 1, y + 1))
            path("3a1c33", (x + side * 4, y), (x + side * 5, y + 1))
    oval(87, 247, 53, 15, "281327")
    oval(97, 235, 38, 23, "35172b")
    oval(97, 234, 37, 22, "914044")
    oval(97, 231, 36, 19, "d06138")
    oval(96, 227, 34, 15, "f78b42")
    oval(93, 224, 29, 12, "ffad4f")
    path("ffe393", (73, 216), (85, 212), (99, 212), (111, 214), (117, 216), w=2)
    for x, y in [(82, 216), (92, 213), (102, 213), (113, 215), (122, 219)]:
        poly(
            "b34a32",
            (x, y),
            (x + 5, y + 1),
            (x + 3, y + 6),
            (x + 4, y + 11),
            (x, y + 7),
            (x - 1, y + 5),
        )
        path("e47038", (x + 1, y), (x + 4, y))
    poly("ffbd68", (93, 232), (109, 237), (110, 247), (97, 252), (79, 249))
    oval(110, 238, 15, 13, "bd533a")
    oval(110, 236, 13, 11, "ed7436")
    path("f7a047", (99, 234), (106, 227), (114, 227), (120, 230), w=2)
    for y in (232, 238, 244):
        path("aa3f31", (121, y), (115, y + 1), (112, y - 1), w=2)
    for c, w, y in [
        ("401628", 13, 253),
        ("a63e2e", 11, 252),
        ("fa7d33", 8, 251),
        ("ffb948", 3, 249),
    ]:
        cable(c, (130, 234), (149, 261), (101, y + 9), (94, y), w)
    for x, y in [(106, 254), (115, 254), (125, 252), (132, 247)]:
        path("90362c", (x, y - 4), (x + 2, y), (x, y + 4), w=3)
    oval(98, 252, 8, 5, "ffaf52")
    oval(94, 251, 5, 4, "ffdfa2")
    for x, y in [(47, 253), (76, 256)]:
        oval(x + 5, y + 1, 11, 7, "6b2835")
        oval(x + 6, y - 1, 11, 6, "ec6a35")
        oval(x + 1, y, 8, 5, "ffcf81")
        oval(x, y - 1, 6, 4, "ffe9b1")
        for dx in (-4, 0):
            path("d37543", (x + dx, y + 2), (x + dx + 1, y + 4))
    oval(66, 237, 24, 17, "5c2331")
    oval(65, 236, 23, 16, "d86132")
    oval(66, 234, 22, 15, "fa9338")
    for x, d in [(45, 1), (85, -1)]:
        poly(
            "5f2630",
            (x - 2 * d, 232),
            (x - 2 * d, 211),
            (x + 3 * d, 211),
            (x + 16 * d, 223),
        )
        poly("fd913c", (x, 233), (x, 212), (x + 15 * d, 225))
        poly("ad3d34", (x + 2 * d, 229), (x + 2 * d, 217), (x + 10 * d, 224))
        poly("f5684b", (x + 3 * d, 227), (x + 3 * d, 221), (x + 8 * d, 225))
        path("ffca62", (x, 226), (x, 212), (x + 3 * d, 213), (x + 11 * d, 220))
    oval(65, 233, 16, 13, "ffa23e")
    for x, y in [(54, 222), (62, 219), (71, 220)]:
        poly("b3462d", (x, y), (x + 5, y), (x + 3, y + 10), (x + 1, y + 7))
        path("de5932", (x, y), (x + 5, y))
    for x, d in [(43, 1), (87, -1)]:
        for y in (232, 237):
            poly("ac3d2c", (x, y - 1), (x + 7 * d, y + 1), (x, y + 3))
    oval(65, 244, 15, 7, "ffbc6b")
    oval(65, 244, 11, 6, "ffe7a7")
    poly("ffe7a7", (60, 241), (65, 233), (70, 241))
    for x in [56, 74]:
        path("4b2030", (x - 3, 235), (x - 2, 237), (x + 2, 237), (x + 3, 235), w=2)
        path("fc7350", (x - 2, 240), (x + 2, 240), w=2)
    path("9a3730", (63, 240), (65, 242), (67, 240), (63, 240))
    path("6c2933", (61, 244), (63, 245), (65, 243), (67, 245), (69, 244))
    for x, d in [(52, -1), (78, 1)]:
        path("ffe5a2", (x, 241), (x + 13 * d, 239))
        path("ffd681", (x, 243), (x + 13 * d, 245))
    glow(70, 220, 68, 35, "391803")


def finish():
    for x, y in [(53, 95), (87, 90), (117, 109), (137, 55), (41, 211), (103, 215)]:
        box(x, y, x, y, "ffab50")
    poly("ff993608", (0, 48), (71, 52), (230, 201), (199, 215))
    poly("ff932809", (0, 56), (24, 61), (167, 208), (145, 208))
    glow(62, 94, 109, 127, "201004")
    glow(167, 124, 91, 115, "060211")
    glow(221, 228, 84, 50, "02091e")
    glow(131, 245, 140, 28, "170208")
    for x in range(280):
        for y in range(280):
            shade = min(
                0.65, (max(abs(x - 140), abs(y - 130)) / 189) ** 5 + (y / 335) ** 8
            )
            if shade > 0.015:
                box(x, y, x, y, f"0e0922{int(shade * 255):02x}")


if __name__ == "__main__":
    walls()
    floor()
    rack()
    plants()
    lamp()
    desktop()
    wires()
    switch()
    cat()
    finish()
    save_symbols()
    room.save(out / "room.webp", lossless=True, method=6)

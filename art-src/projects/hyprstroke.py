from bench import (
    INK,
    PAPER,
    box,
    desk,
    light,
    mix,
    oval,
    path,
    paw,
    point,
    poly,
    rim,
    rng,
    save,
    tabby,
    tint,
    wash,
    windows,
)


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
    oval(141, 86, 66, 6, "45203e")
    rim(99, 78, 85, 11, 3, INK)
    rim(100, 78, 82, 9, 3, "703c65")
    rim(101, 76, 78, 8, 2, "d38b8a")
    box(104, 83, 67, 1, "ffb288")
    poly("43224c", 119, 65, 154, 65, 163, 82, 112, 82)
    poly("865273", 121, 67, 149, 67, 154, 81, 116, 81)
    path("ef9379", 1, 119, 66, 114, 81, 154, 81)
    rim(57, -13, 174, 87, 8, INK)
    rim(58, -14, 172, 86, 8, "4f2c56")
    rim(58, -15, 166, 86, 7, "9e5674")
    rim(59, -16, 160, 85, 6, "ee9d8a")
    rim(59, -17, 157, 84, 5, "ffc497")
    box(59, 0, 2, 62, PAPER)
    box(61, 0, 2, 64, "ffe0a3")
    box(219, 0, 2, 66, "b66a7c")
    for i in range(226, 230, 2):
        box(i, 28, 1, 23, "281e3c")
    rim(65, -12, 146, 72, 4, "94546e")
    rim(67, -12, 143, 71, 4, INK)
    wash(69, 0, 139, 54, "573578", "ec6997")
    light(118, 20, 60, 50, "ff746d", 0.92)
    oval(117, 18, 16, 16, "ffb369")
    oval(117, 17, 15, 15, "fff199")
    for _ in range(59):
        x, y = rng.randrange(70, 202), rng.randrange(24)
        point(x, y, rng.choice(["e8a0d3", "ffedd7", "a067b3"]))
    for j in (15, 19, 23, 24):
        box(99, j, 36, 1, "ff9579")
    for j, shade in [(28, "b360ad"), (33, "774799"), (39, "432e77")]:
        heights = [rng.randrange(j - 17, j + 1) for i in range(16)]
        poly(shade, 69, 43, *(n for i, k in enumerate(heights) for n in (69 + i * 9, k)), 207, j, 207, 43)
    wash(69, 40, 139, 16, "d25eb0", "44326c")
    for _ in range(150):
        x, y = rng.randrange(69, 201), rng.randrange(40, 56)
        box(x, y, rng.randrange(1, 7), 1, rng.choice(["9b549d", "614697", "ee79ad"]))
    for y in range(41, 56, 2):
        box(116 - rng.randrange(3, 11), y, rng.randrange(9, 17), 1, "ffb16a")
    for x in [71, 74, 79, 86, 91, 185, 189, 195, 200, 205]:
        y = rng.randrange(14, 37)
        box(x, y, 1, 46 - y, "281f51")
        for dy in range(3, 24, 4):
            half = min(6, dy // 3)
            poly("281f51", x, y + dy - 3, x - half, min(y + dy + 3, 48), x + half, min(y + dy + 2, 48))
    tint("ffd4cb", 0.16, 146, 0, 164, 0, 132, 55, 115, 55)
    tint("ffd4cb", 0.09, 166, 0, 171, 0, 140, 55, 134, 55)
    path("534177", 1, 69, 54, 71, 56, 206, 56, 207, 55)
    box(74, 62, 3, 2, "9d5769")
    box(79, 62, 6, 2, "da776d")
    for i in range(5):
        box(174 + 5 * i, 63, 4, 2, "804259")
        box(174 + 5 * i, 62, 4, 1, "e89774")
    box(201, 62, 4, 2, "188980")
    box(201, 62, 3, 1, "83ffe1")
    poly("9d6449", 189, 48, 212, 46, 213, 70, 191, 74)
    poly("ffcf62", 188, 47, 211, 45, 212, 67, 190, 72)
    poly("fff598", 188, 46, 211, 44, 211, 49, 189, 51)
    path("cb5938", 2, 196, 57, 199, 54, 202, 56, 204, 54, 206, 55, 206, 58, 202, 63, 196, 57)
    poly("fa7859", 198, 56, 205, 55, 202, 61)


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


def cat():
    oval(244, 101, 49, 9, "502444")
    oval(269, 79, 39, 36, INK)
    oval(269, 78, 38, 35, "bc5340")
    oval(263, 77, 33, 32, "f89243")
    for x, y in [(273, 65), (271, 73), (269, 81)]:
        poly("9d3933", x, y, x + 11, y - 5, x + 12, y + 2)
    oval(246, 84, 18, 20, "ffca7d")
    oval(242, 84, 14, 18, "ffedb3")
    tabby(244, 57)
    path("b84a35", 5, 230, 75, 239, 79, 248, 79, 257, 75)
    oval(238, 82, 4, 4, "7b333d")
    oval(237, 81, 3, 3, "ffbe40")
    box(235, 80, 3, 1, PAPER)
    box(237, 82, 2, 2, "ac5731")
    paw(261, 106)


def reach():
    path(INK, 18, 239, 91, 218, 103)
    path("df623a", 16, 239, 90, 218, 102)
    path("ffb053", 14, 238, 89, 217, 100)
    path("ffdc85", 2, 233, 85, 216, 95)
    path("bf4935", 2, 230, 88, 236, 95)
    path("d55437", 2, 225, 91, 230, 98)
    paw(214, 103)


def keyboard():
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

    slab(-2, -2, 191, 61, -10, 5, INK, INK, INK)
    slab(0, 0, 187, 57, -8, 6, "fed59c", "ab5673", "744378")
    slab(0, 0, 187, 57, -5, 4, "ffd2a0", "e07d74", "c16278")
    edge(1, 57, 186, 57, -3, "ff9671")
    edge(0, 0, 0, 57, 5, PAPER)
    edge(1, 56, 185, 56, 4, "fff3ce")
    slab(3, 2, 181, 52, 2, 6, "261738", "82416a", "b47c87")
    base = ("ffddbe", "dc938a", "b7657e", "fffbdb", "925367")
    shadow = ("c7b6ec", "9d7fcd", "604781", "f8e2fe", "6d4d82")
    plum = ("786299", "543c74", "382a58", "c49bd6", "ffcfba")
    rose = ("fc745c", "c14952", "902c4c", "ffc083", "fff2b3")
    lilac = ("af8ad2", "8063ae", "583c7f", "edd1f7", "f3d4fa")
    rows = [
        [12] * 13 + [24],
        [18] + [12] * 12 + [18],
        [21] + [12] * 11 + [27],
        [27] + [12] * 10 + [33],
        [16, 16, 16, 73, 15, 15, 15, 14],
    ]
    for j, row in enumerate(rows):
        x, y = 4, 3 + j * 10
        for i, w in enumerate(row):
            colors = base if (x < 100 - j * 5) else shadow
            if j == 0 or w > 12:
                colors = plum if i % 3 else lilac
            if (i, j) in ((0, 0), (12, 2), (3, 4)):
                colors = rose
            if i == 0 and j == 4:
                colors = rose
            a, b, c, d, e = colors
            slab(x, y, w - 2, 8, 6, 10, b, b, c)
            slab(x + 1, y, w - 4, 7, 8, 13, a, b, c)
            edge(x + 1, y, x + w - 3, y, 13, d)
            edge(x + 1, y + 1, x + 1, y + 5, 13, d)
            if w < 22:
                u, v = project(x + w * 0.5 - 1, y + 3, 13)
                box(u - 1, v, 3, 1, e)
                if (i + j) % 2:
                    point(u - 1, v + 1, e)
                if i % 3:
                    point(u + 1, v - 1, e)
            elif w < 40:
                edge(x + 5, y + 4, x + w - 8, y + 4, 13, e)
            elif w > 40:
                edge(x + 28, y + 4, x + 40, y + 4, 13, d)
            x += w


def mouse():
    cable = (165, 79, 183, 84, 200, 82, 206, 87, 210, 98, 224, 116, 243, 119, 255, 134)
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


apartment()
monitor()
fern()
mug()
cat()
mouse()
cord = (79, 73, 68, 75, 55, 86, 55, 91, 63, 95, 90, 94, 110, 100, 118, 114)
path(INK, 6, *cord)
path("c85960", 3, *cord)
path("ffb470", 1, *cord)
for i in range(7):
    x = 65 + i * 4
    path(INK, 4, x, 91, x + 3, 97)
    path("e36c68", 3, x, 91, x + 3, 97)
    point(x, 91, PAPER)
keyboard()
reach()
tint("ffb05e", 0.1, 0, 113, 53, 113, 211, 204, 141, 204)
tint("ffb05e", 0.13, 0, 96, 15, 96, 200, 204, 180, 204)
light(10, 40, 98, 114, "ff9153", 0.28)
light(56, 126, 78, 42, "ffa052", 0.24)
light(224, 159, 90, 56, "7e5de9", 0.27)
light(274, 0, 113, 132, "73358c", 0.17)
light(0, 203, 170, 55, "21112f", 0.78)
save("hyprstroke")

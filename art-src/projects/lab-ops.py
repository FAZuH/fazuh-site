from bench import (
    INK,
    PAPER,
    box,
    desk,
    light,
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

BLACK = "0d1126"
IRON = "222c4b"
TEAL = "39818c"
MINT = "98ffe2"
GOLD = "ffb054"


def skyline():
    wash(0, 0, 280, 110, "251857", "ca537d")
    light(94, 46, 147, 92, "ff7651", 0.65)
    for _ in range(120):
        point(rng.randrange(280), rng.randrange(52), rng.choice(["ad739f", "ffa378", "fbb481"]))
    for x, y, w in [(79, 35, 100), (105, 28, 71), (4, 27, 50), (203, 18, 64), (2, 40, 80)]:
        for _ in range(31):
            i = rng.randrange(w)
            j = y - round(6 * (1 - abs(2 * i / w - 1)) ** 2) - rng.randrange(5)
            box(
                x + i,
                j,
                rng.randrange(4, 22),
                rng.randrange(1, 4),
                rng.choice(["894485", "be5282", "e86e82"]),
            )
        box(x, y, w, 1, "ff9979")
    oval(91, 12, 8, 8, "ffefb7")
    oval(87, 9, 8, 8, "663267")
    box(72, 17, 19, 1, "e37884")
    light(95, 17, 24, 24, "ffdf96", 0.32)
    windows(0, 280, 96, (32, 54), ["713972", "954c77", "78336a"], ["ff9172", "ffbb76"])
    windows(0, 280, 105, (18, 63), ["4e3263", "3e305b", "442a5d"], ["f79e65", "cb5679", "9766aa"])
    for x, y in ((107, 34), (129, 49), (38, 40), (268, 32)):
        box(x, y, 15, 80, "2c214b")
        box(x, y, 3, 80, "713b60")
        box(x + 3, y - 5, 9, 6, "45264c")
        box(x + 4, y - 10, 1, 6, "362849")
        point(x + 4, y - 11, "ff9080")
        for j in range(y + 3, 91, 4):
            box(x + 5, j, 8, 1, "5c3864")
            box(x + 5 + rng.randrange(5), j, 3, 1, rng.choice(["ed706f", "76486c", "ffae6d"]))
    for y in (0, 5, 14):
        path("231b40", 1, 0, y, 28, y + 11, 60, y + 20, 80, y + 23, 101, y + 24, 120, y + 22, 179, y + 7)
    box(15, 0, 4, 105, "1b1734")
    for y in (8, 23):
        box(0, y, 30, 3, "18152b")
        for x in range(4, 30, 10):
            box(x, y - 4, 3, 5, "251832")
            box(x, y - 4, 3, 1, "bb637f")
    for x in (1, 29, 122, 255):
        box(x, 90, 9, 47, BLACK)
        box(x, 90, 2, 47, "784564")
    box(0, 89, 280, 9, "1d1c3d")
    box(0, 89, 280, 2, "ca627b")
    desk(132, ["364567", "1a1930", "556184", "191833"])
    light(144, 155, 152, 51, "3379a1", 0.57)


def aerials():
    for x, y in [(128, 10), (218, 4), (248, 0)]:
        rim(x + 2, y, 4, 43, 2, BLACK)
        box(x + 2, y + 2, 1, 26, "e68771")
        rim(x, y + 17, 8, 42, 2, BLACK)
        box(x + 1, y + 18, 2, 22, "5c5270")
        box(x + 3, y + 19, 1, 22, "475676")
        box(x, y + 17, 7, 1, "977684")
    path(BLACK, 5, 246, 75, 260, 83, 266, 90, 269, 126, 278, 134, 280, 134)
    path("945077", 1, 246, 74, 261, 82, 267, 89, 270, 125, 279, 133)


def screw(x, y):
    oval(x, y, 2, 2, BLACK)
    box(x - 1, y - 1, 3, 2, "688293")
    path("213248", 1, x - 1, y + 1, x + 1, y - 1)
    point(x - 1, y - 1, "adcbc4")


def port(x, y):
    rim(x - 8, y - 7, 17, 15, 2, "4d7396")
    box(x - 7, y - 6, 15, 12, BLACK)
    box(x - 6, y - 4, 13, 8, "153449")
    box(x - 4, y - 5, 9, 2, "263656")
    for i in range(5):
        box(x - 4 + i * 2, y + 2, 1, 3, "d48b5c")
    box(x - 6, y - 6, 13, 1, "131832")
    box(x - 6, y + 6, 13, 1, "80a6a6")


def rack():
    oval(195, 156, 82, 10, "17132a")
    for x in (149, 231):
        rim(x, 146, 19, 13, 3, BLACK)
        box(x + 2, 155, 15, 1, "6a6685")
    poly(BLACK, 121, 25, 143, 16, 239, 16, 259, 29, 259, 151, 131, 151, 121, 139)
    poly("394a65", 121, 25, 144, 17, 238, 17, 256, 28, 132, 28)
    poly("7f7184", 121, 25, 144, 17, 148, 17, 130, 27)
    path("ff9f78", 1, 121, 25, 144, 16, 229, 16)
    for x in range(153, 221, 4):
        path("182b4c", 2, x, 20, x - 5, 25)
    poly(IRON, 122, 26, 134, 29, 134, 149, 122, 138)
    path("975572", 1, 122, 26, 122, 137, 132, 148)
    for y in (41, 80, 119):
        for x in range(125, 132, 3):
            box(x, y, 2, 15, BLACK)
    rim(132, 27, 127, 126, 4, BLACK)
    rim(133, 28, 125, 122, 3, "405476")
    rim(134, 29, 123, 118, 2, IRON)
    box(135, 29, 120, 1, "7498ab")
    box(136, 28, 82, 1, "fb9c85")
    for x in (135, 247):
        box(x, 31, 9, 113, "34445f")
        box(x, 32, 1, 111, "748aa5")
        for y in range(34, 143, 17):
            screw(x + 4, y)
        for y in (45, 114):
            rim(x - 1, y, 10, 22, 2, BLACK)
            rim(x, y + 1, 8, 19, 2, "62718e")
            box(x + 1, y + 1, 2, 18, "a397ae")
            box(x + 3, y + 4, 4, 13, IRON)
    for i, y in enumerate((32, 70, 108)):
        rim(144, y, 103, 38, 2, BLACK)
        wash(145, y + 1, 101, 34, "355775", "243651")
        box(146, y + 1, 98, 1, "88aec0")
        box(146, y + 2, 98, 1, "546b91")
        box(146, y + 34, 99, 1, "111529")
        for j in range(5):
            box(149 + j * 3, y + 6, 2, 24, "1a203b")
            box(149 + j * 3, y + 6, 1, 23, "142034")
        for k in range(3):
            x = 172 + 18 * k
            port(x, y + 18)
            box(x - 5, y + 28, 4, 2, "0d2630")
            box(x + 1, y + 28, 4, 2, "0d2630")
            box(x - 5, y + 27, 3, 2, [MINT, "2b7b86", GOLD][(k + i) % 3])
            box(x + 1, y + 27, 3, 2, ["616385", "539c94", "62ecd0"][k])
            box(x - 4, y + 6, 9, 1, "7eabc2")
        oval(231, y + 18, 13, 13, "7085a6")
        oval(231, y + 18, 12, 12, BLACK)
        oval(231, y + 18, 10, 10, "14304b")
        oval(231, y + 18, 9, 9, "101b33")
        oval(231, y + 18, 3, 3, TEAL)
        for x in (220, 242):
            screw(x, y + 7)
            screw(x, y + 29)
    box(145, 145, 101, 2, BLACK)
    box(155, 150, 90, 1, "1f9294")
    box(162, 151, 63, 1, MINT)
    light(194, 152, 67, 16, "18e8d9", 0.35)


def tester():
    oval(59, 162, 64, 9, "141429")
    poly(BLACK, 4, 88, 21, 75, 105, 75, 114, 82, 114, 152, 102, 163, 11, 163, 4, 156)
    poly("765377", 5, 88, 21, 76, 105, 76, 112, 82, 99, 91)
    path("ffae74", 1, 5, 87, 21, 75, 105, 75)
    poly("31345b", 100, 92, 112, 82, 112, 152, 100, 162)
    for y in range(93, 143, 5):
        path(BLACK, 2, 104, y, 110, y - 5)
    rim(4, 85, 100, 79, 6, BLACK)
    rim(5, 86, 98, 75, 5, "b85c60")
    rim(6, 86, 95, 72, 4, "ff9a4b")
    path("ffd980", 1, 6, 111, 6, 91, 10, 87, 97, 87)
    rim(9, 90, 89, 66, 3, "bd4b39")
    rim(10, 91, 87, 63, 3, BLACK)
    rim(11, 92, 85, 60, 2, "263651")
    rim(15, 96, 60, 42, 4, "795374")
    rim(15, 95, 60, 42, 4, BLACK)
    rim(17, 97, 56, 37, 3, "104052")
    for j in range(102, 134, 6):
        box(18, j, 54, 1, "174e5d")
    for x in range(22, 72, 6):
        box(x, 98, 1, 35, "164856")
    tint("58b2ad", 0.12, 18, 98, 43, 98, 28, 133, 18, 133)
    tint("58b2ad", 0.1, 47, 98, 52, 98, 39, 133, 34, 133)
    for x in (82, 90):
        box(x - 3, 97, 6, 19, BLACK)
        for i in range(5):
            box(x - 2, 111 - 3 * i, 4, 2, [MINT, "63d3bf", "419597", GOLD, "ff625e"][i])
    for x in (23, 39, 55):
        oval(x, 145, 6, 6, INK)
        oval(x, 144, 5, 5, "778297")
        oval(x, 144, 4, 4, "3d4967")
        path(PAPER, 1, x, 144, x + rng.randrange(-3, 3), 140)
    for x in (68, 76, 84):
        box(x - 1, 141, 7, 8, BLACK)
        box(x, 142, 5, 6, "d8644f")
        box(x, 142, 5, 2, "ffa562")
    port(86, 128)
    light(45, 115, 49, 39, "24e4d7", 0.16)
    for x, y, c, b in [(190, 50, "bb635a", "ffae57"), (208, 88, "7467bd", "b795fe")]:
        plug = (
            x,
            y,
            x,
            y + 12,
            x - 5,
            y + 17,
            136,
            y + 17,
            124,
            y + 28,
            118,
            143,
            111,
            154,
            98,
            160,
            97,
            172,
            105,
            181,
            110,
            205,
        )
        path(BLACK, 8, *plug)
        path(c, 5, *plug)
        path(b, 2, *plug)
        rim(x - 5, y - 3, 11, 11, 2, BLACK)
        box(x - 4, y - 3, 9, 8, c)
        box(x - 4, y - 3, 9, 2, b)
        box(x - 3, y + 6, 7, 3, b)


skyline()
aerials()
rack()
tester()
oval(55, 83, 43, 4, "382747")
oval(39, 68, 22, 15, INK)
oval(40, 68, 22, 14, "e68343")
for i in range(3):
    path("ad3a3c", 3, 26 + i * 6, 58, 30 + i * 6, 66)
tabby(63, 61, False)
paw(48, 84)
paw(68, 84)
path(INK, 10, 20, 69, 12, 73, 10, 81, 13, 88, 16, 94)
path("e3713f", 8, 20, 69, 12, 73, 10, 81, 13, 88, 16, 94)
for x, y in [(13, 73), (10, 81), (14, 90)]:
    box(x - 3, y, 7, 2, "b7453a")
oval(16, 95, 4, 4, "ffdd9a")
tint("1a142c", 0.26, 0, 167, 280, 167, 280, 204, 0, 204)
light(47, 47, 87, 76, "ff8656", 0.19)
light(277, 80, 62, 147, "794ab8", 0.24)
save("lab-ops")

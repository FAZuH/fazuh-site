from math import cos, pi, sin
from random import Random

from paint import NIGHT, H, Painting, W, rgb
from passengers import traveler


def paving(p, r):
    p.wash(0, 224, W, H - 224, "282444", "1d1835")
    for x in range(0, W, 20):
        p.light(x, r.randint(247, 282), r.randint(16, 39), 69, r.choice(["4277ad", "6b568c", "fa757e"]), 0.19)
    for x, y, rx, ry, c in [
        (193, 262, 91, 42, "46d3ee"),
        (295, 232, 84, 54, "ea5c7e"),
        (418, 245, 57, 43, "dd697a"),
        (514, 260, 130, 35, "708ad7"),
        (578, 272, 73, 50, "85bef1"),
        (690, 257, 109, 38, "df7080"),
        (762, 281, 125, 47, "f48761"),
    ]:
        p.light(x, y, rx, ry, c, 0.55)


def puddle(p, r, x, y, w, h, c, strength):
    for j in range(h):
        spread = w * (0.1 + 0.9 * j / h)
        span = r.uniform(0.26, 1) * spread
        alpha = strength * (1 - j / h) ** 0.5
        if r.random() < 0.18:
            continue
        for _ in range(r.randint(1, 3)):
            u = round(r.uniform(-spread, spread))
            a = int((1 - abs(u) / spread) * alpha)
            p.box(x + u, y + j, r.randint(1, int(span) + 2), 1, (*bytes.fromhex(c), a))


def tiles(p, r):
    p.box(0, 224, W, 3, "626591")
    p.box(0, 224, W, 1, "ffe4ac")
    p.box(0, 226, W, 1, "232640")
    p.box(0, 229, W, 4, "cd724a")
    p.box(0, 229, W, 1, "ffce75")
    p.box(0, 233, W, 1, "462840")
    for i in range(W):
        if i % 3 == 0:
            p.box(i, 230, 2, 1, "ffac53")
            p.box(i, 232, 2, 1, "ffc675")
        if i % 19 == 0:
            p.box(i, 224, 1, 9, "422741")
    for x in range(-11, 12):
        p.line((20, 18, 48, 144), 431 + 43 * x, 235, 431 + 89 * x, 335)
        p.line((227, 190, 206, 32), 433 + 43 * x, 235, 433 + 89 * x, 335)
    for y in (239, 247, 261, 281, 309):
        p.box(0, y, W, 1, (8, 11, 32, 143))
        p.box(0, y + 1, W, 1, (252, 207, 224, 42))
    for x in range(0, 864, 5):
        p.box(x, 235, 3, 1, (20, 18, 41, 87))
    for _ in range(830):
        x, y = r.randrange(W), r.randrange(236, 323)
        tone = r.choice(["3c446c", "191929", "271633", "1e1840", "413355", "456394"])
        p.box(x, y, r.randint(1, 28), 1, (*bytes.fromhex(tone), r.randint(40, 143)))
    for x, y, w, h, c, power in [
        (125, 236, 57, 72, "64e7e1", 148),
        (182, 235, 35, 55, "7be2fa", 166),
        (273, 236, 17, 69, "93eeff", 167),
        (447, 237, 35, 57, "e39bc4", 130),
        (512, 238, 32, 64, "84b5ff", 199),
        (586, 238, 29, 70, "ffc090", 163),
        (638, 237, 25, 86, "ffa989", 220),
        (710, 249, 51, 68, "ff8646", 194),
        (780, 272, 31, 63, "ffc475", 187),
    ]:
        puddle(p, r, x, y, w, h, c, power)
    for _ in range(150):
        x, y = r.randrange(W), r.randrange(236, 312)
        c = r.choice(["c4cdfe", "ffe1a3", "e4accc", "e194a8"])
        p.box(x, y, r.randint(1, 6), 1, (*bytes.fromhex(c), r.randint(53, 167)))


def roof(p):
    p.shape("0e1022", 0, 0, 32, 0, 279, 76, 279, 89, 58, 124, 0, 129)
    for i in range(16):
        x = i * 18
        y = round(5 + x * 0.29)
        p.line("272342", x, y, x - 130, 118, width=2)
        p.line("393056", x + 3, y, x - 126, 118)
        p.line("141630", x + 7, y, x - 122, 118, width=4)
    p.shape("14132c", 0, 0, 30, 0, 293, 73, 293, 88, 0, 131)
    p.shape("272445", 0, 0, 16, 0, 292, 74, 292, 78, 0, 24)
    p.line("60456f", 30, 1, 294, 73, width=2)
    p.line("d98292", 61, 9, 292, 72)
    p.line("593d63", 0, 20, 289, 78)
    p.line("090c1b", 0, 26, 288, 80, width=4)
    for i in range(25):
        x = i * 12
        y = round(25 + x * 0.18)
        end = round(125 - x * 0.14)
        p.line("232341", x, y, x - 25, end, width=4)
        p.line("0e1328", x + 4, y + 1, x - 21, end, width=4)
    for i in (2, 22, 47, 81, 120, 169, 220, 259):
        p.line("0a0d1d", i, round(20 + i * 0.19), i - 13, round(129 - i * 0.15), width=5)
    p.shape("14132b", 0, 111, 294, 79, 294, 90, 0, 137)
    p.line("514771", 0, 112, 294, 80)
    p.line("202144", 0, 119, 294, 83, width=3)
    p.line("0b0d20", 0, 133, 294, 87, width=4)
    p.line("97668a", 0, 137, 293, 90)
    p.line("4e3c5f", 0, 140, 295, 91)
    p.line("0c0d19", 0, 58, 251, 89, width=6)
    p.line("383459", 0, 62, 244, 89)
    p.line("0c1225", 56, 60, 135, 106, width=5)
    p.line("395171", 60, 60, 133, 102)
    p.line("0a0d1c", 114, 70, 143, 82, 167, 85, 197, 86, 225, 85)
    for x, y, w in [(0, 76, 80), (130, 87, 54), (211, 90, 38)]:
        p.line("315275", x - 3, y - 1, x + w + 2, y + 2, width=7)
        p.line("48acc6", x, y, x + w, y + 3, width=5)
        p.light(x + w // 2, y + 1, w, 29, "5adaff", 0.65)
        p.line("e9ffff", x, y, x + w, y + 3, width=3)
        p.line("90eafb", x, y + 2, x + w, y + 5)
    for x, top, base, w in [(88, 72, 293, 22), (207, 90, 262, 12)]:
        p.oval(x + w // 2, base, w * 2, 3, (16, 16, 32, 180))
        p.line("13152a", x + 2, top + 52, x - 49, top + 26, width=7)
        p.line("152243", x + 6, top + 51, x + 65, top + 8, width=8)
        p.line("4c6990", x + 8, top + 54, x + 65, top + 12, width=2)
        p.box(x, top, w, base - top, "191630")
        p.box(x + 1, top, 2, base - top, "303052")
        p.box(x + 4, top, w - 5, base - top, "0b0e20")
        p.box(x + w - 4, top, 3, base - top, "373760")
        p.box(x + w - 1, top, 1, base - top, "d77776")
        p.box(x - 3, base - 9, w + 6, 10, "111324")
        p.box(x - 3, base - 9, w + 6, 1, "57547b")
        for y in [top + 31, base - 31]:
            p.box(x - 2, y, w + 4, 4, "24203d")
            p.box(x - 2, y, w + 4, 1, "485974")
            p.dot(x, y + 2, "9782a1")
            p.dot(x + w, y + 2, "b87385")
        p.box(x + w - 2, top + 8, 1, 20, "7dd3ed")
    for x in (176, 258):
        p.box(x, round(131 - 0.15 * x), 2, 33, "0a1026")
        p.box(x + 1, round(131 - 0.15 * x), 1, 27, "e48482")
    p.box(165, 118, 106, 31, "0b1027")
    p.box(166, 119, 104, 29, "82cadf")
    p.wash(167, 120, 102, 26, "385b91", "182953")
    p.box(166, 145, 104, 3, "d55454")
    p.box(166, 145, 104, 1, "ff9d71")
    p.letters(183, 126, "CIKINI", "fff4d6", 2)
    p.light(222, 125, 77, 37, "72d0fa", 0.29)
    for x in [169, 265]:
        p.dot(x, 123, "ccf8fc")
        p.dot(x, 142, "71c6e9")


def bench(p, r):
    p.oval(307, 295, 116, 6, (9, 11, 24, 183))
    for x in [232, 365]:
        p.box(x, 268, 10, 26, "111225")
        p.box(x + 2, 270, 4, 22, "303453")
        p.box(x + 8, 269, 1, 24, "86445c")
        p.box(x - 2, 293, 15, 3, "171828")
        p.box(x - 1, 293, 12, 1, "554260")
    for x in [235, 318]:
        p.box(x, 230, 6, 37, "0e1329")
        p.box(x, 230, 2, 37, "40375b")
    for y in (230, 240, 250):
        p.box(224, y, 113, 9, "150e22")
        p.wash(225, y + 1, 111, 6, "8b4850", "47233d")
        p.box(224, y, 112, 1, "e78a62")
        p.box(233, y + 4, 2, 2, "30182a")
        p.box(319, y + 4, 2, 2, "30182a")
        for _ in range(12):
            p.box(
                r.randrange(227, 326),
                y + r.randrange(1, 6),
                r.randrange(2, 9),
                1,
                r.choice(["904455", "5a2d45"]),
            )
    p.shape("8f4252", 223, 259, 385, 259, 395, 268, 214, 268)
    for i in range(3):
        p.box(224 - 3 * i, 260 + 3 * i, 161 + 6 * i, 1, "d76a55")
        p.box(223 - 3 * i, 262 + 3 * i, 163 + 6 * i, 1, "34192c")
    p.box(213, 268, 183, 9, "130f22")
    p.box(214, 268, 181, 1, "fd966e")
    p.box(214, 269, 181, 4, "642e44")
    p.box(214, 273, 181, 1, "392036")
    for i in range(5):
        p.box(224 + 38 * i, 270, 2, 2, "241729")
    p.box(217, 265, 2, 8, "6d4862")
    p.box(386, 266, 3, 10, "8f4c57")
    p.box(331, 265, 59, 2, "3b1832")
    p.box(343, 266, 31, 2, "1b1527")


def foliage(p, r, x, y, size, palette):
    for _ in range(size * 2):
        angle = r.random() * pi * 2
        d = size * r.random()
        a = round(x + d * cos(angle))
        b = round(y + d * sin(angle) * 0.74)
        color = r.choice(palette[:3])
        p.oval(a, b, r.randint(2, 7), r.randint(2, 5), color)
        for _ in range(7):
            i = a + r.randrange(-6, 7)
            j = b + r.randrange(-5, 3)
            p.line(r.choice(palette), i, j, i + r.randint(-4, 4), j + r.randrange(1, 4), width=r.randint(1, 2))


def plants(p, r):
    p.box(0, 248, 117, 14, "191429")
    p.wash(0, 262, 114, 54, "3c283e", "101225")
    p.box(0, 248, 116, 2, "af6174")
    p.box(0, 252, 116, 2, "613850")
    p.box(113, 256, 1, 51, "8e485f")
    for x in range(0, 115, 11):
        p.box(x, 265, 2, 40, "151328")
    for x in range(0, 110, 15):
        foliage(p, r, x, 233, r.randint(12, 33), ["151831", "12203a", "174054", "266168", "55a89b"])
    for x, y in [(20, 204), (27, 222), (65, 224), (85, 235), (102, 232)]:
        foliage(p, r, x, y, r.randrange(4, 9), ["67284d", "9d3856", "952053", "dd5367", "ffb27f"])
    for i in range(18):
        x = r.randrange(40, 127)
        y = r.randrange(264, 308)
        p.box(x, y, r.randrange(1, 6), 1, "413050")
    for x in range(0, 113, 18):
        foliage(p, r, x, 313, r.randint(10, 24), ["0a0d20", "0d1428", "111c2e", "222746", "34315b"])


def kopi(p, r):
    p.light(749, 171, 164, 159, "ff8c48", 0.6)
    p.oval(761, 291, 129, 12, (11, 12, 29, 200))
    p.box(696, 142, 168, 131, "2a132a")
    p.wash(701, 146, 163, 84, "73354c", "eb7641")
    p.box(713, 155, 114, 26, "e39753")
    p.box(715, 157, 109, 22, "a43839")
    for x in range(718, 824, 12):
        p.box(x, 158, 10, 20, r.choice(["914036", "882f39", "6d3537"]))
        for y in range(162, 179, 4):
            p.box(x + 1, y, r.randint(4, 8), 1, "f0914c")
    p.box(698, 181, 160, 3, "56243a")
    p.box(699, 181, 160, 1, "ffba6c")
    for x in range(752, 806, 12):
        for j in range(3):
            y = 186 + 12 * j
            c = r.choice(["e65634", "ee8a37", "488588", "933850"])
            p.box(x, y, 10, 12, "673240")
            p.box(x, y, 9, 11, c)
            p.box(x, y, 9, 2, "ffcf89")
            p.box(x + 1, y + 6, 7, 3, "feaf59")
            p.oval(x + 4, y + 5, 2, 2, "ffe39a")
            p.box(x + 7, y + 3, 1, 6, "a74741")
    for x in [693, 733, 810]:
        p.box(x, 128, 8, 99, "4b2036")
        p.box(x, 128, 2, 99, "bb5442")
        p.box(x + 6, 129, 1, 91, "812f36")
        p.box(x, 155, 1, 61, "ffab52")
    for y in range(223, 282, 9):
        p.box(676, y, 188, 9, "321633")
        p.wash(678, y, 186, 7, "733143", "4b1f38")
        for _ in range(19):
            p.box(
                r.randint(679, 854),
                y + r.randint(1, 6),
                r.randint(2, 15),
                1,
                r.choice(["592137", "391836", "8a3544"]),
            )
    for x in [688, 757, 821]:
        p.box(x, 224, 8, 60, "31172e")
        p.box(x, 224, 2, 58, "984346")
    p.box(671, 218, 193, 11, "351832")
    p.box(668, 219, 196, 3, "a8443a")
    p.box(667, 216, 197, 3, "ff934f")
    p.box(667, 216, 197, 1, "ffdb84")
    p.box(668, 218, 196, 1, "f05c36")
    for x in [681, 692, 705]:
        p.box(x, 203, 9, 13, "944043")
        p.box(x + 1, 202, 7, 13, "ebb875")
        p.box(x + 1, 206, 6, 8, r.choice(["cd542e", "80545a", "a34731"]))
        p.box(x + 2, 203, 1, 10, "ffdf96")
        p.box(x + 5, 208, 2, 4, "f5894c")
        p.box(x, 201, 9, 2, "e36737")
        p.box(x, 201, 8, 1, "ffbc63")
    p.oval(739, 198, 10, 13, "6a3341")
    p.oval(739, 198, 8, 11, "ed8d4e")
    p.shape("38213a", 730, 200, 719, 195, 723, 205, 730, 210)
    p.line("ffab59", 731, 201, 723, 196, 718, 195)
    p.line("ffd281", 730, 196, 730, 192, 735, 186, 742, 186)
    p.oval(739, 206, 13, 10, "422b3f")
    p.oval(737, 205, 10, 9, "7e5058")
    p.oval(735, 205, 7, 8, "df8c65")
    p.box(731, 201, 2, 8, "ffc278")
    p.box(729, 201, 1, 6, "fff1ac")
    p.box(742, 206, 6, 5, "52384e")
    p.box(729, 195, 19, 3, "642d3c")
    p.box(735, 192, 6, 3, "54233b")
    p.box(730, 196, 14, 1, "ffb063")
    p.box(726, 212, 26, 4, "2c1831")
    p.box(734, 212, 12, 2, "e54936")
    p.box(737, 212, 5, 1, "ffbf62")
    for x, y, color in [(761, 203, "09726b"), (774, 207, "c84032"), (786, 196, "21666d")]:
        p.box(x, y, 10, 216 - y, "451a32")
        p.box(x + 1, y, 8, 214 - y, color)
        p.box(x + 2, y, 2, 213 - y, "feca75")
        p.box(x, y - 1, 10, 2, "ffc675")
        p.box(x + 2, y - 3, 6, 2, "7a2435")
        p.box(x + 8, y + 1, 1, 214 - y, "833737")
    p.box(797, 183, 55, 33, "411a35")
    p.box(799, 186, 51, 27, "f87231")
    p.box(800, 187, 48, 23, "ffc968")
    for y in (194, 203, 211):
        for x in range(804, 848, 9):
            p.oval(x, y - 3, 4, 3, r.choice(["df793f", "c26437", "ad4841", "e98436"]))
            p.box(x - 2, y - 5, 4, 1, "ffdb89")
        p.box(800, y, 49, 1, "97364a")
    p.box(822, 184, 3, 30, "6c2641")
    p.box(801, 187, 1, 21, "fff0a0")
    p.box(659, 131, 205, 10, "7a273a")
    p.shape("39192e", 657, 130, 699, 81, 864, 81, 864, 132)
    for x in range(657, 864, 19):
        a = round(x + (863 - x) * 0.21)
        b = round(x + 19 + (844 - x) * 0.21)
        red = (x - 657) % 38 == 0
        c, edge, trim = ("b8333a", "fc6141", "f54b38") if red else ("f69f54", "ffffb1", "ffca6f")
        p.shape(c, x, 132, a, 83, b, 83, x + 18, 132)
        p.line(edge, a, 85, x, 131, width=2)
        p.box(x, 132, 19, 10, c)
        p.oval(x + 9, 141, 9, 6, c)
        p.box(x, 131, 19, 3, trim)
        p.line("692237", x, 133, x, 142, x + 4, 146, x + 12, 147, x + 17, 144, x + 18, 142)
    p.box(697, 77, 167, 10, "381831")
    p.box(696, 79, 168, 2, "8c314c")
    p.box(698, 82, 166, 1, "ed7158")
    p.box(713, 90, 109, 37, "421e34")
    p.box(714, 91, 107, 35, "f27042")
    p.box(715, 92, 105, 33, "842436")
    p.box(718, 94, 99, 29, "ffbd68")
    p.wash(719, 95, 97, 27, "fff1a3", "ffb765")
    p.letters(758, 102, "KOPI", "8f2530", 2)
    p.oval(737, 116, 12, 2, "c54634")
    p.oval(746, 109, 5, 4, "98252e")
    p.oval(746, 109, 3, 2, "ffd973")
    p.shape("962336", 728, 105, 746, 105, 744, 113, 741, 115, 732, 115, 729, 112)
    p.box(730, 106, 14, 1, "df4940")
    for x in [732, 737, 742]:
        p.line("ba4637", x, 103, x - 1, 101, x + 1, 98)
    p.light(765, 108, 88, 33, "fff06c", 0.23)
    for x in [693, 808]:
        p.box(x, 146, 2, 11, "2f2335")
        p.shape("822c32", x - 8, 164, x - 3, 157, x + 3, 157, x + 8, 164)
        p.oval(x, 165, 8, 2, "ffba63")
        p.light(x, 168, 44, 58, "ffb33a", 0.84)
        p.oval(x, 167, 4, 4, "fff5b0")
        p.box(x - 2, 166, 5, 3, "fffbd3")
    for x in [708, 789]:
        p.oval(x, 274, 23, 23, "1d142a")
        p.oval(x, 274, 20, 20, "823e4f")
        p.oval(x, 274, 19, 19, "25162b")
        for i in range(16):
            angle = i * pi / 8
            p.line("65324a", x, 274, x + round(cos(angle) * 19), 274 + round(sin(angle) * 19))
        p.oval(x, 274, 5, 5, "371b31")
        p.oval(x, 274, 3, 3, "a65045")
        p.oval(x, 274, 2, 2, "421e33")
    p.box(690, 231, 163, 2, "401d31")
    for x in [642, 752]:
        p.oval(x, 292, 18, 3, "18152c")
        for dx in [-1, 1]:
            p.line("2a192f", x + dx * 8, 255, x + dx * 13, 291, width=5)
            p.line("954045", x + dx * 8, 255, x + dx * 13, 290)
        p.box(x - 9, 277, 19, 4, "34152e")
        p.box(x - 10, 277, 21, 1, "c55c4a")
        p.box(x - 15, 254, 31, 7, "561f36")
        p.oval(x, 254, 16, 3, "fb7746")
        p.box(x - 14, 254, 29, 1, "ffa850")
        p.box(x - 13, 257, 26, 1, "ac353c")
    p.box(854, 71, 10, 233, "1a1227")
    for x, y in [(842, 17), (805, 39), (761, 52), (804, 64), (849, 98), (858, 122), (848, 283), (812, 310)]:
        foliage(p, r, x, y, r.randint(30, 50), ["111129", "191631", "242043", "3a2852", "603454"])
    for x, y in [(816, 68), (855, 143), (836, 238), (823, 272), (853, 292)]:
        foliage(p, r, x, y, r.randrange(14, 25), ["151831", "26233b", "284253", "3f6958", "a48963"])
    for x, y in [(842, 243), (821, 285), (848, 260), (832, 62)]:
        foliage(p, r, x, y, r.randint(6, 10), ["712849", "972940", "cd3b43", "e66855", "ffa86a"])


def signal(p):
    p.box(456, 171, 3, 52, "141329")
    p.box(458, 173, 1, 48, "694262")
    p.box(454, 216, 7, 7, "181630")
    p.box(451, 153, 13, 28, "19152b")
    p.box(450, 155, 15, 24, "0f1225")
    p.box(452, 152, 11, 1, "a67790")
    p.box(451, 154, 1, 24, "453857")
    p.box(464, 156, 1, 22, "7d4a62")
    for y in [160, 173]:
        p.oval(457, y, 5, 5, "392846")
        p.oval(457, y, 4, 4, "1d1931")
        p.box(451, y - 5, 11, 1, "534461")
        p.box(452, y - 4, 10, 2, "090f20")


def lamp(green):
    p = Painting(30, 30)
    p.light(15, 15, 15, 15, "3adaca" if green else "ff4054", 0.62)
    p.oval(15, 15, 3, 3, "23dac1" if green else "f83843")
    p.oval(15, 14, 2, 1, "85fff6" if green else "ff966a")
    p.dot(14, 14, "fff5a3")
    return p


def platform():
    p = Painting()
    r = Random(201)
    tiles(p, r)
    roof(p)
    signal(p)
    traveler(p)
    bench(p, r)
    plants(p, r)
    kopi(p, r)
    border = Painting()
    for y in range(43):
        alpha = round(255 * (1 - y / 42) ** 1.7)
        border.box(0, y, W, 1, (*rgb(NIGHT), alpha))
        border.box(0, H - y - 1, W, 1, (*rgb(NIGHT), alpha))
    p.image.alpha_composite(border.image)
    return p

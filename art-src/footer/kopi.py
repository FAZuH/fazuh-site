from math import cos, floor, hypot, pi, radians, sin, sqrt
from pathlib import Path

from paint import Painting
from PIL import Image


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


def interior(p, r):
    p.box(696, 142, 168, 131, "2a132a")
    p.wash(701, 146, 163, 84, "3d1c3c", "8f3f45")
    p.box(713, 155, 114, 26, "8a4a44")
    p.box(713, 155, 114, 1, "b8694e")
    p.box(715, 157, 110, 22, "351a35")
    for x in range(718, 824, 12):
        p.box(x, 158, 10, 20, r.choice(["43223d", "3c1e3a", "492640"]))
        for y in range(162, 179, 4):
            p.box(x + 1, y, r.randint(4, 8), 1, "7d4247")
    p.box(698, 181, 160, 3, "38182f")
    p.box(699, 181, 160, 1, "a35a48")
    for x in range(752, 806, 12):
        for j in range(3):
            y = 186 + 12 * j
            c = r.choice(["96423f", "a3603c", "3b5a63", "632d42"])
            p.box(x, y, 10, 12, "431f33")
            p.box(x, y, 9, 11, c)
            p.box(x, y, 9, 2, "bf8a5c")
            p.box(x + 1, y + 6, 7, 3, "b0703f")
            p.oval(x + 4, y + 5, 2, 2, "caa06a")
            p.box(x + 7, y + 3, 1, 6, "6d3240")
    for x in [693, 810]:
        p.box(x, 128, 8, 99, "4b2036")
        p.box(x, 128, 2, 99, "bb5442")
        p.box(x + 6, 129, 1, 91, "812f36")
        p.box(x, 155, 1, 61, "ffab52")


def cart(p, r):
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


def pantry(p, r):
    p.box(797, 183, 55, 33, "411a35")
    p.box(797, 183, 55, 1, "c4634a")
    for x in [801, 811, 821]:
        p.box(x, 171, 8, 12, "6d3440")
        p.box(x + 1, 171, 6, 11, "b98a68")
        p.box(x + 1, 176, 6, 6, r.choice(["96604f", "80545a", "a4684f"]))
        p.box(x + 2, 172, 1, 9, "ffe7b0")
        p.box(x, 171, 8, 1, "ffcf86")
    for x, y, color in [(831, 169, "09726b"), (842, 173, "c84032")]:
        p.box(x, y, 10, 183 - y, "451a32")
        p.box(x + 1, y, 8, 182 - y, color)
        p.box(x + 2, y, 2, 181 - y, "feca75")
        p.box(x, y - 1, 10, 2, "ffc675")
        p.box(x + 2, y - 3, 6, 2, "7a2435")
        p.box(x + 8, y + 1, 1, 182 - y, "833737")
    p.box(799, 186, 51, 27, "f87231")
    p.box(800, 187, 48, 23, "ffc968")
    for y in (194, 203, 211):
        for x in range(804, 848, 9):
            p.oval(x, y - 3, 4, 3, r.choice(["df793f", "c26437", "ad4841", "e98436"]))
            p.box(x - 2, y - 5, 4, 1, "ffdb89")
        p.box(800, y, 49, 1, "97364a")
    p.box(822, 184, 3, 30, "6c2641")
    p.box(801, 187, 1, 21, "fff0a0")


def stove(p):
    p.box(726, 212, 26, 4, "2c1831")
    p.box(734, 212, 12, 2, "e54936")
    p.box(737, 212, 5, 1, "ffbf62")


def awning(p):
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


def cup(p, x, y):
    p.oval(x + 5, y + 11, 12, 2, "c54634")
    p.oval(x + 14, y + 4, 5, 4, "98252e")
    p.oval(x + 14, y + 4, 3, 2, "ffd973")
    p.shape("962336", x - 4, y, x + 14, y, x + 12, y + 8, x + 9, y + 10, x, y + 10, x - 3, y + 7)
    p.box(x - 2, y + 1, 14, 1, "df4940")
    for i in [x, x + 5, x + 10]:
        p.line("ba4637", i, y - 2, i - 1, y - 4, i + 1, y - 7)


def signboard(p):
    p.box(713, 90, 109, 37, "421e34")
    p.box(714, 91, 107, 35, "f27042")
    p.box(715, 92, 105, 33, "842436")
    p.box(718, 94, 99, 29, "ffbd68")
    p.wash(719, 95, 97, 27, "fff1a3", "ffb765")
    p.letters(758, 102, "KOPI", "8f2530", 2)
    cup(p, 732, 105)
    p.light(765, 108, 88, 33, "fff06c", 0.23)


def lamps(p):
    for x in [693, 808]:
        p.box(x, 146, 2, 11, "2f2335")
        p.shape("822c32", x - 8, 164, x - 3, 157, x + 3, 157, x + 8, 164)
        p.oval(x, 165, 8, 2, "ffba63")
        p.light(x, 168, 44, 58, "ffb33a", 0.84)
        p.oval(x, 167, 4, 4, "fff5b0")
        p.box(x - 2, 166, 5, 3, "fffbd3")


def wheels(p):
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


def bushes(p, r):
    p.box(854, 71, 10, 233, "1a1227")
    for x, y in [(842, 17), (805, 39), (761, 52), (804, 64), (849, 98), (858, 122), (848, 283), (812, 310)]:
        foliage(p, r, x, y, r.randint(30, 50), ["111129", "191631", "242043", "3a2852", "603454"])
    for x, y in [(816, 68), (855, 143), (836, 238), (823, 272), (853, 292)]:
        foliage(p, r, x, y, r.randrange(14, 25), ["151831", "26233b", "284253", "3f6958", "a48963"])
    for x, y in [(842, 243), (821, 285), (848, 260), (832, 62)]:
        foliage(p, r, x, y, r.randint(6, 10), ["712849", "972940", "cd3b43", "e66855", "ffa86a"])


def stall(p, r):
    p.light(749, 171, 164, 159, "ff8c48", 0.6)
    p.oval(761, 291, 129, 12, (11, 12, 29, 200))
    interior(p, r)
    cart(p, r)
    pantry(p, r)
    stove(p)
    awning(p)
    signboard(p)
    lamps(p)
    wheels(p)
    bushes(p, r)


INK = {
    "o": "1c1130",
    "k": "221839",
    "K": "33264f",
    "L": "75568e",
    "r": "a8505c",
    "s": "c26c4a",
    "S": "e58f5b",
    "H": "ffcd88",
    "d": "974a49",
    "D": "652c3f",
    "h": "291631",
    "e": "240f28",
    "w": "fff6da",
    "m": "742233",
    "t": "fff0cf",
    "b": "f0765a",
    "c": "d96a52",
}

PECI = [
    """
    ......oooooooooooooo......
    .....oLLLLLLLLLLLKKKo.....
    ....oLKKKKKKKKKKKKKKKo....
    ....oLKKKKKKKKKKKKKKKo....
    ....oLKKKKKKKKKKKKKkko....
    ...oLKKKKKKKKKKKKKKKkko...
    ...oLKKKKKKKKKKKKKKKkko...
    ...oLKKKKKKKKKKKKKKkkko...
    ...oKKKKKKKKKKKKKKkkkko...
    ...okkkkkkkkkkkkkkkkkko...
    ...oooooooooooooooooooo...
    """,
    """
    .....ooooooooooooooo......
    ....oLLLLLLLLLLLLKKKo.....
    ....oLKKKKKKKKKKKKKKKo....
    ...oLKKKKKKKKKKKKKKKkko...
    ...oLKKKKKKKKKKKKKKKkko...
    ...oLKKKKKKKKKKKKKKKkkro..
    ...oLKKKKKKKKKKKKKKKkkro..
    ...oLKKKKKKKKKKKKKKkkkro..
    ...oKKKKKKKKKKKKKKkkkkro..
    ...okkkkkkkkkkkkkkkkkkko..
    ...oooooooooooooooooooo...
    """,
    """
    .....ooooooooooooooo......
    ....oLLLLLLLLLLLLKKKo.....
    ...oLKKKKKKKKKKKKKKKKo....
    ...oLKKKKKKKKKKKKKKKKo....
    ...oLKKKKKKKKKKKKKKKkko...
    ..oLKKKKKKKKKKKKKKKKkkro..
    ..oLKKKKKKKKKKKKKKKKkkro..
    ..oLKKKKKKKKKKKKKKKkkkro..
    ..oKKKKKKKKKKKKKKKkkkkro..
    ..okkkkkkkkkkkkkkkkkkkko..
    ..ooooooooooooooooooooo...
    """,
]

FACE = [
    """
    ...ohhhhhhhhhhhhhhhhho....
    ...ohdddddddddddddddDho...
    ...ohSSSSSSSSSSSSSSssho...
    ...ohSSSSSSSSSSSSSSssho...
    ...oHSSSSSSSSSSSSSSssdo...
    .oooHSSSSSSSSSSSSSSssdooo.
    .osoHSSSSSSSSSSSSSSssdosdo
    osSsHSSSSSSSSSSSSSSssdsddo
    osdsHSSSSSSSSSSSSSSssdsdDo
    .osdHSSSSSSSSSSSSSSssdsdo.
    ..ooHSSSSSSSSSSSSSSssddo..
    ...oHSSSSSSSSSSSSSSssdo...
    ...oHSSSSSSSSSSSSSSssdo...
    ...oHSSSSSSSSSSSSSsssdo...
    ....oSSSSSSSSSSSSSssdo....
    ....oHSSSSSSSSSSSSssdo....
    .....oSSSSSSSSSSSssdo.....
    .....osSSSSSSSSSsssdo.....
    ......odsSSSSSssddoo......
    .......ooddddddddo........
    .........oooooooo.........
    """,
    """
    ...ohhhhhhhhhhhhhhhhhho...
    ...odddddddddddddddhhho...
    ...oSSSSSSSSSSSSSSshhho...
    ...oHSSSSSSSSSSSSSshhho...
    ...oHSSSSSSSSSSSSSssdho...
    ..ooHSSSSSSSSSSSSSssoooo..
    ..odHSSSSSSSSSSSSSssosdo..
    ..osHSSSSSSSSSSSSSssSsddo.
    ..odHSSSSSSSSSSSSSsssdDdo.
    ...oHSSSSSSSSSSSSSssdsdo..
    ...oHSSSSSSSSSSSSSssddo...
    ...oHSSSSSSSSSSSSSssdo....
    ...oHSSSSSSSSSSSSSssdo....
    ...oHSSSSSSSSSSSSsssdo....
    ....oSSSSSSSSSSSSsssdo....
    ....oHSSSSSSSSSSSssdo.....
    .....oSSSSSSSSSSsssdo.....
    .....osSSSSSSSSssddo......
    ......odsSSSSsssddo.......
    .......oodddddddoo........
    .........oooooooo.........
    """,
    """
    ...ohhhhhhhhhhhhhhhhhho...
    ...odddddddddddddhhhhho...
    ...oSSSSSSSSSSSSShhhhho...
    ...oHSSSSSSSSSSSShhhhro...
    ...oHSSSSSSSSSSSSshhhro...
    ...oHSSSSSSSSSSSssdshro...
    ...oHSSSSSSSSSSSsSsdhro...
    ...oHSSSSSSSSSSSsSddhho...
    ...oHSSSSSSSSSSSssdshho...
    ...oHSSSSSSSSSSSSssdho....
    ...oHSSSSSSSSSSSSSsdho....
    ...oHSSSSSSSSSSSSSsdo.....
    ...oHSSSSSSSSSSSSssdo.....
    ...oHSSSSSSSSSSSsssdo.....
    ....oSSSSSSSSSSSsssdo.....
    ....oHSSSSSSSSSSssdo......
    .....oSSSSSSSSSsssdo......
    .....osSSSSSSSssddo.......
    ......odsSSSsssddo........
    .......oodddddddo.........
    .........oooooo...........
    """,
]

LOOKS = [
    {"brows": [(5, 5), (16, 5)], "eyes": [(7, 2), (16, 2)], "nose": 11, "tache": 7, "mouth": 10, "blush": (6, 18)},
    {"brows": [(4, 5), (13, 5)], "eyes": [(5, 2), (14, 2)], "nose": 7, "tache": 5, "mouth": 8, "blush": (16, 17)},
    {"brows": [(4, 3), (11, 5)], "eyes": [(5, 1), (12, 2)], "nose": 5, "tache": 4, "mouth": 6, "blush": (14, 15)},
]
MOODS = ["calm", "blink", "grin", "joy", "wink", "pour"]


def stamp(p, rows, x=0, y=0):
    for j, row in enumerate(rows.split()):
        for i, c in enumerate(row):
            if c != ".":
                p.dot(x + i, y + j, INK[c])


def eye(p, x, y, w, mood, down):
    if mood == "blink":
        p.box(x - w + 1, y + 2, 2 * w - 1, 1, INK["e"])
    elif mood == "joy":
        p.box(x, y + 1, w, 1, INK["e"])
        p.dot(x - 1, y + 2, INK["e"])
        p.dot(x + w, y + 2, INK["e"])
    elif mood == "pour" or down:
        p.box(x, y + 1, w, 2, INK["e"])
    else:
        p.box(x, y, w, 3, INK["e"])
        if mood == "grin" and w > 1:
            p.dot(x, y, INK["w"])


def head(turn, nod, mood):
    p = Painting(26, 36)
    look = LOOKS[turn]
    smiling = mood in ("grin", "joy", "wink")
    stamp(p, FACE[turn], 0, 12)
    y = 13 + nod
    for side, (x, w) in enumerate(look["brows"]):
        lift = (mood == "pour") - smiling
        p.box(x, y + 2 + lift, w, 1, INK["h"])
        p.box(x + side, y + 1 + lift, w - 1, 1, INK["h"])
    for side, (x, w) in enumerate(look["eyes"]):
        shown = ("joy" if side else "grin") if mood == "wink" else mood
        eye(p, x, y + 4, w, shown, nod > 1)
    for x in look["blush"]:
        p.dot(x, y + 8, INK["b"])
    stamp(p, ".HH. HHs. HHsd sddd", look["nose"], y + 6)
    x, w = look["tache"], 12 if turn < 2 else 10
    p.box(x + 1, y + 10, w - 2, 1, INK["h"])
    p.box(x, y + 11, w, 1, INK["h"])
    p.box(x, y + 12, 2, 1, INK["h"])
    p.box(x + w - 2, y + 12, 2, 1, INK["h"])
    x, w = look["mouth"], 6 if turn < 2 else 5
    p.box(x, y + 12, w, 1, INK["m"])
    if smiling:
        p.box(x, y + 13, w, 1, INK["m"])
        p.box(x + 1, y + 13, w - 2, 1, INK["t"])
        p.box(x + 1, y + 14, w - 2, 1, INK["m"])
    else:
        p.box(x + 1, y + 13, w - 2, 1, INK["m"])
        if mood == "pour":
            p.box(x + w - 2, y + 13, 2, 2, INK["b"])
    stamp(p, PECI[turn], 0, 2 + (nod > 1) - (nod < -1))
    return p.image


def torso():
    p = Painting(40, 40)
    p.shape("0f1f33", 14, 6, 25, 6, 32, 8, 36, 13, 36, 39, 3, 39, 3, 13, 7, 8)
    p.shape("236b70", 14, 7, 25, 7, 31, 9, 35, 13, 35, 39, 4, 39, 4, 13, 8, 9)
    p.shape("3d998b", 13, 7, 8, 10, 5, 14, 5, 39, 9, 39, 9, 18, 13, 12)
    p.line("8fd9b4", 12, 8, 8, 10, 5, 13)
    p.shape("18505c", 27, 8, 33, 12, 34, 39, 29, 39, 29, 18)
    p.shape(INK["d"], 14, 3, 25, 3, 24, 9, 20, 13, 19, 13, 15, 9)
    p.shape(INK["s"], 14, 3, 20, 3, 19, 11, 15, 9)
    p.line("8fd9b4", 13, 6, 14, 9, 18, 13)
    p.line("3d998b", 26, 6, 25, 9, 21, 13)
    p.line("174552", 14, 11, 18, 15)
    p.line("174552", 25, 11, 21, 15)
    p.shape("6d3544", 11, 14, 28, 14, 29, 21, 32, 27, 32, 39, 7, 39, 7, 27, 10, 21)
    p.shape("eec084", 12, 15, 27, 15, 28, 22, 31, 28, 31, 39, 8, 39, 8, 28, 11, 22)
    p.shape("ffe5ae", 12, 15, 17, 15, 14, 26, 14, 39, 8, 39, 8, 28, 11, 22)
    p.shape("c58d67", 25, 16, 27, 16, 28, 22, 31, 28, 31, 39, 27, 39)
    p.line("ffe5ae", 12, 14, 12, 9)
    p.line("eec084", 27, 14, 27, 9)
    p.box(12, 15, 16, 1, "fff4cf")
    p.box(13, 17, 14, 1, "d49c6c")
    p.shape("b8333a", 16, 20, 23, 20, 22, 24, 20, 25, 18, 25, 17, 24)
    p.box(24, 20, 2, 1, "b8333a")
    p.box(25, 21, 1, 2, "b8333a")
    p.box(23, 23, 2, 1, "b8333a")
    p.box(15, 26, 9, 1, "d96a45")
    p.box(17, 21, 3, 1, "ed7158")
    return p.image


def towel():
    p = Painting(14, 28)
    p.shape("3b1f38", 1, 3, 5, 0, 10, 2, 13, 7, 13, 26, 3, 27, 2, 10)
    p.shape("ecd3bd", 2, 3, 5, 1, 9, 3, 12, 7, 12, 25, 4, 26, 3, 9)
    p.shape("fff6e0", 2, 3, 5, 1, 7, 3, 8, 8, 8, 25, 4, 26, 3, 9)
    p.shape("c49a9b", 10, 5, 12, 8, 12, 25, 11, 25)
    for y in (18, 20, 23):
        p.box(4, y, 7, 1, "e04840")
        p.box(11, y, 2, 1, "a02f3f")
    p.line("d9b7a8", 6, 5, 6, 16)
    for x in (4, 6, 8, 10):
        p.dot(x, 26, "fff6e0")
        p.dot(x + 1, 26, "3b1f38")
    return p.image


HANDS = [
    ".ooooo.. oHHSSSo. oHSdSdo. oSSdSdo. oSsdsdo. .osssdo. ..oooo.. ........",
    ".ooo.... oHHSoo.. oSSSSSo. oddSSSo. oHSSSSo. odddSso. .oSSso.. ..ooo...",
    "...oo... ..oHSo.. .oHSSo.. .oHSSso. .oHSSso. .oSSsso. ..osso.. ...oo...",
    "........ ..oooo.. .oHSSSo. oHSSSSso oSdSdsdo oooooooo ........ ........",
]


def hand(kind):
    p = Painting(8, 8)
    stamp(p, HANDS[kind])
    return p.image


def turned(angle, x0, y0):
    a = radians(-angle)

    def place(*points):
        return [
            floor(v + 0.5)
            for x, y in zip(points[::2], points[1::2])
            for v in (x0 + x * cos(a) - y * sin(a), y0 + x * sin(a) + y * cos(a))
        ]

    return place


def ring(x, y, rx, ry, start=0, end=360):
    return [v for d in range(start, end + 1, 12) for v in (x + rx * cos(radians(d)), y + ry * sin(radians(d)))]


def kettle(angle):
    p = Painting(52, 40)
    at = turned(angle, 23, 5)
    p.line("341a33", *at(*ring(0, 10, 9, 10, 180, 360)), width=5)
    p.shape("341a33", *at(-6, 22, -13, 16, -16, 9, -19, 3, -23, 1, -22, 6, -20, 11, -17, 20, -10, 27))
    p.shape("341a33", *at(*ring(0, 19, 13, 10)))
    p.line("c9763f", *at(*ring(0, 10, 9, 10, 180, 360)), width=3)
    p.line("ffd281", *at(*ring(-0.6, 9.4, 9, 10, 192, 300)))
    p.shape("9c5a50", *at(-7, 21, -13, 17, -17, 10, -19, 4, -21, 3, -19, 9, -16, 18, -10, 25))
    p.line("ffc18a", *at(-21, 3, -19, 9, -16, 17, -11, 22))
    p.shape("7e5058", *at(*ring(0, 19, 12, 9)))
    p.shape("b46f60", *at(*ring(-1.5, 18, 10, 8)))
    p.shape("e29a70", *at(*ring(-3.5, 17, 7, 6.4)))
    p.shape("ffd09a", *at(*ring(-6, 15, 2.6, 4)))
    p.line("fff1ac", *at(-8, 13, -9, 17))
    p.line("a65f58", *at(3, 26, 8, 24, 11, 20))
    p.shape("341a33", *at(*ring(0, 11, 8, 3)))
    p.shape("b9693f", *at(*ring(0, 10.4, 7, 2.4)))
    p.line("ffd281", *at(-6, 10, -2, 8.6, 2, 8.6))
    return p.image


def mug(angle):
    p = Painting(26, 26)
    at = turned(angle, 13, 13)
    p.line("0f2b33", *at(*ring(6, 0, 4, 4, 270, 450)), width=3)
    p.line("7fc9a2", *at(*ring(6, 0, 4, 4, 270, 450)))
    p.shape("0f2b33", *at(-7, -8, 7, -8, 6, 7, -6, 7))
    p.shape("1f7a68", *at(-6, -7, 6, -7, 5, 6, -5, 6))
    p.shape("58b58f", *at(-6, -7, -2, -7, -2, 6, -5, 6))
    p.line("d8fbe0", *at(-5, -5, -4.4, 5))
    p.line("fff8df", *at(-6.4, -7, 6.4, -7), width=2)
    for x, y in [(0, -3), (3, -1), (1, 2), (4, 3), (-2, 0), (-1, 4)]:
        p.dot(*at(x, y), "bfeccc")
    return p.image


def can(angle):
    p = Painting(22, 22)
    at = turned(angle, 11, 11)
    p.shape("2b2140", *at(-5, -7, 5, -7, 5, 7, -5, 7))
    p.shape("f4ead2", *at(-4, -6, 4, -6, 4, 6, -4, 6))
    p.shape("fffdf0", *at(-4, -6, -1, -6, -1, 6, -4, 6))
    p.shape("c5a7a4", *at(3, -6, 4, -6, 4, 6, 3, 6))
    p.shape("3f7fc4", *at(-4, -1, 4, -1, 4, 3, -4, 3))
    p.shape("7fc0ee", *at(-4, -1, -2, -1, -2, 3, -4, 3))
    p.line("ffd36e", *at(-4, -3, 4, -3))
    p.line("b7c0d6", *at(-4, -6, 4, -6))
    return p.image


def glass(kind, full):
    p = Painting(17, 24)
    top, base = (9, 20) if kind == 0 else (5, 23) if kind == 1 else (8, 23)
    if kind == 0:
        p.box(1, 21, 15, 2, "8c4a4a")
        p.box(1, 21, 15, 1, "ffe1a6")
        p.box(4, 23, 9, 1, "5f2c3c")
    if kind == 2:
        p.box(14, top + 4, 3, 8, "ffe0a8")
        p.box(14, top + 6, 1, 4, "7a3a44")
    p.box(3, top, 11, base - top + 1, (255, 226, 170, 80))
    if kind == 0:
        if full:
            p.box(4, top + 2, 9, 9, "35161c")
            p.box(4, top + 4, 2, 6, "6b3226")
            p.box(4, top + 2, 9, 1, "d99a5f")
            p.box(4, top + 3, 9, 1, "8a4f35")
        p.box(4, base - 2, 9, 2, "1f0c16")
    elif kind == 1:
        tones = ["5a2b26", "6d382b", "8a4f35", "a9714a", "c9955f", "e4bd8a", "f5dcb0", "fdebc8"]
        for y in range(top + (3 if full else 8), base):
            p.box(4, y, 9, 1, tones[(y - top - 3) * len(tones) // (base - top - 3)] if full else "4a2022")
        for x, y in [(4, 2), (9, 3), (6, 7)] if full else [(4, 6), (9, 7), (6, 11)]:
            p.box(x, top + y, 4, 4, "a9cbd9")
            p.box(x, top + y, 3, 3, "e2f3f7")
            p.dot(x, top + y, "ffffff")
        if full:
            for y in range(12):
                p.box(12 - y // 4, y, 2, 1, "e5463f" if y // 2 % 2 else "fff6e0")
    elif full:
        p.box(4, top + 3, 9, base - top - 3, "d0783f")
        p.box(4, top + 4, 3, base - top - 5, "f0a35a")
        p.oval(8, top + 1, 5, 3, "fff0cf")
        p.box(4, top + 1, 9, 4, "fff0cf")
        for x, y in [(5, 0), (9, 1), (7, 3), (11, 2), (4, 4), (10, 4)]:
            p.dot(x, top + y, "e3b98a")
    p.box(3, top, 1, base - top + 1, "ffe9b8")
    p.box(13, top, 1, base - top + 1, "b98a74")
    p.box(3, base, 11, 1, "d9a77c")
    p.box(6, top + 4, 1, base - top - 6, (255, 250, 225, 150))
    return p.image


def bubble():
    p = Painting(21, 19)
    p.box(1, 0, 18, 14, "3b1830")
    p.box(0, 1, 20, 12, "3b1830")
    p.shape("3b1830", 12, 13, 20, 18, 17, 12)
    p.box(1, 1, 18, 12, "fff0cf")
    p.shape("fff0cf", 13, 12, 18, 16, 16, 12)
    for y, row in enumerate(["01100110", "11111111", "11111111", "01111110", "00111100", "00011000"]):
        for x, on in enumerate(row):
            if on == "1":
                p.dot(6 + x, 4 + y, "ff9a86" if (x, y) == (1, 1) else "d9343f")
    return p.image


POSES = [(2, "calm"), (2, "blink"), (1, "grin"), (0, "grin"), (0, "blink"), (0, "joy"), (0, "wink"), (2, "pour")]
KETTLE, MUG, CAN = range(0, 41, 8), range(0, 109, 18), range(0, 133, 22)


def atlas():
    image = Image.new("RGBA", (444, 288))
    for row, (turn, mood) in enumerate(POSES):
        for nod in range(-2, 3):
            image.paste(head(turn, nod, mood), ((nod + 2) * 26, row * 36))
    for i, angle in enumerate(KETTLE):
        image.paste(kettle(angle), (132 + i * 52, 0))
    for i, angle in enumerate(MUG):
        image.paste(mug(angle), (132 + i * 26, 40))
    for i, angle in enumerate(CAN):
        image.paste(can(angle), (132 + i * 26, 66))
    image.paste(torso(), (132, 92))
    image.paste(towel(), (172, 92))
    for i in range(len(HANDS)):
        image.paste(hand(i), (186 + i * 8, 92))
    for i in range(6):
        image.paste(glass(i // 2, i % 2), (220 + i * 17, 92))
    image.paste(bubble(), (322, 92))
    return image


def limb(p, sx, sy, hx, hy, side):
    dx, dy = hx - sx, hy - sy
    far = hypot(dx, dy)
    d = min(far, 40.9)
    along = (41 + d * d) / (2 * d)
    out = sqrt(max(0, 441 - along * along)) * max(-1, min(1, (side * dx - 4) / 10))
    ex, ey = sx + (dx * along - side * dy * out) / far, sy + (dy * along + side * dx * out) / far
    path = [[], []]
    for i in range(41):
        t = i / 20
        x = sx + (ex - sx) * t if t < 1 else ex + (hx - ex) * (t - 1)
        y = sy + (ey - sy) * t if t < 1 else ey + (hy - ey) * (t - 1)
        path[i > 21].append((floor(x + 0.5), floor(y + 0.5)))
    for part, r, lift, color in LIMB:
        cut = int(r > 1)
        for x, y in path[part]:
            p.box(x - r - lift, y - r + cut - lift, 2 * r, 2 * (r - cut), color)
            p.box(x - r + cut - lift, y - r - lift, 2 * (r - cut), 2 * r, color)


LIMB = [
    (0, 5, 0, "0f1f33"),
    (1, 4, 0, "1c1130"),
    (1, 3, 0, "e58f5b"),
    (0, 4, 0, "236b70"),
    (0, 2, 1, "3d998b"),
    (1, 1, 1, "ffcd88"),
]


def vendor(frame):
    p = Painting(864, 216)
    sheet = atlas()

    def put(sx, sy, w, h, x, y):
        p.image.alpha_composite(sheet.crop((sx, sy, sx + w, sy + h)), (x, y))

    put(132, 92, 40, 34, 748, 182)
    put(104, 0, 26, 36, 755, 154)
    limb(p, 756, 196, 762, 203, -1)
    limb(p, 779, 196, 771, 206, 1)
    put(172, 92, 14, 28, 772, 188)
    put(132, 0, 52, 40, 716, 179)
    put(220, 92, 17, 20, 758, 191)
    p.box(758, 199, 8, 7, "fff6e0")
    p.box(758, 204, 8, 1, "e04840")
    put(186, 92, 8, 8, 758, 199)
    put(194, 92, 8, 8, 767, 202)
    frame.alpha_composite(p.image)


if __name__ == "__main__":
    atlas().save(Path(__file__).resolve().parents[2] / "public/art/footer/kopi.webp", lossless=True)

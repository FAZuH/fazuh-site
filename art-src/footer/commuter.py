from random import Random

from paint import Painting, mix


def passenger(p, r, x, y):
    shade = r.choice(["493450", "713e57", "3c3151", "534264", "473658"])
    rim = r.choice(["dd806d", "ec9972", "ffb074"])
    hair = r.choice(["42324d", "332c48", "5d3855"])
    p.line(rim, x - 4, y + 1, x - 2, y - 2, x + 2, y - 2, x + 4, y + 1)
    p.box(x - 4, y, 8, 68 - y, shade)
    p.box(x - 2, y - 4, 4, 6, shade)
    p.oval(x, y - 6, 3, 4, hair)
    if r.randrange(2):
        p.box(x + 2, y - 6, 2, 4, rim)
        p.dot(x + 4, y - 5, rim)
        p.box(x + 3, y + 2, 2, 66 - y, mix(shade, rim, 0.4))
    if r.randrange(3) == 0:
        p.shape(hair, x - 4, y - 6, x - 6, y + 3, x + 2, y, x + 1, y - 6)
        p.line(rim, x - 6, y + 2, x - 4, y - 7, x - 1, y - 10)
    elif r.randrange(3) == 0:
        p.line(hair, x + 3, y + 3, x + 6, y, x + 6, y - 3, width=2)
        p.box(x + 5, y - 5, 2, 3, "88e0ea")


def window(p, r, x, width, door=False):
    right = x + width
    p.box(x, 41, width, 28, "462f53")
    p.box(x + 1, 40, width - 2, 30, "2d2645")
    p.box(x + 2, 41, width - 4, 1, "d88672")
    p.wash(x + 2, 42, width - 4, 25, "fff6a7", "fd954d")
    p.box(x + 2, 44, width - 4, 1, "ee975c")
    p.box(x + 2, 45, width - 4, 2, "fffad1")
    p.box(x + 2, 47, width - 4, 1, "bd6760")
    p.box(x + 2, 49, width - 4, 1, "e08359")
    for i in range(x + 6, right - 3, 8):
        p.line("bf6761", i, 48, i, 52, i - 1, 54, i + 1, 54, i, 52)
    if not door:
        for i in range(x + 5, right - 4, 16):
            p.box(i, 55, 13, 12, "e57857")
            p.box(i + 1, 56, 11, 11, "af5759")
        for i in range(x + 9, right - 3, 13):
            if r.random() < 0.65:
                p.oval(i, 57, 3, 3, "b66156")
                p.box(i - 4, 60, 9, 7, "a85452")
        for i in range(x + 7, right - 6, 13):
            if r.random() < 0.73:
                passenger(p, r, i, r.randint(59, 65))
        p.box(x + width // 2, 42, 2, 26, "55334b")
        p.box(x + width // 2 - 1, 42, 1, 26, "f6b162")
        p.box(x, 49, width, 1, "76404d")
        p.line("fff8c0", x + 3, 44, x + 9, 44)
        p.line("ffc974", x + 2, 51, x + 2, 63)
    elif r.random() < 0.6:
        p.oval(x + 6, 57, 3, 4, "8e4a53")
        p.box(x + 2, 61, width - 4, 6, "783c49")
    p.box(x + 2, 67, width - 4, 1, "ac5861")
    p.box(x + 1, 70, width - 2, 1, "ffc09a")
    p.box(right - 2, 42, 1, 26, "794059")


def door(p, r, x):
    p.box(x, 35, 38, 59, "3f3051")
    p.box(x + 1, 34, 36, 1, "574664")
    for i in [x + 2, x + 19]:
        p.wash(i, 36, 16, 56, "cb94a0", "705677")
        p.box(i, 36, 1, 55, "f4aea0")
        p.box(i, 71, 16, 6, "dd4355")
        p.box(i, 77, 16, 1, "ff9755")
        p.box(i, 80, 16, 2, "f09a65")
        p.box(i + 2, 88, 12, 1, "604662")
        p.box(i + 1, 38, 3, 2, "ffe8b0")
        window(p, r, i + 1, 14, True)
    p.box(x, 92, 38, 1, "e3a194")
    p.box(x + 4, 34, 30, 1, "ffbc96")
    p.box(x + 17, 38, 1, 53, "69445d")
    p.box(x + 18, 44, 1, 37, "38273d")
    p.box(x + 36, 36, 1, 56, "6c4559")
    p.box(x + 16, 63, 1, 6, "fbbf8b")


def undercarriage(p, x, length):
    p.box(x + 3, 90, length - 6, 12, "171325")
    for i in range(x + 12, x + length - 51, 47):
        p.box(i, 99, 38, 10, "171424")
        p.box(i + 2, 100, 35, 2, "31213a")
        for j in range(i, i + 30, 4):
            p.box(j, 101, 1, 5, "372339")
    for i in [x + 8, x + length - 59]:
        for j in [i, i + 37]:
            p.oval(j + 6, 103, 7, 7, "100d1c")
            p.oval(j + 6, 103, 4, 4, "35243e")
            p.oval(j + 6, 103, 2, 2, "100d1c")
        p.box(i, 98, 48, 4, "2c2033")
        p.box(i - 2, 99, 9, 4, "160f21")
        p.box(i + 41, 99, 10, 4, "160f21")
        p.box(i + 8, 104, 32, 3, "211a2b")


def roof(p, x, length):
    p.box(x, 23, length, 8, "423957")
    p.box(x + 3, 22, length - 6, 1, "6e587f")
    p.box(x + 1, 24, length - 2, 2, "ad7892")
    p.box(x + 1, 26, length - 2, 1, "f8a38b")
    p.box(x, 28, length, 1, "281f43")
    for i in range(x + 14, x + length - 45, 57):
        p.box(i, 21, 30, 3, "251f3f")
        p.box(i + 1, 20, 28, 1, "ef9498")
        p.box(i + 2, 21, 14, 1, "78597b")
    for i in [x + 36, x + length - 106]:
        p.box(i, 15, 62, 7, "342b4c")
        p.box(i + 1, 14, 60, 1, "756088")
        p.box(i + 2, 13, 58, 1, "f09cad")
        p.box(i + 2, 16, 3, 6, "695379")
        p.box(i + 31, 15, 2, 6, "6a4d68")
        for j in range(i + 6, i + 56, 3):
            p.box(j, 16, 1, 4, "544462")
        p.box(i + 57, 15, 4, 6, "66435d")
        p.box(i + 61, 15, 1, 4, "eda395")
    for i in range(x + 3, x + length - 4, 24):
        p.box(i, 23, 1, 3, "564466")


def carriage(p, r, x):
    p.box(x - 6, 28, 6, 64, "221732")
    p.box(x - 4, 33, 1, 56, "654460")
    p.box(x - 2, 33, 1, 56, "6f505d")
    undercarriage(p, x, 318)
    p.wash(x, 29, 318, 65, "e4a89f", "795978")
    p.box(x, 31, 318, 2, "c34258")
    p.box(x, 33, 318, 1, "ff9e72")
    p.box(x, 71, 318, 7, "e9394c")
    p.box(x, 71, 318, 1, "ff7e61")
    p.box(x, 76, 318, 1, "a92948")
    p.box(x, 78, 318, 1, "8a405b")
    p.box(x, 80, 318, 2, "f9995a")
    for i in range(84, 93, 3):
        p.box(x, i, 318, 1, "a37387")
        p.box(x, i + 1, 318, 1, "66465f")
    for i in range(3):
        a = x + 5 + 104 * i
        door(p, r, a)
        window(p, r, a + 43, 55)
        p.box(a + 46, 36, 10, 3, "b53c51")
        p.box(a + 46, 36, 3, 3, "f48c6d")
        p.box(a + 50, 36, 5, 1, "ffe8b9")
        p.box(a + 83, 35, 14, 4, "443549")
        p.box(a + 84, 36, 10, 1, "ffbe69")
        p.box(a + 85, 37, 7, 1, "ff8b5e")
        p.box(a + 94, 37, 2, 1, "feb262")
        p.box(a + 65, 84, 9, 4, "c58890")
        p.box(a + 66, 85, 7, 1, "6d466a")
        p.box(a + 67, 87, 4, 1, "68465c")
    p.box(x, 94, 318, 2, "492e46")
    p.box(x + 1, 96, 316, 1, "d86c6a")
    p.box(x + 2, 97, 314, 1, "2b1931")
    p.box(x, 29, 1, 65, "88516b")
    p.box(x + 317, 29, 1, 65, "87506c")
    roof(p, x, 318)


def cab(p):
    undercarriage(p, 635, 70)
    p.shape("7d3c56", 638, 22, 697, 22, 705, 27, 710, 49, 711, 87, 704, 101, 641, 101)
    p.shape("e44548", 639, 27, 701, 27, 708, 43, 710, 93, 705, 99, 640, 99)
    p.shape("f47554", 640, 25, 699, 25, 704, 28, 709, 45, 706, 45, 701, 30, 640, 30)
    p.box(641, 24, 59, 1, "ffb182")
    p.box(642, 22, 54, 1, "704968")
    p.box(648, 20, 42, 2, "41304f")
    p.box(651, 19, 34, 1, "e18b99")
    p.box(645, 22, 33, 1, "df7991")
    p.shape("2b203e", 663, 30, 700, 30, 706, 34, 710, 55, 710, 74, 661, 73, 660, 33)
    p.box(666, 32, 34, 10, "1a192c")
    p.letters(668, 33, "BOGOR", "ffb262")
    p.light(681, 36, 20, 9, "ff8944", 0.23)
    p.shape("534064", 663, 43, 705, 43, 709, 62, 709, 68, 663, 68)
    p.shape("272542", 664, 52, 681, 45, 682, 45, 665, 65, 664, 65)
    p.shape("29263e", 687, 64, 702, 45, 705, 45, 709, 64)
    p.line("9d7393", 664, 46, 663, 65)
    p.line("ee866d", 666, 44, 702, 44)
    p.box(664, 64, 44, 5, "28223c")
    p.box(683, 43, 2, 26, "261d35")
    p.box(685, 43, 1, 22, "776080")
    p.oval(673, 56, 3, 4, "261e35")
    p.oval(673, 64, 6, 5, "261e35")
    p.box(671, 52, 7, 1, "d06955")
    p.box(670, 51, 6, 2, "1e1d34")
    p.line("24172a", 667, 66, 676, 62, 680, 55)
    p.line("1d162a", 703, 67, 697, 62, 693, 54)
    p.line("ffbd8a", 709, 55, 710, 69)
    p.box(642, 33, 16, 59, "803550")
    p.box(643, 34, 14, 57, "e85a55")
    p.box(645, 39, 10, 30, "402446")
    p.box(646, 41, 8, 23, "ff9d66")
    p.box(646, 42, 8, 4, "ffda86")
    p.box(647, 54, 6, 10, "8c4753")
    p.box(646, 48, 8, 1, "7e4454")
    p.box(654, 73, 2, 6, "fff1af")
    p.shape("ff9754", 640, 80, 658, 80, 662, 84, 709, 84, 709, 89, 662, 89, 657, 82, 640, 82)
    p.box(662, 76, 47, 8, "aa3043")
    p.box(662, 91, 47, 4, "99253b")
    p.box(665, 90, 41, 1, "f75c51")
    p.box(662, 98, 43, 4, "693047")
    p.box(665, 102, 37, 3, "493352")
    p.box(670, 105, 30, 2, "1c1627")
    p.box(680, 95, 12, 7, "421e35")
    p.box(681, 97, 10, 3, "1e192b")
    for x in [668, 703]:
        p.box(x - 4, 77, 8, 6, "752342")
        p.box(x - 3, 78, 6, 4, "ffa12d")
        p.light(x, 80, 25, 23, "ffa642", 0.67)
        p.box(x - 3, 79, 6, 2, "fffecc")
        p.box(x - 1, 78, 2, 4, "fffdef")


def train():
    p = Painting(716, 112)
    r = Random(124)
    carriage(p, r, 1)
    carriage(p, r, 325)
    p.box(0, 33, 2, 58, "a5324a")
    for x in [129, 465]:
        p.box(x - 7, 1, 29, 2, "211938")
        p.line("251e39", x, 2, x + 19, 11, x, 21, width=2)
        p.line("312442", x + 7, 2, x + 28, 11, x + 7, 21)
        p.box(x - 7, 19, 36, 2, "2b1d32")
        p.box(x - 2, 18, 8, 1, "b27291")
    cab(p)
    return p

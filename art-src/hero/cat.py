from itertools import groupby
from math import cos, floor, hypot, pi, radians, sin, sqrt
from pathlib import Path

from PIL import Image, ImageColor

OUT = Path(__file__).resolve().parents[2] / "public/art/hero/cat.webp"

TURNS, TILTS = 15, 9
HEAD, EARS = (44, 38), 16
BODY, BREATHS, LEANS = (36, 32), 6, 3
RIBBON, WAVES = (24, 16), 24
YAW, PITCH = radians(42), radians(21)
SUN = -0.70, -0.30, 0.64

INKS = {
    "outline": "120e22/100d22",
    "dark": "35132d/33152f",
    "cocoa": "842b39/7a2d43",
    "rust": "c44a38/b4474a",
    "ginger": "ee7937/df7541",
    "honey": "ffb946/f4b255",
    "tan": "e08340/d07c4a",
    "cream": "ffefaf/f7eaba",
    "milk": "ffdb94/f0cf98",
    "peach": "f0ac70/dc9a78",
    "light": "fff7a7/d1eaff",
    "crown": "ffde83/c4e7ff",
    "pink": "b83c48/a83c52",
    "nose": "7c2540/74264a",
    "mouth": "9a3a3a/8c3a48",
    "whisker": "c98a62/9d8a9c",
    "glow": "ff6a4a/f0607a",
    "scarf": "ee2446/d82650",
    "fold": "a8173a/981a44",
    "shade": "661630/5c1838",
    "bell": "ffd24a/f0d890",
    "white": "ffffff",
    "ring": "a33a3a",
    "band": "4d1b33",
}
KEYS = {name: i + 1 for i, name in enumerate(INKS)}
FUR = "honey", "ginger", "rust"
MILK = "cream", "milk", "peach"
CLOTH = "glow", "scarf", "fold"

SKULL = [
    ("skull", (0, -0.6, 0), (11.4, 9.2, 10.2)),
    ("jaw", (0, 3.4, 2.0), (10.4, 5.7, 7.6)),
    ("cheek", (-6.3, 2.8, 1.4), (6.7, 5.3, 6.2)),
    ("cheek", (6.3, 2.8, 1.4), (6.7, 5.3, 6.2)),
    ("snout", (0, 1.6, 8.4), (2.8, 3.6, 5.0)),
    ("snout", (-2.5, 4.6, 9.7), (4.2, 3.4, 4.7)),
    ("snout", (2.5, 4.6, 9.7), (4.2, 3.4, 4.7)),
    ("snout", (0, 6.3, 8.4), (4.2, 2.7, 4.2)),
]
STRIPES = [(-3.9, -8.2, -5.6), (0, -8.6, -4.2), (3.9, -8.2, -5.6)]
TAIL_INKS = {
    "o": "outline", "c": "cream", "h": "honey", "g": "ginger", "r": "rust", "k": "cocoa", "m": "ring", "d": "band"
}
TAIL = """
..oooooooooooooo............................
.oggggggggggggggooooo.......................
ogggggggggggggggmmmggooo....................
ogrrrrrrrrrrrrrgmmmgggggo...................
orrrrrrrrrrrrrrrkkkrrgggmoo.................
.okkkkkkrrrrrrrrkkkrrrrkmmmo................
..oooookkkkkkkkdkkrrrrrkkkmgo...............
.......oooooooooddkkrrkkkkrggo..........oo..
................ooookkkkkrrrggo........occo.
....................oodkrrrrrmo........ochho
......................oorrrrkkmo.......ohhho
........................orrkkkkmo......ochho
.........................okkkkkrgoo...occhho
..........................okkkrrggmooocchhho
...........................okrrrrmmmggghhho.
............................orrrrkkkgrrrhho.
.............................orrkkkkrrrkko..
..............................oodddrkkkoo...
................................ooooooo.....
""".split()
WHISKERS = [((4.8, 4.0, 10.4), (17.4, 2.2, 4.6)), ((4.6, 5.8, 10.2), (16.4, 8.4, 4.0))]


def dot(a, b):
    return sum(i * j for i, j in zip(a, b))


def unit(v):
    size = sqrt(dot(v, v))
    return tuple(i / size for i in v)


def cell(u, v):
    return floor(u), floor(v)


def around(x, y):
    return (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)


class Pose:
    def __init__(self, turn=0, tilt=0):
        self.turn, self.tilt = turn, tilt
        yaw, pitch = YAW * turn, PITCH * tilt * (1 - 0.18 * abs(turn))
        self.pull = 2.8 * abs(turn) * max(0, -tilt)
        cy, sy, cp, sp = cos(yaw), sin(yaw), cos(pitch), sin(pitch)
        self.axes = (cy, -sy * sp, sy * cp), (0, cp, sp), (-sy, -cy * sp, cy * cp)

    def screen(self, point):
        return tuple(dot(axis, point) for axis in self.axes)

    def model(self, point):
        return tuple(sum(axis[i] * k for axis, k in zip(self.axes, point)) for i in range(3))


def trace(pose, blobs, box):
    view = pose.model((0, 0, 1))
    solids = []
    for name, middle, size in blobs:
        ray = tuple(a / b for a, b in zip(view, size))
        solids.append((name, middle, size, ray, dot(ray, ray)))
    hits = {}
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            start = pose.model((x + 0.5, y + 0.5, 0))
            best = None
            for name, middle, size, ray, a in solids:
                gap = tuple((s - m) / r for s, m, r in zip(start, middle, size))
                b = dot(gap, ray)
                root = b * b - a * (dot(gap, gap) - 1)
                if root < 0:
                    continue
                depth = (sqrt(root) - b) / a
                if best is None or depth > best[0]:
                    point = tuple(s + depth * v for s, v in zip(start, view))
                    best = depth, name, point, tuple((p - m) / r**2 for p, m, r in zip(point, middle, size))
            if best:
                hits[x, y] = best
    return hits


def tidy(spots, room):
    kept = {s for s in spots if sum(n in spots for n in around(*s)) > 1}
    return kept | {s for s in room if sum(n in kept for n in around(*s)) > 2}


def ear(pose, side, flick):
    bx, by, bz = pose.screen((side * 7.0, -5.6, -0.8))
    tx, ty, tz = pose.screen((side * (10.6 + 1.6 * flick), -16.4 + 2.2 * flick, -2.6 - 1.5 * flick))
    lean, _, facing = pose.screen(unit((side * (0.24 + 0.3 * flick), 0.05, 0.96)))
    length = hypot(tx - bx, ty - by)
    ax, ay = (tx - bx) / length, (ty - by) / length
    ux, uy = (-ay, ax) if -ay * side > 0 else (ay, -ax)
    wide = hypot(4.9 * facing, 3.5 * sqrt(1 - facing**2))
    shift = 2.4 * lean * side

    def sample(x, y):
        v, u = (x - bx) * ax + (y - by) * ay, (x - bx) * ux + (y - by) * uy
        if not -3 <= v <= length:
            return 0
        f = 1 - max(v, 0) / length
        inner, outer = -1.14 * wide * f - 0.2, 0.86 * wide * f**0.86 + 0.2 + 0.7 * min(v, 0)
        if not inner <= u <= outer:
            return 0
        low = max(shift - 5.4 * facing * f, inner) + 1.5
        high = min(shift + 4.2 * facing * f**0.86, outer) - 1.1
        return 2 if facing > 0.45 and low <= u <= high and v < length - 2.4 else 1

    hits, hollow = {}, set()
    for y in range(-19, 0):
        for x in range(-17, 17):
            found = [sample(x + i / 6, y + j / 6) for i in (1, 3, 5) for j in (1, 3, 5)]
            if sum(map(bool, found)) > 4:
                v = (x + 0.5 - bx) * ax + (y + 0.5 - by) * ay
                hits[x, y] = bz + (tz - bz) * v / length + 0.6, "ear", side
                if found.count(2) > 4:
                    hollow.add((x, y))
    for spot in tidy(hollow, hits):
        hits[spot] = hits[spot][0], "hollow", side
    return hits


def fur(pose, hits):
    tones = {}
    for spot, (_, name, point, *_) in hits.items():
        if name in ("ear", "hollow"):
            tones[spot] = {"hollow": ("pink", "cocoa"), "ear": ("honey", "ginger")}[name][point > 0]
            continue
        x, y, z = point
        lit = dot(pose.screen(unit((x / 132, (y - 0.5) / 95, z / 121))), SUN)
        shade = 0 if lit > 0.20 else 1 if lit > 0.02 else 2
        mask = z > 0 and (x / 6.6) ** 2 + ((y - 5.9) / 4.6) ** 2 < 1
        if mask or name == "snout" and y > 1.2:
            tones[spot] = MILK[shade]
        else:
            tones[spot] = FUR[min(2, shade + (y > 7 and z < 4))]
    return tones


def stripes(pose, hits, tones):
    marks = {}
    for x, top, low in STRIPES:
        facing = pose.screen(unit((x, 0, 9)))[2]
        if facing < (0.62 if x > 0 and pose.turn > 0 else 0.42):
            continue
        line = {}
        for k in range(16):
            y = top + (low - top) * k / 15
            u, v, _ = pose.screen((x, y, 9.4 + 0.35 * (y + 4)))
            for dx in (-0.5, 0.5) if facing > 0.8 else (0,):
                spot = cell(u + dx, v)
                near = {hits.get((spot[0] + i, spot[1] + j), "00")[1] for i in (-1, 0, 1) for j in (-1, 0, 1)}
                if tones.get(spot) in FUR and hits[spot][1] in ("skull", "snout") and not near & {"0", "hollow"}:
                    line[spot] = "cocoa" if tones[spot] == "rust" else "rust"
        if len(line) > 2:
            marks.update(line)
    for side in (-1, 1):
        for y, reach in ((0.4, 38), (3.0, 34)):
            for k in range(12):
                a = radians(92 - reach * k / 11)
                u, v, depth = pose.screen((side * 12.4 * sin(a), y, 9 * cos(a)))
                spot = cell(u, v)
                if depth > 0.5 and tones.get(spot) in FUR:
                    marks[spot] = {"honey": "tan", "ginger": "rust", "rust": "cocoa"}[tones[spot]]
    tones.update(marks)


def edge(tones, lit=4):
    rim = {}
    for (x, y), tone in tones.items():
        if (x - 1, y) not in tones:
            if tone in ("honey", "cream", "milk", "pink") and x < lit:
                rim[x, y] = "light"
        elif (x, y - 1) not in tones and tone == "honey":
            rim[x, y] = "crown"
    for x, y in tones:
        for spot in around(x, y):
            if spot not in tones:
                rim[spot] = "outline"
    tones.update(rim)


def whiskers(pose, tones):
    for side in (-1, 1):
        for root, tip in WHISKERS:
            u, v, _ = pose.screen((side * root[0], root[1], root[2] - pose.pull))
            tu, tv, _ = pose.screen((side * tip[0], *tip[1:]))
            length = max(1, round(abs(tu - u)))
            hair = [cell(u + (tu - u) * k / length, v + (tv - v) * k / length) for k in range(length + 1)]
            hair = [spot for spot in hair if spot not in tones]
            if len(hair) > 1:
                tones.update(dict.fromkeys(hair, "whisker"))


def mouth(pose, tones):
    x, y, _ = pose.screen((0, 2.4, 13.4 - pose.pull))
    nx, ny = round(x - 0.5), round(y - 0.4)
    for i in (-1, 0, 1):
        tones[nx + i, ny] = "nose"
    tones[nx, ny + 1] = "nose"
    x, y, _ = pose.screen((0, 5.0, 12.6 - pose.pull))
    mx, my = round(x - 0.5), max(round(y - 0.4), ny + 2)
    smile = [(-3, 0), (-2, 1), (-1, 1), (0, 0), (1, 1), (2, 1), (3, 0)]
    if abs(pose.turn) > 0.6:
        near = 1 if pose.turn < 0 else -1
        smile = [(-2 * near, 0), (-near, 1), (0, 0), (near, 1), (2 * near, 1), (3 * near, 0)]
    for i, j in smile:
        if tones.get((mx + i, my + j)) in MILK:
            tones[mx + i, my + j] = "mouth"


def eyes(pose, tones):
    for side in (-1, 1):
        facing = cos(YAW * pose.turn + side * 0.436)
        wide = 4 if facing > 0.8 else 3 if facing > 0.5 else 2
        u, v, _ = pose.screen((side * 5.2, -0.6, 9.6))
        x = max(-9, min(9 - wide, floor(u - wide / 2 + 0.5)))
        y = floor(v - 2)
        outer = 0 if side < 0 else wide - 1
        for j in range(5):
            for i in range(wide):
                if 0 < j < 4 or i != outer and (wide < 4 or 0 < i < wide - 1):
                    tones[x + i, y + j] = "outline"
        tones[x + (wide > 2), y + 1] = "white"


def smooth(hits):
    rows = {}
    for x, y in hits:
        rows.setdefault(y, []).append(x)
    while len(rows[max(rows)]) < 7:
        chin = max(rows)
        for x in rows.pop(chin):
            del hits[x, chin]
    order = sorted(rows)
    for side in (-1, 1):
        reach = [max(side * x for x in rows[y]) for y in order]
        full = [min(max(reach[: i + 1]), max(reach[i:])) for i in range(len(reach))]
        for dent, run in groupby(range(len(order)), lambda i: full[i] > reach[i]):
            run = list(run)
            if dent and max(full[i] - reach[i] for i in run) == 1:
                for i in run:
                    hits[side * full[i], order[i]] = hits[side * reach[i], order[i]]


def face(pose, flick=0, skull=None):
    hits = dict(skull or bone(pose))
    for side in (-1, 1):
        for spot, hit in ear(pose, side, flick).items():
            if spot not in hits or hit[0] > hits[spot][0]:
                hits[spot] = hit
    smooth(hits)
    tones = fur(pose, hits)
    stripes(pose, hits, tones)
    edge(tones)
    whiskers(pose, tones)
    mouth(pose, tones)
    return tones


def bone(pose):
    blobs = [(n, (x, y, z - pose.pull * (n == "snout")), size) for n, (x, y, z), size in SKULL]
    return trace(pose, blobs, (-17, -19, 17, 13))


def stamp(target, tones, x, y):
    for (u, v), tone in tones.items():
        if 0 <= x + u < target.width and 0 <= y + v < target.height:
            target.putpixel((x + u, y + v), KEYS[tone])


def heads():
    strip = HEAD[1] + EARS
    sheet = Image.new("L", (TURNS * HEAD[0], TILTS * strip))
    for row in range(TILTS):
        for column in range(TURNS):
            pose = Pose(2 * column / (TURNS - 1) - 1, 2 * row / (TILTS - 1) - 1)
            skull = bone(pose)
            for flick in (0, 1):
                tile = Image.new("L", (HEAD[0], EARS if flick else HEAD[1]))
                stamp(tile, face(pose, flick, skull), HEAD[0] // 2, 21)
                sheet.paste(tile, (column * HEAD[0], row * strip + flick * HEAD[1]))
    return sheet


def torso(breath, lean):
    b = breath / (BREATHS - 1)
    lift = -round(b)

    def bow(y):
        return lean * min(1, max(0, (-y - 6) / 14))

    parts = [
        ("neck", (-0.4, -20.5 + lift, 0), (6.6, 5.0, 5)),
        ("chest", (-1.4, -14.6 - 0.5 * b, 2), (7.5 + 0.5 * b, 7.6, 6.4)),
        ("back", (3.6, -11.8 - 0.4 * b, -1), (8.2 + 0.6 * b, 9.2 + 0.4 * b, 6.4)),
        ("back", (8.2, -7.0, -1), (7.6 + 0.4 * b, 6.9 + 0.3 * b, 6.4)),
        ("haunch", (8.6, -5.2, 4.2), (6.4, 5.4, 5)),
        ("far", (-6.0, -7.0, 4), (2.5, 8.6, 2.6)),
        ("near", (-0.8, -7.0, 6.5), (2.7, 8.6, 2.8)),
        ("toes", (-7.0, -2.0, 7), (3.2, 2.0, 3)),
        ("toes", (-1.6, -1.9, 9), (3.3, 2.0, 3)),
        ("toes", (4.8, -1.7, 9), (3.8, 1.9, 3)),
    ]
    parts = [(name, (x + bow(y), y, z), size) for name, (x, y, z), size in parts]
    hits = trace(Pose(), parts, (-13, -26, 20, 0))
    tones = {}
    for (x, y), (depth, name, point, normal) in hits.items():
        lit = dot(unit(normal), SUN)
        shade = 0 if lit > 0.45 else 1 if lit > 0.12 else 2
        tone = FUR[shade]
        if name in ("back", "haunch"):
            tone = ("ginger", "rust", "cocoa")[0 if lit > 0.62 else 1 if lit > 0.12 else 2]
        if name == "toes":
            tone = MILK[0 if lit > 0.35 else 1 if lit > 0 else 2]
        if name in ("chest", "neck") and point[0] < -1.0 + bow(y) and y < -8:
            tone = MILK[0 if lit > 0.4 else 1]
        tones[x, y] = tone
    for (x, y), (depth, name, *_) in hits.items():
        for spot in ((x - 1, y), (x + 1, y), (x, y - 1)):
            if spot in hits and hits[spot][0] - depth > 2.6 and hits[spot][1] != name:
                tones[x, y] = "cocoa"
    for i, (x, y, wide) in enumerate(((10, -18, 4), (13, -14, 5), (15, -10, 5))):
        right = max(u for u, v in tones if v == y)
        for j in (0, 1):
            for k in range(wide):
                spot = right - k + j, y + j
                if spot in tones:
                    tones[spot] = "dark"
    edge(tones, 0)
    scarf(tones, lift, lean)
    return tones


def scarf(tones, lift, lean):
    wrap = trace(Pose(), [
        ("wrap", (-0.2 + lean, -21.6 + lift, 1), (8.6, 2.9, 7.6)),
        ("knot", (6.4 + lean, -20.6 + lift, 7), (2.5, 2.3, 2)),
    ], (-13, -27, 20, -14))
    cloth = {}
    for spot, (_, name, _, normal) in wrap.items():
        lit = dot(unit(normal), SUN)
        cloth[spot] = CLOTH[0 if lit > 0.72 else 1 if lit > 0.1 else 2]
    for x, y in list(cloth):
        for spot in around(x, y):
            if spot not in cloth:
                tones[spot] = "outline" if tones.get(spot, "outline") == "outline" else "shade"
    tones.update(cloth)


def bodies():
    sheet = Image.new("L", (BREATHS * BODY[0], LEANS * BODY[1]))
    for lean in range(LEANS):
        for breath in range(BREATHS):
            tile = Image.new("L", BODY)
            stamp(tile, torso(breath, lean - 1), 14, 30)
            sheet.paste(tile, (breath * BODY[0], lean * BODY[1]))
    return sheet


def ribbon(frame):
    tones = {}
    for x in range(18):
        s = x / 17
        phase = 5.6 * s - 2 * pi * frame / WAVES
        y = round(5 + 3.4 * s * s + 2.2 * s * sin(phase))
        slope = cos(phase) * s
        for j in range(3 + (x > 11)):
            if x == 17 and j == 1:
                continue
            tones[x, y + j] = "glow" if j == 0 and slope < -0.25 else "fold" if slope > 0.3 or j > 2 else "scarf"
    edge(tones, 0)
    return tones


def ribbons():
    sheet = Image.new("L", (WAVES * RIBBON[0], RIBBON[1]))
    for frame in range(WAVES):
        tile = Image.new("L", RIBBON)
        stamp(tile, ribbon(frame), 2, 0)
        sheet.paste(tile, (frame * RIBBON[0], 0))
    return sheet


def compose():
    parts = [heads(), bodies(), ribbons()]
    sheet = Image.new("L", (max(p.width for p in parts), sum(p.height for p in parts)))
    y = 0
    for part in parts:
        sheet.paste(part, (0, y))
        y += part.height
    return sheet


def ink(sheet, night):
    colors = [ImageColor.getrgb("#" + pair.split("/")[-1 if night else 0]) for pair in INKS.values()]
    tables = [[0, *channel] + [0] * (255 - len(colors)) for channel in zip(*colors)]
    return Image.merge("RGBA", [sheet.point(table) for table in (*tables, [0] + [255] * 255)])


def rest(night=False):
    pose = Pose(-4 / 7)
    head = face(pose)
    eyes(pose, head)
    tail = {(x, y): TAIL_INKS[k] for y, row in enumerate(TAIL) for x, k in enumerate(row) if k != "."}
    sheet = Image.new("L", (72, 76))
    stamp(sheet, tail, 27, 48)
    stamp(sheet, ribbon(0), 28, 24)
    stamp(sheet, torso(0, -1), 21, 54)
    stamp(sheet, head, 19, 21)
    return ink(sheet, night)


if __name__ == "__main__":
    sheet = compose()
    both = Image.new("RGBA", (sheet.width, 2 * sheet.height))
    both.paste(ink(sheet, False), (0, 0))
    both.paste(ink(sheet, True), (0, sheet.height))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    both.save(OUT, lossless=True, quality=100, method=6)
    print(both.size, OUT.stat().st_size)

import sys
from collections import defaultdict
from dataclasses import dataclass
from math import dist
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "public/art"
sys.path += [str(ROOT / "art-src/hero"), str(ROOT / "art-src/footer")]

import build as hero
import city as footer
from station import paving

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
SAIL = ("939dd3", "fac8a5", "a36d9a")
HOUSE, FRAME = "ef7956/775bb9", "693255/312354"
WARM = [("ffb990", "db7a9b"), ("ffbd99", "ff8593"), ("fd9e87", "fcd7ac"), ("f18b77", "ffdd9b")]


@dataclass(frozen=True)
class Pane:
    tower: int
    x: int
    y: int
    w: int
    h: int
    on: bool
    light: str


def hero_layer(paint, tint):
    panes = []
    rect, tower = hero.rect, hero.tower
    count = 0

    def pane(x, y, w, h, on, light, color):
        panes.append(Pane(count, x + hero.CENTER, y, w, h, on, light))
        rect(x, y, w, h, tint or color)

    def survey(x, y, w, depth, style=0, top=True):
        nonlocal count
        count += 1

        def draw(u, v, width, height, color):
            band = style == 1 and height == 1 and color in hero.DEPTH[depth][1:3]
            if not (y + 1 < v < 243 and height < 4 and x <= u and width < w and (band or u > x)):
                return rect(u, v, width, height, color)
            on = color in hero.LIGHTS
            light = color if on else hero.LIGHTS[(u * 7 + v * 3) % 4]
            step = 3 if width > 2 else width
            for i in range(u, u + width, step):
                pane(i, v, min(step, u + width - i), height, on, light, color)

        hero.rect = draw
        tower(x, y, w, depth, style, top)
        hero.rect = house

    def house(u, v, width, height, color):
        if not (width == 5 and height in (6, 8)):
            return rect(u, v, width, height, color)
        rect(u, v, width, height, color)
        for dy, h in (0, 2), (3, 3):
            pane(u, v + dy, width, h, color == HOUSE, HOUSE, color)

    hero.rect, hero.tower = house, survey
    hero.rgb.cache_clear()
    hero.layer = Image.new("RGBA", (hero.WIDTH, hero.HEIGHT))
    hero.draw = ImageDraw.Draw(hero.layer)
    paint()
    hero.rect, hero.tower = rect, tower
    return hero.layer, panes


def footer_layer(tint, slots=None):
    panes = []
    tower, canvas = footer.tower, footer.Cutout
    context = None
    count = 0

    class Survey(canvas):
        def pane(self, x, y, w, h, on, light, color):
            panes.append(Pane(count, x, y, w, h, on, light))
            super().box(x, y, w, h, tint or color)

        def box(self, x, y, w, h, color):
            if context:
                left, top, depth = context
                if left < x and top + 1 < y < 204 and w < 3 and h < 3:
                    return self.pane(x, y, w, h, True, color, color)
            elif color in SAIL and (w, h) == (2, 1):
                return self.pane(x, y, w, h, True, color, color)
            super().box(x, y, w, h, color)
            if color == "505184":
                for i in range(x + 2, x + w - 2, 3):
                    self.pane(i, y, 2, 1, False, SAIL[1], color)

        def dot(self, x, y, color):
            if context and context[1] + 1 < y:
                w, h = slots[count] if slots else (1, 1)
                self.pane(x, y, w, h, False, WARM[context[2]][(x * 5 + y) % 2], color)
            else:
                super().dot(x, y, color)

    def survey(p, r, x, y, w, depth, style=0):
        nonlocal context, count
        count += 1
        context = x, y, depth
        tower(p, r, x, y, w, depth, style)
        context = None

    footer.tower, footer.Cutout = survey, Survey
    scene = footer.city()
    paving(scene, Random(13))
    footer.tower, footer.Cutout = tower, canvas
    return scene.image, panes


def slot_sizes(panes):
    towers = defaultdict(list)
    for p in panes:
        towers[p.tower].append(p)
    return {tower: (max(p.w for p in group), max(p.h for p in group)) for tower, group in towers.items()}


class City:
    def __init__(self, render, front):
        self.art = render(None)[0].load()
        black, panes = render("000000")
        white = render("ffffff")[0].load()
        black, cover = black.load(), front.load()
        owner = {}
        for pane in panes:
            for x in range(pane.x, pane.x + pane.w):
                for y in range(pane.y, pane.y + pane.h):
                    owner[x, y] = pane
        self.pixels = defaultdict(list)
        for (x, y), pane in owner.items():
            if 0 <= x < front.width and black[x, y] != white[x, y] and cover[x, y][3] < 128:
                self.pixels[pane].append((x, y))
        self.whole = [p for p in self.pixels if len(self.pixels[p]) == p.w * p.h]

    def glass(self, pane):
        dark = [p for p in self.whole if p.tower == pane.tower and not p.on]
        near = sorted(dark, key=lambda p: dist((p.x, p.y), (pane.x, pane.y)))[:5]
        spots = [self.art[p.x, p.y][:3] for p in near] or [self.art[pane.x - 1, pane.y][:3]]
        return min(spots, key=sum)

    def floors(self, left, right, count):
        rows = defaultdict(list)
        for p in self.whole:
            if left <= p.x < right:
                rows[p.tower, p.y].append(p)
        best = {}
        for (tower, _), row in rows.items():
            dark = [p for p in row if not p.on]
            story = sorted(dark if len(dark) > 3 else row, key=lambda p: p.x)
            if 5 <= len(story) <= 9 and len(story) > len(best.get(tower, [])):
                best[tower] = story
        return sorted(best.values(), key=len, reverse=True)[:count]

    def homes(self, left, right, count, used):
        """A lit window and its nearest dark neighbour: the light moves from room to room."""
        free = [p for p in self.whole if left <= p.x < right and p.light != HOUSE and p not in used]
        dark = [p for p in free if not p.on]
        lit = [p for p in free if p.on]
        Random(8).shuffle(lit)
        pairs = []
        for p in lit:
            if len(pairs) == count:
                break
            if all(dist((p.x, p.y), (q.x, q.y)) > 9 for q, _ in pairs):
                room = min(dark, key=lambda q: (q.tower != p.tower, abs(q.x - p.x) + 3 * abs(q.y - p.y)))
                dark.remove(room)
                pairs.append([p, room])
        return pairs


def runs(pixels):
    for x, y in sorted(pixels, key=lambda spot: spot[::-1]):
        if (x - 1, y) not in pixels:
            w = 1
            while (x + w, y) in pixels:
                w += 1
            yield x, y, w


def encode(city, area, homes, floors, tv, lamps=True):
    lights, tones = [], []

    def index(table, item):
        if item not in table:
            table.append(item)
        return DIGITS[table.index(item)]

    def tone(color):
        near = next((t for t in tones if dist(t, color) < 18), color)
        return index(tones, near)

    def record(p, x, y, w, h):
        spot = "".join(DIGITS[n // 36] + DIGITS[n % 36] for n in (x, y))
        return spot + DIGITS[w] + DIGITS[h * 2 + p.on] + index(lights, p.light) + (tone(city.glass(p)) if p.on else "0")

    whole = lambda p: record(p, p.x, p.y, p.w, p.h)
    stories = city.floors(*floors)
    used = {p for story in stories for p in story}
    screens = [p for p in city.whole if (p.x, p.y) in tv]
    used.update(screens)
    pairs = city.homes(*homes, used)
    used.update(p for pair in pairs for p in pair)
    Random(3).shuffle(stories)
    rest = [p for p in city.pixels if lamps and p.on and p not in used and area[0] <= p.x < area[1]]
    solid = set(city.whole)
    data = {
        "homes": " ".join("".join(map(whole, pair)) for pair in pairs),
        "floors": " ".join("".join(map(whole, story)) for story in stories),
        "screens": "".join(map(whole, screens)),
        "lamps": "".join(
            whole(p) if p in solid else "".join(record(p, x, y, w, 1) for x, y, w in runs(city.pixels[p])) for p in rest
        ),
    }
    data["lights"] = " ".join(light if "/" in light else f"{light}/{light}" for light in lights)
    data["glass"] = " ".join("%02x%02x%02x" % t for t in tones)
    return data


def cover(*rows):
    atlas = Image.open(ART / "hero/night.webp").convert("RGBA")
    image = Image.new("RGBA", (hero.WIDTH, hero.HEIGHT))
    for row in rows:
        image.alpha_composite(atlas.crop((0, row * hero.HEIGHT, hero.WIDTH, (row + 1) * hero.HEIGHT)))
    return image


if __name__ == "__main__":
    hero.night = True
    slots = slot_sizes(footer_layer(None)[1])
    platform = Image.open(ART / "footer/layers.webp").convert("RGBA").crop((0, 0, 864, 336))
    skyline = City(lambda tint: hero_layer(hero.bay, tint), cover(3, 4, 5))
    houses = City(lambda tint: hero_layer(hero.riverside, tint), cover(5))
    station = City(lambda tint: footer_layer(tint, slots), platform)
    scenes = {
        "skyline": encode(skyline, (200, 1000), (575, 960, 50), (590, 880, 10), [(806, 136), (628, 187)]),
        "houses": encode(houses, (200, 1000), (400, 940, 24), (0, 0, 0), []),
        "station": encode(station, (0, 864), (285, 656, 50), (285, 640, 10), [(557, 121), (339, 87)], lamps=False),
    }
    lines = []
    for name, scene in scenes.items():
        lines.append(f"export const {name} = {{")
        lines += [f'  {key}: "{value}",' for key, value in scene.items()]
        lines.append("};")
    (ROOT / "public/city-windows-data.js").write_text("\n".join(lines) + "\n")

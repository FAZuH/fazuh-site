import sys
from math import hypot
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT / "art-src/hero"), str(ROOT / "art-src/footer")]

import build as hero
from city import Cutout
from paint import Painting, mix, rgb

W = 720
NIGHT = "0c0d18"
BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)


def threshold(x, y):
    return (BAYER[(y % 4) * 4 + x % 4] + 0.5) / 16


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


class Strip(Cutout):
    def __init__(self, h, w=W):
        Painting.__init__(self, w, h)

    def paste(self, image, x=0, y=0):
        self.image.alpha_composite(image, (x, y))

    def disc(self, x, y, r, color):
        for dy in range(-r, r + 1):
            half = round((r * r + r - dy * dy) ** 0.5) if r * r + r > dy * dy else 0
            self.box(x - half, y + dy, 2 * half + 1, 1, color)

    def ring(self, x, y, r, color, thick=1):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if r - thick < hypot(dx, dy) - 0.5 + 0.5 <= r + 0.4:
                    self.dot(x + dx, y + dy, color)

    def wire(self, x, y, u, v, sag, color, width=1):
        for i in range(u - x + 1):
            t = i / (u - x)
            self.box(x + i, round(y + (v - y) * t + 4 * sag * t * (1 - t)), 1, width, color)

    def tint(self, color, strength):
        """Mix every painted pixel towards a colour. strength(x, y) is 0 to 1."""
        pixels = self.image.load()
        for y in range(self.image.height):
            for x in range(self.image.width):
                *tone, alpha = pixels[x, y]
                amount = strength(x, y)
                if alpha and amount > 0:
                    pixels[x, y] = (*mix(tone, color, min(1, amount)), alpha)

    def fill(self, paint, top=0, bottom=None):
        """Set pixels from paint(x, y) -> (colour, alpha 0 to 1) or None."""
        pixels = self.image.load()
        for y in range(top, bottom or self.image.height):
            for x in range(self.image.width):
                color, alpha = paint(x, y) or (None, 0)
                if alpha > 0:
                    pixels[x, y] = (*rgb(color), round(255 * min(1, alpha)))


def ramp(stops, t):
    for (a, start), (b, end) in zip(stops, stops[1:]):
        if t <= b:
            return mix(start, end, (t - a) / (b - a))
    return tuple(rgb(stops[-1][1]))


def hero_layer(w, h, center, late, paint):
    """Run the hero's own brushes on a new layer. late 0 is its sunset palette, 1 its night."""

    def blend(color):
        if not isinstance(color, str):
            return color
        day, _, evening = color.partition("/")
        return mix(day, evening or day, late)

    kept = {name: getattr(hero, name) for name in ("rgb", "WIDTH", "HEIGHT", "CENTER", "LEFT", "RIGHT")}
    hero.rgb, hero.night = blend, False
    hero.WIDTH, hero.HEIGHT, hero.CENTER, hero.LEFT, hero.RIGHT = w, h, center, -center, w - center
    hero.layer = Image.new("RGBA", (w, h))
    hero.draw = ImageDraw.Draw(hero.layer)
    paint()
    image = hero.layer
    for name, value in kept.items():
        setattr(hero, name, value)
    return image


def save(image, name, folder="public/art/scenery"):
    out = ROOT / folder
    out.mkdir(parents=True, exist_ok=True)
    image.save(out / f"{name}.webp", lossless=True, quality=100, method=6)

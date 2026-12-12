from pathlib import Path

from PIL import Image, ImageDraw

OUTPUT = Path(__file__).resolve().parents[2] / "public" / "art" / "about"


def rgb(color):
    if isinstance(color, tuple):
        return color
    return bytes.fromhex(color)


def mix(start, end, amount):
    amount = max(0, min(1, amount))
    return tuple(round(a + (b - a) * amount) for a, b in zip(rgb(start), rgb(end)))


class Pixels:
    def __init__(self, size, base):
        self.image = Image.new("RGB", size, "#" + base)
        self.draw = ImageDraw.Draw(self.image)

    def dot(self, color, x, y):
        self.draw.point((x, y), tuple(rgb(color)))

    def polygon(self, color, *points):
        self.draw.polygon(points, tuple(rgb(color)))

    def line(self, color, *points, width=1):
        self.draw.line(points, tuple(rgb(color)), width=width)

    def oval(self, color, x, y, w, h):
        self.draw.ellipse((x, y, x + w - 1, y + h - 1), tuple(rgb(color)))

    def save(self, name):
        OUTPUT.mkdir(exist_ok=True, parents=True)
        self.image.save(OUTPUT / f"{name}.webp", lossless=True, method=6)

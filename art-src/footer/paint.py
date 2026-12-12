from math import hypot

from PIL import Image, ImageDraw

W, H = 864, 336
NIGHT = "0c0d18"


def rgb(color):
    return bytes.fromhex(color) if isinstance(color, str) else color


def mix(a, b, amount):
    return tuple(round(x + (y - x) * amount) for x, y in zip(rgb(a), rgb(b)))


class Painting:
    def __init__(self, w=W, h=H):
        self.image = Image.new("RGBA", (w, h))
        self.brush = ImageDraw.Draw(self.image)

    def dot(self, x, y, c):
        self.brush.point((x, y), tuple(rgb(c)))

    def box(self, x, y, w, h, c):
        self.brush.rectangle((x, y, x + w - 1, y + h - 1), tuple(rgb(c)))

    def line(self, color, *points, width=1):
        self.brush.line(points, tuple(rgb(color)), width=width)

    def shape(self, color, *points):
        self.brush.polygon(points, tuple(rgb(color)))

    def oval(self, x, y, rx, ry, color):
        self.brush.ellipse((x - rx, y - ry, x + rx, y + ry), tuple(rgb(color)))

    def wash(self, x, y, w, h, start, end):
        for row in range(h):
            self.box(x, y + row, w, 1, mix(start, end, row / (h - 1)))

    def light(self, x, y, rx, ry, color, power=1):
        pixels = self.image.load()
        for j in range(max(y - ry, 0), min(y + ry, self.image.height)):
            for i in range(max(x - rx, 0), min(x + rx, self.image.width)):
                d = hypot((i - x) / rx, (j - y) / ry)
                if d < 1:
                    r, g, b, a = pixels[i, j]
                    strength = power * (1 - d) ** 2
                    pixels[i, j] = (
                        *(mix((r, g, b), color, strength) if a else rgb(color)),
                        max(a, round(255 * strength)),
                    )

    def letters(self, x, y, text, color, scale=1):
        for ch in text:
            for i, row in enumerate(FONT[ch]):
                for j in range(5):
                    if row & (16 >> j):
                        self.box(x + j * scale, y + i * scale, scale, scale, color)
            x += scale * 6


FONT = {
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14],
    "G": [14, 17, 16, 23, 17, 17, 15],
    "I": [14, 4, 4, 4, 4, 4, 14],
    "K": [17, 18, 20, 24, 20, 18, 17],
    "L": [16, 16, 16, 16, 16, 16, 31],
    "N": [17, 25, 25, 21, 19, 19, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "R": [30, 17, 17, 30, 20, 18, 17],
}

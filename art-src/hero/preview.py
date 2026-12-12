from math import hypot
from pathlib import Path

from PIL import Image, ImageDraw

ART = Path(__file__).resolve().parents[2] / "public" / "art"
WIDTH, HEIGHT = 600, 315
SUN = 405
TOP = 19
ROOF = 379


def lettering():
    mask = Image.new("L", (58, 12))
    draw = ImageDraw.Draw(mask)
    draw.rectangle((0, 0, 9, 2), 255)
    draw.rectangle((0, 0, 2, 11), 255)
    draw.rectangle((0, 5, 8, 7), 255)
    draw.polygon(
        [
            (12, 11),
            (12, 2),
            (14, 0),
            (19, 0),
            (21, 2),
            (21, 11),
            (19, 11),
            (19, 8),
            (14, 8),
            (14, 11),
        ],
        255,
    )
    draw.rectangle((15, 3, 18, 5), 0)
    draw.rectangle((24, 0, 33, 2), 255)
    for row in range(6):
        draw.line((29 - row, 3 + row, 33 - row, 3 + row), 255)
    draw.rectangle((24, 9, 33, 11), 255)
    draw.rectangle((36, 3, 38, 9), 255)
    draw.rectangle((37, 9, 45, 10), 255)
    draw.rectangle((38, 11, 45, 11), 255)
    draw.rectangle((43, 3, 45, 10), 255)
    draw.rectangle((48, 0, 50, 11), 255)
    draw.rectangle((55, 0, 57, 11), 255)
    draw.rectangle((48, 5, 57, 7), 255)
    return mask


def name(card, x, y, scale):
    mask = lettering().resize((58 * scale, 12 * scale), Image.Resampling.NEAREST)
    for offset, color in [(3, "#25112e"), (2, "#923049"), (1, "#f3784c")]:
        card.paste(
            color,
            (x, y + offset * scale, x + mask.width, y + mask.height + offset * scale),
            mask,
        )
    face = Image.new("RGB", mask.size, "#ffffff")
    draw = ImageDraw.Draw(face)
    for row, color in [(1, "#fffae8"), (5, "#ffeccb"), (8, "#ffdea4"), (10, "#ffbf76")]:
        draw.rectangle((0, row * scale, face.width, face.height), fill=color)
    card.paste(face, (x, y), mask)


def skyline():
    atlas = Image.open(ART / "hero" / "sunset.webp").convert("RGBA")
    scene = Image.new("RGBA", (WIDTH, HEIGHT), "#0c0d18")
    for i in range(6):
        x = 720 - (ROOF if i == 5 else SUN)
        y = i * 360 + TOP
        plane = atlas.crop((x, y, x + WIDTH, y + HEIGHT))
        if i == 1:
            bank = plane.crop((42, 0, 215, HEIGHT))
            plane.paste(bank.resize((215, HEIGHT), Image.Resampling.NEAREST), (0, 0))
        scene.alpha_composite(plane)
        if i == 2:
            train = atlas.crop((0, 2160, 200, 2174))
            scene.alpha_composite(train, (SUN - 133, 218 - TOP))
        if i == 4:
            u, v = SUN - 103, 245 - TOP
            cup = scene.crop((u, v + 1, u + 23, v + 17))
            scene.paste(cup.resize((23, 25), Image.Resampling.NEAREST), (u, v + 1))

    frame = 5 * 72
    tabby = atlas.crop((frame, 2178, frame + 72, 2254))
    scene.alpha_composite(tabby, (ROOF + 12, 247 - TOP))
    return scene.convert("RGB")


def smooth(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def shade(scene):
    mask = Image.new("L", scene.size)
    pixels = mask.load()
    for y in range(HEIGHT):
        for x in range(WIDTH):
            left = smooth((SUN - x - 12) / 99)
            sky = smooth((200 - y) / 96)
            base = smooth((y - 266) / 52)
            west = smooth((260 - x) / 250)
            dusk = left * (0.2 + 0.56 * sky)
            distance = hypot(x - 286, (y - 67) * 1.3)
            dusk += (1 - dusk) * 0.72 * smooth((128 - distance) / 72)
            pixels[x, y] = round(255 * max(dusk, 0.87 * west, 0.82 * base))
    scene.paste("#0d0d22", (0, 0, WIDTH, HEIGHT), mask)


def accents(scene):
    draw = ImageDraw.Draw(scene)
    for x, y, size in [
        (80, 86, 1),
        (117, 36, 1),
        (135, 63, 3),
        (224, 22, 1),
        (319, 48, 1),
        (373, 60, 1),
    ]:
        draw.line((x - size, y, x + size, y), "#f0a283")
        draw.line((x, y - size - 1, x, y + size + 1), "#f0a283")
        draw.point((x, y), "#fff6c2")
    for x, y, dy in [(381, 115, -2), (389, 111, -3), (401, 107, 1), (396, 118, -1)]:
        draw.line([(x - 3, y + dy), (x, y), (x + 3, y - 2)], "#783044")
    for x, y, sag in [(116, 167, 24), (110, 164, 22), (119, 176, 36)]:
        points = []
        for i in range(x + 1):
            t = i / x
            height = round(y + (1 - t) * (-85 + 4 * t * sag))
            points.append((i, height))
        draw.line(points, "#0b0b18")
    draw.rectangle((114, 155, 116, 229), "#0b0b18")
    for y in [165, 177]:
        draw.rectangle((107, y, 123, y + 1), "#0b0b18")
        for x in [109, 112, 119, 122]:
            draw.line((x, y - 3, x, y), "#0b0b18")


def card():
    scene = skyline()
    shade(scene)
    accents(scene)
    preview = scene.resize((1200, 630), Image.Resampling.NEAREST)
    name(preview, 306, 120, 7)
    return preview


if __name__ == "__main__":
    card().save(ART / "preview.png", optimize=True)

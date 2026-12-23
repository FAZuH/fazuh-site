from math import sin
from pathlib import Path
from random import Random

import kopi
import sky
from commuter import train
from paint import H, W
from passengers import cat_body, cat_head
from PIL import Image
from station import lamp, paving, platform


def compose():
    city = sky.background()
    paving(city, Random(13))
    near = platform()
    cars = train()
    frame = city.image.copy()
    frame.alpha_composite(cars.image, (-280, 112))
    for dy in range(86):
        y = 234 + dy
        sy = 217 - dy
        dx = round(sin(dy * 2.1) * 2 + sin(dy * 0.4))
        row = frame.crop((0, sy, W, sy + 1))
        row.putalpha(round(255 * (0.65 - dy * 0.004)))
        frame.alpha_composite(row, (dx, y))
    frame.alpha_composite(near.image)
    frame.alpha_composite(lamp(False).image, (442, 145))
    kopi.vendor(frame)
    frame.alpha_composite(Image.open(Path(__file__).with_name("tail.png")))
    frame.alpha_composite(cat_body(0, 0, False), (328, 201))
    frame.alpha_composite(cat_head(0, 0, False), (333, 223))
    rails = H + 112
    bodies = rails + 112
    heads = bodies + 3 * 68
    layers = Image.new("RGBA", (W, heads + 7 * 28))
    layers.paste(near.image, (0, 0))
    layers.paste(city.image.crop((0, H - 112, W, H)), (0, H))
    layers.paste(cars.image, (0, rails))
    layers.paste(lamp(False).image, (720, rails + 68))
    layers.paste(lamp(True).image, (750, rails + 68))
    for pitch in range(-1, 2):
        for lean in range(-2, 3):
            for raining in (False, True):
                column = lean + 2 + (5 if raining else 0)
                layers.paste(cat_body(lean, pitch, raining), (column * 64, bodies + (pitch + 1) * 68))
    for nod in range(-3, 4):
        for turn in range(-4, 5):
            for closed in (False, True):
                column = turn + 4 + (9 if closed else 0)
                layers.paste(cat_head(turn, nod, closed), (column * 44, heads + (nod + 3) * 28))
    return frame, layers


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[2] / "public/art/footer"
    folder.mkdir(parents=True, exist_ok=True)
    still, layers = compose()
    still.save(folder / "cikini.webp", lossless=True)
    layers.save(folder / "layers.webp", lossless=True)
    sky.atlas().save(folder / "sky.webp", lossless=True)
    kopi.atlas().save(folder / "kopi.webp", lossless=True)

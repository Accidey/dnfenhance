# -*- coding: utf-8 -*-
"""Build a unified carbon pair from the existing 16x16 AI carbon icon.

The BOX downscale averaged the AI art's thin ember cracks into dark olive tones.
This script restores them at the 16x16 level: every warm pixel (r-b >= 15) is
pushed to the ember/gold palette (two tiers by luminance), giving:
  furnace_carbon.png            = dark chunk + orange ember cracks
  advanced_furnace_carbon.png   = same chunk (slightly darker) + golden veins
Pixel-identical silhouettes -> a perfectly unified item family.
"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEMS = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/item")

EMBER_BRIGHT = (235, 125, 35, 255)
EMBER_DARK = (170, 85, 25, 255)
GOLD_BRIGHT = (252, 204, 66, 255)
GOLD_DARK = (200, 150, 40, 255)


def restore_cracks(img, bright, dark, darken_body=0):
    img = img.copy()
    data = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = data[x, y]
            if a == 0:
                continue
            if r - b >= 15:
                data[x, y] = bright if r >= 55 else dark
            elif darken_body:
                data[x, y] = (max(0, r - darken_body), max(0, g - darken_body),
                              min(255, b + darken_body // 2), a)
    return img


def main():
    src = Image.open(os.path.join(ITEMS, "furnace_carbon.png")).convert("RGBA")

    carbon = restore_cracks(src, EMBER_BRIGHT, EMBER_DARK)
    carbon.save(os.path.join(ITEMS, "furnace_carbon.png"))
    print("saved furnace_carbon.png (embers restored)")

    advanced = restore_cracks(src, GOLD_BRIGHT, GOLD_DARK, darken_body=10)
    advanced.save(os.path.join(ITEMS, "advanced_furnace_carbon.png"))
    print("saved advanced_furnace_carbon.png (gold veins)")

    pad = 16
    sheet = Image.new("RGBA", (2 * 256 + pad * 3, 256 + pad * 2), (54, 54, 60, 255))
    x = pad
    for icon in (carbon, advanced):
        big = icon.resize((256, 256), Image.NEAREST)
        bg = checker()
        bg.paste(big, (0, 0), big)
        sheet.paste(bg, (x, pad))
        x += 256 + pad
    out = os.path.join(ROOT, "advanced_compare.png")
    sheet.save(out)
    print("preview:", out)


def checker(size=256, cell=16):
    bg = Image.new("RGBA", (size, size))
    for y in range(0, size, cell):
        for x in range(0, size, cell):
            c = (150, 150, 150, 255) if (x // cell + y // cell) % 2 == 0 else (110, 110, 110, 255)
            bg.paste(c, (x, y, x + cell, y + cell))
    return bg


if __name__ == "__main__":
    main()

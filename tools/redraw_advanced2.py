# -*- coding: utf-8 -*-
"""3-way compare for advanced furnace carbon:
1) current furnace carbon (reference)
2) recolored clone of it (ember -> gold, body darkened)  [pixel-perfect sibling]
3) new AI candidate (black-dominant prompt)
"""
import os
import sys

sys_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sys_path)

from PIL import Image

from process_ai_batch import process_item, checker

ROOT = os.path.dirname(sys_path)
SRC = os.path.join(ROOT, "generated-images")
ITEMS = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/item")

AI_NAME = "Pixel_art_game_item_icon_of_an_2026-09-09T14-24-21.png"


def recolor_carbon(src, dst):
    """Clone the current carbon icon: darken body slightly, turn ember cracks golden."""
    img = Image.open(src).convert("RGBA")
    data = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = data[x, y]
            if a == 0:
                continue
            if r >= 85 and (r - b) >= 26:
                # ember crack -> golden vein
                if r >= 170:
                    c = (252, 204, 66, a)
                elif r >= 125:
                    c = (216, 162, 42, a)
                else:
                    c = (176, 128, 36, a)
                data[x, y] = c
            else:
                # body -> slightly darker obsidian tone
                data[x, y] = (max(0, r - 8), max(0, g - 8), min(255, b + 5), a)
    img.save(dst)
    return img


def main():
    carbon = Image.open(os.path.join(ITEMS, "furnace_carbon.png")).convert("RGBA")
    recol = recolor_carbon(os.path.join(ITEMS, "furnace_carbon.png"),
                           os.path.join(ITEMS, "advanced_furnace_carbon.png"))
    ai = process_item(os.path.join(SRC, AI_NAME))
    ai.save(os.path.join(ROOT, "new_advanced_ai.png"))

    pad = 16
    sheet = Image.new("RGBA", (3 * 256 + pad * 4, 256 + pad * 2), (54, 54, 60, 255))
    x = pad
    for icon in (carbon, recol, ai):
        big = icon.resize((256, 256), Image.NEAREST)
        bg = checker()
        bg.paste(big, (0, 0), big)
        sheet.paste(bg, (x, pad))
        x += 256 + pad
    out = os.path.join(ROOT, "advanced_compare.png")
    sheet.save(out)
    print("preview:", out)


if __name__ == "__main__":
    main()

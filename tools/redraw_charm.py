# -*- coding: utf-8 -*-
"""Process the two new protection charm candidates into 16x16 and build a compare preview."""
import os
from PIL import Image

sys_path = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, sys_path)

from process_ai_batch import process_item, checker

ROOT = os.path.dirname(sys_path)
SRC = os.path.join(ROOT, "generated-images")

CANDIDATES = [
    ("charm_medal", "Pixel_art_game_item_icon_of_a__2026-09-09T14-08-59.png"),
    ("charm_tag", "Pixel_art_game_item_icon_of_a__2026-09-09T14-09-19.png"),
]

pad = 16
sheet = Image.new("RGBA", (len(CANDIDATES) * 256 + pad * (len(CANDIDATES) + 1), 256 + pad * 2), (54, 54, 60, 255))
x = pad
for name, src_name in CANDIDATES:
    icon = process_item(os.path.join(SRC, src_name))
    icon.save(os.path.join(ROOT, f"new_{name}.png"))
    big = icon.resize((256, 256), Image.NEAREST)
    bg = checker()
    bg.paste(big, (0, 0), big)
    sheet.paste(bg, (x, pad))
    x += 256 + pad
    print("saved", name)

out = os.path.join(ROOT, "charm_compare.png")
sheet.save(out)
print("preview:", out)

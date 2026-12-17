# -*- coding: utf-8 -*-
"""Generate a 1:1 (512x512) Modrinth logo from the enhancement furnace front texture.

Design: dark cavity background + vanilla stone frame + the lit furnace face (nearest-neighbor
upscale of the real in-game texture) + a hand-drawn pixel-font "+15" in mod rainbow colors
with Minecraft-style drop shadow.
"""
import os
import random
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONT_ON = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/block/enhancement_furnace_front_on.png")
OUT = os.path.join(ROOT, "logo.png")

SIZE = 512
BG = (23, 19, 15, 255)        # furnace cavity dark
BG_VAR = (30, 26, 21, 255)    # subtle background variation
OUTLINE = (0, 0, 0, 255)
FRAME = (62, 62, 62, 255)     # STONE_DD
FRAME_L = (87, 87, 87, 255)   # STONE_D

# mod rainbow palette (same as EnhanceLogic.RAINBOW)
RAINBOW = [(255, 85, 85, 255), (255, 170, 0, 255), (255, 255, 85, 255),
           (85, 255, 85, 255), (85, 255, 255, 255), (85, 85, 255, 255), (255, 85, 255, 255)]

# 5x7 pixel font
GLYPHS = {
    '+': ["00000",
          "00100",
          "00100",
          "11111",
          "00100",
          "00100",
          "00000"],
    '1': ["00100",
          "01100",
          "00100",
          "00100",
          "00100",
          "00100",
          "11111"],
    '5': ["11111",
          "10000",
          "10000",
          "11111",
          "00001",
          "00001",
          "11111"],
}


def draw_background(img):
    """Dark cavity background with soft 8px cell variation, framed like a block face."""
    img.paste(BG, (0, 0, SIZE, SIZE))
    rng = random.Random(20260909)
    cell = 8
    for y in range(0, SIZE, cell):
        for x in range(0, SIZE, cell):
            if rng.random() < 0.30:
                d = rng.randint(-4, 4)
                c = (BG[0] + d, BG[1] + d, BG[2] + d, 255)
                img.paste(c, (x, y, x + cell, y + cell))
    # block-like frame: 4px near-black outline + 4px stone-dark band + top-left highlight
    img.paste(OUTLINE, (0, 0, SIZE, 4))
    img.paste(OUTLINE, (0, SIZE - 4, SIZE, SIZE))
    img.paste(OUTLINE, (0, 0, 4, SIZE))
    img.paste(OUTLINE, (SIZE - 4, 0, SIZE, SIZE))
    img.paste(FRAME, (4, 4, SIZE - 4, 8))
    img.paste(FRAME, (4, SIZE - 8, SIZE - 4, SIZE - 4))
    img.paste(FRAME, (4, 4, 8, SIZE - 4))
    img.paste(FRAME, (SIZE - 8, 4, SIZE - 4, SIZE - 4))
    img.paste(FRAME_L, (8, 8, SIZE - 8, 10))
    img.paste(FRAME_L, (8, 8, 10, SIZE - 8))


def draw_text(img, text, colors, scale, x0, y0):
    """Flat pixel-font text, no shadow."""
    x = x0
    for ch, color in zip(text, colors):
        rows = GLYPHS[ch]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == '1':
                    px = x + rx * scale
                    py = y0 + ry * scale
                    img.paste(color, (px, py, px + scale, py + scale))
        x += (len(rows[0]) + 1) * scale  # glyph width + 1px logical gap


def main():
    # 1) furnace face: real in-game lit texture, nearest-neighbor upscale
    front = Image.open(FRONT_ON).convert("RGBA")
    scale = 24
    face = front.resize((16 * scale, 16 * scale), Image.NEAREST)

    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    draw_background(img)

    # furnace centered horizontally, bottom-anchored
    fx = (SIZE - face.width) // 2
    fy = SIZE - 16 - face.height
    img.paste(face, (fx, fy))

    # 2) "+15" rainbow headline above the furnace (lifted clear of the furnace top edge)
    text_scale = 12                      # 7px glyph -> 84px tall
    text_w = (3 * 5 + 2) * text_scale    # 3 glyphs (5px) + 2 gaps (1px)
    colors = [RAINBOW[0], RAINBOW[2], RAINBOW[4]]  # red / yellow / aqua
    draw_text(img, "+15", colors, text_scale,
              (SIZE - text_w) // 2, 18)

    img.save(OUT)
    print("saved", OUT, img.size)


if __name__ == "__main__":
    main()

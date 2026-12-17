# -*- coding: utf-8 -*-
"""Downscale AI-generated item art to 16x16 Minecraft item textures.

The AI images paint a FAKE transparency checkerboard (light-gray tiles) instead of real
alpha, so first chroma-key it away (bright + low-saturation pixels -> transparent),
erode 1px to kill the fringe, then alpha-crop -> center -> BOX resize -> hard alpha ->
small palette quantization for flat pixel-art shading.
"""
import os
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "generated-images")
ITEMS = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/item")

JOBS = [
    ("Pixel_art_game_item_icon_of_a__2026-09-09T13-45-46.png", "furnace_carbon.png"),
    ("Pixel_art_game_item_icon_of_a__2026-09-09T13-46-04.png", "advanced_furnace_carbon.png"),
    ("Pixel_art_game_item_icon_of_a__2026-09-09T13-46-29.png", "luck_charm.png"),
]


def key_background(img):
    """Bright, low-saturation pixels (the painted checkerboard) -> fully transparent."""
    data = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = data[x, y]
            mx, mn = max(r, g, b), min(r, g, b)
            if mn > 170 and (mx - mn) < 25:
                data[x, y] = (r, g, b, 0)
    return img


def hard_alpha(img, low=100, high=200):
    r, g, b, a = img.split()
    lut = [0 if v < low else (255 if v > high else int((v - low) / (high - low) * 255)) for v in range(256)]
    return Image.merge("RGBA", (r, g, b, a.point(lut)))


def keep_largest(img):
    """Zero out all but the largest opaque connected component (drops floating debris)."""
    w, h = img.size
    data = img.load()
    seen = [[False] * w for _ in range(h)]
    best, best_size = [], 0
    for sy in range(h):
        for sx in range(w):
            if seen[sy][sx] or data[sx, sy][3] == 0:
                continue
            comp = []
            stack = [(sx, sy)]
            seen[sy][sx] = True
            while stack:
                x, y = stack.pop()
                comp.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and data[nx, ny][3] > 0:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            if len(comp) > best_size:
                best, best_size = comp, len(comp)
    for y in range(h):
        for x in range(w):
            if data[x, y][3] > 0 and (x, y) not in best:
                data[x, y] = (0, 0, 0, 0)
    return img


def process(src, size=16, margin=1):
    img = Image.open(src).convert("RGBA")
    img = key_background(img)
    # erode 1px to remove the white fringe left by keying
    img.putalpha(img.getchannel("A").filter(ImageFilter.MinFilter(3)))
    bbox = img.getchannel("A").getbbox()
    if bbox:
        img = img.crop(bbox)
    w, h = img.size
    side = max(w, h)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(img, ((side - w) // 2, (side - h) // 2))
    inner = size - margin * 2
    small = hard_alpha(square.resize((inner, inner), Image.BOX))
    small = small.quantize(colors=12, method=Image.FASTOCTREE, dither=Image.NONE).convert("RGBA")
    small = keep_largest(small)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(small, (margin, margin), small)
    return out


def main():
    outs = []
    for src_name, dst_name in JOBS:
        src = os.path.join(SRC, src_name)
        dst = os.path.join(ITEMS, dst_name)
        icon = process(src)
        icon.save(dst)
        outs.append((dst_name, icon))
        print("saved", dst)

    pad = 16

    def checker(size=256, cell=16):
        bg = Image.new("RGBA", (size, size))
        for y in range(0, size, cell):
            for x in range(0, size, cell):
                c = (150, 150, 150, 255) if (x // cell + y // cell) % 2 == 0 else (110, 110, 110, 255)
                bg.paste(c, (x, y, x + cell, y + cell))
        return bg

    sheet = Image.new("RGBA", (3 * 256 + pad * 4, 256 + pad * 2), (54, 54, 60, 255))
    x = pad
    for name, icon in outs:
        big = icon.resize((256, 256), Image.NEAREST)
        cell_bg = checker()
        cell_bg.paste(big, (0, 0), big)
        sheet.paste(cell_bg, (x, pad))
        x += 256 + pad
    preview = os.path.join(ROOT, "ai_item_preview.png")
    sheet.save(preview)
    print("preview:", preview)


if __name__ == "__main__":
    main()

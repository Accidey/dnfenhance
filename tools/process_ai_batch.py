# -*- coding: utf-8 -*-
"""Batch-process AI-generated art into Minecraft textures.

Items (magenta-keyed) -> 16x16 transparent icons.
Block faces (full-frame) -> 16x16 opaque textures; the lit front also derives the
idle (unlit) front by mapping flame pixels to dark cavity tones (perfect alignment).
"""
import os
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "generated-images")
ITEMS = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/item")
BLOCKS = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/block")

ITEM_JOBS = [
    ("Pixel_art_game_item_icon_of_an_2026-09-09T14-03-48.png", "furnace_carbon.png"),
    ("Pixel_art_game_item_icon_of_a__2026-09-09T14-04-07.png", "luck_charm.png"),
]
BLOCK_JOBS = [
    ("blocks/Pixel_art_texture_for_a_Minecr_2026-09-09T14-03-15.png", "enhancement_furnace_side.png"),
    ("blocks/Pixel_art_texture_for_a_Minecr_2026-09-09T14-03-33.png", "enhancement_furnace_top.png"),
]
FRONT_ON_JOB = ("blocks/Pixel_art_texture_for_a_Minecr_2026-09-09T14-02-52.png", "enhancement_furnace_front_on.png")

CAVITY_DARK = (23, 19, 15, 255)
CAVITY_WARM = (52, 34, 20, 255)


# ---------------------------------------------------------------- items

def key_magenta(img, tol=110):
    """Adaptive background key: sample the 4 corner pixels, key everything close to that color."""
    w, h = img.size
    corners = [img.getpixel((0, 0)), img.getpixel((w - 1, 0)),
               img.getpixel((0, h - 1)), img.getpixel((w - 1, h - 1))]
    bg = tuple(sorted(c[i] for c in corners)[1] + sorted(c[i] for c in corners)[2] >> 1 for i in range(3))
    data = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = data[x, y]
            if ((r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2) ** 0.5 < tol:
                data[x, y] = (r, g, b, 0)
    return img


def hard_alpha(img, low=100, high=200):
    r, g, b, a = img.split()
    lut = [0 if v < low else (255 if v > high else int((v - low) / (high - low) * 255)) for v in range(256)]
    return Image.merge("RGBA", (r, g, b, a.point(lut)))


def keep_largest(img):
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


def process_item(src, size=16, margin=1):
    img = Image.open(src).convert("RGBA")
    img = key_magenta(img)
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


# ---------------------------------------------------------------- blocks

def process_block(src, size=16):
    img = Image.open(src).convert("RGB")
    small = img.resize((size, size), Image.BOX)
    small = small.quantize(colors=28, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
    return small.convert("RGBA")


def derive_unlit(front_on):
    """Map flame pixels (bright warm colors) to dark cavity tones -> idle front face."""
    img = front_on.copy()
    data = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = data[x, y]
            # 只处理炉口区域（下方 60%），顶部的高光装饰保持原样
            if y >= h * 0.4 and r > 110 and (r - b) > 30 and g > 40:
                data[x, y] = CAVITY_WARM if (r + g) > 330 else CAVITY_DARK
    return img


# ---------------------------------------------------------------- main

def checker(size=256, cell=16):
    bg = Image.new("RGBA", (size, size))
    for y in range(0, size, cell):
        for x in range(0, size, cell):
            c = (150, 150, 150, 255) if (x // cell + y // cell) % 2 == 0 else (110, 110, 110, 255)
            bg.paste(c, (x, y, x + cell, y + cell))
    return bg


def main():
    pad = 16
    cells = []

    for src_name, dst_name in ITEM_JOBS:
        icon = process_item(os.path.join(SRC, src_name))
        icon.save(os.path.join(ITEMS, dst_name))
        cells.append((dst_name, icon, True))
        print("saved item", dst_name)

    for rel, dst_name in BLOCK_JOBS:
        tex = process_block(os.path.join(SRC, rel))
        tex.save(os.path.join(BLOCKS, dst_name))
        cells.append((dst_name, tex, False))
        print("saved block", dst_name)

    front_rel, front_dst = FRONT_ON_JOB
    front_on = process_block(os.path.join(SRC, front_rel))
    front_on.save(os.path.join(BLOCKS, front_dst))
    cells.append((front_dst, front_on, False))
    print("saved block", front_dst)

    unlit = derive_unlit(front_on)
    unlit.save(os.path.join(BLOCKS, "enhancement_furnace_front.png"))
    cells.append(("front (derived off)", unlit, False))
    print("saved block enhancement_furnace_front.png (derived)")

    cell_w = 256
    sheet = Image.new("RGBA", (len(cells) * cell_w + pad * (len(cells) + 1), cell_w + pad * 2), (54, 54, 60, 255))
    x = pad
    for name, icon, transparent in cells:
        big = icon.resize((cell_w, cell_w), Image.NEAREST)
        if transparent:
            bg = checker()
            bg.paste(big, (0, 0), big)
            sheet.paste(bg, (x, pad))
        else:
            sheet.paste(big, (x, pad))
        x += cell_w + pad
    preview = os.path.join(ROOT, "ai_item_preview.png")
    sheet.save(preview)
    print("preview:", preview)


if __name__ == "__main__":
    main()

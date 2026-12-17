# -*- coding: utf-8 -*-
"""Process the new advanced-carbon candidate (dominant-border-color flood key) and
build a side-by-side with the current furnace carbon."""
import os
import sys
from collections import Counter, deque

sys_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sys_path)

from PIL import Image, ImageFilter

from process_ai_batch import hard_alpha, checker

ROOT = os.path.dirname(sys_path)
SRC = os.path.join(ROOT, "generated-images")
ITEMS = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/item")

SRC_NAME = "Pixel_art_game_item_icon_of_an_2026-09-09T14-22-35.png"


def dominant_border_bg(img):
    """Most frequent color cluster along the image border (= the background)."""
    w, h = img.size
    data = img.load()
    counter = Counter()
    samples = {}
    border = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + \
             [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    for x, y in border:
        c = data[x, y][:3]
        key = (c[0] // 32, c[1] // 32, c[2] // 32)
        counter[key] += 1
        samples.setdefault(key, []).append(c)
    best = counter.most_common(1)[0][0]
    pts = samples[best]
    n = len(pts)
    return tuple(sum(p[i] for p in pts) // n for i in range(3))


def key_flood(img, tol=90):
    w, h = img.size
    data = img.load()
    bg = dominant_border_bg(img)

    def is_bg(x, y):
        r, g, b, _ = data[x, y]
        return ((r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2) ** 0.5 < tol

    seen = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        q.append((x, 0))
        q.append((x, h - 1))
    for y in range(h):
        q.append((0, y))
        q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if seen[y][x]:
            continue
        seen[y][x] = True
        if not is_bg(x, y):
            continue
        r, g, b, _ = data[x, y]
        data[x, y] = (r, g, b, 0)
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx]:
                q.append((nx, ny))
    return img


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
    img = key_flood(img)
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


new_advanced = process_item(os.path.join(SRC, SRC_NAME))
new_advanced.save(os.path.join(ROOT, "new_advanced_furnace_carbon.png"))
current_carbon = Image.open(os.path.join(ITEMS, "furnace_carbon.png")).convert("RGBA")

pad = 16
sheet = Image.new("RGBA", (2 * 256 + pad * 3, 256 + pad * 2), (54, 54, 60, 255))
x = pad
for icon in (current_carbon, new_advanced):
    big = icon.resize((256, 256), Image.NEAREST)
    bg = checker()
    bg.paste(big, (0, 0), big)
    sheet.paste(bg, (x, pad))
    x += 256 + pad

out = os.path.join(ROOT, "advanced_compare.png")
sheet.save(out)
print("saved new_advanced_furnace_carbon.png, preview:", out)

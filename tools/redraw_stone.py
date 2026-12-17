# -*- coding: utf-8 -*-
"""Process the two protection-stone candidates into 16x16 (flood-fill keyed) + preview."""
import os
import sys
from collections import deque

from PIL import Image

sys_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sys_path)

from process_ai_batch import hard_alpha, checker

ROOT = os.path.dirname(sys_path)
SRC = os.path.join(ROOT, "generated-images")

CANDIDATES = [
    ("stone_gem2", "Pixel_art_game_item_icon_of_a__2026-09-09T14-14-44.png"),
    ("stone_rune", "Pixel_art_game_item_icon_of_a__2026-09-09T14-15-07.png"),
]


def key_flood(img, tol=110):
    """Remove only the border-connected background (pixels within tol of the corner color).
    Interior pixels are safe even if their color resembles the background."""
    w, h = img.size
    data = img.load()
    corners = [data[0, 0], data[w - 1, 0], data[0, h - 1], data[w - 1, h - 1]]
    bg = tuple((sorted(c[i] for c in corners)[1] + sorted(c[i] for c in corners)[2]) >> 1 for i in range(3))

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
    img.putalpha(img.getchannel("A").filter(__import__("PIL.ImageFilter", fromlist=["MinFilter"]).MinFilter(3)))
    bbox = img.getchannel("A").getbbox()
    if bbox:
        img = img.crop(bbox)
    w, h = img.size
    side = max(w, h)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(img, ((side - w) // 2, (side - h) // 2))
    inner = size - margin * 2
    small = square.resize((inner, inner), Image.BOX)
    # 提亮增饱和：BOX 均值缩放会让颜色发灰，先救回来
    from PIL import ImageEnhance
    r, g, b, a = small.split()
    rgb = Image.merge("RGB", (r, g, b))
    rgb = ImageEnhance.Color(rgb).enhance(1.28)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.08)
    small = Image.merge("RGBA", (*rgb.split(), a))
    small = hard_alpha(small)
    small = small.quantize(colors=12, method=Image.FASTOCTREE, dither=Image.NONE).convert("RGBA")
    small = keep_largest(small)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(small, (margin, margin), small)
    return out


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

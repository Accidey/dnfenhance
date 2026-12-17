# -*- coding: utf-8 -*-
"""DNF Enhance mod texture generator v2 — vanilla Minecraft pixel-art style.

Vanilla style rules applied:
- 4~6 colors per texture, flat pixel clusters, no gradients
- 1px darker outline, top-left highlight / bottom-right shadow
- noise applied in small patches instead of per-pixel salt
- fire drawn as hand-placed flame clusters (like vanilla furnace fire)
"""
import os
import random
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX_BLOCK = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/block")
TEX_ITEM = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/item")
TEX_GUI = os.path.join(ROOT, "src/main/resources/assets/dnfenhance/textures/gui")

# vanilla-ish stone palette (like furnace/blast furnace)
STONE = (125, 125, 125, 255)
STONE_D = (87, 87, 87, 255)
STONE_DD = (62, 62, 62, 255)
STONE_L = (156, 156, 156, 255)
CAVITY = (23, 19, 15, 255)
# vanilla fire palette
FIRE_Y = (247, 226, 122, 255)
FIRE_O = (240, 140, 26, 255)
FIRE_DO = (216, 84, 26, 255)
FIRE_R = (168, 58, 16, 255)
# gui palette (vanilla container)
G_BG = (198, 198, 198, 255)
G_SLOT = (139, 139, 139, 255)
G_DARK = (55, 55, 55, 255)
G_WHITE = (255, 255, 255, 255)
G_BLACK = (0, 0, 0, 255)
G_ARROW = (115, 115, 115, 255)

rng = random.Random(20260907)


def patch_noise(img, box, base, spread=7, cell=2):
    """Apply noise in small square patches (vanilla feel), not per-pixel."""
    x0, y0, x1, y1 = box
    y = y0
    while y <= y1:
        x = x0
        while x <= x1:
            d = rng.randint(-spread, spread)
            c = tuple(max(0, min(255, v + d)) for v in base[:3]) + (255,)
            for dy in range(cell):
                for dx in range(cell):
                    px, py = x + dx, y + dy
                    if px <= x1 and py <= y1:
                        img.putpixel((px, py), c)
            x += cell
        y += cell


def rect(img, box, color):
    x0, y0, x1, y1 = box
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), color)


def px(img, x, y, color):
    img.putpixel((x, y), color)


def stone_frame(img):
    """1px dark border + inner top-left highlight / bottom-right shadow."""
    rect(img, (0, 0, 15, 0), STONE_DD)
    rect(img, (0, 0, 0, 15), STONE_DD)
    rect(img, (0, 15, 15, 15), STONE_DD)
    rect(img, (15, 0, 15, 15), STONE_DD)
    rect(img, (1, 1, 14, 1), STONE_L)
    rect(img, (1, 1, 1, 14), STONE_L)
    rect(img, (1, 14, 14, 14), STONE_D)
    rect(img, (14, 2, 14, 14), STONE_D)


# ------------------------------------------------------------------ blocks

def gen_front(lit=False):
    # 固定种子：front / front_on 石材噪声完全一致，lit 切换时只有炉口火焰变化
    rng.seed(20260907)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    patch_noise(img, (0, 0, 15, 15), STONE)
    stone_frame(img)
    # top intake slit (like furnace front slit)
    rect(img, (4, 2, 11, 3), CAVITY)
    rect(img, (4, 4, 11, 4), STONE_DD)
    # window frame
    rect(img, (4, 6, 11, 6), STONE_DD)
    rect(img, (4, 13, 11, 13), STONE_DD)
    rect(img, (4, 6, 4, 13), STONE_DD)
    rect(img, (11, 6, 11, 13), STONE_DD)
    # cavity
    rect(img, (5, 7, 10, 12), CAVITY)
    # hand-placed flame clusters (vanilla furnace fire feel) — only when lit
    if lit:
        flame = {
            (6, 7): FIRE_O, (8, 7): FIRE_DO,
            (5, 8): FIRE_O, (7, 8): FIRE_Y, (9, 8): FIRE_O,
            (5, 9): FIRE_DO, (6, 9): FIRE_Y, (8, 9): FIRE_Y, (10, 9): FIRE_DO,
            (5, 10): FIRE_R, (7, 10): FIRE_O, (9, 10): FIRE_O,
            (6, 11): FIRE_DO, (8, 11): FIRE_Y,
            (5, 11): FIRE_R, (9, 11): FIRE_DO,
            (5, 12): FIRE_R, (6, 12): FIRE_DO, (7, 12): FIRE_O, (8, 12): FIRE_DO,
            (9, 12): FIRE_R, (10, 12): FIRE_R,
        }
        for (x, y), c in flame.items():
            px(img, x, y, c)
    return img


def gen_side():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    patch_noise(img, (0, 0, 15, 15), STONE)
    stone_frame(img)
    # grate (blast-furnace side style)
    rect(img, (4, 4, 11, 11), STONE_DD)
    rect(img, (5, 5, 10, 10), (51, 51, 51, 255))
    for x in (6, 8, 10):
        rect(img, (x - 1, 5, x - 1, 10), (34, 34, 34, 255))
    # highlight under grate
    rect(img, (4, 12, 11, 12), STONE_L)
    return img


def gen_top():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    patch_noise(img, (0, 0, 15, 15), STONE)
    stone_frame(img)
    # center plate with 4 vent holes (blast furnace top style)
    rect(img, (3, 3, 12, 12), STONE_D)
    rect(img, (4, 4, 11, 11), STONE_DD)
    for (hx, hy) in ((5, 5), (9, 5), (5, 9), (9, 9)):
        rect(img, (hx, hy, hx + 1, hy + 1), CAVITY)
    return img


# ------------------------------------------------------------------ items

def gen_carbon():
    """Coal-like black chunk with a couple of glowing crevices."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    rows = {
        4: (6, 9), 5: (4, 11), 6: (3, 12), 7: (3, 12), 8: (2, 12),
        9: (3, 13), 10: (4, 12), 11: (5, 11), 12: (6, 10),
    }
    body = (35, 35, 38, 255)
    for y, (x0, x1) in rows.items():
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), body)
    # bottom-right shadow
    for (x, y) in ((10, 11), (11, 10), (12, 9), (12, 8), (11, 11), (12, 10),
                   (9, 12), (10, 12), (13, 9), (11, 6), (12, 6), (12, 7)):
        img.putpixel((x, y), (23, 23, 26, 255))
    # top-left facet highlights
    for (x, y) in ((5, 5), (6, 4), (7, 4), (4, 6), (5, 6), (6, 5), (8, 4), (3, 7)):
        img.putpixel((x, y), (68, 68, 76, 255))
    for (x, y) in ((6, 6), (7, 5), (4, 7)):
        img.putpixel((x, y), (52, 52, 60, 255))
    # few ember crevices (restrained)
    px(img, 9, 8, FIRE_DO)
    px(img, 10, 9, FIRE_O)
    px(img, 5, 9, FIRE_R)
    px(img, 8, 10, FIRE_O)
    px(img, 10, 8, FIRE_Y)
    return img



def gen_advanced_carbon():
    """高级炉岩碳：更深的黑曜碳块，渗出金色熔纹（金锭熔铸痕迹）。"""
    img = gen_carbon()
    darker = (18, 16, 22, 255)
    for y in range(16):
        for x in range(16):
            p = img.getpixel((x, y))
            if p[3] > 0 and p[:3] != (0, 0, 0):
                img.putpixel((x, y), (max(0, p[0] - 14), max(0, p[1] - 14), p[2], p[3]))
    # 金色熔纹（对角流线）
    gold = (229, 185, 59, 255)
    gold_l = (244, 222, 122, 255)
    for (x, y) in ((5, 5), (6, 6), (7, 7), (8, 7), (9, 8), (10, 9), (11, 10), (4, 9), (5, 10), (10, 4), (11, 5)):
        img.putpixel((x, y), gold)
    for (x, y) in ((6, 5), (8, 8), (9, 9), (5, 9), (10, 5)):
        img.putpixel((x, y), gold_l)
    return img

def gen_charm():
    """Small golden medal with red gem and red string (vanilla item style)."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    gold = (229, 185, 59, 255)
    gold_l = (244, 222, 122, 255)
    gold_d = (166, 124, 27, 255)
    gold_dd = (138, 106, 26, 255)
    red = (183, 51, 43, 255)
    red_l = (224, 106, 90, 255)
    # string
    px(img, 7, 1, red)
    px(img, 8, 2, red)
    px(img, 7, 2, gold_dd)
    # medal body
    rows = {3: (6, 9), 4: (5, 10), 5: (5, 10), 6: (4, 11), 7: (4, 11),
            8: (4, 11), 9: (5, 10), 10: (5, 10), 11: (6, 9)}
    for y, (x0, x1) in rows.items():
        for x in range(x0, x1 + 1):
            img.putpixel((x, y), gold)
    # outline shading: darker edges bottom-right, highlight top-left
    for (x, y) in ((10, 4), (11, 6), (11, 7), (11, 8), (10, 10), (9, 11), (10, 9), (10, 5)):
        img.putpixel((x, y), gold_d)
    for (x, y) in ((8, 11), (7, 11), (9, 10), (6, 11)):
        img.putpixel((x, y), gold_d)
    for (x, y) in ((5, 4), (6, 3), (7, 3), (4, 6), (4, 7), (5, 5), (6, 4)):
        img.putpixel((x, y), gold_l)
    # red gem center
    rect(img, (7, 6, 8, 7), red)
    px(img, 7, 6, red_l)
    return img


# ------------------------------------------------------------------ GUI

def draw_slot(img, x, y, hint=None):
    """Exact vanilla slot frame: bg at (x,y) 16x16, frame 1px outside."""
    rect(img, (x, y, x + 15, y + 15), G_SLOT)
    rect(img, (x - 1, y - 1, x + 16, y - 1), G_DARK)
    rect(img, (x - 1, y - 1, x - 1, y + 16), G_DARK)
    rect(img, (x, y + 16, x + 16, y + 16), G_WHITE)
    rect(img, (x + 16, y, x + 16, y + 16), G_WHITE)
    ghost = (95, 95, 95, 255)
    if hint == "carbon":
        rows = {6: (7, 8), 7: (5, 9), 8: (5, 10), 9: (6, 10), 10: (7, 9)}
        for dy, (x0, x1) in rows.items():
            for dx in range(x0, x1 + 1):
                img.putpixel((x + dx, y + dy), ghost)
    elif hint == "sword":
        for i in range(6):
            img.putpixel((x + 5 + i, y + 10 - i), ghost)
        img.putpixel((x + 4, y + 11), ghost)
        img.putpixel((x + 5, y + 12), ghost)
        img.putpixel((x + 6, y + 11), ghost)
    elif hint == "charm":
        rows = {5: (7, 8), 6: (6, 9), 7: (6, 9), 8: (6, 9), 9: (7, 8)}
        for dy, (x0, x1) in rows.items():
            for dx in range(x0, x1 + 1):
                img.putpixel((x + dx, y + dy), ghost)


def draw_arrow(img, x, y, direction=1):
    """Vanilla furnace-style chevron arrow."""
    for i in range(3):
        for j in range(i, 5 - i):
            xx = x + (4 - i if direction > 0 else i)
            img.putpixel((xx, y + j), G_ARROW)


def gen_gui():
    W, H = 176, 210
    img = Image.new("RGBA", (W, H), G_BG)
    # vanilla container border: outer black, then white TL / dark BR
    rect(img, (0, 0, W - 1, 0), G_BLACK)
    rect(img, (0, 0, 0, H - 1), G_BLACK)
    rect(img, (0, H - 1, W - 1, H - 1), G_BLACK)
    rect(img, (W - 1, 0, W - 1, H - 1), G_BLACK)
    rect(img, (1, 1, W - 2, 1), G_WHITE)
    rect(img, (1, 1, 1, H - 2), G_WHITE)
    rect(img, (1, H - 2, W - 2, H - 2), (85, 85, 85, 255))
    rect(img, (W - 2, 1, W - 2, H - 2), (85, 85, 85, 255))

    # slots: carbon (20,28), equip (70,28), booster (120,28)
    draw_slot(img, 20, 28, hint="carbon")
    draw_slot(img, 70, 28, hint="sword")
    draw_slot(img, 120, 28, hint="charm")

    # chevron arrows between slots
    draw_arrow(img, 48, 33, 1)
    draw_arrow(img, 102, 33, -1)

    # control strip: 强化按钮 + 自动强化控件区（y=44~77），与信息面板同款的凹陷边框
    rect(img, (7, 44, 168, 44), G_DARK)
    rect(img, (7, 44, 7, 77), G_DARK)
    rect(img, (8, 77, 168, 77), G_WHITE)
    rect(img, (168, 45, 168, 77), G_WHITE)

    # info panel: vanilla inset frame, flat bg
    rect(img, (7, 78, 168, 78), G_DARK)
    rect(img, (7, 78, 7, 117), G_DARK)
    rect(img, (8, 117, 168, 117), G_WHITE)
    rect(img, (168, 79, 168, 117), G_WHITE)

    # player inventory (3 rows y=134) + hotbar (y=188)
    for row in range(3):
        for col in range(9):
            draw_slot(img, 8 + col * 18, 134 + row * 18)
    for col in range(9):
        draw_slot(img, 8 + col * 18, 188)
    return img


# ------------------------------------------------------------------ preview

def upscale(img, scale=8):
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


def gen_preview(paths):
    imgs = [Image.open(p) for p in paths]
    small = [i for i in imgs if i.width == 16]
    gui = [i for i in imgs if i.width > 16][0]
    gap = 12
    row_w = len(small) * 16 * 8 + gap * (len(small) + 1)
    total_w = max(row_w, gui.width * 3 + gap * 2)
    total_h = gap * 3 + 16 * 8 + gui.height * 3
    sheet = Image.new("RGBA", (total_w, total_h), (64, 64, 72, 255))
    x = gap
    for i in small:
        sheet.paste(upscale(i, 8), (x, gap))
        x += 16 * 8 + gap
    sheet.paste(upscale(gui, 3), (gap, gap * 2 + 16 * 8))
    out = os.path.join(ROOT, "texture_preview.png")
    sheet.save(out)
    return out


def main():
    os.makedirs(TEX_BLOCK, exist_ok=True)
    os.makedirs(TEX_ITEM, exist_ok=True)
    os.makedirs(TEX_GUI, exist_ok=True)
    outputs = []
    for name, img, folder in (
        ("enhancement_furnace_front.png", gen_front(), TEX_BLOCK),
        ("enhancement_furnace_side.png", gen_side(), TEX_BLOCK),
        ("enhancement_furnace_top.png", gen_top(), TEX_BLOCK),
        ("furnace_carbon.png", gen_carbon(), TEX_ITEM),
        ("advanced_furnace_carbon.png", gen_advanced_carbon(), TEX_ITEM),
        ("luck_charm.png", gen_charm(), TEX_ITEM),
        ("enhancement_furnace.png", gen_gui(), TEX_GUI),
        # lit 变体放最后：gen_front 内部重新播种，不影响其他贴图的噪声流
        ("enhancement_furnace_front_on.png", gen_front(lit=True), TEX_BLOCK),
    ):
        path = os.path.join(folder, name)
        img.save(path)
        outputs.append(path)
        print("saved", path)
    print("preview:", gen_preview(outputs))


if __name__ == "__main__":
    main()

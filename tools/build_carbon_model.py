#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DNF 炉岩碳 / 高级炉岩碳 物品 3D 模型生成脚本。
设计图：C:/Users/13475/Downloads/炉岩碳.jpeg
  - 低多边形纯方盒组合，约 12×12×12 units（物品模型 16×16 空间居中）
  - 外圈炭块（charcoal 深灰像素噪声贴图）
  - 方块缝隙里的发光余烬核心 / 裂缝（ember 熔岩橙黄贴图）
  - 表面棱角凸起小块（ridge 炭块）
  - 悬浮的火花颗粒盒（ember_particle）
产物：
  - textures/item/furnace_carbon_charcoal.png / _charcoal_b.png / _ridge.png
    / _ember.png / _ember_gold.png / _ember_particle.png（16x16 像素放大 256 保持像素感）
  - models/item/furnace_carbon.json（炉岩碳）
  - models/item/advanced_furnace_carbon.json（继承父模型，把 ember 换成金色）
  - .workbuddy/tmp/carbon_preview.png 预览图
用法： python tools/build_carbon_model.py
"""
import json
import os
import random
import colorsys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX_DIR = os.path.join(ROOT, 'src/main/resources/assets/dnfenhance/textures/item')
MODEL_DIR = os.path.join(ROOT, 'src/main/resources/assets/dnfenhance/models/item')
TMP = os.path.join(ROOT, '.workbuddy/tmp')


# ============================================================================
# 贴图（16x16 像素艺术 → 256x256 最近邻放大）
# ============================================================================
def upscale(im16, name):
    big = im16.resize((256, 256), Image.NEAREST)
    big.save(os.path.join(TEX_DIR, name))


def gen_charcoal(name, seed, base=(46, 46, 53), palette=None):
    rnd = random.Random(seed)
    palette = palette or [(28, 28, 34), (38, 38, 44), (48, 48, 55), (58, 58, 66), (70, 70, 80), (88, 88, 100)]
    im = Image.new('RGBA', (16, 16))
    px = im.load()
    for y in range(16):
        for x in range(16):
            # 块状噪声（每 2x2 同色倾向，模拟低多边形炭面）
            bx, by = x // 2, y // 2
            r = rnd.random()
            idx = rnd.randrange(len(palette))
            px[x, y] = palette[idx] + (255,)
    # 轻微暗角/裂纹
    for _ in range(9):
        x, y = rnd.randrange(16), rnd.randrange(16)
        for k in range(rnd.randint(1, 3)):
            xx, yy = (x + k) % 16, (y + (k % 2)) % 16
            px[xx, yy] = (24, 24, 29, 255)
    upscale(im, name)


def gen_ridge():
    gen_charcoal('furnace_carbon_ridge.png', 77,
                 palette=[(40, 40, 46), (52, 52, 59), (66, 66, 74), (80, 80, 90), (94, 94, 106)])


def gen_ember(name, hot=(255, 178, 58), mid=(255, 106, 32), dark=(196, 56, 22), core=(255, 232, 150), seed=5):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (16, 16))
    px = im.load()
    for y in range(16):
        for x in range(16):
            # 斜向熔岩流纹 + 噪声
            v = (x * 0.55 + y * 0.85) / 16.0
            n = rnd.random()
            if n > 0.90:
                c = core
            elif n > 0.72:
                c = hot
            elif n > 0.42:
                c = mid
            else:
                c = dark
            # 少量焦炭碎点
            if rnd.random() < 0.10:
                c = (58, 34, 28)
            px[x, y] = c + (255,)
    # 热斑
    for _ in range(5):
        x, y = rnd.randrange(1, 15), rnd.randrange(1, 15)
        px[x, y] = core + (255,)
        px[(x + 1) % 16, y] = hot + (255,)
    upscale(im, name)


def gen_particle():
    rnd = random.Random(11)
    im = Image.new('RGBA', (16, 16))
    px = im.load()
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if d > 6.5:
                c = (255, 150, 50)
            elif d > 4.5:
                c = (255, 190, 70)
            elif d > 2.5:
                c = (255, 220, 120)
            else:
                c = (255, 244, 190)
            px[x, y] = c + (255,)
    upscale(im, 'furnace_carbon_ember_particle.png')


# ============================================================================
# 模型（约 12×12×12 炭块团）
# ============================================================================
BOXES = []
TEX = {
    'charcoal': 'dnfenhance:item/furnace_carbon_charcoal',
    'charcoal_b': 'dnfenhance:item/furnace_carbon_charcoal_b',
    'ridge': 'dnfenhance:item/furnace_carbon_ridge',
    'ember': 'dnfenhance:item/furnace_carbon_ember',
    'ember_particle': 'dnfenhance:item/furnace_carbon_ember_particle',
}


def box(name, frm, to, tex, rot=None):
    BOXES.append({'name': name, 'from': list(frm), 'to': list(to), 'tex': tex, 'rot': rot})


def build_boxes():
    BOXES.clear()
    # ---------------- 外圈炭块（16 块大炭块拼球团，刻意留缝） ----------------
    # 顶/中/底主块
    box('coal_top', (6.40, 10.50, 6.50), (9.70, 13.80, 9.50), 'charcoal')
    box('coal_top_w', (3.40, 9.00, 6.20), (6.00, 11.70, 9.20), 'charcoal_b')
    box('coal_top_e', (10.10, 9.10, 6.20), (12.60, 12.00, 9.30), 'charcoal')
    box('coal_mid_w', (2.30, 6.40, 6.30), (5.30, 8.60, 9.40), 'charcoal')
    box('coal_mid_e', (10.90, 6.50, 6.30), (13.70, 8.90, 9.40), 'charcoal_b')
    box('coal_low_w', (3.50, 3.60, 6.30), (6.60, 6.30, 9.40), 'charcoal')
    box('coal_low_e', (9.40, 3.50, 6.40), (12.40, 6.20, 9.50), 'charcoal_b')
    box('coal_bottom', (6.40, 2.10, 6.70), (9.70, 5.20, 9.90), 'charcoal_b')
    # 前侧
    box('coal_front_top', (6.20, 9.10, 3.90), (9.10, 11.60, 6.10), 'charcoal_b')
    box('coal_front_mid', (5.70, 5.90, 3.30), (8.50, 8.70, 6.30), 'charcoal')
    box('coal_front_right', (8.80, 5.50, 4.40), (11.50, 8.30, 7.10), 'charcoal_b')
    box('coal_front_left', (3.80, 5.00, 4.20), (5.30, 7.80, 6.80), 'charcoal')
    # 后侧
    box('coal_back_top', (6.20, 8.80, 9.90), (9.20, 11.60, 12.50), 'charcoal')
    box('coal_back_low', (6.00, 5.40, 9.50), (8.90, 8.20, 12.40), 'charcoal_b')
    box('coal_back_right', (9.30, 5.60, 9.30), (11.80, 8.40, 12.00), 'charcoal')
    box('coal_back_left', (3.80, 5.20, 9.00), (6.40, 8.00, 11.80), 'charcoal_b')
    # 角部补块（打破球形轮廓，让它更像自然炭块团）
    box('coal_corner_tlf', (3.90, 11.00, 4.30), (6.10, 12.70, 6.30), 'charcoal_b')
    box('coal_corner_trf', (10.90, 9.80, 4.40), (12.80, 11.50, 6.40), 'charcoal')
    box('coal_corner_blw', (2.50, 4.30, 8.90), (4.60, 6.40, 11.00), 'charcoal')
    box('coal_corner_bre', (11.70, 4.20, 9.40), (13.50, 6.00, 11.10), 'charcoal_b')
    box('coal_bottom_front', (8.40, 2.50, 4.10), (10.30, 4.30, 6.30), 'charcoal_b')
    box('coal_top_back', (10.60, 10.00, 9.40), (12.60, 11.70, 11.30), 'charcoal_b')

    # ---------------- 余烬裂缝（填在刻意留出的 0.4 宽缝里） ----------------
    # 正面横缝（front_top 与 front_mid 之间 y 8.70..9.10）
    box('ember_front_h', (6.25, 8.68, 3.75), (8.95, 9.12, 6.20), 'ember')
    # 正面竖缝（front_mid 与 front_right 之间 x 8.50..8.80）
    box('ember_front_v', (8.44, 5.70, 4.65), (8.86, 8.20, 6.40), 'ember')
    # 正面左竖缝（front_left 与 front_mid 之间 x 5.30..5.70）
    box('ember_front_v2', (5.24, 5.20, 4.40), (5.76, 7.70, 6.40), 'ember')
    # 正面上横缝（top 与 front_top 之间 z 6.10..6.50）
    box('ember_front_top', (6.45, 10.55, 6.06), (9.00, 11.65, 6.54), 'ember')
    # 顶左缝（coal_top 与 coal_top_w 之间 x 6.00..6.40）
    box('ember_top_w', (5.94, 10.70, 6.60), (6.46, 11.75, 9.20), 'ember')
    # 顶右缝（coal_top 与 coal_top_e 之间 x 9.70..10.10）
    box('ember_top_e', (9.64, 10.30, 6.40), (10.16, 11.90, 9.30), 'ember')
    # 顶后缝（coal_top 与 coal_back_top 之间 z 9.50..9.90）
    box('ember_top_b', (6.45, 10.40, 9.46), (9.60, 11.70, 9.94), 'ember')
    # 左侧横缝（coal_top_w 与 coal_mid_w 之间 y 8.60..9.00）
    box('ember_left_h', (3.20, 8.56, 6.10), (5.90, 9.04, 9.10), 'ember')
    # 右侧横缝（coal_top_e 与 coal_mid_e 之间 y 8.90..9.10）
    box('ember_right_h', (10.00, 8.86, 6.10), (12.70, 9.14, 9.20), 'ember')
    # 背部横缝（coal_back_top 与 coal_back_low 之间 y 8.20..8.80）
    box('ember_back_h', (6.05, 8.16, 9.90), (9.00, 8.84, 12.30), 'ember')
    # 背部竖缝（coal_back_low 与 coal_back_right 之间 x 8.90..9.30）
    box('ember_back_v', (8.86, 5.60, 9.55), (9.34, 8.20, 11.90), 'ember')
    # 前下缝（front_mid 与 bottom 之间）
    box('ember_front_low', (6.20, 5.16, 5.85), (8.40, 5.94, 6.80), 'ember')
    # 右下横缝（front_right 与 low_e 之间 y 6.20..6.50? 取角缝）
    box('ember_right_low', (11.30, 6.16, 7.10), (12.60, 6.56, 9.20), 'ember')
    # 分支裂纹小补丁（让裂纹分叉不那么呆板）
    box('ember_branch_f1', (8.42, 8.15, 4.30), (8.92, 8.74, 4.80), 'ember')
    box('ember_branch_f2', (6.00, 8.95, 4.85), (6.62, 9.55, 5.45), 'ember')
    box('ember_branch_t1', (6.55, 11.35, 5.20), (7.25, 11.90, 5.90), 'ember')

    # ---------------- 表面棱角凸起小块（ridge） ----------------
    box('ridge_top', (7.00, 13.74, 7.15), (9.35, 14.12, 9.15), 'ridge')
    box('ridge_front_top', (6.45, 10.55, 3.62), (8.35, 11.35, 4.05), 'ridge')
    box('ridge_front_low', (6.10, 6.30, 3.02), (7.95, 7.05, 3.48), 'ridge')
    box('ridge_right', (13.64, 7.05, 6.85), (14.02, 8.05, 8.80), 'ridge')
    box('ridge_left', (1.98, 6.95, 6.80), (2.44, 7.85, 8.65), 'ridge')
    box('ridge_back', (6.65, 6.15, 12.34), (8.55, 6.95, 12.62), 'ridge')
    box('ridge_front_left', (4.05, 5.65, 3.92), (5.15, 6.70, 4.35), 'ridge')

    # ---------------- 悬浮火花颗粒盒 ----------------
    box('spark_0', (11.20, 12.25, 4.55), (11.90, 12.95, 5.25), 'ember_particle')
    box('spark_1', (4.30, 12.45, 12.05), (4.90, 13.05, 12.65), 'ember_particle')
    box('spark_2', (13.10, 9.90, 10.85), (13.60, 10.40, 11.35), 'ember_particle')
    box('spark_3', (1.55, 5.65, 10.15), (2.15, 6.25, 10.75), 'ember_particle')
    box('spark_4', (12.35, 4.30, 4.00), (12.85, 4.80, 4.50), 'ember_particle')
    box('spark_5', (8.90, 14.30, 4.20), (9.40, 14.80, 4.70), 'ember_particle')


def write_model():
    elements = []
    for b in BOXES:
        t = b['tex']
        face = {'texture': '#' + t, 'uv': [0, 0, 16, 16]}
        el = {
            'name': b['name'],
            'from': [round(v, 3) for v in b['from']],
            'to': [round(v, 3) for v in b['to']],
            'shade': True,
            'faces': {d: dict(face) for d in ('north', 'east', 'south', 'west', 'up', 'down')},
        }
        if b['rot']:
            el['rotation'] = b['rot']
        elements.append(el)
    model = {
        '__comment': 'DNF 炉岩碳 — 低多边形炭块团（由 tools/build_carbon_model.py 生成，设计图 炉岩碳.jpeg）',
        'parent': 'minecraft:block/block',
        'textures': {
            'charcoal': TEX['charcoal'],
            'charcoal_b': TEX['charcoal_b'],
            'ridge': TEX['ridge'],
            'ember': TEX['ember'],
            'ember_particle': TEX['ember_particle'],
            'particle': TEX['charcoal'],
        },
        'elements': elements,
    }
    with open(os.path.join(MODEL_DIR, 'furnace_carbon.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(model, f, ensure_ascii=False, indent=2)
    adv = {
        '__comment': 'DNF 高级炉岩碳 — 继承炉岩碳模型，余烬替换为金色熔金（由 tools/build_carbon_model.py 生成）',
        'parent': 'dnfenhance:item/furnace_carbon',
        'textures': {
            'ember': 'dnfenhance:item/furnace_carbon_ember_gold',
            'ember_particle': 'dnfenhance:item/furnace_carbon_ember_gold',
            'particle': 'dnfenhance:item/furnace_carbon_charcoal',
        },
    }
    with open(os.path.join(MODEL_DIR, 'advanced_furnace_carbon.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(adv, f, ensure_ascii=False, indent=2)


# ============================================================================
# 预览渲染（等轴测，仅用于自查布局）
# ============================================================================
def render_preview(out_name, ember_color_override=None):
    S = 30.0
    C30, S30 = 0.8660254, 0.5
    W, H = 760, 860
    ox, oy = 380, 150

    def proj(p):
        x, y, z = p
        return (ox + (x - z) * C30 * S,
                oy + (x + z - 16) * S30 * S + (14 - y) * S)

    base_colors = {
        'charcoal': (50, 50, 57),
        'charcoal_b': (44, 44, 51),
        'ridge': (64, 64, 72),
        'ember': (255, 120, 45),
        'ember_particle': (255, 190, 80),
    }
    faces = []
    for b in BOXES:
        f, t = b['from'], b['to']
        x0, y0, z0 = f
        x1, y1, z1 = t
        col = base_colors[b['tex']]
        if ember_color_override and b['tex'] in ('ember', 'ember_particle'):
            col = ember_color_override
        cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        depth = cx + cy + cz
        quads = [
            ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), 1.00),  # top
            ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), 0.78),  # +x
            ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), 0.60),  # +z
        ]
        for q in quads:
            pts = [proj(p) for p in q[:4]]
            shade = q[4]
            faces.append((depth, [(int(col[0] * shade), int(col[1] * shade), int(col[2] * shade)) for _ in range(4)], pts))
    faces.sort(key=lambda it: it[0])
    im = Image.new('RGB', (W, H), (24, 34, 58))
    d = ImageDraw.Draw(im)
    for _, cols, pts in faces:
        d.polygon(pts, fill=cols[0], outline=(16, 16, 18))
    im.save(os.path.join(TMP, out_name))


def main():
    os.makedirs(TMP, exist_ok=True)
    gen_charcoal('furnace_carbon_charcoal.png', 3)
    gen_charcoal('furnace_carbon_charcoal_b.png', 21, palette=[(26, 26, 32), (36, 36, 42), (46, 46, 52), (56, 56, 63), (66, 66, 74), (82, 82, 94)])
    gen_ridge()
    gen_ember('furnace_carbon_ember.png')
    gen_ember('furnace_carbon_ember_gold.png', hot=(255, 214, 92), mid=(255, 170, 40), dark=(190, 120, 24), core=(255, 246, 180), seed=9)
    gen_particle()
    build_boxes()
    write_model()
    render_preview('carbon_preview.png')
    print('boxes:', len(BOXES))


if __name__ == '__main__':
    main()

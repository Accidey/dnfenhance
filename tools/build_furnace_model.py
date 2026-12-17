#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DNF 强化机（强化炉）Blockbench 模型生成脚本。

产物：
  1. DNF强化机.bbmodel  —— GeckoLib Animated Model 格式，带骨骼分组与 4 段动画
                           (idle / enhancing / success / failure)
  2. DNF强化机.json     —— Java Block/Item 导出形态，供 tools/pack_models.py 生成
                           src/main/resources/.../enhancement_furnace.json

贴图全部取自：
  D:\\Games\\MINECRAFT\\1.21.1\\.minecraft\\resourcepacks\\hardtop-vanillaccurate-256x-v1.9.01
  \\assets\\minecraft\\textures\\block\\
并同步复制到 src/main/resources/assets/dnfenhance/textures/block/。

用法： python tools/build_furnace_model.py
"""
import base64
import json
import os
import random
import shutil
import uuid
import math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX_SRC = (r'D:\Games\MINECRAFT\1.21.1\.minecraft\resourcepacks'
           r'\hardtop-vanillaccurate-256x-v1.9.01\assets\minecraft\textures\block')
TEX_DST = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'dnfenhance', 'textures', 'block')
REL_PATH = ('../../../MINECRAFT/1.21.1/.minecraft/resourcepacks/'
            'hardtop-vanillaccurate-256x-v1.9.01/assets/minecraft/textures/block/')

# ----------------------------------------------------------------------------
# 材质表：语义名 -> 资源包里的方块贴图
# ----------------------------------------------------------------------------
MAT_TEX = {
    # 结构深色铁 / 深板岩（官方深色板岩系）
    'frame': 'polished_blackstone',
    'frame_brick': 'deepslate_tiles',
    'dark': 'netherite_block',
    # 银白机体（官方铁块 / 凝灰岩系）
    'iron': 'iron_block',
    'tuff': 'tuff_bricks',
    'tuff_smooth': 'polished_tuff',
    # 铜 / 黄铜（官方铜块系）
    'copper': 'copper_block',
    'copper_cut': 'cut_copper',
    'copper_ornate': 'chiseled_copper',
    'copper_weathered_cut': 'weathered_cut_copper',
    'patina': 'oxidized_copper',
    'patina_cut': 'oxidized_cut_copper',
    'patina_ornate': 'oxidized_chiseled_copper',
    'brass': 'gold_block',
    'brass_bright': 'gold_block',
    # 木材
    'wood': 'spruce_planks',
    'wood_dark': 'dark_oak_planks',
    # 玻璃（通透原版玻璃）
    'glass': 'glass',
    # 发光件
    'core': 'redstone_block',
    'glow': 'copper_bulb_lit',
    'glow_warm': 'shroomlight',
    'magma': 'magma',
    'lamp_cyan': 'sea_lantern',
    # 表盘
    'dial': 'quartz_block_side',
    # 梦幻内景：紫水晶 + 各色混凝土 + 海晶石
    'amethyst': 'amethyst_block',
    'budding': 'budding_amethyst',
    'prismarine': 'prismarine_bricks',
    'cyan_concrete': 'cyan_concrete',
    'light_blue_concrete': 'light_blue_concrete',
    'magenta_concrete': 'magenta_concrete',
    'pink_concrete': 'pink_concrete',
    'purple_concrete': 'purple_concrete',
    'lime_concrete': 'lime_concrete',
    'yellow_concrete': 'yellow_concrete',
    'orange_concrete': 'orange_concrete',
}

# 固定 UV 区域的材质（不随机裁切）
FULL_UV = {'glass'}
FIXED_UV = {
    'core': (3.0, 3.0, 13.0, 13.0),
    'glow': (2.0, 2.0, 14.0, 14.0),
    'glow_warm': (2.0, 2.0, 14.0, 14.0),
    'dial': (2.0, 2.0, 14.0, 14.0),
    'lamp_cyan': (1.5, 1.5, 14.5, 14.5),
    'magma': (1.5, 1.5, 14.5, 14.5),
}

rng = random.Random(1216)
FACES = ('north', 'east', 'south', 'west', 'up', 'down')


def uid():
    return str(uuid.uuid4())


def ruv(mat):
    """官方方块式贴图映射：整面铺满一张方块贴图；仅发光窗/表盘取中心区域。"""
    if mat in FIXED_UV:
        return [round(v, 3) for v in FIXED_UV[mat]]
    return [0, 0, 16, 16]



# ----------------------------------------------------------------------------
# 骨骼（分组）定义
# ----------------------------------------------------------------------------
GROUP_ORDER = []
GROUPS = {}


def group(name, origin, parent=None, color=0):
    g = {
        'name': name, 'uuid': uid(), 'export': True, 'locked': False, 'scope': 0,
        'selected': False, 'visibility': True,
        '_static': {'properties': {}, 'temp_data': {}},
        'origin': [round(v, 4) for v in origin], 'rotation': [0, 0, 0], 'color': color,
        'children': [], 'reset': False, 'shade': True, 'mirror_uv': False,
        'autouv': 0, 'isOpen': True, 'primary_selected': False,
    }
    g['_parent'] = parent
    GROUPS[name] = g
    GROUP_ORDER.append(name)
    return g


group('root', (8, 0, 8), None, 7)
group('base', (8, 0, 8), 'root', 7)
group('upper', (8, 2.08, 8), 'root', 0)
group('body', (8, 4.8, 8), 'upper', 0)
group('gauge_left', (4.30, 5.55, 2.80), 'upper', 4)
group('gauge_right', (11.70, 5.55, 2.80), 'upper', 4)
group('hopper', (8.0, 2.08, 2.45), 'upper', 1)
group('gear_big', (2.64, 4.95, 8.00), 'upper', 5)
group('tank_east', (14.25, 9.4, 11.68), 'upper', 1)
group('valve_e', (15.86, 6.0, 11.85), 'tank_east', 5)
# 西罐整体后移 +1.2（见 build_tank 的 dz_shift），组轴心随之后移，否则旋转会绕错轴
group('tank_west', (1.75, 9.4, 12.88), 'upper', 1)
group('valve_w', (0.14, 6.0, 13.05), 'tank_west', 5)
group('chamber', (8.0, 7.55, 8.0), 'upper', 3)
group('core', (8.0, 10.35, 8.0), 'chamber', 6)
group('core_orbit', (8.0, 10.35, 8.0), 'chamber', 6)
group('top', (8.0, 13.0, 8.0), 'upper', 2)
group('chimney_cap', (8.0, 18.92, 8.0), 'top', 3)
# 拉杆轴心与几何旋转轴 LP 对齐（绕 Z 旋转的轴心 x,y 必须一致）
group('lever_arm', (5.20, 16.05, 4.07), 'top', 4)

CUBES = []


def cube(group_name, name, a, b, mat, rot=None, origin=None, mats=None):
    """a=(x1,y1,z1), b=(x2,y2,z2)；mats 可按面覆盖材质。"""
    frm = [round(min(a[i], b[i]), 4) for i in range(3)]
    to = [round(max(a[i], b[i]), 4) for i in range(3)]
    mats = mats or {}
    default_mat = mat
    if 'all' in mats:
        default_mat = mats['all']
    face_mats = {}
    for f in FACES:
        if f in mats:
            face_mats[f] = mats[f]
        elif 'side' in mats and f in ('north', 'east', 'south', 'west'):
            face_mats[f] = mats['side']
        elif 'cap' in mats and f in ('up', 'down'):
            face_mats[f] = mats['cap']
        else:
            face_mats[f] = default_mat
    faces = {}
    for f in FACES:
        faces[f] = {'_crop': ruv(face_mats[f]), '_tex': MAT_TEX[face_mats[f]]}
    el = {
        'name': name, 'box_uv': False, 'render_order': 'default', 'rescale': False,
        'locked': False, 'shade_direction_override': '', 'light_emission': 0,
        'export': True, 'scope': 0, 'allow_mirror_modeling': True,
        'from': frm, 'to': to, 'autouv': 0, 'color': GROUPS[group_name]['color'],
        'origin': [round(v, 4) for v in (origin if origin is not None else frm)],
        'faces': faces, 'type': 'cube', 'uuid': uid(), '_group': group_name,
    }
    if rot and any(abs(v) > 1e-6 for v in rot):
        el['rotation'] = [round(v, 4) for v in rot]
    CUBES.append(el)
    return el


def mirror_x(box):
    (x1, y1, z1, x2, y2, z2) = box
    return (16 - x2, y1, z1, 16 - x1, y2, z2)


def mirror_z(box):
    (x1, y1, z1, x2, y2, z2) = box
    return (x1, y1, 16 - z2, x2, y2, 16 - z1)


# ============================================================================
# 1. 底座 BASE
# ============================================================================
def base_corner(suffix, fx, fz):
    def B(g, n, box, mat, **kw):
        b = box
        if fx:
            b = mirror_x(b)
        if fz:
            b = mirror_z(b)
        if 'origin' in kw and kw['origin'] is not None:
            ox, oy, oz = kw['origin']
            if fx:
                ox = 16 - ox
            if fz:
                oz = 16 - oz
            kw['origin'] = (ox, oy, oz)
        return cube(g, n + '_' + suffix, b[:3], b[3:], mat, **kw)

    g = 'base'
    # 脚座 + 黄铜底片
    B(g, 'foot_core', (1.05, 0.06, 1.05, 3.75, 0.76, 3.75), 'frame_brick')
    B(g, 'foot_sole', (0.82, 0.0, 0.82, 3.98, 0.20, 3.98), 'copper_cut')
    # 包角铁 + 亮黄铜包角帽
    B(g, 'corner_clamp', (0.12, 1.64, 0.12, 1.02, 2.42, 1.02), 'frame_brick')
    B(g, 'corner_clamp_cap', (0.22, 2.42, 0.22, 0.92, 2.62, 0.92), 'copper')
    # 台面方形垫座 + 铆钉
    B(g, 'pad_base', (0.86, 2.08, 0.86, 2.86, 2.30, 2.86), 'copper_cut')
    B(g, 'pad_inner', (1.18, 2.30, 1.18, 2.54, 2.44, 2.54), 'amethyst', rot=(0, 45, 0), origin=(1.86, 2.36, 1.86))
    B(g, 'pad_bolt', (1.56, 2.42, 1.56, 2.16, 2.74, 2.16), 'brass_bright')


for sfx, fx, fz in (('nw', False, False), ('ne', True, False), ('sw', False, True), ('se', True, True)):
    base_corner(sfx, fx, fz)

# 底座主体（深色铁芯 + 四边铜板 + 铜绿嵌条）
cube('base', 'base_body', (0.45, 0.70, 0.45), (15.55, 1.78, 15.55), 'frame')
cube('base', 'base_deck', (0.18, 1.78, 0.18), (15.82, 2.08, 15.82), 'tuff_smooth')

# 四边铜装甲板 + 铜绿饰条 + 铆钉
side_defs = [
    ('front', 'n', (3.30, 0.95, 0.27, 12.70, 1.62, 0.47), (4.05, 1.18, 0.23, 11.95, 1.42, 0.33)),
    ('back', 's', (3.30, 0.95, 15.53, 12.70, 1.62, 15.73), (4.05, 1.18, 15.67, 11.95, 1.42, 15.77)),
    ('west', 'w', (0.27, 0.95, 3.30, 0.47, 1.62, 12.70), (0.23, 1.18, 4.05, 0.33, 1.42, 11.95)),
    ('east', 'e', (15.53, 0.95, 3.30, 15.73, 1.62, 12.70), (15.67, 1.18, 4.05, 15.77, 1.42, 11.95)),
]
for sname, sn, panel, strip in side_defs:
    cube('base', 'base_panel_' + sname, panel[:3], panel[3:], 'tuff')
    cube('base', 'base_patina_' + sname, strip[:3], strip[3:], 'cyan_concrete')
    # 四个角铆钉
    if sname in ('front', 'back'):
        z0, z1 = (0.12, 0.29) if sname == 'front' else (15.71, 15.88)
        for i, x0 in enumerate((4.15, 11.63)):
            for j, y0 in enumerate((0.98, 1.38)):
                cube('base', f'base_rivet_{sn}_{i}{j}', (x0, y0, z0), (x0 + 0.22, y0 + 0.18, z1), 'brass_bright')
    else:
        x0, x1 = (0.12, 0.29) if sname == 'west' else (15.71, 15.88)
        for i, z0 in enumerate((4.15, 11.63)):
            for j, y0 in enumerate((0.98, 1.38)):
                cube('base', f'base_rivet_{sn}_{i}{j}', (x0, y0, z0), (x1, y0 + 0.18, z0 + 0.22), 'brass_bright')

# 台面黄铜包边（四条，首尾对接不重叠）
cube('base', 'deck_rim_n', (0.30, 2.08, 0.30), (15.70, 2.20, 0.64), 'copper_cut')
cube('base', 'deck_rim_s', (0.30, 2.08, 15.36), (15.70, 2.20, 15.70), 'copper_cut')
cube('base', 'deck_rim_w', (0.30, 2.08, 0.64), (0.64, 2.20, 15.36), 'copper_cut')
cube('base', 'deck_rim_e', (15.36, 2.08, 0.64), (15.70, 2.20, 15.36), 'copper_cut')

# 台面侧沿铆钉（每边 3 颗）
for side, coords in (
    ('n', [((x0, 1.84, 0.10), (x0 + 0.26, 2.04, 0.26)) for x0 in (4.55, 7.87, 11.19)]),
    ('s', [((x0, 1.84, 15.74), (x0 + 0.26, 2.04, 15.90)) for x0 in (4.55, 7.87, 11.19)]),
    ('w', [((0.10, 1.84, z0), (0.26, 2.04, z0 + 0.26)) for z0 in (4.55, 7.87, 11.19)]),
    ('e', [((15.74, 1.84, z0), (15.90, 2.04, z0 + 26 / 100)) for z0 in (4.55, 7.87, 11.19)]),
):
    for i, (a, b) in enumerate(coords):
        cube('base', f'deck_bolt_{side}_{i}', a, b, 'brass_bright')

# ============================================================================
# 2. 机身 BODY
# ============================================================================
cube('body', 'body_plinth', (2.95, 2.20, 2.95), (13.05, 2.46, 13.05), 'frame_brick')
cube('body', 'body_core', (3.35, 2.42, 3.35), (12.65, 7.50, 12.65), 'frame')
cube('body', 'body_skirt', (3.22, 2.46, 3.22), (12.78, 2.96, 12.78), 'copper_cut')
cube('body', 'body_crown', (3.20, 7.05, 3.20), (12.80, 7.55, 12.80), 'copper_cut')

# ---- 正面 (-Z) --------------------------------------------------------------
cube('body', 'front_panel_west', (3.55, 3.08, 3.06), (5.05, 6.95, 3.38), 'iron')
cube('body', 'front_panel_east', (10.95, 3.08, 3.06), (12.45, 6.95, 3.38), 'iron')
cube('body', 'front_inner_west', (5.10, 3.12, 3.10), (6.25, 6.86, 3.34), 'copper_cut')
cube('body', 'front_inner_east', (9.75, 3.12, 3.10), (10.90, 6.86, 3.34), 'copper_cut')
cube('body', 'front_post_west', (3.22, 3.02, 2.90), (3.50, 7.00, 3.44), 'frame_brick')
cube('body', 'front_post_east', (12.50, 3.02, 2.90), (12.78, 7.00, 3.44), 'frame_brick')
cube('body', 'front_top_band', (5.14, 6.24, 3.04), (10.86, 7.00, 3.42), 'copper_cut')
for i, x0 in enumerate((6.0, 7.8, 9.6)):
    cube('body', f'front_top_rivet_{i}', (x0, 6.42, 2.98), (x0 + 0.22, 6.64, 3.10), 'brass_bright')

# 面板上的方形铜雕牌 + 角铆钉
for sname, x1, x2 in (('west', 3.80, 4.80), ('east', 11.20, 12.20)):
    cube('body', f'front_plaque_{sname}', (x1, 3.38, 3.00), (x2, 4.38, 3.12), 'copper_ornate')
    for i, (px, py) in enumerate(((3.72, 3.22), (4.80, 3.22), (3.72, 6.62), (4.80, 6.60))):
        cx = px if sname == 'west' else 16 - px - 0.20
        cube('body', f'front_panel_rivet_{sname}_{i}', (cx, py, 2.94), (cx + 0.20, py + 0.20, 3.08), 'brass_bright')

# ---- 背面 (+Z) --------------------------------------------------------------
cube('body', 'back_panel', (3.55, 3.08, 12.62), (12.45, 6.95, 12.94), 'iron')
cube('body', 'back_post_west', (3.40, 3.02, 12.66), (3.64, 7.00, 13.02), 'frame_brick')
cube('body', 'back_post_east', (12.36, 3.02, 12.66), (12.60, 7.00, 13.02), 'frame_brick')
cube('body', 'back_door_frame', (4.35, 3.58, 12.92), (11.65, 6.55, 13.10), 'frame')
cube('body', 'back_door_panel', (4.75, 3.95, 13.08), (11.25, 6.20, 13.22), 'copper_ornate')
cube('body', 'back_door_hinge_top', (4.42, 6.22, 13.08), (11.58, 6.47, 13.18), 'brass')
cube('body', 'back_door_hinge_bot', (4.42, 3.66, 13.08), (11.58, 3.90, 13.18), 'brass')
for i, (px, py) in enumerate(((4.82, 4.02), (10.94, 4.02), (4.82, 5.94), (10.94, 5.94))):
    cube('body', f'back_door_rivet_{i}', (px, py, 13.18), (px + 0.20, py + 0.20, 13.30), 'brass_bright')
# 门闩
cube('body', 'back_latch_base', (10.20, 4.82, 13.20), (10.92, 5.34, 13.28), 'frame')
cube('body', 'back_latch', (10.34, 4.92, 13.26), (10.84, 5.24, 13.44), 'brass_bright')
# 背面铜绿饰条（上下）
cube('body', 'back_patina_top', (3.86, 6.58, 12.92), (12.14, 6.82, 12.98), 'patina_cut')
cube('body', 'back_patina_bot', (3.86, 3.22, 12.92), (12.14, 3.46, 12.98), 'patina_cut')

# ---- 西面 (-X, 齿轮侧) ------------------------------------------------------
cube('body', 'west_panel', (3.05, 3.08, 4.00), (3.38, 6.95, 12.00), 'iron')
cube('body', 'west_patina_top', (3.00, 6.58, 4.18), (3.07, 6.82, 11.82), 'patina_cut')
cube('body', 'west_patina_bot', (3.00, 3.26, 4.18), (3.07, 3.50, 11.82), 'patina_cut')
for i, (py, pz) in enumerate(((6.20, 4.35), (6.20, 11.35), (3.55, 4.35), (3.55, 11.35))):
    cube('body', f'west_panel_rivet_{i}', (2.98, py, pz), (3.06, py + 0.22, pz + 0.22), 'brass_bright')

# ---- 东面 (+X, 锅炉液位窗) ---------------------------------------------------
cube('body', 'east_panel', (12.62, 3.08, 4.00), (12.95, 6.95, 12.00), 'iron')
cube('body', 'east_patina_top', (12.93, 6.58, 4.18), (13.00, 6.82, 11.82), 'patina_cut')
cube('body', 'east_patina_bot', (12.93, 3.26, 4.18), (13.00, 3.50, 11.82), 'patina_cut')
# 液位窗：深色外框 + 青色发光液柱 + 黄铜压条
cube('body', 'sight_frame', (12.93, 3.65, 6.20), (13.10, 6.45, 9.80), 'frame')
cube('body', 'sight_glass', (13.08, 3.95, 6.52), (13.18, 6.16, 9.48), 'lamp_cyan')
cube('body', 'sight_strap_top', (13.16, 5.42, 6.36), (13.27, 5.68, 9.64), 'brass')
cube('body', 'sight_strap_bot', (13.16, 4.55, 6.36), (13.27, 4.81, 9.64), 'brass')
for i, (py, pz) in enumerate(((6.10, 6.08), (6.10, 9.70), (3.72, 6.08), (3.72, 9.70))):
    cube('body', f'sight_corner_{i}', (13.06, py, pz), (13.18, py + 0.22, pz + 0.22), 'brass_bright')

# ============================================================================
# 3. 正面压力表（表壳在 body，指针在独立骨骼）
# ============================================================================
for gname, tag, cx in (('gauge_left', 'l', 4.30), ('gauge_right', 'r', 11.70)):
    cy = 5.55
    cube('body', f'gauge_{tag}_flange', (cx - 0.82, cy - 0.82, 2.96), (cx + 0.82, cy + 0.82, 3.14), 'copper_cut')
    # 表圈（四条围成空心环）
    cube('body', f'gauge_{tag}_bezel_t', (cx - 0.62, cy + 0.46, 2.78), (cx + 0.62, cy + 0.62, 2.94), 'frame')
    cube('body', f'gauge_{tag}_bezel_b', (cx - 0.62, cy - 0.62, 2.78), (cx + 0.62, cy - 0.46, 2.94), 'frame')
    cube('body', f'gauge_{tag}_bezel_w', (cx - 0.62, cy - 0.46, 2.78), (cx - 0.46, cy + 0.46, 2.94), 'frame')
    cube('body', f'gauge_{tag}_bezel_e', (cx + 0.46, cy - 0.46, 2.78), (cx + 0.62, cy + 0.46, 2.94), 'frame')
    cube('body', f'gauge_{tag}_dial', (cx - 0.50, cy - 0.50, 2.83), (cx + 0.50, cy + 0.50, 2.91), 'dial')
    for i, (dx, dy) in enumerate(((-0.76, 0.60), (0.60, 0.60), (-0.76, -0.76), (0.60, -0.76))):
        cube('body', f'gauge_{tag}_bolt_{i}', (cx + dx, cy + dy, 2.92), (cx + dx + 0.16, cy + dy + 0.16, 3.02), 'brass_bright')
    # 指针（可动）
    orig = [cx, cy, 2.80]
    cube(gname, f'needle_{tag}_bar', (cx - 0.065, cy - 0.10, 2.80), (cx + 0.065, cy + 0.46, 2.855), 'core', origin=orig)
    cube(gname, f'needle_{tag}_hub', (cx - 0.13, cy - 0.13, 2.74), (cx + 0.13, cy + 0.13, 2.82), 'brass_bright', origin=orig)

# ============================================================================
# 4. 投料砧 / 料斗 HOPPER（正面）
# ============================================================================
cube('hopper', 'hopper_foot', (6.22, 2.30, 1.00), (9.78, 2.60, 3.15), 'frame_brick')
cube('hopper', 'hopper_foot_skirt', (6.42, 2.60, 1.15), (9.58, 2.84, 3.10), 'copper_cut')
cube('hopper', 'hopper_stem', (7.05, 2.84, 1.60), (8.95, 3.74, 2.95), 'frame_brick')
cube('hopper', 'hopper_stem_collar', (6.86, 3.00, 1.44), (9.14, 3.30, 3.10), 'copper')
for i, x0 in enumerate((7.32, 8.48)):
    cube('hopper', f'hopper_stem_rivet_{i}', (x0, 3.44, 1.52), (x0 + 0.20, 3.66, 1.62), 'brass_bright')

# 料斗四壁（空心，前沿贴近机身但不埋进机身）
cube('hopper', 'hopper_wall_n', (5.65, 3.74, 0.95), (10.35, 5.36, 1.36), 'copper')
cube('hopper', 'hopper_wall_s', (5.65, 3.74, 2.65), (10.35, 5.36, 3.06), 'copper')
cube('hopper', 'hopper_wall_w', (5.65, 3.74, 1.36), (6.07, 5.36, 2.65), 'copper')
cube('hopper', 'hopper_wall_e', (9.93, 3.74, 1.36), (10.35, 5.36, 2.65), 'copper')
cube('hopper', 'hopper_floor', (6.07, 3.74, 1.36), (9.93, 4.06, 2.65), 'frame')
cube('hopper', 'hopper_ember_bed', (6.55, 4.06, 1.72), (9.45, 4.21, 2.42), 'magma', mats={'up': 'magma'})
# 正面铁箍 + 铜雕徽章 + 铆钉
cube('hopper', 'hopper_band_n', (5.57, 4.36, 0.88), (10.43, 4.72, 1.02), 'frame')
cube('hopper', 'hopper_badge', (7.52, 4.74, 0.88), (8.48, 5.14, 0.98), 'brass', mats={'north': 'copper_ornate'})
for i, (px, py) in enumerate(((5.84, 3.96), (9.98, 3.96), (5.84, 4.82), (9.98, 4.82))):
    cube('hopper', f'hopper_rivet_n_{i}', (px, py, 0.88), (px + 0.22, py + 0.22, 0.99), 'brass_bright')
for i, (px, py) in enumerate(((5.84, 3.96), (9.98, 3.96), (5.84, 4.82), (9.98, 4.82))):
    cube('hopper', f'hopper_rivet_s_{i}', (px, py, 3.02), (px + 0.22, py + 0.22, 3.13), 'brass_bright')

# 外翻厚沿（四条围成方口）+ 黄铜护角
cube('hopper', 'hopper_rim_n', (5.28, 5.14, 0.62), (10.72, 5.72, 1.44), 'frame')
cube('hopper', 'hopper_rim_s', (5.28, 5.14, 2.57), (10.72, 5.72, 3.40), 'frame')
cube('hopper', 'hopper_rim_w', (5.28, 5.14, 1.44), (6.15, 5.72, 2.57), 'frame')
cube('hopper', 'hopper_rim_e', (9.85, 5.14, 1.44), (10.72, 5.72, 2.57), 'frame')
for tag, (x1, z1) in (('nw', (5.22, 0.56)), ('ne', (10.04, 0.56)), ('sw', (5.22, 2.72)), ('se', (10.04, 2.72))):
    cube('hopper', f'hopper_rim_cap_{tag}', (x1, 5.06, z1), (x1 + 0.74, 5.90, z1 + 0.74), 'copper')
# 沿口顶面黄铜细嵌条
cube('hopper', 'hopper_rim_inlay_n', (5.96, 5.72, 0.68), (10.04, 5.79, 0.88), 'brass_bright')
cube('hopper', 'hopper_rim_inlay_s', (5.96, 5.72, 3.16), (10.04, 5.79, 3.38), 'brass_bright')
cube('hopper', 'hopper_rim_inlay_w', (5.34, 5.72, 1.48), (5.54, 5.79, 2.53), 'brass_bright')
cube('hopper', 'hopper_rim_inlay_e', (10.46, 5.72, 1.48), (10.66, 5.79,2.53), 'brass_bright')

# 左右出料臂（铁砧角）
cube('hopper', 'hopper_arm_e', (10.30, 4.55, 1.86), (11.78, 5.06, 2.54), 'iron')
cube('hopper', 'hopper_arm_e_cap', (11.72, 4.43, 1.80), (11.98, 5.18, 2.60), 'brass')
cube('hopper', 'hopper_arm_e_brace', (10.42, 4.08, 2.06), (10.80, 4.55, 2.36), 'frame')
cube('hopper', 'hopper_arm_w', (4.22, 4.55, 1.86), (5.70, 5.06, 2.54), 'iron')
cube('hopper', 'hopper_arm_w_cap', (4.02, 4.43, 1.80), (4.28, 5.18, 2.60), 'brass')
cube('hopper', 'hopper_arm_w_brace', (5.20, 4.08, 2.06), (5.58, 4.55, 2.36), 'frame')

# ============================================================================
# 5. 玻璃反应室 CHAMBER
# ============================================================================
pillar_centers = ((3.95, 3.95), (12.05, 3.95), (3.95, 12.05), (12.05, 12.05))
for idx, (cx, cz) in enumerate(pillar_centers):
    tag = ('nw', 'ne', 'sw', 'se')[idx]
    cube('chamber', f'pillar_base_{tag}', (cx - 0.78, 7.50, cz - 0.78), (cx + 0.78, 8.06, cz + 0.78), 'frame_brick')
    cube('chamber', f'pillar_collar_{tag}', (cx - 0.70, 8.06, cz - 0.70), (cx + 0.70, 8.23, cz + 0.70), 'copper_cut')
    cube('chamber', f'pillar_shaft_{tag}', (cx - 0.46, 8.23, cz - 0.46), (cx + 0.46, 12.50, cz + 0.46), 'iron')
    cube('chamber', f'pillar_ring_{tag}', (cx - 0.54, 8.52, cz - 0.54), (cx + 0.54, 8.80, cz + 0.54), 'patina_cut')
    cube('chamber', f'pillar_band_{tag}', (cx - 0.53, 10.14, cz - 0.53), (cx + 0.53, 10.50, cz + 0.53), 'copper')
    cube('chamber', f'pillar_cap_collar_{tag}', (cx - 0.66, 12.46, cz - 0.66), (cx + 0.66, 12.70, cz + 0.66), 'copper_cut')
    cube('chamber', f'pillar_cap_{tag}', (cx - 0.74, 12.67, cz - 0.74), (cx + 0.74, 13.12, cz + 0.74), 'frame_brick')

# 四片着色玻璃（薄板，不再是一整块实心玻璃）
cube('chamber', 'glass_front', (4.55, 8.23, 4.34), (11.45, 12.52, 4.50), 'glass')
cube('chamber', 'glass_back', (4.55, 8.23, 11.50), (11.45, 12.52, 11.66), 'glass')
cube('chamber', 'glass_west', (4.34, 8.23, 4.60), (4.50, 12.52, 11.40), 'glass')
cube('chamber', 'glass_east', (11.50, 8.23, 4.60), (11.66, 12.52, 11.40), 'glass')

# 玻璃上下压条（深色铁 + 四角与立柱衔接）
cube('chamber', 'glassbar_n_bot', (4.41, 8.00, 4.25), (11.59, 8.30, 4.55), 'frame')
cube('chamber', 'glassbar_n_top', (4.41, 12.40, 4.25), (11.59, 12.66, 4.55), 'frame')
cube('chamber', 'glassbar_s_bot', (4.41, 8.00, 11.45), (11.59, 8.30, 11.75), 'frame')
cube('chamber', 'glassbar_s_top', (4.41, 12.40, 11.45), (11.59, 12.66, 11.75), 'frame')
cube('chamber', 'glassbar_w_bot', (4.25, 8.00, 4.55), (4.55, 8.30, 11.45), 'frame')
cube('chamber', 'glassbar_w_top', (4.25, 12.40, 4.55), (4.55, 12.66, 11.45), 'frame')
cube('chamber', 'glassbar_e_bot', (11.45, 8.00, 4.55), (11.75, 8.30, 11.45), 'frame')
cube('chamber', 'glassbar_e_top', (11.45, 12.40, 4.55), (11.75, 12.66, 11.45), 'frame')

# 反应室地板 + 核心基座
cube('chamber', 'chamber_floor', (4.50, 7.56, 4.50), (11.50, 7.98, 11.50), 'frame_brick')
# 梦幻内景地板：紫色混凝土 + 紫水晶方块 + 海晶石/青色混凝土基座 + 熔岩核心床
cube('chamber', 'chamber_floor_inlay', (4.86, 7.98, 4.86), (11.14, 8.06, 11.14), 'purple_concrete')
cube('chamber', 'floor_gem_plate', (6.10, 8.06, 6.10), (9.90, 8.12, 9.90), 'amethyst')
cube('chamber', 'pedestal_plate', (6.55, 8.12, 6.55), (9.45, 8.28, 9.45), 'prismarine')
cube('chamber', 'pedestal_step', (6.85, 8.28, 6.85), (9.15, 8.44, 9.15), 'cyan_concrete')
cube('chamber', 'pedestal_bed', (7.15, 8.44, 7.15), (8.85, 8.59, 8.85), 'magma')
for tag, (x1, z1) in (('nw', (6.62, 6.62)), ('ne', (9.08, 6.62)), ('sw', (6.62, 9.08)), ('se', (9.08, 9.08))):
    cube('chamber', f'pedestal_post_{tag}', (x1, 8.20, z1), (x1 + 0.30, 8.60, z1 + 0.30), 'brass_bright')

# 四角紫水晶簇（各配一种彩色混凝土晶尖，底座落在地板上）
for tag, x0, z0, c2mat, sgn in (('nw', 5.46, 5.46, 'light_blue_concrete', 1),
                                ('ne', 10.54, 5.46, 'magenta_concrete', -1),
                                ('se', 10.54, 10.54, 'pink_concrete', 1),
                                ('sw', 5.46, 10.54, 'lime_concrete', -1)):
    cube('chamber', f'crystal_base_{tag}', (x0 - 0.30, 8.06, z0 - 0.30), (x0 + 0.30, 8.40, z0 + 0.30), 'budding')
    cube('chamber', f'crystal_a_{tag}', (x0 - 0.17, 8.34, z0 - 0.13), (x0 + 0.17, 9.12, z0 + 0.13),
         'amethyst', rot=(0, 0, sgn * 12), origin=(x0, 8.36, z0))
    cube('chamber', f'crystal_b_{tag}', (x0 - 0.11, 8.34, z0 - 0.15), (x0 + 0.11, 8.88, z0 + 0.15),
         c2mat, rot=(-sgn * 14, 0, 0), origin=(x0, 8.36, z0))

# 后壁锅炉管（两根立管 + 顶部横管）
for tag, x1 in (('w', 5.08), ('e', 10.56)):
    cube('chamber', f'boiler_tube_{tag}', (x1, 8.10, 11.04), (x1 + 0.36, 12.44, 11.40), 'patina_cut')
    cube('chamber', f'boiler_tube_{tag}_collar', (x1 - 0.07, 10.02, 10.97), (x1 + 43 / 100, 10.34, 11.47), 'brass')
    cube('chamber', f'boiler_tube_{tag}_foot', (x1 - 0.08, 7.90, 10.96), (x1 + 0.44, 8.40, 11.44), 'frame')
cube('chamber', 'boiler_tube_top', (5.44, 11.92, 11.06), (10.56, 12.26, 11.38), 'copper_cut')
cube('chamber', 'boiler_tube_top_ring', (7.82, 11.86, 11.00), (8.18, 12.32, 11.44), 'brass_bright')

# 核心 CORE（可旋转、可缩放）：熔岩核心 + 发光窗，底部带能量光柱与基座相连
cube('core', 'core_beam', (7.84, 8.59, 7.84), (8.16, 9.20, 8.16), 'glow')
cube('core', 'core_body', (6.85, 9.24, 6.85), (9.15, 11.46, 9.15), 'magma')
# 六面发光窗
cube('core', 'core_win_n', (7.22, 9.58, 6.77), (8.78, 11.12, 6.86), 'glow')
cube('core', 'core_win_s', (7.22, 9.58, 9.14), (8.78, 11.12, 9.23), 'glow')
cube('core', 'core_win_w', (6.77, 9.58, 7.22), (6.86, 11.12, 8.78), 'glow')
cube('core', 'core_win_e', (9.14, 9.58, 7.22), (9.23, 11.12, 8.78), 'glow')
cube('core', 'core_win_u', (7.22, 11.45, 7.22), (8.78, 11.54, 8.78), 'glow')
cube('core', 'core_win_d', (7.22, 9.16, 7.22), (8.78, 9.25, 8.78), 'glow')
# 八个黄铜护角
for ix, x0 in enumerate((6.78, 8.92)):
    for iy, y0 in enumerate((9.16, 11.24)):
        for iz, z0 in enumerate((6.78, 8.92)):
            cube('core', f'core_stud_{ix}{iy}{iz}', (x0, y0, z0), (x0 + 0.28, y0 + 0.28, z0 + 0.28), 'brass_bright')

# 环绕核心漂浮的彩色混凝土粒子（独立骨骼，绕核心公转）：
# 按用户要求不接紫水晶杆/臂，混凝土块直接悬浮在空中
cy0 = 10.35
# 四颗正向混凝土粒子（东/西/南/北）
card_mat = {'e': 'light_blue_concrete', 'w': 'magenta_concrete', 's': 'pink_concrete', 'n': 'purple_concrete'}
for tag, (dx, dz) in (('e', (1, 0)), ('w', (-1, 0)), ('s', (0, 1)), ('n', (0, -1))):
    if dx:
        cube('core_orbit', f'orbit_node_{tag}', (8 + dx * 2.34 - 0.21, cy0 - 0.21, 7.79), (8 + dx * 2.34 + 0.21, cy0 + 0.21, 8.21), card_mat[tag])
    else:
        cube('core_orbit', f'orbit_node_{tag}', (7.79, cy0 - 0.21, 8 + dz * 2.34 - 0.21), (8.21, cy0 + 0.21, 8 + dz * 2.34 + 0.21), card_mat[tag])
# 四颗斜向混凝土粒子，高低错落
diag_mat = {'se': 'yellow_concrete', 'nw': 'lime_concrete', 'ne': 'orange_concrete', 'sw': 'cyan_concrete'}
for tag, sx, sz, sy in (('se', 1, 1, 0.42), ('nw', -1, -1, 0.42), ('ne', 1, -1, -0.42), ('sw', -1, 1, -0.42)):
    yy = cy0 + sy
    nx, nz = 8 + sx * 2.28, 8 + sz * 2.28
    cube('core_orbit', f'orbit_node_{tag}', (nx - 0.20, yy - 0.20, nz - 0.20), (nx + 0.20, yy + 0.20, nz + 0.20), diag_mat[tag])

# ============================================================================
# 6. 顶板与烟囱 TOP
# ============================================================================
cube('top', 'slab_lower', (3.15, 12.98, 3.15), (12.85, 13.72, 12.85), 'frame_brick')
cube('top', 'slab_main', (2.92, 13.62, 2.92), (13.08, 14.50, 13.08), 'iron')
# 顶部黄铜包边（四条）
cube('top', 'slab_rim_n', (2.86, 14.50, 2.86), (13.14, 14.68, 3.12), 'patina_cut')
cube('top', 'slab_rim_s', (2.86, 14.50, 12.88), (13.14, 14.68, 13.14), 'patina_cut')
cube('top', 'slab_rim_w', (2.86, 14.50, 3.12), (3.12, 14.68, 12.88), 'patina_cut')
cube('top', 'slab_rim_e', (12.88, 14.50, 3.12), (13.14, 14.68, 12.88), 'patina_cut')
# 暖色木甲板
cube('top', 'slab_deck', (3.12, 14.50, 3.12), (12.88, 14.62, 12.88), 'wood')
# 顶板侧面铆钉
for i, (px, pz) in enumerate(((5.1, 2.86), (10.9, 2.86), (5.1, 13.0), (10.9, 13.0))):
    pass
for side, pts in (
    ('n', [(5.15, 2.86, 14.05), (10.65, 2.86, 14.05)]),
    ('s', [(5.15, 13.0, 14.05), (10.65, 13.0, 14.05)]),
    ('e', [(13.0, 5.15, 14.05), (13.0, 10.65, 14.05)]),
):
    for i, (x0, z0, yc) in enumerate(pts):
        if side in ('n', 's'):
            cube('top', f'slab_rivet_{side}_{i}', (x0, yc, z0), (x0 + 0.22, yc + 0.22, z0 + 0.12), 'brass_bright')
        else:
            cube('top', f'slab_rivet_{side}_{i}', (x0, yc, z0), (x0 + 0.12, yc + 0.22, z0 + 0.22), 'brass_bright')

# 顶板四角护角
for tag, fx, fz in (('nw', False, False), ('ne', True, False), ('sw', False, True), ('se', True, True)):
    boxes = [
        ('guard', (2.80, 13.56, 2.80, 3.82, 14.84, 3.82), 'copper'),
        ('guard_plate', (3.00, 14.84, 3.00, 3.62, 15.02, 3.62), 'amethyst'),
        ('guard_bolt', (3.14, 15.02, 3.14, 3.48, 15.28, 3.48), 'brass_bright'),
    ]
    for nm, b, mat in boxes:
        bb = b
        if fx:
            bb = mirror_x(bb)
        if fz:
            bb = mirror_z(bb)
        cube('top', f'slab_{nm}_{tag}', bb[:3], bb[3:], mat)

# ---- 烟囱底座 + 竖井（静态） -------------------------------------------------
cube('top', 'chimney_base', (6.35, 14.62, 6.35), (9.65, 15.80, 9.65), 'frame_brick')
for tag, b in (
    ('n', (6.78, 15.06, 6.28, 9.22, 15.56, 6.40)),
    ('s', (6.78, 15.06, 9.60, 9.22, 15.56, 9.72)),
    ('w', (6.28, 15.06, 6.78, 6.40, 15.56, 9.22)),
    ('e', (9.60, 15.06, 6.78, 9.72, 15.56, 9.22)),
):
    cube('top', f'chimney_base_plate_{tag}', b[:3], b[3:], 'copper_ornate')
    # 铜牌四角小铆钉（每面两枚，跨在铜牌外沿）
    for i, x0 in enumerate((6.95, 8.87)):
        if tag in ('n', 's'):
            z0 = 6.24 if tag == 'n' else 9.68
            rr = (x0, 15.18, z0, x0 + 0.18, 15.36, z0 + 0.08)
        else:
            x0e = 6.24 if tag == 'w' else 9.68
            rr = (x0e, 15.18, x0, x0e + 0.08, 15.36, x0 + 0.18)
        cube('top', f'chimney_base_rivet_{tag}_{i}', rr[:3], rr[3:], 'brass_bright')
cube('top', 'chimney_band', (6.15, 15.80, 6.15), (9.85, 16.20, 9.85), 'copper_cut')
cube('top', 'chimney_shaft', (7.00, 16.20, 7.00), (9.00, 18.80, 9.00), 'patina')
for tag, fx, fz in (('nw', False, False), ('ne', True, False), ('sw', False, True), ('se', True, True)):
    b = (6.91, 16.30, 6.91, 7.14, 18.70, 7.14)
    if fx:
        b = mirror_x(b)
    if fz:
        b = mirror_z(b)
    cube('top', f'chimney_rib_{tag}', b[:3], b[3:], 'copper_cut')
cube('top', 'chimney_mid_band', (6.86, 17.18, 6.86), (9.14, 17.60, 9.14), 'brass')
cube('top', 'chimney_neck', (6.80, 18.64, 6.80), (9.20, 18.94, 9.20), 'patina_cut')

# ---- 烟囱帽（可上下动作） -----------------------------------------------------
cube('chimney_cap', 'cap_body', (6.48, 18.94, 6.48), (9.52, 20.28, 9.52), 'iron')
cube('chimney_cap', 'cap_patina_band', (6.40, 19.04, 6.40), (9.60, 19.36, 9.60), 'patina_cut')
# 顶部中空方口（四条黄铜围边 + 深色喉底）
cube('chimney_cap', 'cap_rim_n', (6.22, 20.28, 6.22), (9.78, 20.82, 7.12), 'copper')
cube('chimney_cap', 'cap_rim_s', (6.22, 20.28, 8.88), (9.78, 20.82,9.78), 'copper')
cube('chimney_cap', 'cap_rim_w', (6.22, 20.28, 7.12), (7.12, 20.82, 8.88), 'copper')
cube('chimney_cap', 'cap_rim_e', (8.88, 20.28, 7.12), (9.78, 20.82, 8.88), 'copper')
cube('chimney_cap', 'cap_throat', (7.12, 20.22, 7.12), (8.88, 20.38, 8.88), 'dark')
# 帽身四角亮金小钉（前/后）
for i, x0 in enumerate((6.72, 8.98)):
    cube('chimney_cap', f'cap_face_rivet_n_{i}', (x0, 19.62, 6.40), (x0 + 0.30, 19.92, 6.50), 'brass_bright')
    cube('chimney_cap', f'cap_face_rivet_s_{i}', (x0, 19.62, 9.50), (x0 + 0.30, 19.92, 9.60), 'brass_bright')

# ---- 拉杆底座（静态在 top，移到顶板左前角，离烟囱更远） -------------------------
cube('top', 'lever_base_plate', (4.27, 14.62, 3.53), (6.13, 14.88, 5.07), 'frame_brick')
cube('top', 'lever_base_trim', (4.41, 14.88, 3.67), (5.99, 15.04, 4.93), 'copper_cut')
cube('top', 'lever_housing', (4.57, 15.04, 3.75), (5.87, 16.52, 4.85), 'copper_cut')
# 正面槽板 + 深色槽口
cube('top', 'lever_slot_plate', (4.79, 15.30, 3.68), (5.65, 16.34, 3.78), 'frame')
cube('top', 'lever_slot', (4.99, 15.50, 3.62), (5.45, 16.18, 3.72), 'dark')
# 黄铜小标牌 + 两侧铆钉（亮金小件）
cube('top', 'lever_tag', (5.68, 15.20, 3.67), (5.82, 15.82, 3.79), 'brass')
for i, (x0, y0) in enumerate(((4.53, 15.28), (4.53, 16.04))):
    cube('top', f'lever_rivet_w_{i}', (x0, y0, 4.25), (x0 + 0.10, y0 + 0.22, 4.47), 'brass_bright')
for i, (x0, y0) in enumerate(((5.81, 15.28), (5.81, 16.04))):
    cube('top', f'lever_rivet_e_{i}', (x0, y0, 4.25), (x0 + 0.10, y0 + 0.22, 4.47), 'brass_bright')
cube('top', 'lever_saddle', (4.89, 16.52, 3.79), (5.51, 16.76, 4.39), 'frame_brick')

# ---- 拉杆手柄（可动骨骼，静止倾斜 20°） ----------------------------------------
LZ = 20.0
LP = (5.20, 16.05, 4.07)
cube('lever_arm', 'lever_collar', (4.85, 15.94, 3.81), (5.55, 16.42, 4.45), 'frame', rot=(0, 0, LZ), origin=LP)
cube('lever_arm', 'lever_shaft', (4.99, 16.30, 3.85), (5.41, 18.56, 4.29), 'iron', rot=(0, 0, LZ), origin=LP)
cube('lever_arm', 'lever_ring', (4.92, 17.56, 3.78), (5.48, 17.88, 4.36), 'brass', rot=(0, 0, LZ), origin=LP)
cube('lever_arm', 'lever_grip', (4.82, 18.44, 3.68), (5.58, 19.16, 4.46), 'wood_dark', rot=(0, 0, LZ), origin=LP)
cube('lever_arm', 'lever_grip_cap', (4.90, 19.12, 3.76), (5.50, 19.44, 4.38), 'brass', rot=(0, 0, LZ), origin=LP)
cube('lever_arm', 'lever_knob', (5.06, 19.44, 3.92), (5.34, 19.74, 4.22), 'brass_bright', rot=(0, 0, LZ), origin=LP)

# ============================================================================
# 7. 两侧锅炉罐 + 管线 + 手轮 TANKS
# ============================================================================
def build_tank(side):
    """side='e' 东侧 (+X)，'w' 西侧按 x -> 16-x 镜像。"""
    flip = (side == 'w')
    tg = 'tank_east' if side == 'e' else 'tank_west'
    vg = 'valve_e' if side == 'e' else 'valve_w'
    dz_shift = 1.2 if side == 'w' else 0.0

    def T(box):
        if flip:
            return mirror_x(box)
        return box

    def C(g, name, a, b, mat, **kw):
        if flip:
            box = mirror_x((a[0], a[1], a[2], b[0], b[1], b[2]))
            a, b = box[:3], box[3:]
        if 'origin' in kw and flip:
            kw['origin'] = (16 - kw['origin'][0], kw['origin'][1], kw['origin'][2])
        # 西侧罐整体后移（按用户要求移到后面），东罐保持原位置
        if dz_shift:
            a = (a[0], a[1], a[2] + dz_shift)
            b = (b[0], b[1], b[2] + dz_shift)
            if 'origin' in kw and kw['origin'] is not None:
                kw['origin'] = (kw['origin'][0], kw['origin'][1], kw['origin'][2] + dz_shift)
        if 'rot' in kw and flip and kw['rot']:
            rx, ry, rz = kw['rot']
            kw['rot'] = (rx, -ry, -rz)
        return cube(g, name + '_' + side, a, b, mat, **kw)

    # 支腿与脚板（西罐整体后移后收短支腿/脚板，刚好停在西南角垫座前方，不压到垫座与紫水晶）
    if dz_shift:
        C(tg, 'tank_leg', (13.60, 2.12, 11.10), (14.90, 3.26, 11.88), 'frame_brick')
        C(tg, 'tank_foot', (13.42, 2.02, 10.92), (15.08, 2.34, 11.94), 'copper_cut')
    else:
        C(tg, 'tank_leg', (13.60, 2.12, 11.18), (14.90, 3.26, 12.86), 'frame_brick')
        C(tg, 'tank_foot', (13.42, 2.02, 10.92), (15.08, 2.34, 13.10), 'copper_cut')
    # 罐体
    C(tg, 'tank_body', (12.98, 3.22, 10.32), (15.52, 8.74, 13.03), 'iron')
    C(tg, 'tank_hoop_bot', (12.90, 3.18, 10.24), (15.60, 3.58, 13.11), 'copper')
    C(tg, 'tank_hoop_top', (12.90, 8.42, 10.24), (15.60, 8.86, 13.11), 'copper')
    C(tg, 'tank_hoop_mid', (12.90, 5.62, 10.24), (15.60, 6.04, 13.11), 'patina_cut')
    # 四角竖向铁肋
    for tag, (x1, z1) in (('of', (15.44, 10.18)), ('if', (12.82, 10.18)), ('ob', (15.44, 12.93)), ('ib', (12.82, 12.93))):
        C(tg, f'tank_rib_{tag}', (x1, 3.58, z1), (x1 + 0.24, 8.42, z1 + 0.24), 'frame')
    # 正面镶板：深色外框 + 铜格内板 + 铜雕徽章 + 角铆钉
    C(tg, 'tank_face_frame', (13.35, 3.92, 10.17), (14.82, 8.18, 10.37), 'frame')
    C(tg, 'tank_face_plate', (13.56, 4.14, 10.10), (14.61, 7.96, 10.30), 'copper_cut')
    C(tg, 'tank_face_badge', (13.78, 5.66, 10.04), (14.42, 6.30, 10.22), 'amethyst', rot=(0, 0, 45), origin=(14.10, 5.98, 10.04))
    for i, (px, py) in enumerate(((13.65, 4.26), (14.50, 4.26), (13.65, 7.62), (14.50, 7.62))):
        C(tg, f'tank_face_rivet_{i}', (px, py, 10.02), (px + 0.18, py + 0.18, 10.13), 'brass_bright')
    # 竖直液位管（青色发光液柱 + 深色管框 + 两道黄铜卡箍）
    C(tg, 'tank_tube_frame', (15.01, 3.96, 10.06), (15.39, 8.14, 10.32), 'frame')
    C(tg, 'tank_tube_glow', (15.08, 4.22, 10.00), (15.32, 7.88, 10.26), 'lamp_cyan')
    C(tg, 'tank_tube_clamp_t', (14.96, 6.86, 9.96), (15.44, 7.12, 10.36), 'copper')
    C(tg, 'tank_tube_clamp_b', (14.96, 4.86, 9.96), (15.44, 5.12, 10.36), 'copper')
    # 顶部颈圈
    C(tg, 'tank_collar', (13.38, 8.86, 10.62), (15.12, 9.50, 12.66), 'copper_cut')
    C(tg, 'tank_collar_cap', (13.58, 9.50, 10.82), (14.92, 9.82, 12.46), 'patina')

    # ---- 外侧手轮（valve 骨骼，绕 X 轴旋转） ----
    # 用法兰盘中心 (y=6.0, z=11.85)
    cy, cz = 6.0, 11.85
    # 暗色底板
    C(vg, 'valve_plate_dark', (15.50, 5.16, 11.01), (15.66, 6.84, 12.69), 'frame')
    # 黄铜八边形盘（两块正方形错 45° 叠出八边形轮廓）
    C(vg, 'valve_plate_a', (15.63, 5.24, 11.09), (15.77, 6.76, 12.61), 'copper')
    C(vg, 'valve_plate_b', (15.67, 5.24, 11.09), (15.73, 6.76, 12.61), 'copper_cut',
      rot=(45, 0, 0), origin=(15.70, 6.0, 11.85))
    # 手轮（全部位于 valve 骨骼内）
    C(vg, 'valve_hub', (15.72, 5.80, 11.65), (16.00, 6.20, 12.05), 'brass_bright')
    C(vg, 'valve_rim_t', (15.78, 6.56, 11.38), (15.94, 6.76, 12.32), 'copper')
    C(vg, 'valve_rim_b', (15.78, 5.24, 11.38), (15.94, 5.44, 12.32), 'copper')
    C(vg, 'valve_rim_f', (15.78, 5.44, 11.18), (15.94, 6.56, 11.38), 'copper')
    C(vg, 'valve_rim_k', (15.78, 5.44, 12.32), (15.94, 6.56, 12.52), 'copper')
    # 四根辐条（由轮毂伸向轮缘，交接处由轮毂盖住）
    C(vg, 'valve_spoke_t', (15.84, 6.14, 11.77), (15.89, 6.70, 11.93), 'frame_brick')
    C(vg, 'valve_spoke_b', (15.84, 5.30, 11.77), (15.89, 5.86, 11.93), 'frame_brick')
    C(vg, 'valve_spoke_f', (15.84, 5.92, 11.28), (15.89, 6.08, 11.71), 'frame_brick')
    C(vg, 'valve_spoke_k', (15.84, 5.92, 11.99), (15.89, 6.08, 12.42), 'frame_brick')

    # ---- 顶部管线：竖管 + 弯头 + 法兰 ----
    C(tg, 'pipe_rise', (13.99, 9.55, 11.41), (14.51, 13.50, 11.89), 'copper_cut')
    C(tg, 'pipe_flange_low', (13.86, 9.74, 11.26), (14.64, 10.04, 12.04), 'copper')
    C(tg, 'pipe_flange_mid', (13.88, 11.52, 11.28), (14.62, 11.82, 12.02), 'patina_cut')
    C(tg, 'pipe_elbow', (12.75, 13.05, 11.35), (14.55, 13.56, 11.95), 'copper_cut')
    C(tg, 'pipe_wall_flange', (12.68, 12.90, 11.27), (12.94, 13.60, 12.03), 'copper')


build_tank('e')
build_tank('w')

# ============================================================================
# 8. 齿轮组 GEARS（西面 -X，绕 X 轴旋转）
# ============================================================================
def build_gear(gname, cx, cy, cz, thickness, body_half, tooth_r0, tooth_r1, tooth_w, hub, mats, big=True):
    """cx: 齿轮平面中心 x；cy,cz: 中心 y/z；轴沿 X。"""
    body_mat, tooth_mat, hub_mat, hub_core_mat = mats
    # 阶梯八边形轮辐盘（3 层对称）
    x0 = cx - thickness / 2
    x1 = cx + thickness / 2
    h1 = body_half * 0.50   # 中带半高
    h2 = body_half * 0.84   # 中带半宽(沿 z)
    steps = [
        (cy - h1, cy + h1, cz - body_half, cz + body_half, 0.0),
        (cy + h1, cy + h2, cz - body_half * 0.74, cz + body_half * 0.74, 0.02),
        (cy - h2, cy - h1, cz - body_half * 0.74, cz + body_half * 0.74, 0.02),
        (cy + h2, cy + body_half, cz - body_half * 0.52, cz + body_half * 0.52, 0.02),
        (cy - body_half, cy - h2, cz - body_half * 0.52, cz + body_half * 0.52, 0.02),
    ]
    for i, (ya, yb, za, zb, inset) in enumerate(steps):
        cube(gname, f'{gname}_disc_{i}', (x0 + inset, ya, za), (x1 - inset, yb, zb), body_mat)
    # 8 个齿：4 个正向 + 4 个 45° 斜向
    tw = tooth_w / 2
    for tag, (dy, dz) in (('n', (1, 0)), ('s', (-1, 0)), ('e', (0, 1)), ('w', (0, -1))):
        if dy:
            ya = cy + dy * tooth_r0
            yb = cy + dy * tooth_r1
            cube(gname, f'{gname}_tooth_{tag}', (x0 - 0.04, min(ya, yb), cz - tw), (x1 + 0.04, max(ya, yb), cz + tw), tooth_mat)
        else:
            za = cz + dz * tooth_r0
            zb = cz + dz * tooth_r1
            cube(gname, f'{gname}_tooth_{tag}', (x0 - 0.04, cy - tw, min(za, zb)), (x1 + 0.04, cy + tw, max(za, zb)), tooth_mat)
    # 斜齿：中心位于半径 (r0+r1)/2 * 0.7071 处，绕自身中心旋转 ±45°
    rm = (tooth_r0 + tooth_r1) / 2
    tl = (tooth_r1 - tooth_r0) + 0.16
    for tag, (sy, sz) in (('ne', (1, 1)), ('nw', (1, -1)), ('se', (-1, 1)), ('sw', (-1, -1))):
        oy = cy + sy * rm * 0.7071
        oz = cz + sz * rm * 0.7071
        ang = 45.0 if sy * sz > 0 else -45.0
        cube(gname, f'{gname}_tooth_{tag}',
             (x0 - 0.04, oy - tl / 2, oz - tw), (x1 + 0.04, oy + tl / 2, oz + tw), tooth_mat,
             rot=(ang, 0, 0), origin=(cx, oy, oz))
    # 轮毂（菱形凸台 + 中心轴帽）
    hx0 = cx - thickness / 2 - 0.20
    hx1 = cx - thickness / 2 + 0.02
    cube(gname, f'{gname}_hub', (hx0, cy - hub, cz - hub), (hx1, cy + hub, cz + hub), hub_mat,
         rot=(45, 0, 0), origin=(cx, cy, cz))
    cube(gname, f'{gname}_hub_core', (hx0 - 0.10, cy - hub * 0.42, cz - hub * 0.42), (hx0 + 0.08, cy + hub * 0.42, cz + hub * 0.42), hub_core_mat)
    # 轮盘上的黄铜装饰钉（四个方向）
    if big:
        for tag, (dy, dz) in (('n', (1, 0)), ('s', (-1, 0)), ('e', (0, 1)), ('w', (0, -1))):
            ry = cy + dy * (body_half - 0.32) - 0.11
            rz = cz + dz * (body_half - 0.32) - 0.11
            cube(gname, f'{gname}_stud_{tag}', (cx - thickness / 2 - 0.06, ry, rz), (cx - thickness / 2 + 0.02, ry + 0.22, rz + 0.22), hub_mat)


# 大齿轮（唯一齿轮）：中心 (y=4.95, z=8.00)，齿顶半径 2.40，整体外移贴在西面居中位置
# x 方向：轮盘 2.34..2.98、齿 2.30..2.98，均不穿入西面板(3.05)/铜绿饰条(3.00)/机身；底缘 y=2.55 高于台面 2.20
build_gear('gear_big', 2.64, 4.95, 8.00, 0.60, 1.86, 1.72, 2.40, 0.76, 0.62,
           ('copper_ornate', 'brass', 'brass_bright', 'frame'), big=True)

# ============================================================================
# ---- 自动错开共面重叠（把被压住的“小件”向外微鼓 0.05，消除 z-fighting） ----
def resolve_coplanar(eps=0.05, max_pass=16):
    nudge_count = {id(c): 0 for c in CUBES}
    for _ in range(max_pass):
        flat = [c for c in CUBES if not c.get('rotation')]
        conflicts = []
        for i in range(len(flat)):
            ci = flat[i]; fi = ci['from']; ti = ci['to']
            for j in range(i + 1, len(flat)):
                cj = flat[j]; fj = cj['from']; tj = cj['to']
                hit = False
                for a in range(3):
                    b = (a + 1) % 3; c2 = (a + 2) % 3
                    ob = min(ti[b], tj[b]) - max(fi[b], fj[b])
                    oc = min(ti[c2], tj[c2]) - max(fi[c2], fj[c2])
                    if ob <= 1e-4 or oc <= 1e-4:
                        continue
                    if (abs(fi[a] - fj[a]) < 1e-4 or abs(fi[a] - tj[a]) < 1e-4 or
                            abs(ti[a] - fj[a]) < 1e-4 or abs(ti[a] - tj[a]) < 1e-4):
                        hit = True
                        break
                if hit:
                    conflicts.append((ci, cj))
        if not conflicts:
            return 0
        mark = {}
        for ci, cj in conflicts:
            vi = (ci['to'][0] - ci['from'][0]) * (ci['to'][1] - ci['from'][1]) * (ci['to'][2] - ci['from'][2])
            vj = (cj['to'][0] - cj['from'][0]) * (cj['to'][1] - cj['from'][1]) * (cj['to'][2] - cj['from'][2])
            if vi < vj - 1e-9:
                pick, other = ci, cj
            elif vj < vi - 1e-9:
                pick, other = cj, ci
            else:
                pick, other = (ci, cj) if nudge_count[id(ci)] <= nudge_count[id(cj)] else (cj, ci)
            if nudge_count[id(pick)] >= 5 and nudge_count[id(other)] < 5:
                pick = other
            mark[id(pick)] = pick
        for c in mark.values():
            if nudge_count[id(c)] >= 8:
                continue
            c['from'] = [round(v - eps, 4) for v in c['from']]
            c['to'] = [round(v + eps, 4) for v in c['to']]
            nudge_count[id(c)] += 1
    return len(conflicts)


_remaining_coplanar = -1  # 共面冲突交由 Blockbench fix_z_fighting 统一处理
print('coplanar conflicts remaining after auto-nudge:', _remaining_coplanar)

# ============================================================================
# 9. 组装 bbmodel —— GeckoLib 单贴图模式：把 20 张材质拼成一张彩色图集
# ============================================================================
from PIL import Image

tex_names = []
for c in CUBES:
    for f in c['faces'].values():
        if f['_tex'] not in tex_names:
            tex_names.append(f['_tex'])
tex_index = {name: i for i, name in enumerate(tex_names)}

COLS, ROWS = 8, 8
TILE = 256
atlas = Image.new('RGBA', (COLS * TILE, ROWS * TILE), (0, 0, 0, 0))
os.makedirs(TEX_DST, exist_ok=True)
for i, tname in enumerate(tex_names):
    src = os.path.join(TEX_SRC, tname + '.png')
    dst = os.path.join(TEX_DST, tname + '.png')
    if not os.path.exists(src):
        raise FileNotFoundError(src)
    shutil.copyfile(src, dst)
    im = Image.open(src).convert('RGBA')
    if im.size != (TILE, TILE):
        im = im.crop((0, 0, TILE, TILE))
    atlas.paste(im, ((i % COLS) * TILE, (i // COLS) * TILE))

atlas_path = os.path.join(TEX_DST, 'steampunk_atlas.png')
atlas.save(atlas_path)
with open(atlas_path, 'rb') as f:
    atlas_data = f.read()

# 熄灭态图集（供 GeckoLib 运行时按 激活/红石信号 切换）：把发光灯窗材质换成未点亮的 copper_bulb
atlas_off = atlas.copy()
if 'copper_bulb_lit' in tex_index:
    i_glow = tex_index['copper_bulb_lit']
    src_off = os.path.join(TEX_SRC, 'copper_bulb.png')
    if not os.path.exists(src_off):
        raise FileNotFoundError(src_off)
    shutil.copyfile(src_off, os.path.join(TEX_DST, 'copper_bulb.png'))
    im_off = Image.open(src_off).convert('RGBA')
    if im_off.size != (TILE, TILE):
        im_off = im_off.crop((0, 0, TILE, TILE))
    atlas_off.paste(im_off, ((i_glow % COLS) * TILE, (i_glow // COLS) * TILE))
atlas_off_path = os.path.join(TEX_DST, 'steampunk_atlas_off.png')
atlas_off.save(atlas_off_path)

textures = [{
    'name': 'steampunk_atlas.png', 'relative_path': '', 'folder': '',
    'namespace': '', 'id': '0', 'group': '', 'scope': 0, 'width': COLS * TILE, 'height': ROWS * TILE,
    'uv_width': 16, 'uv_height': 16, 'particle': False, 'use_as_default': False,
    'layers_enabled': False, 'sync_to_project': '', 'file_format': 'png',
    'render_mode': 'default', 'render_sides': 'auto', 'wrap_mode': 'limited',
    'pbr_channel': 'color', 'fps': 7, 'force_translucent': False, 'frame_time': 1,
    'frame_order_type': 'loop', 'frame_order': '', 'frame_interpolate': False,
    'visible': True, 'internal': True, 'saved': True, 'uuid': uid(),
    'source': 'data:image/png;base64,' + base64.b64encode(atlas_data).decode('ascii'),
}]

for c in CUBES:
    for f in c['faces'].values():
        idx = tex_index[f['_tex']]
        col = idx % COLS
        row = idx // COLS
        cu1, cv1, cu2, cv2 = f['_crop']
        f['_atlas_uv'] = [
            round((col + cu1 / 16.0) * (16.0 / COLS), 4),
            round((row + cv1 / 16.0) * (16.0 / ROWS), 4),
            round((col + cu2 / 16.0) * (16.0 / COLS), 4),
            round((row + cv2 / 16.0) * (16.0 / ROWS), 4),
        ]

# ---- 树结构：outliner / groups.children -------------------------------------
group_cubes = {g: [] for g in GROUPS}
for c in CUBES:
    group_cubes[c['_group']].append(c['uuid'])
group_children = {g: [] for g in GROUPS}
root_groups = []
for gname in GROUP_ORDER:
    par = GROUPS[gname]['_parent']
    if par is None:
        root_groups.append(gname)
    else:
        group_children[par].append(gname)


def outliner_node(gname):
    children = list(group_cubes[gname]) + [outliner_node(sub) for sub in group_children[gname]]
    return {'uuid': GROUPS[gname]['uuid'], 'isOpen': True, 'children': children}


outliner = [outliner_node(g) for g in root_groups]
groups_out = [{k: v for k, v in GROUPS[g].items() if not k.startswith('_')} for g in GROUP_ORDER]

# ============================================================================
# 10. 动画
# ----------------------------------------------------------------------------
ANIMS = []


def add_anim(name, loop, length, tracks):
    """tracks: {bone: {channel: [(time, (x,y,z)), ...]}}"""
    animators = {}
    for bone, chans in tracks.items():
        g = GROUPS[bone]
        kfs = []
        for channel in ('rotation', 'position', 'scale'):
            if channel not in chans:
                continue
            for t, val in sorted(chans[channel], key=lambda kv: kv[0]):
                kf = {
                    'channel': channel,
                    'data_points': [{'x': str(round(val[0], 4)), 'y': str(round(val[1], 4)), 'z': str(round(val[2], 4))}],
                    'uuid': uid(), 'time': round(float(t), 4), 'color': -1, 'interpolation': 'linear',
                }
                if channel == 'scale':
                    kf['uniform'] = True
                kfs.append(kf)
        animators[g['uuid']] = {
            'name': bone, 'type': 'bone', 'rotation_global': False,
            'quaternion_interpolation': False, 'keyframes': kfs,
        }
    ANIMS.append({
        'uuid': uid(), 'name': name, 'loop': loop, 'override': False, 'length': float(length),
        'snapping': 24, 'selected': False, 'saved': False, 'path': '', 'scope': 0,
        'anim_time_update': '', 'blend_weight': '', 'start_delay': '', 'loop_delay': '',
        'animators': animators,
    })


def lin(t0, v0, t1, v1, n):
    return [(t0 + (t1 - t0) * i / n, tuple(v0[k] + (v1[k] - v0[k]) * i / n for k in range(3))) for i in range(n + 1)]


def scale(v):
    s = v if isinstance(v, (tuple, list)) else (v, v, v)
    return s


def rot(axis, deg):
    v = [0.0, 0.0, 0.0]
    v['xyz'.index(axis)] = deg
    return tuple(v)


# ---------------- idle：待机（4s 循环） ----------------
t = {}
t['core'] = {
    'rotation': [(0, rot('y', 0)), (1, rot('y', 90)), (2, rot('y', 180)), (3, rot('y', 270)), (4, rot('y', 360))],
    'position': [(0, (0, 0, 0)), (1, (0, 0.10, 0)), (2, (0, 0, 0)), (3, (0, -0.06, 0)), (4, (0, 0, 0))],
    'scale': [(0, (1, 1, 1)), (1, (1.035, 1.035, 1.035)), (2, (1, 1, 1)), (3, (0.985, 0.985, 0.985)), (4, (1, 1, 1))],
}
t['core_orbit'] = {
    'rotation': [(0, rot('y', 0)), (1, rot('y', -90)), (2, rot('y', -180)), (3, rot('y', -270)), (4, rot('y', -360))],
    'scale': [(0, (1, 1, 1)), (2, (1.04, 1.0, 1.04)), (4, (1, 1, 1))],
}
t['gauge_left'] = {
    'rotation': [(0, rot('z', -22)), (0.8, rot('z', -16)), (1.6, rot('z', -24)), (2.4, rot('z', -19)),
                 (3.2, rot('z', -23)), (4.0, rot('z', -22))],
}
t['gauge_right'] = {
    'rotation': [(0, rot('z', -24)), (0.8, rot('z', -19)), (1.6, rot('z', -26)), (2.4, rot('z', -21)),
                 (3.2, rot('z', -25)), (4.0, rot('z', -24))],
}
t['upper'] = {
    'position': [(0, (0, 0, 0)), (1, (0, 0.03, 0)), (2, (0, 0, 0)), (3, (0, 0.02, 0)), (4, (0, 0, 0))],
}
t['chimney_cap'] = {
    'position': [(0, (0, 0, 0)), (1.4, (0, 0.04, 0)), (2.2, (0, 0, 0)), (3.2, (0, 0.02, 0)), (4, (0, 0, 0))],
}
t['lever_arm'] = {'rotation': [(0, rot('z', 0)), (2, rot('z', 1.2)), (4, rot('z', 0))]}
add_anim('animation.enhancement_furnace.idle', 'loop', 4.0, t)

# ---------------- enhancing：强化进行中（2s 循环） ----------------
t = {}
# 大齿轮 1 圈 / 2s（唯一齿轮，持续旋转）
t['gear_big'] = {'rotation': [(i * 0.5, rot('x', 90 * i)) for i in range(5)]}
# 拉杆：红石激活 / 强化进行时扳到另一侧（-42° 基准 = 反向倾斜），并保持轻微抖动
t['lever_arm'] = {'rotation': [(0, rot('z', -42)), (0.25, rot('z', -39)), (0.5, rot('z', -43)), (0.75, rot('z', -40)),
                               (1.0, rot('z', -42)), (1.25, rot('z', -39)), (1.5, rot('z', -43)), (1.75, rot('z', -40)),
                               (2.0, rot('z', -42))]}
# 核心：高速自转 + 上下浮动 + 脉冲
t['core'] = {
    'rotation': [(i * 0.5, rot('y', 90 * i)) for i in range(5)],
    'position': [(0, (0, 0, 0)), (0.25, (0, 0.16, 0)), (0.5, (0, 0, 0)), (0.75, (0, -0.12, 0)),
                 (1.0, (0, 0, 0)), (1.25, (0, 0.16, 0)), (1.5, (0, 0, 0)), (1.75, (0, -0.12, 0)), (2.0, (0, 0, 0))],
    'scale': [(0, (1, 1, 1)), (0.25, (1.15, 1.15, 1.15)), (0.5, (1, 1, 1)), (0.75, (1.09, 1.09, 1.09)),
              (1.0, (1, 1, 1)), (1.25, (1.15, 1.15, 1.15)), (1.5, (1, 1, 1)), (1.75, (1.09, 1.09, 1.09)), (2.0, (1, 1, 1))],
}
# 能量粒子：反向 4 圈 + 呼吸膨胀
t['core_orbit'] = {
    'rotation': [(i * 0.25, rot('y', -180 * i)) for i in range(9)],
    'scale': [(0, (1, 1, 1)), (0.25, (1.12, 1.0, 1.12)), (0.5, (0.96, 1.0, 0.96)), (0.75, (1.12, 1.0, 1.12)),
              (1.0, (1, 1, 1)), (1.25, (1.12, 1.0, 1.12)), (1.5, (0.96, 1.0, 0.96)), (1.75, (1.12, 1.0, 1.12)), (2.0, (1, 1, 1))],
}
# 烟囱帽：2 次喷汽
t['chimney_cap'] = {
    'position': [(0, (0, 0, 0)), (0.2, (0, 0.32, 0)), (0.45, (0, 0.06, 0)), (0.7, (0, 0.24, 0)), (1.0, (0, 0, 0)),
                 (1.2, (0, 0.32, 0)), (1.45, (0, 0.06, 0)), (1.7, (0, 0.24, 0)), (2.0, (0, 0, 0))],
    'rotation': [(0, rot('z', 0)), (0.2, rot('z', -2)), (0.7, rot('z', 1.5)), (1.0, rot('z', 0)),
                 (1.2, rot('z', -2)), (1.7, rot('z', 1.5)), (2.0, rot('z', 0))],
}
# 手轮对转
t['valve_e'] = {'rotation': [(i * 0.5, rot('x', 90 * i)) for i in range(5)]}
t['valve_w'] = {'rotation': [(i * 0.5, rot('x', -90 * i)) for i in range(5)]}
# 压力表指针上下扫动
t['gauge_left'] = {'rotation': [(0, rot('z', -22)), (0.33, rot('z', 22)), (0.66, rot('z', -18)), (1.0, rot('z', 30)),
                                (1.33, rot('z', -22)), (1.66, rot('z', 22)), (2.0, rot('z', -22))]}
t['gauge_right'] = {'rotation': [(0, rot('z', -24)), (0.33, rot('z', 16)), (0.66, rot('z', -12)), (1.0, rot('z', 26)),
                                 (1.33, rot('z', -24)), (1.66, rot('z', 16)), (2.0, rot('z', -24))]}
# 机身轻微震颤
t['upper'] = {
    'position': [(0, (0, 0, 0)), (0.25, (0.035, 0.02, 0.015)), (0.5, (-0.03, 0, -0.02)), (0.75, (0.03, 0.02, 0.015)),
                 (1.0, (-0.035, 0, -0.015)), (1.25, (0.03, 0.02, 0.015)), (1.5, (-0.03, 0, -0.02)),
                 (1.75, (0.035, 0.02, 0.015)), (2.0, (0, 0, 0))],
    'rotation': [(0, (0, 0, 0)), (0.5, (0, 0, 0.45)), (1.0, (0, 0, -0.45)), (1.5, (0, 0, 0.4)), (2.0, (0, 0, 0))],
}
# 料斗轻颤
t['hopper'] = {
    'position': [(0, (0, 0, 0)), (0.25, (0, 0.05, 0)), (0.5, (0, 0, 0)), (0.75, (0, -0.05, 0)),
                 (1.0, (0, 0, 0)), (1.25, (0, 0.05, 0)), (1.5, (0, 0, 0)), (1.75, (0, -0.05, 0)), (2.0, (0, 0, 0))],
    'rotation': [(0, (0, 0, 0)), (0.5, (0, 0, 1.2)), (1.0, (0, 0, -1.2)), (1.5, (0, 0, 1.2)), (2.0, (0, 0, 0))],
}
# 两侧锅炉罐轻晃
t['tank_east'] = {'rotation': [(0, (0, 0, 0)), (0.5, (1.4, 0, 0)), (1.0, (-1.2, 0, 0)), (1.5, (1.4, 0, 0)), (2.0, (0, 0, 0))]}
t['tank_west'] = {'rotation': [(0, (0, 0, 0)), (0.5, (-1.4, 0, 0)), (1.0, (1.2, 0, 0)), (1.5, (-1.4, 0, 0)), (2.0, (0, 0, 0))]}
add_anim('animation.enhancement_furnace.enhancing', 'loop', 2.0, t)

# ---------------- success：强化成功（1.30s，hold） ----------------
# 节奏：蓄力下压 → 爆发弹起 → 二次欢呼余震 → 回弹归位
t = {}
t['upper'] = {
    'position': [(0, (0, 0, 0)), (0.10, (0, -0.08, 0)), (0.24, (0, 0.48, 0)), (0.40, (0, 0.08, 0)),
                 (0.58, (0, 0.22, 0)), (0.78, (0, 0, 0)), (0.94, (0, 0.05, 0)), (1.12, (0, 0, 0)), (1.30, (0, 0, 0))],
    'rotation': [(0, (0, 0, 0)), (0.10, (0, 0, 0)), (0.24, (0, 0, -2.0)), (0.42, (0, 0, 1.0)),
                 (0.60, (0, 0, -0.6)), (0.80, (0, 0, 0.3)), (1.0, (0, 0, 0)), (1.30, (0, 0, 0))],
}
t['core'] = {
    'rotation': [(0, rot('y', 0)), (0.24, rot('y', -180)), (0.46, rot('y', -300)), (0.64, rot('y', -360)), (1.30, rot('y', -360))],
    'position': [(0, (0, 0, 0)), (0.10, (0, -0.12, 0)), (0.24, (0, 0.34, 0)), (0.42, (0, 0.06, 0)), (0.60, (0, 0.18, 0)),
                 (0.82, (0, 0, 0)), (1.0, (0, 0.06, 0)), (1.18, (0, 0, 0)), (1.30, (0, 0, 0))],
    'scale': [(0, (1, 1, 1)), (0.10, (0.88, 0.88, 0.88)), (0.24, (1.46, 1.46, 1.46)), (0.40, (1.12, 1.12, 1.12)),
              (0.58, (1.22, 1.22, 1.22)), (0.78, (1, 1, 1)), (0.96, (1.08, 1.08, 1.08)), (1.14, (1, 1, 1)), (1.30, (1, 1, 1))],
}
t['core_orbit'] = {
    'rotation': [(0, rot('y', 0)), (0.24, rot('y', -180)), (0.50, rot('y', -360)), (0.80, rot('y', -540)), (1.10, rot('y', -720)), (1.30, rot('y', -720))],
    'scale': [(0, (1, 1, 1)), (0.10, (0.80, 1, 0.80)), (0.24, (1.48, 1, 1.48)), (0.42, (1.12, 1, 1.12)),
              (0.60, (1.28, 1, 1.28)), (0.82, (1, 1, 1)), (0.98, (1.10, 1, 1.10)), (1.16, (1, 1, 1)), (1.30, (1, 1, 1))],
}
t['lever_arm'] = {
    'rotation': [(0, rot('z', -42)), (0.10, rot('z', -48)), (0.22, rot('z', 10)), (0.34, rot('z', -6)),
                 (0.48, rot('z', 4)), (0.62, rot('z', -2)), (0.78, rot('z', 1)), (0.95, rot('z', 0)), (1.30, rot('z', 0))],
}
t['chimney_cap'] = {
    'position': [(0, (0, 0, 0)), (0.10, (0, -0.10, 0)), (0.26, (0, 0.62, 0)), (0.44, (0, 0.12, 0)), (0.62, (0, 0.36, 0)),
                 (0.86, (0, 0, 0)), (1.02, (0, 0.10, 0)), (1.18, (0, 0, 0)), (1.30, (0, 0, 0))],
    'rotation': [(0, rot('z', 0)), (0.26, rot('z', -4.5)), (0.50, rot('z', 3.2)), (0.74, rot('z', -1.5)), (0.92, rot('z', 0)), (1.30, rot('z', 0))],
}
t['gear_big'] = {'rotation': [(0, rot('x', 0)), (0.20, rot('x', -360)), (0.44, rot('x', -660)), (0.64, rot('x', -720)), (1.30, rot('x', -720))]}
t['valve_e'] = {'rotation': [(0, rot('x', 0)), (0.22, rot('x', 360)), (0.52, rot('x', 720)), (1.30, rot('x', 720))]}
t['valve_w'] = {'rotation': [(0, rot('x', 0)), (0.22, rot('x', -360)), (0.52, rot('x', -720)), (1.30, rot('x', -720))]}
t['gauge_left'] = {'rotation': [(0, rot('z', -22)), (0.12, rot('z', -30)), (0.26, rot('z', 62)), (0.42, rot('z', 22)),
                                (0.58, rot('z', 52)), (0.74, rot('z', 6)), (0.90, rot('z', 18)), (1.06, rot('z', -28)),
                                (1.20, rot('z', -22)), (1.30, rot('z', -22))]}
t['gauge_right'] = {'rotation': [(0, rot('z', -24)), (0.12, rot('z', -32)), (0.26, rot('z', 64)), (0.42, rot('z', 26)),
                                 (0.58, rot('z', 56)), (0.74, rot('z', 8)), (0.90, rot('z', 20)), (1.06, rot('z', -30)),
                                 (1.20, rot('z', -24)), (1.30, rot('z', -24))]}
t['hopper'] = {
    'position': [(0, (0, 0, 0)), (0.12, (0, -0.06, 0)), (0.26, (0, 0.40, 0)), (0.44, (0, 0, 0)), (0.60, (0, 0.16, 0)), (0.80, (0, 0, 0)), (1.30, (0, 0, 0))],
    'rotation': [(0, rot('x', 0)), (0.12, rot('x', 3.2)), (0.30, rot('x', -4.5)), (0.55, rot('x', 2.2)), (0.85, rot('x', 0)), (1.30, rot('x', 0))],
}
t['tank_east'] = {'rotation': [(0, (0, 0, 0)), (0.10, (0, 0, -1.8)), (0.26, (0, 0, 3.6)), (0.46, (0, 0, -1.6)), (0.70, (0, 0, 1.5)), (0.92, (0, 0, 0)), (1.30, (0, 0, 0))]}
t['tank_west'] = {'rotation': [(0, (0, 0, 0)), (0.10, (0, 0, 1.8)), (0.26, (0, 0, -3.6)), (0.46, (0, 0, 1.6)), (0.70, (0, 0, -1.5)), (0.92, (0, 0, 0)), (1.30, (0, 0, 0))]}
add_anim('animation.enhancement_furnace.success', 'hold', 1.30, t)

# ---------------- failure：强化失败（1.35s，hold） ----------------
# 节奏：骤停下挫 → 核心坍缩 → 全机剧烈震颤 → 泄压回位
t = {}
t['upper'] = {
    'position': [(0, (0, 0, 0)), (0.06, (0, -0.12, 0)), (0.12, (-0.20, 0.02, 0.05)), (0.19, (0.18, 0, -0.06)), (0.26, (-0.16, 0.02, 0.05)),
                 (0.33, (0.14, 0, -0.04)), (0.40, (-0.12, 0.02, 0.04)), (0.47, (0.10, 0, -0.03)), (0.54, (-0.08, 0, 0.02)),
                 (0.62, (0.06, 0, -0.02)), (0.72, (-0.04, 0, 0.01)), (0.84, (0.02, 0, 0)), (0.98, (0, 0, 0)), (1.35, (0, 0, 0))],
    'rotation': [(0, (0, 0, 0)), (0.06, (0, 0, 0)), (0.12, (0.8, 0, 2.4)), (0.19, (-0.5, 0, -2.0)), (0.26, (0.6, 0, 1.8)),
                 (0.33, (-0.4, 0, -1.4)), (0.40, (0.5, 0, 1.1)), (0.47, (-0.35, 0, -0.8)), (0.54, (0.25, 0, 0.6)),
                 (0.62, (-0.15, 0, -0.4)), (0.72, (0.1, 0, 0.25)), (0.84, (-0.05, 0, 0.12)), (0.98, (0, 0, 0)), (1.35, (0, 0, 0))],
}
t['core'] = {
    'rotation': [(0, rot('y', 0)), (0.08, rot('y', 8)), (0.16, rot('y', -16)), (0.24, rot('y', 12)), (0.32, rot('y', -10)),
                 (0.40, rot('y', 8)), (0.48, rot('y', -7)), (0.56, rot('y', 6)), (0.64, rot('y', -5)), (0.74, rot('y', 3)),
                 (0.86, rot('y', -2)), (1.0, rot('y', 0)), (1.35, rot('y', 0))],
    'position': [(0, (0, 0, 0)), (0.08, (0, -0.10, 0)), (0.18, (0, -0.62, 0)), (0.30, (0, -0.42, 0)), (0.42, (0, -0.58, 0)),
                 (0.56, (0, -0.36, 0)), (0.70, (0, -0.46, 0)), (0.86, (0, -0.16, 0)), (1.05, (0, 0, 0)), (1.35, (0, 0, 0))],
    'scale': [(0, (1, 1, 1)), (0.08, (0.80, 0.80, 0.80)), (0.18, (0.62, 0.62, 0.62)), (0.30, (0.84, 0.84, 0.84)),
              (0.42, (0.58, 0.58, 0.58)), (0.56, (0.86, 0.86, 0.86)), (0.70, (0.72, 0.72, 0.72)), (0.86, (0.92, 0.92, 0.92)),
              (1.05, (1, 1, 1)), (1.35, (1, 1, 1))],
}
t['core_orbit'] = {
    'rotation': [(0, rot('y', 0)), (0.12, rot('y', 48)), (0.22, rot('y', -28)), (0.34, rot('y', 32)), (0.46, rot('y', -20)),
                 (0.58, rot('y', 16)), (0.70, rot('y', -10)), (0.84, rot('y', 6)), (1.0, rot('y', -2)), (1.15, rot('y', 0)), (1.35, rot('y', 0))],
    'scale': [(0, (1, 1, 1)), (0.10, (0.72, 1, 0.72)), (0.20, (0.52, 1, 0.52)), (0.34, (0.88, 1, 0.88)), (0.46, (0.56, 1, 0.56)),
              (0.60, (0.86, 1, 0.86)), (0.74, (0.68, 1, 0.68)), (0.90, (0.92, 1, 0.92)), (1.08, (1, 1, 1)), (1.35, (1, 1, 1))],
}
t['lever_arm'] = {
    'rotation': [(0, rot('z', -42)), (0.07, rot('z', -56)), (0.16, rot('z', -26)), (0.24, rot('z', -50)), (0.32, rot('z', -18)),
                 (0.40, rot('z', -44)), (0.50, rot('z', -8)), (0.60, rot('z', -30)), (0.72, rot('z', 16)), (0.86, rot('z', -6)),
                 (1.0, rot('z', 3)), (1.14, rot('z', -1)), (1.28, rot('z', 0)), (1.35, rot('z', 0))],
}
t['chimney_cap'] = {
    'position': [(0, (0, 0, 0)), (0.07, (0, -0.08, 0)), (0.17, (0, -0.36, 0)), (0.27, (0, -0.14, 0)), (0.37, (0, -0.38, 0)),
                 (0.48, (0, -0.16, 0)), (0.59, (0, -0.32, 0)), (0.72, (0, -0.08, 0)), (0.86, (0, -0.16, 0)), (1.02, (0, 0, 0)), (1.35, (0, 0, 0))],
    'rotation': [(0, (0, 0, 0)), (0.17, (3.5, 0, 4.5)), (0.29, (-2.5, 0, -3.5)), (0.41, (3.0, 0, 3.5)), (0.55, (-2.2, 0, -2.8)),
                 (0.69, (1.6, 0, 2.2)), (0.84, (-1.0, 0, -1.4)), (1.0, (0, 0, 0)), (1.35, (0, 0, 0))],
}
t['gear_big'] = {'rotation': [(0, rot('x', 0)), (0.10, rot('x', 36)), (0.20, rot('x', -26)), (0.32, rot('x', 38)), (0.44, rot('x', -20)),
                              (0.56, rot('x', 22)), (0.68, rot('x', -12)), (0.82, rot('x', 6)), (0.96, rot('x', -2)), (1.10, rot('x', 0)), (1.35, rot('x', 0))]}
t['valve_e'] = {'rotation': [(0, rot('x', 0)), (0.14, rot('x', 34)), (0.26, rot('x', -24)), (0.38, rot('x', 20)), (0.52, rot('x', -12)),
                             (0.66, rot('x', 7)), (0.82, rot('x', -3)), (1.0, rot('x', 0)), (1.35, rot('x', 0))]}
t['valve_w'] = {'rotation': [(0, rot('x', 0)), (0.14, rot('x', -34)), (0.26, rot('x', 24)), (0.38, rot('x', -20)), (0.52, rot('x', 12)),
                             (0.66, rot('x', -7)), (0.82, rot('x', 3)), (1.0, rot('x', 0)), (1.35, rot('x', 0))]}
t['gauge_left'] = {'rotation': [(0, rot('z', -22)), (0.09, rot('z', -50)), (0.17, rot('z', -86)), (0.26, rot('z', -66)), (0.36, rot('z', -82)),
                                (0.48, rot('z', -64)), (0.60, rot('z', -78)), (0.74, rot('z', -58)), (0.90, rot('z', -34)),
                                (1.08, rot('z', -22)), (1.35, rot('z', -22))]}
t['gauge_right'] = {'rotation': [(0, rot('z', -24)), (0.09, rot('z', -52)), (0.17, rot('z', -88)), (0.26, rot('z', -68)), (0.36, rot('z', -84)),
                                 (0.48, rot('z', -66)), (0.60, rot('z', -80)), (0.74, rot('z', -60)), (0.90, rot('z', -36)),
                                 (1.08, rot('z', -24)), (1.35, rot('z', -24))]}
t['hopper'] = {
    'position': [(0, (0, 0, 0)), (0.10, (0, 0.05, 0)), (0.20, (0, -0.12, 0)), (0.34, (0, 0.06, 0)), (0.48, (0, -0.07, 0)),
                 (0.64, (0, 0.04, 0)), (0.82, (0, 0, 0)), (1.35, (0, 0, 0))],
    'rotation': [(0, rot('x', 0)), (0.10, rot('x', 2.5)), (0.20, rot('x', -9)), (0.38, rot('x', -5)), (0.56, rot('x', -9.5)),
                 (0.74, rot('x', -4.5)), (0.92, rot('x', -2)), (1.12, rot('x', 0)), (1.35, rot('x', 0))],
}
t['tank_east'] = {'rotation': [(0, (0, 0, 0)), (0.12, (0, 0, -3.2)), (0.24, (0, 0, 2.6)), (0.36, (0, 0, -2.2)), (0.48, (0, 0, 1.6)),
                               (0.62, (0, 0, -1.2)), (0.78, (0, 0, 0.7)), (0.94, (0, 0, 0)), (1.35, (0, 0, 0))]}
t['tank_west'] = {'rotation': [(0, (0, 0, 0)), (0.12, (0, 0, 3.2)), (0.24, (0, 0, -2.6)), (0.36, (0, 0, 2.2)), (0.48, (0, 0, -1.6)),
                               (0.62, (0, 0, 1.2)), (0.78, (0, 0, -0.7)), (0.94, (0, 0, 0)), (1.35, (0, 0, 0))]}
add_anim('animation.enhancement_furnace.failure', 'hold', 1.35, t)

# ============================================================================
# 11. 写文件
# ============================================================================
elements_out = []
for c in CUBES:
    el = {k: v for k, v in c.items() if not k.startswith('_')}
    # GeckoLib 单贴图：face 只保留图集 uv，不带 texture 字段
    el['faces'] = {f: {'uv': list(v['_atlas_uv'])} for f, v in c['faces'].items()}
    elements_out.append(el)

bbmodel = {
    'meta': {'format_version': '5.0', 'model_format': 'geckolib_model', 'box_uv': False},
    'name': 'DNF强化机',
    'model_identifier': 'dnfenhance:enhancement_furnace',
    'visible_box': [1, 1, 0],
    'variable_placeholders': '',
    'multi_file_ruleset': '',
    'variable_placeholder_buttons': [],
    'timeline_setups': [],
    'unhandled_root_fields': {},
    'geckolib_modid': 'dnfenhance',
    'geckolib_model_type': {},
    'geckolib_filepath_cache': {},
    'resolution': {'width': 16, 'height': 16},
    'elements': elements_out,
    'groups': groups_out,
    'outliner': outliner,
    'textures': textures,
    'animations': ANIMS,
}

bb_path = os.path.join(ROOT, 'DNF强化机.bbmodel')
with open(bb_path, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(bbmodel, f, ensure_ascii=False, separators=(',', ':'))

# ---- Java Block/Item 导出形态（供 pack_models.py）：每张材质独立引用 ----------
java_elements = []
for c in CUBES:
    el = {
        'name': c['name'],
        'from': c['from'], 'to': c['to'],
        'rotation': {'angle': 0, 'axis': 'y', 'origin': c['origin']},
        'faces': {},
    }
    if c.get('rotation') and any(abs(v) > 1e-6 for v in c['rotation']):
        nz = [(i, v) for i, v in enumerate(c['rotation']) if abs(v) > 1e-6]
        axis_i, angle = nz[0]
        el['rotation'] = {'angle': angle, 'axis': 'xyz'[axis_i], 'origin': c['origin']}
    for d, face in c['faces'].items():
        el['faces'][d] = {
            'uv': [round(x, 3) for x in face['_crop']],
            'texture': '#' + str(tex_index[face['_tex']]),
        }
    java_elements.append(el)

java_json = {
    'format_version': '1.21.1',
    'credit': 'DNF Enhance - generated by tools/build_furnace_model.py (textures: hardtop-vanillaccurate-256x)',
    'textures': {str(i): t for i, t in enumerate(tex_names)},
    'elements': java_elements,
}
json_path = os.path.join(ROOT, 'DNF强化机.json')
with open(json_path, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(java_json, f, ensure_ascii=False, indent=2)

print('cubes:', len(elements_out), 'groups:', len(groups_out), 'textures:', len(tex_names), 'animations:', len(ANIMS))
from collections import Counter
cnt = Counter(c['_group'] for c in CUBES)
for g in GROUP_ORDER:
    if cnt[g]:
        print(f'  {g:12s} {cnt[g]}')
print('textures:', tex_names)
print('atlas:', atlas_path, f'{COLS*TILE}x{ROWS*TILE}')
print('wrote', bb_path)
print('wrote', json_path)

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DNF 分解机（decomposer）Blockbench 模型生成脚本（GeckoLib Animated Model）。

严格按设计图（C:/Users/13475/Pictures/Screenshots/分解机/）建模：
  - 底座 = 单块厚板 + 四角柱脚座/螺栓；不放多余杂物
  - 顶部漏斗（阶梯斜壁 + 顶部厚沿四角紫水晶护角），漏斗内壁用各色混凝土走梦幻彩虹（腔内无碎料）
  - 分解核心（两级粉碎）：
    一级 顶部漏斗内双轴小刀组 —— 两根水平刀轴（沿 X，z=7.15/8.85）各挂 4 片 8 齿小刀盘
         （共 8 片），沿 X 交错半刀位、径向重迭、对转咬合；台板/漏斗法兰开喉口
         5.90..10.10 让一级落料落到下方大齿轮上
    二级 中部两枚 12 齿宽圆柱大齿轮（齿辊，沿 X 轴向，与东侧齿轮同轴）：
         gear_big_a(y=9.95,z=9.60, x5.0..11.0) 套在 gear_east_big 轴上，
         gear_big_b(y=9.95,z=6.50, x5.3..11.3) 套在 gear_east_small 轴上，
         东端由贯通连接杆穿东墙相连；两辊轴距 3.10、相位差半齿 15° 啮合下拽物料
    底部大收集盒 RAM（x4.1..11.9, z2.1..11.0，空心仓：底板+四壁+暗仓底+敞口铜沿，
         正面铜面板/槽口/把手）正对两齿辊咬合落料区（z≈8.0）；working 时
         fall_debris 碎料从辊隙落进仓底再沉入循环
  - 右侧(+X)：侧面图.png 的齿轮 —— 大 X 轮辐飞轮 + 小齿轮，贴东墙外侧安装；下方 X 交叉撑
  - 左侧(-X)：红石电动驱动 —— 铜壳电机（散热片/接线盒/指示灯）+ 两枚 12 齿传动轮
    （motor_pinion 与 gear_big_a 同轴、drive_gear 与 gear_big_b 同轴，经贯通连接杆
    穿西墙直连两枚大齿辊，1:1 反向啮合同步转动）
  - 东西两侧均为铁板侧墙（齿轮/曲柄装在外侧）
  - 前部：中横梁、下方中央冲压滑块（带槽口与把手）
  - 背部：整面壁板 + 大号铜箍烟囱（居中于背板，拔高至 y18.5）+ 下部百叶通风口
  - 西北角顶部：方座 + 黄铜圈 + 红石指示灯（glow：有红石信号亮 / 无则灭）
  - 已删除：右后外侧弯管组（pipe_*）与右上角排汽箱/排汽帽（vent_*、vent_cap）

动画（GeckoLib）：
  - animation.decomposer.idle    —— 没通红石信号（4s 循环，静止待机占位）
  - animation.decomposer.working —— 通红石信号/分解中（2s 循环，两级刀组/齿辊/传动轮
                                    同步转动、落料 fall_debris 掉进料仓、料仓/机身微颤）

产物：
  DNF分解机.bbmodel / DNF分解机.json / textures/block/decomposer_atlas[_off].png
尺寸与强化炉一致：占地约 0.10~15.90，总高约 20.9。
用法： python tools/build_decomposer_model.py
"""
import base64
import json
import os
import shutil
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX_SRC = (r'D:\Games\MINECRAFT\1.21.1\.minecraft\resourcepacks'
           r'\hardtop-vanillaccurate-256x-v1.9.01\assets\minecraft\textures\block')
TEX_DST = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'dnfenhance', 'textures', 'block')

MAT_TEX = {
    'frame': 'polished_blackstone',
    'frame_brick': 'deepslate_tiles',
    'dark': 'netherite_block',
    'iron': 'iron_block',
    'copper': 'copper_block',
    'copper_cut': 'cut_copper',
    'copper_ornate': 'chiseled_copper',
    'patina': 'oxidized_copper',
    'patina_cut': 'oxidized_cut_copper',
    'patina_ornate': 'oxidized_chiseled_copper',
    'brass': 'gold_block',
    'brass_bright': 'gold_block',
    'wood_dark': 'dark_oak_planks',
    'glow': 'copper_bulb_lit',
    'amethyst': 'amethyst_block',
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

FIXED_UV = {
    'glow': (2.0, 2.0, 14.0, 14.0),
}
FACES = ('north', 'east', 'south', 'west', 'up', 'down')


def uid():
    return str(uuid.uuid4())


def ruv(mat):
    if mat in FIXED_UV:
        return [round(v, 3) for v in FIXED_UV[mat]]
    return [0, 0, 16, 16]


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
group('upper', (8, 2.2, 8), 'root', 0)
group('frame', (8, 2.2, 8), 'upper', 0)
group('funnel', (8, 14.38, 8), 'upper', 1)
# 一级分解：顶部漏斗内双轴小刀组（8 片小刀盘，z=7.15 / 8.85）
group('rotor_north', (8.0, 16.55, 7.15), 'upper', 5)
group('rotor_south', (8.0, 16.55, 8.85), 'upper', 5)
# 二级分解：中部正面两枚大齿轮（轴 Z，正面啮合，x=6.45 / 9.55）
group('gear_big_a', (8.0, 9.95, 9.60), 'upper', 5)
group('gear_big_b', (8.3, 9.95, 6.50), 'upper', 5)
group('ram', (8.0, 4.4, 6.5), 'upper', 4)
group('fall_debris', (8.0, 2.22, 8.05), 'upper', 6)
group('gear_east_big', (15.40, 9.95, 9.60), 'upper', 5)
group('gear_east_small', (15.31, 9.95, 6.50), 'upper', 5)
# 电动驱动：电机（西墙外侧）+ 传动大齿轮 + 电机轴小驱动齿轮
group('drive_gear', (0.45, 9.95, 6.50), 'upper', 5)
group('motor_pinion', (0.40, 9.95, 9.60), 'upper', 5)
group('motor_west', (1.12, 9.95, 9.60), 'upper', 3)

CUBES = []


def cube(group_name, name, a, b, mat, rot=None, origin=None, mats=None):
    frm = [round(min(a[i], b[i]), 4) for i in range(3)]
    to = [round(max(a[i], b[i]), 4) for i in range(3)]
    mats = mats or {}
    default_mat = mats.get('all', mat)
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
    faces = {f: {'_crop': ruv(face_mats[f]), '_tex': MAT_TEX[face_mats[f]]} for f in FACES}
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


def stud(g, name, x, y, z, mat='brass_bright', s=0.22):
    cube(g, name, (x, y, z), (x + s, y + s, z + s), mat)


def mir(box, fx, fz):
    x1, y1, z1, x2, y2, z2 = box
    if fx:
        x1, x2 = 16 - x2, 16 - x1
    if fz:
        z1, z2 = 16 - z2, 16 - z1
    return (x1, y1, z1, x2, y2, z2)


# ============================================================================
# 1. 底座 BASE：厚板 + 四角膜块柱脚 + 板面大铆钉（干净、无杂物）
# ============================================================================
cube('base', 'base_lip', (0.10, 0.00, 0.10), (15.90, 0.55, 15.90), 'frame')
cube('base', 'base_slab', (0.35, 0.55, 0.35), (15.65, 2.20, 15.65), 'frame_brick')
CORNERS = (('nw', 1.85, 1.85, -1, -1), ('ne', 14.15, 1.85, 1, -1),
           ('sw', 1.85, 14.15, -1, 1), ('se', 14.15, 14.15, 1, 1))
for tag, cx, cz, sx, sz in CORNERS:
    cube('base', f'corner_plinth_{tag}', (cx - 1.30, 1.55, cz - 1.30), (cx + 1.30, 2.75, cz + 1.30), 'copper_ornate')
    stud('base', f'corner_bolt_{tag}', cx + sx * 1.10 - 0.13, 2.75, cz + sz * 1.10 - 0.13, mat='brass_bright', s=0.26)
for i, x0 in enumerate((5.6, 9.7)):
    cube('base', f'base_bolt_n_{i}', (x0, 1.15, 0.22), (x0 + 0.34, 1.62, 0.40), 'brass_bright')
    cube('base', f'base_bolt_s_{i}', (x0, 1.15, 15.60), (x0 + 0.34, 1.62, 15.78), 'brass_bright')
for i, z0 in enumerate((5.6, 9.7)):
    cube('base', f'base_bolt_w_{i}', (0.22, 1.15, z0), (0.40, 1.62, z0 + 0.34), 'brass_bright')
    cube('base', f'base_bolt_e_{i}', (15.60, 1.15, z0), (15.78, 1.62, z0 + 0.34), 'brass_bright')

# ============================================================================
# 2. 机架 FRAME：四立柱、顶板、横梁、侧板、X 撑、背板、弯管、排汽箱
# ============================================================================
for tag, cx, cz, sx, sz in CORNERS:
    cube('frame', f'post_{tag}', (cx - 0.80, 2.75, cz - 0.80), (cx + 0.80, 12.60, cz + 0.80), 'iron')
    cube('frame', f'post_collar_{tag}', (cx - 0.86, 12.05, cz - 0.86), (cx + 0.86, 12.85, cz + 0.86), 'copper_cut')
    stud('frame', f'post_bolt_{tag}_0', cx + sx * 0.80 - 0.14, 4.70, cz + sz * 0.80 - 0.14, s=0.28)
    stud('frame', f'post_bolt_{tag}_1', cx + sx * 0.80 - 0.14, 9.40, cz + sz * 0.80 - 0.14, s=0.28)

# 顶部承重台板（中部留 5.90..10.10 喉口，直通下方撕碎刀组，顶部可俯视看见刀盘咬合）
cube('frame', 'top_slab_n', (0.95, 12.60, 0.95), (15.05, 14.20, 5.90), 'frame_brick')
cube('frame', 'top_slab_s', (0.95, 12.60, 10.10), (15.05, 14.20, 15.05), 'frame_brick')
cube('frame', 'top_slab_w', (0.95, 12.60, 5.90), (5.90, 14.20, 10.10), 'frame_brick')
cube('frame', 'top_slab_e', (10.10, 12.60, 5.90), (15.05, 14.20, 10.10), 'frame_brick')
cube('frame', 'top_band_n', (0.87, 13.00, 0.87), (15.13, 13.85, 1.05), 'copper_cut')
cube('frame', 'top_band_s', (0.87, 13.00, 14.95), (15.13, 13.85, 15.13), 'copper_cut')
cube('frame', 'top_band_w', (0.87, 13.00, 1.05), (1.05, 13.85, 14.95), 'copper_cut')
cube('frame', 'top_band_e', (14.95, 13.00, 1.05), (15.13, 13.85, 14.95), 'copper_cut')
for tag, fx, fz in (('nw', False, False), ('ne', True, False), ('sw', False, True), ('se', True, True)):
    for nm, b, mat in (
        ('corner_plate', (1.20, 14.20, 1.20, 2.35, 14.42, 2.35), 'copper_cut'),
        ('corner_pin', (1.64, 14.42, 1.64, 1.90, 14.66, 1.90), 'brass_bright'),
    ):
        bb = mir(b, fx, fz)
        cube('frame', f'top_{nm}_{tag}', bb[:3], bb[3:], mat)

# 中横梁（前 + 左右两侧）
cube('frame', 'beam_mid_front', (2.55, 6.65, 1.10), (13.45, 7.55, 2.45), 'frame_brick')
cube('frame', 'beam_mid_strip', (3.20, 6.85, 1.00), (12.80, 7.35, 1.18), 'copper_cut')
stud('frame', 'beam_mid_bolt_0', 4.20, 6.98, 0.94, s=0.20)
stud('frame', 'beam_mid_bolt_1', 11.60, 6.98, 0.94, s=0.20)
cube('frame', 'beam_mid_w', (1.15, 6.65, 2.55), (2.45, 7.55, 13.45), 'frame_brick')
cube('frame', 'beam_mid_e', (13.55, 6.65, 2.55), (14.85, 7.55, 13.45), 'frame_brick')

# 东西侧墙（铁板，封住机架侧面；齿轮/曲柄安装在其外侧面）
cube('frame', 'side_wall_e', (14.58, 7.55, 2.65), (14.88, 12.60, 13.35), 'iron')
cube('frame', 'side_wall_w', (1.12, 7.55, 2.65), (1.42, 12.60, 13.35), 'iron')

# 右侧下方 X 交叉撑（两端嵌入底座/中梁/前后立柱）
xb_a = (14.56, 4.50 - 6.027, 7.76, 14.98, 4.50 + 6.027, 8.24)
xb_b = (14.62, 4.50 - 6.027, 7.76, 15.04, 4.50 + 6.027, 8.24)
cube('frame', 'xbrace_a', xb_a[:3], xb_a[3:], 'copper_cut', rot=(67.05, 0, 0), origin=(14.77, 4.50, 8.00))
cube('frame', 'xbrace_b', xb_b[:3], xb_b[3:], 'copper_cut', rot=(-67.05, 0, 0), origin=(14.77, 4.50, 8.00))

# 背板（整面）+ 方形螺栓铭牌 + 下部百叶通风口
cube('frame', 'back_wall', (2.65, 2.20, 14.20), (13.35, 12.60, 14.95), 'frame_brick')
cube('frame', 'back_plate', (4.20, 7.85, 14.95), (9.60, 12.05, 15.12), 'copper_cut')
# 背部大烟囱（立于背板铭牌位，x 居中 6.90）：铜基座 + 深色砖身 + 4 道铜箍 + 喇叭口铜沿 + 黄铜顶圈 + 黑喉口
cube('frame', 'chimney_foot', (5.10, 7.70, 15.00), (8.70, 8.55, 17.05), 'copper_cut')
cube('frame', 'chimney_foot_trim', (5.30, 8.55, 15.20), (8.50, 8.85, 16.85), 'copper_ornate')
cube('frame', 'chimney_shaft', (5.70, 8.85, 15.40), (8.10, 17.30, 16.65), 'frame_brick')
for i, y0 in enumerate((9.90, 11.80, 13.70, 15.60)):
    cube('frame', f'chimney_band_{i}', (5.55, y0, 15.25), (8.25, y0 + 0.42, 16.80), 'copper')
cube('frame', 'chimney_lip', (5.45, 17.30, 15.15), (8.35, 17.75, 16.90), 'copper_cut')
cube('frame', 'chimney_rim', (5.20, 17.75, 14.90), (8.60, 18.15, 17.15), 'copper')
cube('frame', 'chimney_trim', (5.32, 18.15, 15.02), (8.48, 18.42, 17.03), 'brass')
cube('frame', 'chimney_throat', (5.70, 18.42, 15.40), (8.10, 18.52, 16.65), 'dark')
for i, (px, py) in enumerate(((4.32, 7.96), (9.06, 7.96), (4.32, 11.60), (9.06, 11.60))):
    cube('frame', f'back_plate_bolt_{i}', (px, py, 15.06), (px + 0.24, py + 0.24, 15.26), 'brass_bright')
cube('frame', 'back_vent_frame', (4.90, 2.65, 14.95), (11.10, 5.95, 15.12), 'copper_cut')
cube('frame', 'back_vent_dark', (5.25, 2.95, 15.12), (10.75, 5.65, 15.22), 'dark')
for i in range(3):
    y0 = 3.15 + i * 0.78
    cube('frame', f'back_vent_slat_{i}', (5.35, y0, 15.22), (10.65, y0 + 0.33, 15.36), 'brass')

# 西北角顶部指示灯（top_corner_plate_nw 旁）：红石信号亮（glow 图集）/ 无信号灭
cube('frame', 'indicator_base', (2.42, 14.20, 1.04), (3.04, 14.42, 1.66), 'frame')
cube('frame', 'indicator_bezel', (2.49, 14.42, 1.11), (2.97, 14.56, 1.59), 'brass')
cube('frame', 'indicator_lamp', (2.56, 14.56, 1.18), (2.90, 15.02, 1.52), 'glow')
cube('frame', 'indicator_cap', (2.50, 15.02, 1.12), (2.96, 15.16, 1.58), 'brass')

# 室内素色地板（单一海晶石地台，不堆杂物）
cube('frame', 'chamber_floor', (2.65, 2.20, 2.65), (13.35, 2.42, 14.20), 'frame_brick')

# ============================================================================
# 3. 顶部漏斗 FUNNEL（阶梯斜壁 + 各色混凝土内衬 + 顶部厚沿四角紫水晶）
# ============================================================================
# 漏斗法兰改为环形，中部喉口 5.90..10.10 与漏斗内腔对齐，直通下方刀组
cube('funnel', 'funnel_flange_n', (5.05, 14.20, 5.05), (10.95, 14.38, 5.90), 'copper')
cube('funnel', 'funnel_flange_s', (5.05, 14.20, 10.10), (10.95, 14.38, 10.95), 'copper')
cube('funnel', 'funnel_flange_w', (5.05, 14.20, 5.90), (5.90, 14.38, 10.10), 'copper')
cube('funnel', 'funnel_flange_e', (10.10, 14.20, 5.90), (10.95, 14.38, 10.10), 'copper')
F_Y0 = 14.38
F_H = 0.945
F_OUT = (2.70, 3.11, 3.52, 3.93, 4.34, 4.75)
F_LINER = ('magenta_concrete', 'purple_concrete', 'light_blue_concrete', 'cyan_concrete', 'lime_concrete', 'orange_concrete')
for i, o in enumerate(F_OUT):
    y0 = F_Y0 + i * F_H
    y1 = y0 + F_H
    inner = o - 0.60
    mat = 'copper_cut' if i % 2 == 0 else 'copper'
    cube('funnel', f'funnel_n_{i}', (8 - o, y0, 8 - o), (8 + o, y1, 8 - inner), mat)
    cube('funnel', f'funnel_s_{i}', (8 - o, y0, 8 + inner), (8 + o, y1, 8 + o), mat)
    cube('funnel', f'funnel_w_{i}', (8 - o, y0, 8 - inner), (8 - inner, y1, 8 + inner), mat)
    cube('funnel', f'funnel_e_{i}', (8 + inner, y0, 8 - inner), (8 + o, y1, 8 + inner), mat)
    col = F_LINER[i]
    ly0 = y0 + 0.10
    ly1 = y1 - 0.10
    cube('funnel', f'liner_n_{i}', (8 - inner + 0.22, ly0, 8 - inner), (8 + inner - 0.22, ly1, 8 - inner + 0.12), col)
    cube('funnel', f'liner_s_{i}', (8 - inner + 0.22, ly0, 8 + inner - 0.12), (8 + inner - 0.22, ly1, 8 + inner), col)
    cube('funnel', f'liner_w_{i}', (8 - inner, ly0, 8 - inner + 0.22), (8 - inner + 0.12, ly1, 8 + inner - 0.22), col)
    cube('funnel', f'liner_e_{i}', (8 + inner - 0.12, ly0, 8 - inner + 0.22), (8 + inner, ly1, 8 + inner - 0.22), col)
# 漏斗顶沿（20.05..20.70）+ 四角紫水晶护角
cube('funnel', 'rim_n', (3.05, 20.05, 3.05), (12.95, 20.70, 3.75), 'copper')
cube('funnel', 'rim_s', (3.05, 20.05, 12.25), (12.95, 20.70, 12.95), 'copper')
cube('funnel', 'rim_w', (3.05, 20.05, 3.75), (3.75, 20.70, 12.25), 'copper')
cube('funnel', 'rim_e', (12.25, 20.05, 3.75), (12.95, 20.70, 12.25), 'copper')
for tag, fx, fz in (('nw', False, False), ('ne', True, False), ('sw', False, True), ('se', True, True)):
    for nm, b, mat in (
        ('rim_cap', (2.95, 19.98, 2.95, 4.05, 20.76, 4.05), 'copper_ornate'),
        ('rim_gem', (3.28, 20.76, 3.28, 3.78, 20.88, 3.78), 'amethyst'),
    ):
        bb = mir(b, fx, fz)
        cube('funnel', f'{nm}_{tag}', bb[:3], bb[3:], mat)

# ============================================================================
# 4. 分解核心（两级粉碎）：
#   一级 —— 顶部漏斗内双轴小刀组：两根水平刀轴（沿 X，z=7.15/8.85）各挂 4 片
#          8 齿小刀盘（共 8 片），沿 X 交错半个刀位（间距 0.58）、径向重迭
#          （R_tip 1.20，轴距 1.70），对转时刀齿咬合做第一次分解。
#   二级 —— 中部正面两枚 12 齿大齿轮（轴 Z，x=6.45/9.55，y=10.05，z≈3.80），
#          左右反向对转、中心正面啮合；一级落料由喉口落到两轮上方正中，
#          被大齿轮卷进轮隙做第二次分解，再落到最底部收集盒里。
# ============================================================================
def build_cutter_disc(gname, idx, xc, cy, cz, t, R_root, R_tip, hub, teeth,
                      base_mat, inner_mat, tooth_mat, gem_mat, phase):
    """一片带齿刀盘（轴向 X）：八边形盘体 + 铜雕内圈 + 轮毂紫水晶 + teeth 枚径向刀齿。"""
    xa, xb = xc - 0.52 * t, xc + 0.52 * t
    cube(gname, f'{gname}_d{idx}_base_y', (xc - 0.34 * t, cy - R_root, cz - 0.62 * R_root),
         (xc + 0.34 * t, cy + R_root, cz + 0.62 * R_root), base_mat)
    cube(gname, f'{gname}_d{idx}_base_z', (xa, cy - 0.62 * R_root, cz - R_root),
         (xb, cy + 0.62 * R_root, cz + R_root), base_mat)
    cube(gname, f'{gname}_d{idx}_inner', (xc - 0.60 * t, cy - 0.52 * R_root, cz - 0.52 * R_root),
         (xc + 0.60 * t, cy + 0.52 * R_root, cz + 0.52 * R_root), inner_mat,
         rot=(45, 0, 0), origin=(xc, cy, cz))
    cube(gname, f'{gname}_d{idx}_hub', (xc - 0.68 * t, cy - hub, cz - hub),
         (xc + 0.68 * t, cy + hub, cz + hub), 'frame')
    cube(gname, f'{gname}_d{idx}_gem', (xc - 0.76 * t, cy - hub * 0.60, cz - hub * 0.60),
         (xc + 0.76 * t, cy + hub * 0.60, cz + hub * 0.60), gem_mat)
    for k in range(teeth):
        ang = phase + k * (360.0 / teeth)
        cube(gname, f'{gname}_d{idx}_tooth_{k}', (xc - 0.44 * t, cy + R_root - 0.06, cz - 0.30 * R_root),
             (xc + 0.44 * t, cy + R_tip, cz + 0.30 * R_root), tooth_mat,
             rot=(ang, 0, 0), origin=(xc, cy, cz))


# ---------------- 一级：顶部漏斗内 8 片小刀盘 ----------------
Y_S = 16.55
Z_SN, Z_SS = 7.15, 8.85
S_ROOT, S_TIP = 0.86, 1.20
S_T = 0.38
S_X0, S_STEP = 5.97, 0.58          # 8 个刀位 x = 5.97 + k*0.58（偶位北轴 / 奇位南轴）

for gname, zc in (('rotor_north', Z_SN), ('rotor_south', Z_SS)):
    cube(gname, f'{gname}_shaft', (5.00, Y_S - 0.15, zc - 0.15), (11.00, Y_S + 0.15, zc + 0.15), 'frame')

for k in range(8):
    xc = S_X0 + k * S_STEP
    if k % 2 == 0:
        build_cutter_disc('rotor_north', k, xc, Y_S, Z_SN, S_T, S_ROOT, S_TIP, 0.30, 8,
                          'copper_cut', 'copper_ornate', 'brass_bright', 'amethyst', 0.0)
    else:
        build_cutter_disc('rotor_south', k, xc, Y_S, Z_SS, S_T, S_ROOT, S_TIP, 0.30, 8,
                          'patina_cut', 'patina_ornate', 'brass', 'amethyst', 22.5)


# ---------------- 二级：中部两枚宽圆柱大齿轮（X 轴向齿辊） ----------------
# 与东墙 gear_east_big / gear_east_small 同轴向（沿 X），分别套在它们的同一根轴上：
#   gear_big_a —— 后辊，轴心 (y=9.95, z=9.60)，与 gear_east_big 同轴
#   gear_big_b —— 前辊，轴心 (y=9.95, z=6.50)，与 gear_east_small 同轴
# 两辊各宽 6 格（A x 5.0..11.0，B x 5.3..11.3），呈宽圆柱鼓形：
# 鼓身 R1.08（八角柱）、3 道 R1.14 凸箍纹、12 枚长齿贯穿全宽（齿根 R1.00、齿顶 R1.72、
# 齿宽 0.32）；两轴距 3.10，相位差半齿 15° 沿 Z 向啮合；东端轮毂接贯通连接杆
# （穿东墙直连东侧齿轮轮毂），西端带轮毂/菱形盖/轴心。转向与对应东侧齿轮完全一致。
BIG_TIP, BIG_TW = 1.72, 0.32
BIG_DRUM, BIG_BAND = 1.08, 1.14


def build_roll_gear(gname, xa, xb, cy, cz, base_mat, band_mat, tooth_mat, phase, shaft_to):
    DR, BR = BIG_DRUM, BIG_BAND
    # 鼓身（两片交叠八角柱拼成，X 向厚度错开 0.04）
    cube(gname, f'{gname}_drum_y', (xa, cy - DR, cz - 0.62 * DR), (xb, cy + DR, cz + 0.62 * DR), base_mat)
    cube(gname, f'{gname}_drum_z', (xa + 0.04, cy - 0.62 * DR, cz - DR), (xb - 0.04, cy + 0.62 * DR, cz + DR), base_mat)
    # 3 道凸箍纹（八角环，半径 1.14，厚 0.32）
    width = xb - xa
    for tag, bx0 in (('f', xa + 0.07), ('m', xa + width / 2 - 0.16), ('k', xb - 0.39)):
        bx1 = bx0 + 0.32
        cube(gname, f'{gname}_band_{tag}_y', (bx0, cy - BR, cz - 0.62 * BR), (bx1, cy + BR, cz + 0.62 * BR), band_mat)
        cube(gname, f'{gname}_band_{tag}_z', (bx0 + 0.04, cy - 0.62 * BR, cz - BR), (bx1 - 0.04, cy + 0.62 * BR, cz + BR), band_mat)
    # 12 枚长齿（贯穿整根鼓身，两端各缩 0.44）
    for k in range(12):
        ang = phase + k * 30.0
        cube(gname, f'{gname}_tooth_{k}', (xa + 0.44, cy + 1.00, cz - BIG_TW / 2),
             (xb - 0.44, cy + BIG_TIP, cz + BIG_TW / 2), tooth_mat,
             rot=(ang, 0, 0), origin=((xa + xb) / 2, cy, cz))
    # 西端轮毂 + 菱形黄铜盖 + 深色轴心
    cube(gname, f'{gname}_hub_w', (xa - 0.18, cy - 0.46, cz - 0.46), (xa + 0.16, cy + 0.46, cz + 0.46), 'frame')
    cube(gname, f'{gname}_cap_w', (xa - 0.30, cy - 0.34, cz - 0.34), (xa - 0.12, cy + 0.34, cz + 0.34),
         'brass_bright', rot=(45, 0, 0), origin=(xa - 0.21, cy, cz))
    # 东端轮毂 + 贯通连接杆（穿东墙直连东侧齿轮轮毂）
    cube(gname, f'{gname}_hub_e', (xb - 0.16, cy - 0.46, cz - 0.46), (xb + 0.18, cy + 0.46, cz + 0.46), 'frame')
    cube('frame', f'{gname}_linkrod', (xb + 0.14, cy - 0.20, cz - 0.20), (shaft_to, cy + 0.20, cz + 0.20), 'frame')


build_roll_gear('gear_big_a', 5.00, 11.00, 9.95, 9.60, 'copper_cut', 'copper_ornate', 'brass_bright', 0.0, 15.20)
build_roll_gear('gear_big_b', 5.30, 11.30, 9.95, 6.50, 'patina_cut', 'patina_ornate', 'brass', 15.0, 15.20)

# ============================================================================
# 5. 底部收集盒 RAM（敞口大料仓，正对两枚大齿辊咬合落料区）
#    盒体从机架前脸一直延伸到两辊咬合线正下方（z 2.10..11.00，x 4.10..11.90），
#    顶部敞口：铜沿 + 暗色内腔；正面仍有铜雕面板 + 落料槽口 + 黄铜抽屉把手；
#    二级碾碎后的碎料从 z≈8.0 的辊隙落下直接进仓。
# ============================================================================
# 空心料仓：底板 + 四面仓壁 + 暗色仓底（顶部敞口，内部空）
cube('ram', 'ram_floor', (4.20, 2.42, 2.20), (11.80, 2.90, 10.90), 'iron')
cube('ram', 'ram_wall_n', (4.20, 2.90, 2.20), (11.80, 6.15, 2.55), 'iron')
cube('ram', 'ram_wall_s', (4.20, 2.90, 10.55), (11.80, 6.15, 10.90), 'iron')
cube('ram', 'ram_wall_w', (4.20, 2.90, 2.55), (4.55, 6.15, 10.55), 'iron')
cube('ram', 'ram_wall_e', (11.45, 2.90, 2.55), (11.80, 6.15, 10.55), 'iron')
cube('ram', 'ram_inner_floor', (4.55, 2.90, 2.55), (11.45, 3.02, 10.55), 'frame')
cube('ram', 'ram_rim_n', (4.10, 6.15, 2.10), (11.90, 6.42, 2.70), 'copper_cut')
cube('ram', 'ram_rim_s', (4.10, 6.15, 10.40), (11.90, 6.42, 11.00), 'copper_cut')
cube('ram', 'ram_rim_w', (4.10, 6.15, 2.70), (4.70, 6.42, 10.40), 'copper_cut')
cube('ram', 'ram_rim_e', (11.30, 6.15, 2.70), (11.90, 6.42, 10.40), 'copper_cut')
cube('ram', 'ram_plate', (4.42, 2.70, 2.06), (11.58, 5.90, 2.28), 'copper_ornate')
cube('ram', 'ram_slot_frame', (6.35, 4.30, 1.94), (9.65, 5.10, 2.14), 'frame')
cube('ram', 'ram_slot_dark', (6.80, 4.50, 1.86), (9.20, 4.90, 2.06), 'dark')
cube('ram', 'ram_handle', (6.15, 3.25, 1.82), (9.85, 3.65, 2.10), 'brass_bright')
for i, (px, py) in enumerate(((4.58, 2.85), (11.20, 2.85), (4.58, 5.55), (11.20, 5.55))):
    cube('ram', f'ram_bolt_{i}', (px, py, 2.00), (px + 0.22, py + 0.22, 2.14), 'brass_bright')

# 分解时从两齿辊辊隙掉进料仓的碎料（working 动画里从辊隙落进仓底再沉入，idle 时停在仓底夹层里不可见）
FALL_DEBRIS = (
    ('amethyst', (5.62, 2.22, 7.20), (0.24, 0.22, 0.24), (0, 20, 0)),
    ('copper_cut', (6.35, 2.22, 8.55), (0.26, 0.22, 0.26), (0, -12, 0)),
    ('brass', (7.05, 2.22, 7.05), (0.22, 0.24, 0.22), None),
    ('cyan_concrete', (7.60, 2.22, 9.10), (0.18, 0.20, 0.18), None),
    ('magenta_concrete', (8.42, 2.22, 7.55), (0.20, 0.22, 0.20), None),
    ('patina_cut', (9.05, 2.22, 8.85), (0.24, 0.22, 0.24), (0, 30, 0)),
    ('amethyst', (9.72, 2.22, 7.15), (0.20, 0.20, 0.20), (0, -25, 0)),
    ('copper_ornate', (10.42, 2.22, 8.10), (0.24, 0.24, 0.24), None),
)
for i, (mat, (x, y, z), (sx, sy, sz), rr) in enumerate(FALL_DEBRIS):
    if rr:
        cube('fall_debris', f'fall_debris_{i}', (x - sx / 2, y - sy / 2, z - sz / 2),
             (x + sx / 2, y + sy / 2, z + sz / 2), mat, rot=rr, origin=(x, y, z))
    else:
        cube('fall_debris', f'fall_debris_{i}', (x - sx / 2, y - sy / 2, z - sz / 2),
             (x + sx / 2, y + sy / 2, z + sz / 2), mat)

# ============================================================================
# 7. 右侧(+X) 侧面图齿轮组：贴东墙外侧安装——大 X 轮辐齿轮 + 小齿轮
# ============================================================================
def build_cog_x(gname, x0, cy, cz, R, root, tip, tw, hub, base_mat, dia_mat,
                tooth_mat='brass', teeth=12, xlen=0.38, phase=0.0):
    x1 = x0 + xlen
    cube(gname, f'{gname}_disc_h', (x0, cy - R, cz - 0.78 * R), (x1, cy + R, cz + 0.78 * R), base_mat)
    cube(gname, f'{gname}_disc_v', (x0 + 0.05, cy - 0.78 * R, cz - R), (x1 - 0.05, cy + 0.78 * R, cz + R), dia_mat)
    for k in range(teeth):
        ang = phase + k * (360.0 / teeth)
        cube(gname, f'{gname}_tooth_{k}', (x0 - 0.05, cy + root, cz - tw / 2), (x1 + 0.05, cy + tip, cz + tw / 2),
             tooth_mat, rot=(ang, 0, 0), origin=((x0 + x1) / 2, cy, cz))
    cube(gname, f'{gname}_hub', (x0 - 0.08, cy - hub, cz - hub), (x1 + 0.10, cy + hub, cz + hub), 'frame')


by, bz = 9.95, 9.60
# 短轴直接固定在东墙外表面 x=14.88
build_cog_x('gear_east_big', 15.12, by, bz, 1.75, 1.57, 2.20, 0.50, 0.44, 'copper_cut', 'copper_ornate')
cube('gear_east_big', 'grb_arm_a', (15.60, by - 2.05, bz - 0.24), (15.82, by + 2.05, bz + 0.24),
     'copper_ornate', rot=(45.0, 0, 0), origin=(15.34, by, bz))
cube('gear_east_big', 'grb_arm_b', (15.54, by - 2.05, bz - 0.24), (15.68, by + 2.05, bz + 0.24),
     'copper_ornate', rot=(-45.0, 0, 0), origin=(15.34, by, bz))
cube('gear_east_big', 'grb_cap', (15.70, by - 0.42, bz - 0.42), (15.86, by + 0.42, bz + 0.42),
     'brass_bright', rot=(45, 0, 0), origin=(15.78, by, bz))
cube('gear_east_big', 'grb_core', (15.84, by - 0.12, bz - 0.12), (15.90, by + 0.12, bz + 0.12), 'dark')

sy0, sz0 = 9.95, 6.50
build_cog_x('gear_east_small', 15.03, sy0, sz0, 0.86, 0.74, 1.15, 0.36, 0.34, 'patina_cut', 'copper_cut')
cube('gear_east_small', 'grs_cap', (15.45, sy0 - 0.22, sz0 - 0.22), (15.59, sy0 + 0.22, sz0 + 0.22), 'brass_bright')
cube('gear_east_small', 'grs_hole', (15.57, sy0 - 0.12, sz0 - 0.12), (15.65, sy0 + 0.12, sz0 + 0.12), 'dark')

# ============================================================================
# 8. 左侧(-X) 电动驱动（与中部两枚大齿辊同轴直连）：
#    西墙外侧两个 12 齿大传动轮，分别与 gear_big_a / gear_big_b 同轴同径：
#      motor_pinion (y=9.95, z=9.60) —— 与 gear_big_a 同轴，经贯通连接杆(pinion_link_a)相连
#      drive_gear   (y=9.95, z=6.50) —— 与 gear_big_b 同轴，经贯通连接杆(linkrod_drive_b)相连
#    两轮同径 12 齿、轴距 3.10、相位差半齿 15° 啮合（与齿辊同转速 1:1 反向）；
#    铜壳电机（散热片/端盖/法兰/接线盒/指示灯）与 motor_pinion 同轴装在其后方。
# ============================================================================
MCY, MCZ = 9.95, 9.60
# 大传动轮（12 齿，铜盘 + 铜雕 + 亮黄铜厚齿；盘径 1.42 让齿明显外露）
build_cog_x('drive_gear', 0.26, 9.95, 6.50, 1.42, 1.25, 1.85, 0.36, 0.34,
            'copper_cut', 'copper_ornate', tooth_mat='brass_bright', teeth=12, xlen=0.38, phase=15.0)
cube('drive_gear', 'dg_cap', (0.10, 9.95 - 0.30, 6.50 - 0.30), (0.22, 9.95 + 0.30, 6.50 + 0.30),
     'brass_bright', rot=(45, 0, 0), origin=(0.16, 9.95, 6.50))
cube('drive_gear', 'dg_hole', (0.06, 9.95 - 0.10, 6.50 - 0.10), (0.12, 9.95 + 0.10, 6.50 + 0.10), 'dark')
# 小驱动轮（12 齿，氧化铜盘 + 铜雕 + 黄铜厚齿；与 motor_pinion 同轴对应 gear_big_a）
build_cog_x('motor_pinion', 0.28, MCY, MCZ, 1.42, 1.25, 1.85, 0.36, 0.26,
            'patina_cut', 'copper_cut', tooth_mat='brass', teeth=12, xlen=0.24, phase=0.0)
cube('motor_pinion', 'mp_cap', (0.12, MCY - 0.28, MCZ - 0.28), (0.24, MCY + 0.28, MCZ + 0.28),
     'brass_bright', rot=(45, 0, 0), origin=(0.18, MCY, MCZ))
cube('motor_pinion', 'mp_hole', (0.08, MCY - 0.10, MCZ - 0.10), (0.14, MCY + 0.10, MCZ + 0.10), 'dark')
# 贯通连接杆：两轮分别穿过西墙直连 gear_big_a / gear_big_b 的西端轮毂
cube('gear_big_a', 'pinion_link_a', (0.36, 9.75, 9.40), (5.00, 10.15, 9.80), 'frame')
cube('gear_big_b', 'linkrod_drive_b', (0.70, 9.75, 6.30), (5.20, 10.15, 6.70), 'frame')

# 电机机体（八角形铜壳）+ 后端盖 + 前端法兰 + 安装座（贴西墙）
cube('motor_west', 'motor_body_a', (0.68, MCY - 0.46, MCZ - 0.44), (1.10, MCY + 0.46, MCZ + 0.44), 'copper_cut')
cube('motor_west', 'motor_body_b', (0.71, MCY - 0.36, MCZ - 0.48), (1.07, MCY + 0.36, MCZ + 0.48), 'copper_cut')
cube('motor_west', 'motor_bell', (0.60, MCY - 0.34, MCZ - 0.34), (0.70, MCY + 0.34, MCZ + 0.34), 'brass')
cube('motor_west', 'motor_flange', (1.08, MCY - 0.53, MCZ - 0.47), (1.13, MCY + 0.53, MCZ + 0.47), 'brass')
cube('motor_west', 'motor_bracket', (0.62, 9.16, 9.05), (1.17, 9.55, 10.15), 'frame_brick')
cube('motor_west', 'motor_stud_0', (0.56, 9.22, 9.18), (0.62, 9.34, 9.30), 'brass_bright')
cube('motor_west', 'motor_stud_1', (0.56, 9.22, 9.90), (0.62, 9.34, 10.02), 'brass_bright')
# 散热片（绕电机轴 45° 菱形薄片 ×3）
for i, fx in enumerate((0.79, 0.89, 0.99)):
    cube('motor_west', f'motor_fin_{i}', (fx - 0.04, MCY - 0.36, MCZ - 0.36), (fx + 0.04, MCY + 0.36, MCZ + 0.36),
         'frame_brick', rot=(45, 0, 0), origin=(fx, MCY, MCZ))
# 接线盒 + 红石指示灯（glow：亮图集=铜灯点亮 / 灭图集=熄灭）
cube('motor_west', 'motor_terminal', (0.80, MCY - 0.22, MCZ + 0.44), (0.90, MCY + 0.22, MCZ + 0.68), 'frame')
cube('motor_west', 'motor_lamp', (0.83, MCY - 0.12, MCZ + 0.60), (0.87, MCY + 0.12, MCZ + 0.78), 'glow')

# ============================================================================
# 9. 动画
# ============================================================================
ANIMS = []


def add_anim(name, loop, length, tracks):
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


def rot(axis, deg):
    v = [0.0, 0.0, 0.0]
    v['xyz'.index(axis)] = deg
    return tuple(v)


# ---------------- idle：没通红石信号（4s 循环） ----------------
t = {}
add_anim('animation.decomposer.idle', 'loop', 4.0, t)

# ---------------- working：通红石信号 / 分解中（2s 循环） ----------------
t = {}
# 碎料从辊隙下方（Δy+6.05 → 绝对 y≈8.27）散布在 x5.6..10.4、z7.0..9.1 落下，落到仓底（Δy+0.92 → y≈3.14），
# 再沉入仓底消失（Δy+0.50，藏在底板里），瞬移回辊隙循环（每 1s 一批，2s 两批）
_fall_profile = [(0.00, 6.05), (0.10, 5.70), (0.25, 4.70), (0.45, 3.30), (0.65, 1.95),
                 (0.80, 1.20), (0.88, 0.92), (0.92, 0.50), (0.93, 6.05)]
_fall_keys = []
for cyc in (0.0, 1.0):
    for tt, dy in _fall_profile:
        _fall_keys.append((round(cyc + tt, 3), (0, dy, 0)))
_fall_keys.append((2.0, (0, 6.05, 0)))
t['fall_debris'] = {'position': sorted(_fall_keys, key=lambda kv: kv[0])}
# 一级：顶部双轴小刀组反向对转（北轴 +X / 南轴 -X，刀齿在中间咬合下拽物料）
t['rotor_north'] = {'rotation': [(i * 0.5, rot('x', 90 * i)) for i in range(5)]}
t['rotor_south'] = {'rotation': [(i * 0.5, rot('x', -90 * i)) for i in range(5)]}
# 二级：中部两枚大齿轮反向对转（左轮 -Z / 右轮 +Z，把落料卷入轮隙往下碾）
t['gear_big_a'] = {'rotation': [(i * 0.5, rot('x', -90 * i)) for i in range(5)]}
t['gear_big_b'] = {'rotation': [(i * 0.5, rot('x', 90 * i)) for i in range(5)]}
t['gear_east_big'] = {'rotation': [(i * 0.5, rot('x', -90 * i)) for i in range(5)]}
t['gear_east_small'] = {'rotation': [(i * 0.5, rot('x', 15.0 + 90 * i)) for i in range(5)]}
# 电驱：两枚 12 齿传动轮 1:1 反向（与中部两枚大齿辊及东侧齿轮同转速，全链同步）
t['motor_pinion'] = {'rotation': [(i * 0.5, rot('x', -90 * i)) for i in range(5)]}
t['drive_gear'] = {'rotation': [(i * 0.5, rot('x', 90 * i)) for i in range(5)]}
ram_pos = [(0, (0, 0, 0))]
for k in range(4):
    b0 = k * 0.5
    ram_pos += [(b0 + 0.12, (0, 0.05, 0)), (b0 + 0.25, (0, 0.0, 0)), (b0 + 0.37, (0, 0.055, 0)), (b0 + 0.50, (0, 0.01, 0))]
ram_pos[-1] = (2.0, (0, 0, 0))
t['ram'] = {'position': ram_pos}
up_pos = [(0, (0, 0, 0))]
up_rot = [(0, (0, 0, 0))]
for k in range(8):
    tt = round((k + 1) * 0.25, 3)
    sx = 0.02 if k % 2 == 0 else -0.02
    up_pos.append((tt, (sx, 0.012 if k % 2 == 0 else 0.0, sx * 0.5)))
    up_rot.append((tt, (0, 0, 0.3 if k % 2 == 0 else -0.3)))
up_pos[-1] = (2.0, (0, 0, 0))
up_rot[-1] = (2.0, (0, 0, 0))
t['upper'] = {'position': up_pos, 'rotation': up_rot}
fun_pos = [(0, (0, 0, 0))]
for k in range(8):
    tt = round((k + 1) * 0.25, 3)
    fun_pos.append((tt, (0, -0.02 if k % 2 == 0 else 0.01, 0)))
fun_pos[-1] = (2.0, (0, 0, 0))
t['funnel'] = {'position': fun_pos}
add_anim('animation.decomposer.working', 'loop', 2.0, t)

# ============================================================================
# 10. 图集 + 输出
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
atlas_path = os.path.join(TEX_DST, 'decomposer_atlas.png')
atlas.save(atlas_path)
with open(atlas_path, 'rb') as f:
    atlas_data = f.read()

atlas_off = atlas.copy()
if 'copper_bulb_lit' in tex_index:
    i_glow = tex_index['copper_bulb_lit']
    src_off = os.path.join(TEX_SRC, 'copper_bulb.png')
    shutil.copyfile(src_off, os.path.join(TEX_DST, 'copper_bulb.png'))
    im_off = Image.open(src_off).convert('RGBA')
    if im_off.size != (TILE, TILE):
        im_off = im_off.crop((0, 0, TILE, TILE))
    atlas_off.paste(im_off, ((i_glow % COLS) * TILE, (i_glow // COLS) * TILE))
atlas_off_path = os.path.join(TEX_DST, 'decomposer_atlas_off.png')
atlas_off.save(atlas_off_path)

textures = [{
    'name': 'decomposer_atlas.png', 'relative_path': '', 'folder': '',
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

elements_out = []
for c in CUBES:
    el = {k: v for k, v in c.items() if not k.startswith('_')}
    el['faces'] = {f: {'uv': list(v['_atlas_uv'])} for f, v in c['faces'].items()}
    elements_out.append(el)

bbmodel = {
    'meta': {'format_version': '5.0', 'model_format': 'geckolib_model', 'box_uv': False},
    'name': 'DNF分解机',
    'model_identifier': 'dnfenhance:decomposer',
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
bb_path = os.path.join(ROOT, 'DNF分解机.bbmodel')
with open(bb_path, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(bbmodel, f, ensure_ascii=False, separators=(',', ':'))

java_elements = []
for c in CUBES:
    el = {
        'name': c['name'], 'from': c['from'], 'to': c['to'],
        'rotation': {'angle': 0, 'axis': 'y', 'origin': c['origin']}, 'faces': {},
    }
    if c.get('rotation') and any(abs(v) > 1e-6 for v in c['rotation']):
        nz = [(i, v) for i, v in enumerate(c['rotation']) if abs(v) > 1e-6]
        axis_i, angle = nz[0]
        el['rotation'] = {'angle': angle, 'axis': 'xyz'[axis_i], 'origin': c['origin']}
    for d, face in c['faces'].items():
        el['faces'][d] = {'uv': [round(x, 3) for x in face['_crop']], 'texture': '#' + str(tex_index[face['_tex']])}
    java_elements.append(el)

java_json = {
    'format_version': '1.21.1',
    'credit': 'DNF Enhance - generated by tools/build_decomposer_model.py (textures: hardtop-vanillaccurate-256x)',
    'textures': {str(i): t for i, t in enumerate(tex_names)},
    'elements': java_elements,
}
json_path = os.path.join(ROOT, 'DNF分解机.json')
with open(json_path, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(java_json, f, ensure_ascii=False, indent=2)

print('cubes:', len(elements_out), 'groups:', len(groups_out), 'textures:', len(tex_names), 'animations:', len(ANIMS))
from collections import Counter
cnt = Counter(c['_group'] for c in CUBES)
for g in GROUP_ORDER:
    if cnt[g]:
        print(f'  {g:18s} {cnt[g]}')
print('textures:', tex_names)
print('atlas:', atlas_path, f'{COLS*TILE}x{ROWS*TILE}')
print('atlas_off:', atlas_off_path)
print('wrote', bb_path)
print('wrote', json_path)

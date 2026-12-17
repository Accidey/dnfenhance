#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
按「geo 居中坐标 + 渲染器 1.5 倍缩放（以方块中心/底部为原点）」计算碰撞箱。
输出合并后的 Java Block.box(...) 列表（体素单位，1 方块 = 16）。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO_DIR = os.path.join(ROOT, 'src/main/resources/assets/dnfenhance/geo')
SCALE = 1.5


def cubes_of(path):
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    out = []  # (bone, [x1,x2,y1,y2,z1,z2]) 世界体素坐标
    for geo in d['minecraft:geometry']:
        for bone in geo['bones']:
            for c in bone.get('cubes') or []:
                ox, oy, oz = c['origin']
                sx, sy, sz = c['size']
                # GeckoLib: x 镜像 x_rel=[-(ox+sx),-ox]/16；z 不镜像；y 不变
                x1 = 8 + SCALE * (-(ox + sx))
                x2 = 8 + SCALE * (-ox)
                y1 = SCALE * oy
                y2 = SCALE * (oy + sy)
                z1 = 8 + SCALE * oz
                z2 = 8 + SCALE * (oz + sz)
                out.append((bone['name'], [min(x1, x2), max(x1, x2), y1, y2, min(z1, z2), max(z1, z2)]))
    return out


def merge(boxes):
    boxes = [list(b) for b in boxes]
    changed = True
    while changed:
        changed = False
        res = []
        while boxes:
            b = boxes.pop()
            for i, o in enumerate(res):
                # 3D 相交则合并
                if (b[0] < o[1] - 0.5 and b[1] > o[0] + 0.5 and
                        b[2] < o[3] - 0.5 and b[3] > o[2] + 0.5 and
                        b[4] < o[5] - 0.5 and b[5] > o[4] + 0.5):
                    o[0] = min(o[0], b[0]); o[1] = max(o[1], b[1])
                    o[2] = min(o[2], b[2]); o[3] = max(o[3], b[3])
                    o[4] = min(o[4], b[4]); o[5] = max(o[5], b[5])
                    changed = True
                    break
            else:
                res.append(b)
        boxes = res
    return boxes


def contained(boxes):
    res = []
    for b in boxes:
        inside = False
        for o in boxes:
            if o is b:
                continue
            if (o[0] <= b[0] + 0.3 and o[1] >= b[1] - 0.3 and
                    o[2] <= b[2] + 0.3 and o[3] >= b[3] - 0.3 and
                    o[4] <= b[4] + 0.3 and o[5] >= b[5] - 0.3):
                inside = True
                break
        if not inside:
            res.append(b)
    return res


def emit(name):
    cubes = cubes_of(os.path.join(GEO_DIR, name))
    # 按骨骼分组合并 → 再全局合并/去包含
    by_bone = {}
    for bone, b in cubes:
        by_bone.setdefault(bone, []).append(b)
    per_bone = []
    for bone, bs in by_bone.items():
        m = merge(bs)
        if len(m) == 1:
            per_bone.append(m[0])
        else:
            per_bone.extend(m)
    merged = contained(merge(per_bone))
    merged.sort(key=lambda b: (b[2], b[0]))
    print(f'=== {name}: {len(cubes)} cubes -> {len(merged)} collision boxes')
    for b in merged:
        # 钳制 y>=0，保留 1 位小数
        y1 = max(0, round(b[2], 1))
        y2 = min(48, round(b[3], 1))
        print(f'        Block.box({round(b[0],1)}, {y1}, {round(b[4],1)}, {round(b[1],1)}, {y2}, {round(b[5],1)}),')


for f in ['enhancement_furnace.geo.json', 'decomposer.geo.json']:
    emit(f)

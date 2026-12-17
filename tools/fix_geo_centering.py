#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
将 GeckoLib geo JSON 从「边缘对齐 0..16」坐标改为「中心对齐 -8..8」坐标。

原因：GeoBlockRenderer.preRender 会 translate(0.5, 0, 0.5) 把模型原点放到方块中心，
并绕中心做 FACING 旋转。Bedrock 导出时 X 轴镜像（x -> -(x+size)）后 0..16 建模的模型
在游戏里会整体向 +x/+z 偏移半格，导致「模型位置与鼠标交互位置不一致」。

转换规则（GeckoLib constructCube: x_rel = -(origin.x+size.x)/16 .. -origin.x/16）：
  - 立方体 origin / 立方体 pivot：x += 8, z -= 8（size 不变）
  - 骨骼 pivot：x += 8, z -= 8（与立方体同步平移，保持旋转中心相对位置不变）
  - y 不变（原点在方块底部）

用法： python tools/fix_geo_centering.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO_DIR = os.path.join(ROOT, 'src/main/resources/assets/dnfenhance/geo')

FILES = ['enhancement_furnace.geo.json', 'decomposer.geo.json']


def shift_point(p):
    p[0] = round(p[0] + 8, 4)
    p[2] = round(p[2] - 8, 4)
    return p


def process(path):
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    cubes_n = 0
    for geo in d['minecraft:geometry']:
        for bone in geo['bones']:
            if bone.get('pivot'):
                shift_point(bone['pivot'])
            for c in bone.get('cubes') or []:
                shift_point(c['origin'])
                if c.get('pivot'):
                    shift_point(c['pivot'])
                cubes_n += 1
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
    return cubes_n


def bbox(path):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    for geo in d['minecraft:geometry']:
        for bone in geo['bones']:
            for c in bone.get('cubes') or []:
                o, s = c['origin'], c['size']
                for i in range(3):
                    lo[i] = min(lo[i], o[i])
                    hi[i] = max(hi[i], o[i] + s[i])
    return lo, hi


def main():
    for name in FILES:
        p = os.path.join(GEO_DIR, name)
        n = process(p)
        lo, hi = bbox(p)
        print(f"{name}: {n} cubes | x[{lo[0]:.1f},{hi[0]:.1f}] y[{lo[1]:.1f},{hi[1]:.1f}] z[{lo[2]:.1f},{hi[2]:.1f}]")


if __name__ == '__main__':
    main()

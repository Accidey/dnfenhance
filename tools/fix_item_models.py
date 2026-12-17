import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'dnfenhance')
BLOCK_DIR = os.path.join(ROOT, 'tools', 'model_src')
ITEM_DIR = os.path.join(ASSETS, 'models', 'item')

ALLOWED = (-45.0, -22.5, 0.0, 22.5, 45.0)
AXIS_ROTATION_DEGREES = 90.0


def rot_point(p, axis, deg, pivot):
    x, y, z = p[0] - pivot[0], p[1] - pivot[1], p[2] - pivot[2]
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == 'x':
        y, z = y * c - z * s, y * s + z * c
    elif axis == 'y':
        x, z = x * c + z * s, -x * s + z * c
    elif axis == 'z':
        x, y = x * c - y * s, x * s + y * c
    else:
        raise ValueError('bad axis ' + axis)
    return (x + pivot[0], y + pivot[1], z + pivot[2])


def convert_element(e, stat):
    rot = e.get('rotation')
    if not rot:
        stat['kept'] += 1
        return e
    ang = float(rot['angle'])
    if ang in ALLOWED:
        stat['kept'] += 1
        return e
    axis = rot['axis'].lower()
    pivot = list(rot.get('origin', [8.0, 8.0, 8.0]))

    k = int(round(ang / AXIS_ROTATION_DEGREES))
    rem = ang - AXIS_ROTATION_DEGREES * k
    if rem <= -45.0 - 1e-9 or rem > 45.0 + 1e-9:
        k = int(math.floor((ang + 45.0) / AXIS_ROTATION_DEGREES))
        rem = ang - AXIS_ROTATION_DEGREES * k
    snap = min(ALLOWED, key=lambda a: (abs(a - rem), abs(a)))

    x0, y0, z0 = e['from']
    x1, y1, z1 = e['to']
    if k % 4 != 0:
        pts = [rot_point((x, y, z), axis, AXIS_ROTATION_DEGREES * k, pivot)
               for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        nf = [round(min(p[i] for p in pts), 4) for i in range(3)]
        nt = [round(max(p[i] for p in pts), 4) for i in range(3)]
        stat['baked90'] += 1
    else:
        nf, nt = [x0, y0, z0], [x1, y1, z1]
    if abs(snap - rem) > 1e-6:
        stat['snapped'] += 1
        stat['snap_delta'].append(round(snap - rem, 2))

    out = {kk: vv for kk, vv in e.items() if kk not in ('rotation', 'from', 'to')}
    out['from'] = nf
    out['to'] = nt
    if abs(snap) > 1e-9:
        out['rotation'] = {
            'angle': snap,
            'axis': axis,
            'origin': [round(v, 4) for v in pivot],
        }
    stat['converted'] += 1
    return out


def build(name):
    with open(os.path.join(BLOCK_DIR, name + '.json'), encoding='utf-8') as f:
        model = json.load(f)
    stat = {'kept': 0, 'converted': 0, 'baked90': 0, 'snapped': 0, 'snap_delta': []}
    elements = [convert_element(e, stat) for e in model.get('elements', [])]
    out = {
        '__comment': (
            '1.20.1 专用物品模型（由 tools/fix_item_models.py 从 models/block/%s.json 生成）：'
            '1.20.1 只允许元素旋转角 -45/-22.5/0/22.5/45，原模型中的 90°倍数已烘进坐标、'
            '其余非法角已吸附到最近合法角。方块本体由 GeckoLib 渲染，此模型仅用于物品图标/手持。' % name
        ),
        'parent': model.get('parent', 'minecraft:block/block'),
        'textures': model['textures'],
    }
    if 'render_type' in model:
        out['render_type'] = model['render_type']
    out['elements'] = elements

    for e in elements:
        if 'rotation' in e:
            assert float(e['rotation']['angle']) in ALLOWED, (name, e.get('name'))
        assert e['from'][0] < e['to'][0] and e['from'][1] < e['to'][1] and e['from'][2] < e['to'][2]

    dst = os.path.join(ITEM_DIR, name + '.json')
    with open(dst, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    deltas = stat['snap_delta']
    print('%s: elements=%d kept=%d converted=%d (bake90=%d, snapped=%d, max|delta|=%.2f) -> %s (%d bytes)' % (
        name, len(elements), stat['kept'], stat['converted'], stat['baked90'], stat['snapped'],
        max((abs(d) for d in deltas), default=0.0), os.path.relpath(dst, ROOT), os.path.getsize(dst)))


if __name__ == '__main__':
    build('enhancement_furnace')
    build('decomposer')

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
把 Blockbench 导出的 java_block 模型（项目根目录的 DNF*.json）转换成模组资源模型。

用法：python tools/pack_models.py

流程：
  Blockbench 建模 → export_model(codec=java_block) 导出到项目根目录 DNF*.json
  → 本脚本重写贴图引用（指向 dnfenhance:block/...）、加 particle / display
  → 生成 src/main/resources/assets/dnfenhance/models/{block,item}/*.json
  → 同时生成 _on 变体（只覆盖炉口 / 指示灯等贴图变量）
贴图本身由资源包 hardtop-vanillaccurate-256x 复制到 assets/dnfenhance/textures/block/。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'src/main/resources/assets/dnfenhance')
NS = 'dnfenhance'


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('  wrote', os.path.relpath(path, ROOT).replace('\\', '/'))


def build(raw, cfg):
    """raw = Blockbench 导出的 java_block JSON；cfg = 见 MODELS"""
    alias = cfg.get('var_alias', {})
    textures, keymap = {}, {}
    for key, name in raw['textures'].items():
        var = alias.get(name, name)
        keymap[key] = var
        textures[var] = '%s:block/%s' % (NS, name)

    elements = []
    for e in raw['elements']:
        out = {'name': e['name'], 'from': e['from'], 'to': e['to']}
        rot = e.get('rotation')
        if rot and abs(rot.get('angle', 0)) > 1e-6:
            out['rotation'] = rot
        faces = {}
        for d, f in e['faces'].items():
            nf = {'uv': f['uv'], 'texture': '#' + keymap[f['texture'][1:]]}
            if f.get('rotation'):
                nf['rotation'] = f['rotation']
            faces[d] = nf
        out['faces'] = faces
        elements.append(out)

    model = {'__comment': cfg['comment'], 'parent': 'minecraft:block/block',
             'textures': textures}
    if cfg.get('render_type'):
        model['render_type'] = cfg['render_type']
    model['elements'] = elements
    if cfg.get('display'):
        model['display'] = cfg['display']
    model['textures']['particle'] = '%s:block/%s' % (NS, cfg['particle'])
    return model


def build_variant(cfg):
    """_on 变体：继承基础模型，只覆盖贴图变量"""
    tex = {var: '%s:block/%s' % (NS, name) for var, name in cfg['on'].items()}
    return {'__comment': cfg['comment'] + '（点燃）', 'parent': '%s:%s/%s' % (NS, cfg['kind'], cfg['name']),
            'textures': tex}


# 物品模型的 display：模型都居中于 (8,8,8)，这里只放大让它们在物品栏 / 手里更显眼
ITEM_DISPLAY_SMALL = {
    'gui': {'rotation': [30, 225, 0], 'translation': [0, 0, 0], 'scale': [0.95, 0.95, 0.95]},
    'ground': {'rotation': [0, 0, 0], 'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
    'fixed': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [0.8, 0.8, 0.8]},
    'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.6, 0.6, 0.6]},
    'thirdperson_lefthand': {'rotation': [75, 225, 0], 'translation': [0, 2.5, 0], 'scale': [0.6, 0.6, 0.6]},
    'firstperson_righthand': {'rotation': [0, 45, 0], 'translation': [0, 0, 0], 'scale': [0.65, 0.65, 0.65]},
    'firstperson_lefthand': {'rotation': [0, 225, 0], 'translation': [0, 0, 0], 'scale': [0.65, 0.65, 0.65]},
}

MODELS = [
    {
        'kind': 'block', 'name': 'enhancement_furnace', 'src': 'DNF强化机.json',
        'particle': 'smooth_stone',
        'render_type': 'minecraft:cutout',
        'comment': 'DNF 强化炉 — Blockbench 建模（工程文件 DNF强化机.bbmodel），tools/pack_models.py 从 DNF强化机.json 生成（贴图取自 hardtop-vanillaccurate-256x）',
    },
    {
        'kind': 'block', 'name': 'decomposer', 'src': 'DNF分解机.json',
        'particle': 'deepslate_tiles',
        'comment': 'DNF 分解机 — 由 tools/build_decomposer_model.py 生成（GeckoLib 工程 DNF分解机.bbmodel；贴图取自 hardtop-vanillaccurate-256x）',
    },
    {
        'kind': 'item', 'name': 'furnace_carbon', 'src': 'DNF炉岩碳.json',
        'particle': 'coal_block',
        'var_alias': {'iron_block': 'band', 'redstone_block': 'ember'},
        'display': ITEM_DISPLAY_SMALL,
        'comment': 'DNF 炉岩碳 — Blockbench 建模（工程文件 DNF炉岩碳.bbmodel），tools/pack_models.py 从 DNF炉岩碳.json 生成',
    },
    {
        'kind': 'item', 'name': 'luck_charm', 'src': 'DNF保护石.json',
        'particle': 'copper_block',
        'display': ITEM_DISPLAY_SMALL,
        'comment': 'DNF 装备保护石 — Blockbench 建模（工程文件 DNF保护石.bbmodel），tools/pack_models.py 从 DNF保护石.json 生成',
    },
]

# 高级炉岩碳：继承炉岩碳几何，只把铁箍换成金箍、余烬换成金焰
EXTRA_VARIANTS = [
    {
        'kind': 'item', 'name': 'advanced_furnace_carbon', 'parent': 'furnace_carbon',
        'textures': {'band': 'gold_block', 'ember': 'glowstone'},
        'comment': 'DNF 高级炉岩碳 — 继承炉岩碳几何，替换贴图变量',
    },
]


def main():
    import sys
    only = set(sys.argv[1:])
    for cfg in MODELS:
        if only and cfg['name'] not in only:
            continue
        src = os.path.join(ROOT, cfg['src'])
        if not os.path.exists(src):
            print('  skip (missing source):', cfg['src'])
            continue
        print(cfg['name'])
        raw = load(src)
        model = build(raw, cfg)
        out = os.path.join(ASSETS, 'models', cfg['kind'], cfg['name'] + '.json')
        dump(out, model)
        if cfg.get('on'):
            dump(os.path.join(ASSETS, 'models', cfg['kind'], cfg['name'] + '_on.json'), build_variant(cfg))
    for cfg in EXTRA_VARIANTS:
        if only and cfg['name'] not in only:
            continue
        print(cfg['name'])
        tex = {var: '%s:block/%s' % (NS, name) for var, name in cfg['textures'].items()}
        dump(os.path.join(ASSETS, 'models', cfg['kind'], cfg['name'] + '.json'),
             {'__comment': cfg['comment'], 'parent': '%s:%s/%s' % (NS, cfg['kind'], cfg['parent']),
              'textures': tex})


if __name__ == '__main__':
    main()

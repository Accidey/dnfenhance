import os
import sys
import time

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_model_gif import Model, Renderer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'dnfenhance')

OUT_DIR = r'C:\Users\13475\Desktop\新建文件夹 (4)'

CAMERA = dict(size=480, ss=2, eye_dir=(1.0, 0.42, -1.0),
              target=(-0.3009, 9.5, -0.6011), dist=54.5)

JOBS = [
    ('enhancement_furnace', 'animation.enhancement_furnace.idle', 'steampunk_atlas_off.png',
     'enhancement_furnace_idle.gif', 4.0, 50, 80, 0, 160),
    ('enhancement_furnace', 'animation.enhancement_furnace.enhancing', 'steampunk_atlas.png',
     'enhancement_furnace_enhancing.gif', 2.0, 40, 50, 0, 160),
    ('enhancement_furnace', 'animation.enhancement_furnace.success', 'steampunk_atlas.png',
     'enhancement_furnace_success.gif', 1.3, 26, 50, 700, 192),
    ('enhancement_furnace', 'animation.enhancement_furnace.failure', 'steampunk_atlas.png',
     'enhancement_furnace_failure.gif', 1.35, 27, 50, 700, 192),
    ('decomposer', 'animation.decomposer.idle', 'decomposer_atlas_off.png',
     'decomposer_idle.gif', 0.0, 1, 1000, 0, 192),
    ('decomposer', 'animation.decomposer.working', 'decomposer_atlas.png',
     'decomposer_working.gif', 2.0, 32, 60, 0, 128),
]


def export(job):
    geo_name, anim_name, tex_name, file_name, length, frames, frame_ms, hold_ms, colors = job
    geo = os.path.join(RES, 'geo', geo_name + '.geo.json')
    anim = os.path.join(RES, 'animations', geo_name + '.animation.json')
    atlas = os.path.join(RES, 'textures', 'block', tex_name)
    model = Model(geo, anim, anim_name, atlas)
    r = Renderer(model, **CAMERA)
    t0 = time.time()
    if length <= 0 or frames <= 1:
        imgs = [r.render(0.0)]
        durations = [frame_ms]
    else:
        imgs = [r.render(length * i / frames) for i in range(frames)]
        durations = [frame_ms] * frames
        if hold_ms > 0:
            imgs.append(r.render(length))
            durations.append(hold_ms)
    size = CAMERA['size']
    cols = min(4, len(imgs))
    mosaic = Image.new('RGB', (size * cols, size))
    for k in range(cols):
        mosaic.paste(imgs[(k * len(imgs)) // cols], (k * size, 0))
    pal = mosaic.quantize(colors=colors, method=Image.MEDIANCUT)
    pframes = [im.quantize(palette=pal, dither=Image.NONE) for im in imgs]
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, file_name)
    pframes[0].save(out_path, save_all=True, append_images=pframes[1:],
                    duration=durations, loop=0, optimize=True)
    kb = os.path.getsize(out_path) / 1024
    print('%-14s %2d frames %5.1fs render -> %7.1f KB  %s' % (
        anim_name.split('.')[-1], len(imgs), time.time() - t0, kb, out_path), flush=True)


def main():
    for job in JOBS:
        export(job)


if __name__ == '__main__':
    main()

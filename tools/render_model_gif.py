import json
import math
import os
import sys
import time

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'dnfenhance')

FACE_NAMES = ('north', 'south', 'east', 'west', 'up', 'down')

FACE_CORNERS = {
    'north': ((0, 0, -1), [(1, 1, 0), (0, 1, 0), (1, 0, 0), (0, 0, 0)]),
    'south': ((0, 0, 1), [(0, 1, 1), (1, 1, 1), (0, 0, 1), (1, 0, 1)]),
    'east': ((1, 0, 0), [(1, 1, 1), (1, 1, 0), (1, 0, 1), (1, 0, 0)]),
    'west': ((-1, 0, 0), [(0, 1, 0), (0, 1, 1), (0, 0, 0), (0, 0, 1)]),
    'up': ((0, 1, 0), [(0, 1, 0), (1, 1, 0), (0, 1, 1), (1, 1, 1)]),
    'down': ((0, -1, 0), [(0, 0, 1), (1, 0, 1), (0, 0, 0), (1, 0, 0)]),
}


def load_geo(path):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    return data['minecraft:geometry'][0]


def build_faces(cube):
    ox, oy, oz = cube['origin']
    sx, sy, sz = cube['size']
    x0, y0, z0 = ox, oy, oz
    x1, y1, z1 = ox + sx, oy + sy, oz + sz
    uv = cube['uv']
    out = []
    for name in FACE_NAMES:
        normal, idx = FACE_CORNERS[name]
        rect = uv[name]
        u0, v0 = rect['uv']
        du, dv = rect['uv_size']
        pts = [(x1 if ix else x0, y1 if iy else y0, z1 if iz else z0) for (ix, iy, iz) in idx]
        out.append((name, np.array(normal, dtype=np.float64), np.array(pts, dtype=np.float64),
                    (u0, v0, du, dv)))
    return out


def rot_matrix(rot):
    rx, ry, rz = [math.radians(a) for a in rot]
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def local_matrix(pivot, rot=None, pos=None, scale=None):
    piv = np.array(pivot, dtype=np.float64)
    R = rot_matrix(rot) if rot is not None else np.eye(3)
    S = np.diag(scale) if scale is not None else np.eye(3)
    T1 = np.eye(4)
    T1[:3, 3] = piv + (np.array(pos) if pos is not None else 0)
    T2 = np.eye(4)
    T2[:3, 3] = -piv
    B = np.eye(4)
    B[:3, :3] = R @ S
    return T1 @ B @ T2


class Animation:
    def __init__(self, path, name):
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        anim = data['animations'][name]
        self.length = float(anim.get('animation_length', 1.0))
        self.loop = anim.get('loop', False) is True
        self.bones = {}
        for bone, channels in anim.get('bones', {}).items():
            ch = {}
            for chan, keys in channels.items():
                times, vecs = [], []
                for ts, val in keys.items():
                    t = float(ts)
                    if isinstance(val, dict):
                        v = val.get('vector', val.get('pre', val.get('post')))
                    else:
                        v = val
                    if isinstance(v, (int, float)):
                        v = [v, v, v]
                    times.append(t)
                    vecs.append([float(x) for x in v])
                order = np.argsort(times)
                ch[chan] = (np.array(times)[order], np.array(vecs)[order])
            self.bones[bone] = ch

    def sample(self, bone, channel, t, default):
        ch = self.bones.get(bone, {}).get(channel)
        if ch is None:
            return default
        times, vecs = ch
        if self.loop:
            t = t % self.length
        t = min(max(t, times[0]), times[-1])
        res = np.empty(3)
        for i in range(3):
            res[i] = np.interp(t, times, vecs[:, i])
        return res


class Model:
    def __init__(self, geo_path, anim_path, anim_name, atlas_path):
        geo = load_geo(geo_path)
        self.bones = {}
        self.bone_order = []
        for b in geo['bones']:
            self.bones[b['name']] = b
            self.bone_order.append(b['name'])
        self.anim = Animation(anim_path, anim_name)
        self.atlas = np.asarray(Image.open(atlas_path).convert('RGBA'), dtype=np.uint8)
        self.atlas_h, self.atlas_w = self.atlas.shape[:2]
        self.faces = []
        for bname in self.bone_order:
            b = self.bones[bname]
            for cube in b.get('cubes', []):
                c_rot = cube.get('rotation')
                c_piv = cube.get('pivot')
                Mc = local_matrix(c_piv, rot=c_rot) if c_rot is not None else None
                for fname, normal, pts, (u0, v0, du, dv) in build_faces(cube):
                    if Mc is not None:
                        pts = pts @ Mc[:3, :3].T + Mc[:3, 3]
                        normal = Mc[:3, :3] @ normal
                        n = np.linalg.norm(normal)
                        if n > 1e-12:
                            normal = normal / n
                    uu = np.array([u0, u0 + du, u0, u0 + du]) / 16.0 * self.atlas_w
                    vv = np.array([v0, v0, v0 + dv, v0 + dv]) / 16.0 * self.atlas_h
                    self.faces.append((bname, pts, normal, np.stack([uu, vv], axis=1)))

    def bone_matrices(self, t):
        mats = {}

        def get(name):
            if name in mats:
                return mats[name]
            b = self.bones[name]
            parent = b.get('parent')
            local = np.eye(4)
            if name in self.anim.bones or b.get('cubes'):
                piv = b.get('pivot', [0, 0, 0])
                rot = self.anim.sample(name, 'rotation', t, [0, 0, 0])
                pos = self.anim.sample(name, 'position', t, [0, 0, 0])
                scl = self.anim.sample(name, 'scale', t, [1, 1, 1])
                local = local_matrix(piv, rot=rot, pos=pos, scale=scl)
            mats[name] = get(parent) @ local if parent else local
            return mats[name]

        for name in self.bone_order:
            get(name)
        return mats


def normalize(v):
    v = np.asarray(v, dtype=np.float64)
    return v / np.linalg.norm(v)


class Renderer:
    def __init__(self, model, size=480, ss=2, fov=30.0, eye_dir=(-1.0, 0.42, -1.0),
                 target=(0.0, 9.8, 0.0), dist=63.0,
                 bg=(24, 28, 35), light=(-0.45, 0.78, -0.50)):
        self.model = model
        self.out_w = self.out_h = size
        self.ss = ss
        self.W = self.H = size * ss
        self.fov = math.radians(fov)
        self.target = np.array(target, dtype=np.float64)
        self.eye = self.target + normalize(eye_dir) * dist
        self.forward = normalize(self.target - self.eye)
        self.right = normalize(np.cross(self.forward, np.array([0.0, 1.0, 0.0])))
        self.up = np.cross(self.right, self.forward)
        self.focal = 1.0 / math.tan(self.fov / 2.0)
        self.bg = np.array(bg, dtype=np.float64)
        self.light = normalize(light)
        self.light2 = normalize((0.6, 0.25, -0.4))
        self.atlas = model.atlas.astype(np.float32)

    def project(self, P):
        d = P - self.eye
        xc = d @ self.right
        yc = d @ self.up
        zc = d @ self.forward
        zc_safe = np.maximum(zc, 1e-4)
        ndx = self.focal * xc / zc_safe
        ndy = self.focal * yc / zc_safe
        sx = (ndx * 0.5 + 0.5) * self.W
        sy = (0.5 - ndy * 0.5) * self.H
        return sx, sy, zc

    def render(self, t):
        W, H = self.W, self.H
        color = np.empty((H, W, 3), dtype=np.float32)
        color[:] = self.bg
        zbuf = np.full((H, W), 1e9, dtype=np.float32)
        mats = self.model.bone_matrices(t)
        atlas = self.model.atlas
        eye = self.eye
        light, light2 = self.light, self.light2

        for bname, pts, normal, uvs in self.model.faces:
            M = mats[bname]
            wp = pts @ M[:3, :3].T + M[:3, 3]
            nw = M[:3, :3] @ normal
            ln = np.linalg.norm(nw)
            if ln < 1e-12:
                continue
            nw = nw / ln
            centroid = wp.mean(axis=0)
            if np.dot(nw, eye - centroid) <= 0:
                continue
            sx, sy, sz = self.project(wp)
            if np.all(sz <= 0.01):
                continue
            shade = 0.52 + 0.56 * max(0.0, float(np.dot(nw, light))) + 0.14 * max(0.0, float(np.dot(nw, light2)))
            shade = min(shade, 1.12)
            for tri in ((0, 1, 2), (1, 3, 2)):
                ax, ay, az = sx[tri[0]], sy[tri[0]], sz[tri[0]]
                bx, by, bz = sx[tri[1]], sy[tri[1]], sz[tri[1]]
                cx, cy, cz = sx[tri[2]], sy[tri[2]], sz[tri[2]]
                if az <= 0.01 or bz <= 0.01 or cz <= 0.01:
                    continue
                area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
                if abs(area) < 1e-9:
                    continue
                x0 = max(int(math.floor(min(ax, bx, cx))), 0)
                x1 = min(int(math.ceil(max(ax, bx, cx))), W - 1)
                y0 = max(int(math.floor(min(ay, by, cy))), 0)
                y1 = min(int(math.ceil(max(ay, by, cy))), H - 1)
                if x1 < x0 or y1 < y0:
                    continue
                px = np.arange(x0, x1 + 1, dtype=np.float32) + 0.5
                py = np.arange(y0, y1 + 1, dtype=np.float32) + 0.5
                gx, gy = np.meshgrid(px, py)
                w0 = ((bx - gx) * (cy - gy) - (by - gy) * (cx - gx)) / area
                w1 = ((cx - gx) * (ay - gy) - (cy - gy) * (ax - gx)) / area
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
                if not inside.any():
                    continue
                iza, izb, izc = 1.0 / az, 1.0 / bz, 1.0 / cz
                iz = w0 * iza + w1 * izb + w2 * izc
                z = 1.0 / np.maximum(iz, 1e-9)
                zb = zbuf[y0:y1 + 1, x0:x1 + 1]
                mask = inside & (z < zb)
                if not mask.any():
                    continue
                uva, uvb, uvc = uvs[tri[0]], uvs[tri[1]], uvs[tri[2]]
                u = (w0 * iza * uva[0] + w1 * izb * uvb[0] + w2 * izc * uvc[0]) / iz
                v = (w0 * iza * uva[1] + w1 * izb * uvb[1] + w2 * izc * uvc[1]) / iz
                ui = np.clip(u.astype(np.int32), 0, self.model.atlas_w - 1)
                vi = np.clip(v.astype(np.int32), 0, self.model.atlas_h - 1)
                tex = atlas[vi, ui]
                mask &= tex[..., 3] >= 128
                if not mask.any():
                    continue
                rgb = tex[..., :3].astype(np.float32) * shade
                zb[mask] = z[mask]
                color[y0:y1 + 1, x0:x1 + 1][mask] = rgb[mask]

        img = np.clip(color, 0, 255).astype(np.uint8)
        im = Image.fromarray(img, 'RGB')
        if self.ss != 1:
            im = im.resize((self.out_w, self.out_h), Image.LANCZOS)
        return im


def export_gif(model, out_path, size=480, frames=30, colors=192, length=2.0):
    r = Renderer(model, size=size, ss=2, eye_dir=(1.0, 0.42, -1.0),
                 target=(-0.3009, 9.5, -0.6011), dist=54.5)
    imgs = []
    t0 = time.time()
    for i in range(frames):
        imgs.append(r.render(length * i / frames))
    print('rendered %d frames in %.1fs' % (frames, time.time() - t0))
    cols = 4
    mosaic = Image.new('RGB', (size * cols, size))
    for k in range(cols):
        mosaic.paste(imgs[(k * frames) // cols], (k * size, 0))
    pal = mosaic.quantize(colors=colors, method=Image.MEDIANCUT)
    pframes = [im.quantize(palette=pal, dither=Image.NONE) for im in imgs]
    duration = int(round(length * 100 / frames)) * 10
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    pframes[0].save(out_path, save_all=True, append_images=pframes[1:],
                    duration=duration, loop=0, optimize=True)
    print('saved', out_path, '%.1f KB' % (os.path.getsize(out_path) / 1024),
          '%dx%d, %d frames, %dms/frame' % (size, size, frames, duration))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'gif'
    geo = os.path.join(RES, 'geo', 'enhancement_furnace.geo.json')
    anim = os.path.join(RES, 'animations', 'enhancement_furnace.animation.json')
    atlas = os.path.join(RES, 'textures', 'block', 'steampunk_atlas.png')
    t0 = time.time()
    model = Model(geo, anim, 'animation.enhancement_furnace.enhancing', atlas)
    print('loaded', len(model.faces), 'faces in %.1fs' % (time.time() - t0))
    if mode == 'gif':
        export_gif(model, os.path.join(ROOT, 'generated-images', '强化炉_工作动画.gif'))
    elif mode == 'still':
        t = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
        r = Renderer(model, size=480, ss=2, eye_dir=(1.0, 0.42, -1.0),
                     target=(-0.3009, 9.5, -0.6011), dist=54.5)
        out = os.path.join(ROOT, 'generated-images', 'furnace_still_t%.2f.png' % t)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        r.render(t).save(out)
        print('saved', out)


if __name__ == '__main__':
    main()

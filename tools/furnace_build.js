'use strict';
/**
 * DNF 强化炉（enhancement_furnace）模型与贴图生成器
 *
 * 产物：
 *  - src/main/resources/.../textures/block/enhancement_furnace_*.png  （9 张 256x256 贴图，Pixlli 256x 素材拼合）
 *  - src/main/resources/.../models/block/enhancement_furnace.json     （方块模型，熄灭状态）
 *  - src/main/resources/.../models/block/enhancement_furnace_on.json  （继承 off 模型，仅替换炉口贴图）
 *  - DNF强化机.json       （项目根目录，游戏格式模型，供 Blockbench 打开查看）
 *  - DNF强化机.bbmodel    （项目根目录，Blockbench 工程文件，内嵌贴图）
 *  - generated-images/enhancement_furnace_preview.png （等距预览图）
 *
 * 运行：node tools/furnace_build.js
 */
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');
const crypto = require('crypto');

const ROOT = path.resolve(__dirname, '..');
const TEXDIR = path.join(ROOT, 'src/main/resources/assets/dnfenhance/textures/block');
const ITEMTEXDIR = path.join(ROOT, 'src/main/resources/assets/dnfenhance/textures/item');
const MODELDIR = path.join(ROOT, 'src/main/resources/assets/dnfenhance/models/block');
const ITEMMODELDIR = path.join(ROOT, 'src/main/resources/assets/dnfenhance/models/item');
const PREVIEWDIR = path.join(ROOT, 'generated-images');

/* ---------------- PNG 编码（RGBA 8bit，filter 0） ---------------- */
const CRC_TABLE = (() => {
  const t = new Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    t[n] = c >>> 0;
  }
  return t;
})();
function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}
function pngChunk(type, data) {
  const b = Buffer.alloc(8 + data.length + 4);
  b.writeUInt32BE(data.length, 0);
  b.write(type, 4, 'ascii');
  data.copy(b, 8);
  b.writeUInt32BE(crc32(Buffer.concat([Buffer.from(type, 'ascii'), data])), 8 + data.length);
  return b;
}
function encodePNG(w, h, data) {
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0);
  ihdr.writeUInt32BE(h, 4);
  ihdr[8] = 8; ihdr[9] = 6; ihdr[12] = 0;
  const raw = Buffer.alloc((w * 4 + 1) * h);
  for (let y = 0; y < h; y++) {
    raw[y * (w * 4 + 1)] = 0;
    data.copy(raw, y * (w * 4 + 1) + 1, y * w * 4, (y + 1) * w * 4);
  }
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    pngChunk('IHDR', ihdr),
    pngChunk('IDAT', zlib.deflateSync(raw, { level: 9 })),
    pngChunk('IEND', Buffer.alloc(0)),
  ]);
}
function writePNG(file, w, h, data) {
  fs.writeFileSync(file, encodePNG(w, h, data));
}

/* ---------------- 256x256 画布（16 纹素 × 16px/纹素） ---------------- */
const TEX_PX = 256;   // 贴图分辨率（Pixlli 256x）
const T = 16;         // 每纹素像素数
const pxOf = (t) => t * T;
function canvas() { return { size: TEX_PX, data: Buffer.alloc(TEX_PX * TEX_PX * 4) }; }
function setPx(c, x, y, rgb) {
  if (x < 0 || y < 0 || x >= c.size || y >= c.size) return;
  const i = (y * c.size + x) * 4;
  c.data[i] = rgb[0]; c.data[i + 1] = rgb[1]; c.data[i + 2] = rgb[2];
  c.data[i + 3] = rgb.length > 3 ? rgb[3] : 255;
}
function fillRect(c, x0, y0, x1, y1, rgb) {  // 像素坐标（闭区间）
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) setPx(c, x, y, rgb);
}
function fillT(c, tx0, ty0, tx1, ty1, rgb) { // 纹素坐标（闭区间）
  fillRect(c, pxOf(tx0), pxOf(ty0), pxOf(tx1 + 1) - 1, pxOf(ty1 + 1) - 1, rgb);
}
function rivetT(c, tx, ty, rgb) {            // 半纹素铆钉（居中 8px）
  fillRect(c, pxOf(tx) + 4, pxOf(ty) + 4, pxOf(tx) + 11, pxOf(ty) + 11, rgb);
}
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function patches(c, rng, x0, y0, x1, y1, colors, tries) {  // 斑块噪声（小矩形色块）
  for (let i = 0; i < tries; i++) {
    const w = 8 + Math.floor(rng() * 24);
    const h = 8 + Math.floor(rng() * 24);
    const x = x0 + Math.floor(rng() * Math.max(1, x1 - x0 + 1 - w));
    const y = y0 + Math.floor(rng() * Math.max(1, y1 - y0 + 1 - h));
    fillRect(c, x, y, Math.min(x + w - 1, x1), Math.min(y + h - 1, y1), colors[Math.floor(rng() * colors.length)]);
  }
}
function drawLine(c, x1, y1, x2, y2, w, rgb) {  // 方形笔刷粗线
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1)) + 1;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const x = Math.round(x1 + (x2 - x1) * t);
    const y = Math.round(y1 + (y2 - y1) * t);
    fillRect(c, x - w, y - w, x + w, y + w, rgb);
  }
}
/* ---------------- 贴图素材（Pixlli 256x 优先，原版 16x 兜底） ---------------- */
const PIX_DIR = path.join(__dirname, 'pixlli_textures');
const VAN_FALLBACK = path.join(__dirname, 'vanilla_textures');
const TEX_CACHE = {};
const DARK = [56, 56, 56];     // Pixlli 高炉深灰
const DARKER = [40, 40, 40];
const DARKEST = [24, 24, 24];
const MID_D = [104, 104, 104];
const FIRE_Y = [255, 250, 170];

// 解码 PNG（1/2/4/8/16 位深，调色板/灰度/RGB/RGBA + 全部滤波类型）
function decodeVanPNG(file) {
  const buf = fs.readFileSync(file);
  let pos = 8;
  let w = 0, h = 0, bitDepth = 0, colorType = 0;
  const idat = [];
  let palette = null, trns = null;
  while (pos < buf.length) {
    const len = buf.readUInt32BE(pos);
    const type = buf.toString('ascii', pos + 4, pos + 8);
    const data = buf.slice(pos + 8, pos + 8 + len);
    if (type === 'IHDR') {
      w = data.readUInt32BE(0); h = data.readUInt32BE(4);
      bitDepth = data[8]; colorType = data[9];
    } else if (type === 'PLTE') palette = data;
    else if (type === 'tRNS') trns = data;
    else if (type === 'IDAT') idat.push(data);
    pos += 12 + len;
    if (type === 'IEND') break;
  }
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const channels = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[colorType];
  const bytesPerSample = bitDepth === 16 ? 2 : 1;
  const bpp = channels * bytesPerSample;                      // 滤波步长（字节/像素）
  const pixelsPerByte = bitDepth < 8 ? 8 / bitDepth : 1;
  const stride = bitDepth < 8 ? Math.ceil(w * channels / pixelsPerByte) : w * bpp;  // 16-bit 时每像素 8 字节
  const unpack = (line, x) => {                               // 仅用于 <8 位深
    const byte = line[Math.floor(x / pixelsPerByte)];
    const shift = bitDepth * (pixelsPerByte - 1 - (x % pixelsPerByte));
    return (byte >> shift) & ((1 << bitDepth) - 1);
  };
  const out = Buffer.alloc(w * h * 4);
  const prev = Buffer.alloc(stride);
  for (let y = 0; y < h; y++) {
    const filter = raw[y * (stride + 1)];
    const line = raw.slice(y * (stride + 1) + 1, (y + 1) * (stride + 1));
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? line[x - bpp] : 0;
      const b = prev[x];
      const c2 = x >= bpp ? prev[x - bpp] : 0;
      let v = line[x];
      if (filter === 1) v = (v + a) & 0xff;
      else if (filter === 2) v = (v + b) & 0xff;
      else if (filter === 3) v = (v + ((a + b) >> 1)) & 0xff;
      else if (filter === 4) {
        const p = a + b - c2, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c2);
        v = (v + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c2)) & 0xff;
      }
      line[x] = v;
    }
    prev.set(line);
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      if (colorType === 3) {
        const idx = unpack(line, x);
        out[i] = palette[idx * 3]; out[i + 1] = palette[idx * 3 + 1]; out[i + 2] = palette[idx * 3 + 2];
        out[i + 3] = trns && idx < trns.length ? trns[idx] : 255;
      } else if (colorType === 6 || colorType === 2 || colorType === 4) {
        const o = x * bpp;
        const rd = (k) => bytesPerSample === 2 ? line[o + k * 2] : line[o + k];
        out[i] = rd(0);
        out[i + 1] = colorType === 4 ? rd(0) : rd(1);
        out[i + 2] = colorType === 4 ? rd(0) : rd(2);
        out[i + 3] = colorType === 6 ? rd(3) : (colorType === 4 ? rd(1) : 255);
      } else {  // colorType 0 灰度
        const g = bitDepth === 16 ? line[x * 2] : (bitDepth === 8 ? line[x] : Math.round(unpack(line, x) * 255 / ((1 << bitDepth) - 1)));
        out[i] = out[i + 1] = out[i + 2] = g; out[i + 3] = 255;
      }
    }
  }
  return { w, h, data: out };
}
function van(name) {
  if (!TEX_CACHE[name]) {
    const p = path.join(PIX_DIR, name + '.png');
    TEX_CACHE[name] = decodeVanPNG(fs.existsSync(p) ? p : path.join(VAN_FALLBACK, name + '.png'));
  }
  return TEX_CACHE[name];
}
function vanPx(name, x, y) {
  const t = van(name);
  const i = (y * t.w + x) * 4;
  return [t.data[i], t.data[i + 1], t.data[i + 2], t.data[i + 3]];
}
function blitPx(c, name, sx, sy, w, h, dx, dy) {  // 从素材图按像素裁一块贴到画布
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) setPx(c, dx + x, dy + y, vanPx(name, sx + x, sy + y));
}
function blitT(c, name, scx, scy, tw, th, dxT, dyT) { // 按纹素坐标裁贴（源 1 纹素 = 16px）
  blitPx(c, name, scx * T, scy * T, tw * T, th * T, pxOf(dxT), pxOf(dyT));
}

function texBody() {  // 机身：Pixlli 高炉侧面（深色砖墙 + 亮带）
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  blitPx(c, 'blast_furnace_side', 0, 0, TEX_PX, TEX_PX, 0, 0);
  return c;
}
function texBodyBack() {  // 背面：同机身 + 散热窗 + 红石警示条
  const c = texBody();
  fillT(c, 2, 2, 9, 6, DARKER);                                // 散热窗（纹素 2..9 x 2..6）
  fillRect(c, pxOf(3), pxOf(3), pxOf(9) - 1, pxOf(3) + 7, MID_D);  // 百叶亮条 1（8px 高）
  fillRect(c, pxOf(3), pxOf(5), pxOf(9) - 1, pxOf(5) + 7, MID_D);  // 百叶亮条 2
  blitPx(c, 'redstone_block', 32, 128, 160, 16, pxOf(1), pxOf(8)); // 红色警示条（纹素行 8）
  fillRect(c, pxOf(4), pxOf(8), pxOf(5) - 1, pxOf(9) - 1, DARKEST); // 警示条暗段
  fillRect(c, pxOf(8), pxOf(8), pxOf(9) - 1, pxOf(9) - 1, DARKEST);
  return c;
}
function texBase() {  // 底座：Pixlli 铁砧顶面（深色金属）
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  blitPx(c, 'anvil_top', 0, 0, TEX_PX, TEX_PX, 0, 0);
  return c;
}
function texFrame() {  // 炉框：平滑石亮钢梁 + Pixlli 熔炉腔内壁
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  blitPx(c, 'furnace_front', 80, 176, 96, 80, pxOf(10), 0);        // 内壁上半（纹素列 10..15, 行 0..4）
  blitPx(c, 'furnace_front', 80, 176, 96, 80, pxOf(10), pxOf(5));  // 内壁下半（行 5..9）
  blitPx(c, 'smooth_stone', 0, 0, 160, 32, 0, 0);                  // 横梁正面（行 0..1）
  blitPx(c, 'smooth_stone', 0, 32, 160, 48, 0, pxOf(2));           // 金属带（行 2..4）
  blitPx(c, 'smooth_stone', 0, 64, 32, 96, 0, pxOf(4));            // 立柱正面（列 0..1, 行 4..9）
  rivetT(c, 1, 1, DARKER); rivetT(c, 8, 1, DARKER);                // 铆钉
  rivetT(c, 1, 7, DARKER);
  return c;
}
function texHazard() {  // 底梁：平滑石条 + 两颗铆钉（贴图键名沿用 hazard）
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  blitPx(c, 'smooth_stone', 0, 16, 160, 16, 0, 0);
  rivetT(c, 1, 0, DARKER); rivetT(c, 8, 0, DARKER);
  return c;
}
function texMouth(on) {  // 炉口：直接裁 Pixlli 熔炉贴图（熄灭=腔体，点燃=火焰）
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  if (!on) blitPx(c, 'furnace_front', 80, 160, 96, 96, pxOf(5), pxOf(5));
  else blitPx(c, 'furnace_front_on', 80, 160, 96, 96, pxOf(5), pxOf(5));
  fillRect(c, pxOf(1), pxOf(1), pxOf(3) - 1, pxOf(2) - 1, on ? FIRE_Y : [120, 40, 30]);  // 状态灯（uv [1,1,3,2]）
  return c;
}
function texGrille() {  // 顶格栅：Pixlli 高炉顶面 + 深灰沟槽
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  blitPx(c, 'blast_furnace_top', 0, 0, 160, 160, 0, 0);
  for (const ty of [1, 3, 5, 7, 9]) fillRect(c, 0, pxOf(ty), pxOf(10) - 1, pxOf(ty) + 7, DARKEST);
  blitPx(c, 'blast_furnace_top', 0, 240, 160, 16, 0, pxOf(15));
  return c;
}
function texChimney() {  // 排烟管：炼药锅铁管 + 高炉顶面管盖
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  blitPx(c, 'cauldron_side', 0, 0, 64, 32, 0, 0);              // 管身（纹素 0..3 x 0..1）
  blitPx(c, 'cauldron_side', 0, 64, 96, 16, 0, pxOf(6));       // 盖侧面（行 6）
  blitPx(c, 'blast_furnace_top', 0, 0, 96, 96, 0, pxOf(8));    // 盖顶（行 8..13）
  fillT(c, 1, 9, 4, 12, DARKER);                               // 排烟口
  fillT(c, 2, 10, 3, 11, DARKEST);
  return c;
}
function texFull(name) {  // 整张贴素材（自动按源尺寸最近邻缩放到画布大小）
  const c = canvas();
  const t = van(name);
  const k = TEX_PX / t.w;
  for (let y = 0; y < TEX_PX; y++) {
    for (let x = 0; x < TEX_PX; x++) {
      setPx(c, x, y, vanPx(name, Math.min(t.w - 1, Math.floor(x / k)), Math.min(t.h - 1, Math.floor(y / k))));
    }
  }
  return c;
}
// 炉岩碳物品贴图：参考图（熔岩炭矿像素图标.png）盒平均降采样到 512x + 径向渐隐去方形背景
function texNetheriteIngot() {  // 矿物锭材质：原版下界合金块纹理 + 散布金色像素
  const c = texFull('netherite_block');
  const rng = mulberry32(70210);
  for (let i = 0; i < 12; i++) {
    const tx = Math.floor(rng() * 16), ty = Math.floor(rng() * 16);
    const col = rng() < 0.4 ? [255, 236, 160] : [246, 208, 61];
    fillRect(c, tx * 16, ty * 16, tx * 16 + 15, ty * 16 + 15, col);
  }
  return c;
}

// 晶体棱面贴图：纵向棱面渐变（上亮下暗）+ 左右棱边
function texCrystal(pal) {
  const c = canvas();
  for (let ty = 0; ty < 16; ty++) {
    const t = ty / 15;
    const col = t < 0.15 ? pal.glow : t < 0.45 ? pal.light : t < 0.75 ? pal.mid : pal.dark;
    fillRect(c, 0, pxOf(ty), TEX_PX - 1, pxOf(ty + 1) - 1, col);
  }
  fillRect(c, 0, 0, 15, TEX_PX - 1, pal.light);                   // 左棱高光
  fillRect(c, TEX_PX - 16, 0, TEX_PX - 1, TEX_PX - 1, pal.dark);  // 右棱阴影
  return c;
}
const CRYSTAL_RED = { glow: [255, 150, 130], light: [215, 85, 80], mid: [160, 38, 45], dark: [100, 20, 28] };
const CRYSTAL_GOLD = { glow: [255, 255, 220], light: [255, 235, 160], mid: [245, 170, 60], dark: [190, 100, 30] };

function buildCarbonSprite() {
  const src = decodeVanPNG(path.join(ROOT, '熔岩炭矿像素图标.png'));
  const S = 512;
  const out = Buffer.alloc(S * S * 4);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      let r = 0, g = 0, b = 0, n = 0;
      const x0 = Math.floor(x * src.w / S), x1 = Math.max(x0 + 1, Math.floor((x + 1) * src.w / S));
      const y0 = Math.floor(y * src.h / S), y1 = Math.max(y0 + 1, Math.floor((y + 1) * src.h / S));
      for (let yy = y0; yy < y1; yy++) {
        for (let xx = x0; xx < x1; xx++) {
          const i = (yy * src.w + xx) * 4;
          r += src.data[i]; g += src.data[i + 1]; b += src.data[i + 2]; n++;
        }
      }
      r /= n; g /= n; b /= n;
      const dx = (x + 0.5) / S - 0.5, dy = (y + 0.5) / S - 0.5;
      const rr = Math.sqrt(dx * dx + dy * dy) / 0.5;
      const a = rr < 0.55 ? 255 : Math.max(0, Math.round(255 * (1 - (rr - 0.55) / 0.3)));
      const o = (y * S + x) * 4;
      out[o] = Math.round(r); out[o + 1] = Math.round(g); out[o + 2] = Math.round(b); out[o + 3] = Math.min(255, a);
    }
  }
  return { size: S, data: out };
}

// 绿宝石棱面贴图：纯色平涂棱面（棱面感靠几何+明暗对比，不做渐变）
function texFacetTop() {  // 顶面：亮绿平涂 + 金斑（金锭）+ 白闪斜纹（钻石）+ 焰点（烈焰粉）
  const c = canvas(), rng = mulberry32(913377);
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, [110, 226, 130]);
  patches(c, rng, 0, 0, 255, 255, [[130, 238, 148], [92, 204, 116]], 10);
  for (let i = 0; i < 5; i++) {  // 金斑（金锭）
    const x = 24 + Math.floor(rng() * 190), y = 24 + Math.floor(rng() * 190);
    fillRect(c, x, y, x + 15, y + 15, [246, 208, 61]);
  }
  drawLine(c, 48, 190, 200, 56, 5, [235, 255, 245]);  // 白闪斜纹（钻石）
  fillRect(c, 40, 180, 60, 200, [230, 90, 30]);       // 焰点（烈焰粉）
  fillRect(c, 210, 90, 228, 106, [230, 90, 30]);
  return c;
}
function texFacetLight() {  // 亮侧棱：平涂亮绿 + 微差噪声
  const c = canvas(), rng = mulberry32(112233);
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, [64, 200, 110]);
  patches(c, rng, 0, 0, 255, 255, [[82, 216, 126], [50, 178, 96]], 12);
  return c;
}
function texFacetDark() {  // 暗侧棱：平涂深绿 + 微差噪声
  const c = canvas(), rng = mulberry32(445566);
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, [26, 130, 70]);
  patches(c, rng, 0, 0, 255, 255, [[20, 106, 56], [34, 154, 88]], 12);
  return c;
}
function texCarbonBricks() {  // 红砖底 + 两块描金砖（对齐 Pixlli 砖缝：横缝 y=48/112/176/240，竖缝随排交错）
  const c = texFull('bricks');
  const goldBrick = (x0, y0, x1, y1) => {
    const inset = 3;
    const rows = Math.floor((y1 - inset - (y0 + inset)) / 3);
    for (let ry = 0; ry < rows; ry++) {
      const yy = y0 + inset + ry * 3;
      const col = ry === 0 ? [255, 222, 130] : ry === rows - 1 ? [186, 128, 44] : [236, 174, 66];
      fillRect(c, x0 + inset, yy, x1 - inset, Math.min(yy + 2, y1 - inset - 1), col);
    }
    setPx(c, x0 + 28, y0 + 20, [255, 246, 200]);
    setPx(c, x1 - 32, y1 - 26, [255, 240, 180]);
    setPx(c, x0 + 60, y0 + 34, [255, 236, 170]);
  };
  goldBrick(64, 0, 176, 48);      // 第一排中砖
  goldBrick(192, 128, 256, 176);  // 第三排右砖
  return c;
}
function texGlass() {  // 玻璃贴图：Pixlli 玻璃（当前未被模型引用，保留备用）
  return texFull('glass');
}
function texTrim() {  // 分解机沿口/梁：平滑石整面
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  blitPx(c, 'smooth_stone', 0, 0, TEX_PX, TEX_PX, 0, 0);
  return c;
}
function texSlot(on) {  // 分解槽：红石灯（熄灭暗红 / 点亮炽红）
  const c = canvas();
  fillRect(c, 0, 0, TEX_PX - 1, TEX_PX - 1, DARK);
  blitPx(c, on ? 'redstone_lamp_on' : 'redstone_lamp', 0, 0, 96, 48, pxOf(5), pxOf(5));
  return c;
}

/* ---------------- 方块结构（0~16，整数格，避免 z-fighting） ---------------- */
const CUBES = [
  { name: '底座', from: [1, 0, 1], to: [15, 2, 15], faces: {
    up:    { t: 'base', uv: [0, 0, 14, 14] },
    down:  { t: 'base', uv: [0, 0, 14, 14] },
    north: { t: 'base', uv: [0, 14, 14, 16] },
    south: { t: 'base', uv: [0, 14, 14, 16] },
    east:  { t: 'base', uv: [0, 14, 14, 16] },
    west:  { t: 'base', uv: [0, 14, 14, 16] },
  } },
  { name: '机身', from: [2, 2, 2], to: [14, 12, 14], faces: {
    north: { t: 'body', uv: [0, 0, 12, 10] },
    south: { t: 'body_back', uv: [0, 0, 12, 10] },
    east:  { t: 'body', uv: [0, 0, 12, 10] },
    west:  { t: 'body', uv: [0, 0, 12, 10] },
    up:    { t: 'body', uv: [0, 4, 12, 16] },
    down:  { t: 'body', uv: [0, 4, 12, 16] },
  } },
  { name: '炉框·顶梁', from: [3, 10, 0], to: [13, 12, 2], faces: {
    north: { t: 'frame', uv: [0, 0, 10, 2] },
    south: { t: 'frame', uv: [0, 0, 10, 2] },
    east:  { t: 'frame', uv: [2, 2, 4, 4] },
    west:  { t: 'frame', uv: [2, 2, 4, 4] },
    up:    { t: 'frame', uv: [0, 2, 10, 4] },
    down:  { t: 'frame', uv: [10, 0, 16, 2] },
  } },
  { name: '炉框·左柱', from: [3, 4, 0], to: [5, 10, 2], faces: {
    north: { t: 'frame', uv: [0, 4, 2, 10] },
    south: { t: 'frame', uv: [0, 4, 2, 10] },
    east:  { t: 'frame', uv: [10, 4, 12, 10] },
    west:  { t: 'frame', uv: [0, 4, 2, 10] },
    up:    { t: 'frame', uv: [2, 2, 4, 4] },
    down:  { t: 'frame', uv: [2, 2, 4, 4] },
  } },
  { name: '炉框·右柱', from: [11, 4, 0], to: [13, 10, 2], faces: {
    north: { t: 'frame', uv: [0, 4, 2, 10] },
    south: { t: 'frame', uv: [0, 4, 2, 10] },
    east:  { t: 'frame', uv: [0, 4, 2, 10] },
    west:  { t: 'frame', uv: [10, 4, 12, 10] },
    up:    { t: 'frame', uv: [2, 2, 4, 4] },
    down:  { t: 'frame', uv: [2, 2, 4, 4] },
  } },
  { name: '炉框·底梁', from: [3, 3, 0], to: [13, 4, 2], faces: {
    north: { t: 'hazard', uv: [0, 0, 10, 1] },
    south: { t: 'hazard', uv: [0, 0, 10, 1] },
    east:  { t: 'frame', uv: [10, 0, 12, 1] },
    west:  { t: 'frame', uv: [10, 0, 12, 1] },
    up:    { t: 'frame', uv: [10, 0, 16, 2] },
    down:  { t: 'frame', uv: [10, 0, 16, 2] },
  } },
  { name: '炉口', from: [5, 4, 1], to: [11, 10, 2], faces: {
    north: { t: 'mouth', uv: [5, 5, 11, 11] },
    south: { t: 'frame', uv: [10, 0, 14, 2] },
    east:  { t: 'frame', uv: [10, 0, 12, 6] },
    west:  { t: 'frame', uv: [10, 0, 12, 6] },
    up:    { t: 'frame', uv: [10, 0, 14, 2] },
    down:  { t: 'frame', uv: [10, 0, 14, 2] },
  } },
  { name: '顶部格栅', from: [3, 12, 3], to: [13, 13, 13], faces: {
    up:    { t: 'grille', uv: [0, 0, 10, 10] },
    down:  { t: 'frame', uv: [10, 0, 16, 2] },
    north: { t: 'grille', uv: [0, 15, 10, 16] },
    south: { t: 'grille', uv: [0, 15, 10, 16] },
    east:  { t: 'grille', uv: [0, 15, 10, 16] },
    west:  { t: 'grille', uv: [0, 15, 10, 16] },
  } },
  { name: '排烟管', from: [6, 13, 6], to: [10, 15, 10], faces: {
    north: { t: 'chimney', uv: [0, 0, 4, 2] },
    south: { t: 'chimney', uv: [0, 0, 4, 2] },
    east:  { t: 'chimney', uv: [0, 0, 4, 2] },
    west:  { t: 'chimney', uv: [0, 0, 4, 2] },
    up:    { t: 'chimney', uv: [0, 0, 4, 4] },
    down:  { t: 'chimney', uv: [0, 0, 4, 4] },
  } },
  { name: '排烟管盖', from: [5, 15, 5], to: [11, 16, 11], faces: {
    up:    { t: 'chimney', uv: [0, 8, 6, 14] },
    north: { t: 'chimney', uv: [0, 6, 6, 7] },
    south: { t: 'chimney', uv: [0, 6, 6, 7] },
    east:  { t: 'chimney', uv: [0, 6, 6, 7] },
    west:  { t: 'chimney', uv: [0, 6, 6, 7] },
    down:  { t: 'chimney', uv: [0, 0, 4, 4] },
  } },
  { name: '状态指示灯', from: [7, 12, 0], to: [9, 13, 3], faces: {
    north: { t: 'mouth', uv: [1, 1, 3, 2] },
    south: { t: 'frame', uv: [8, 2, 10, 3] },
    east:  { t: 'frame', uv: [0, 2, 3, 3] },
    west:  { t: 'frame', uv: [3, 2, 6, 3] },
    up:    { t: 'frame', uv: [6, 2, 8, 5] },
    down:  { t: 'frame', uv: [6, 2, 8, 5] },
  } },
];

/* 分解机：同家族机身，顶部进料口 + 正面破碎槽（红石灯）+ 侧端口 */
const DECOMPOSER_CUBES = [
  { name: '底座', from: [1, 0, 1], to: [15, 2, 15], faces: {
    up:    { t: 'base', uv: [0, 0, 14, 14] },
    down:  { t: 'base', uv: [0, 0, 14, 14] },
    north: { t: 'base', uv: [0, 14, 14, 16] },
    south: { t: 'base', uv: [0, 14, 14, 16] },
    east:  { t: 'base', uv: [0, 14, 14, 16] },
    west:  { t: 'base', uv: [0, 14, 14, 16] },
  } },
  { name: '机身', from: [2, 2, 2], to: [14, 12, 14], faces: {
    north: { t: 'body', uv: [0, 0, 12, 10] },
    south: { t: 'body_back', uv: [0, 0, 12, 10] },
    east:  { t: 'body', uv: [0, 0, 12, 10] },
    west:  { t: 'body', uv: [0, 0, 12, 10] },
    up:    { t: 'body', uv: [0, 4, 12, 16] },
    down:  { t: 'body', uv: [0, 4, 12, 16] },
  } },
  { name: '沿口·前', from: [2, 12, 2], to: [14, 14, 4], faces: {
    up:    { t: 'trim', uv: [0, 0, 12, 2] },
    north: { t: 'trim', uv: [0, 4, 12, 6] },
    south: { t: 'trim', uv: [0, 6, 12, 8] },
    east:  { t: 'trim', uv: [0, 0, 2, 2] },
    west:  { t: 'trim', uv: [0, 0, 2, 2] },
  } },
  { name: '沿口·后', from: [2, 12, 12], to: [14, 14, 14], faces: {
    up:    { t: 'trim', uv: [0, 0, 12, 2] },
    south: { t: 'trim', uv: [0, 4, 12, 6] },
    north: { t: 'trim', uv: [0, 6, 12, 8] },
    east:  { t: 'trim', uv: [0, 0, 2, 2] },
    west:  { t: 'trim', uv: [0, 0, 2, 2] },
  } },
  { name: '沿口·左', from: [2, 12, 4], to: [4, 14, 12], faces: {
    up:    { t: 'trim', uv: [0, 0, 2, 8] },
    west:  { t: 'trim', uv: [0, 4, 8, 6] },
    east:  { t: 'trim', uv: [0, 6, 8, 8] },
    north: { t: 'trim', uv: [0, 0, 2, 2] },
    south: { t: 'trim', uv: [0, 0, 2, 2] },
  } },
  { name: '沿口·右', from: [12, 12, 4], to: [14, 14, 12], faces: {
    up:    { t: 'trim', uv: [0, 0, 2, 8] },
    east:  { t: 'trim', uv: [0, 4, 8, 6] },
    west:  { t: 'trim', uv: [0, 6, 8, 8] },
    north: { t: 'trim', uv: [0, 0, 2, 2] },
    south: { t: 'trim', uv: [0, 0, 2, 2] },
  } },
  { name: '进料口', from: [4, 12, 4], to: [12, 13, 12], faces: {
    up:    { t: 'mouth', uv: [4, 4, 12, 12] },   // 内凹黑洞（复用熔炉腔贴图）
  } },
  { name: '破碎口·左柱', from: [3, 4, 0], to: [5, 9, 2], faces: {
    north: { t: 'trim', uv: [0, 2, 2, 7] },
    west:  { t: 'trim', uv: [2, 2, 4, 7] },
    east:  { t: 'frame', uv: [10, 2, 12, 7] },   // 槽内壁（暗）
    up:    { t: 'trim', uv: [4, 2, 6, 4] },
    down:  { t: 'frame', uv: [10, 0, 12, 2] },
  } },
  { name: '破碎口·右柱', from: [11, 4, 0], to: [13, 9, 2], faces: {
    north: { t: 'trim', uv: [0, 2, 2, 7] },
    east:  { t: 'trim', uv: [2, 2, 4, 7] },
    west:  { t: 'frame', uv: [10, 2, 12, 7] },
    up:    { t: 'trim', uv: [4, 2, 6, 4] },
    down:  { t: 'frame', uv: [10, 0, 12, 2] },
  } },
  { name: '破碎口·上梁', from: [5, 8, 0], to: [11, 9, 2], faces: {
    north: { t: 'trim', uv: [0, 0, 6, 1] },
    east:  { t: 'frame', uv: [10, 0, 12, 1] },
    west:  { t: 'frame', uv: [10, 0, 12, 1] },
    up:    { t: 'trim', uv: [0, 0, 6, 2] },
    down:  { t: 'frame', uv: [10, 0, 16, 2] },
  } },
  { name: '破碎口·下梁', from: [5, 4, 0], to: [11, 5, 2], faces: {
    north: { t: 'hazard', uv: [0, 0, 6, 1] },
    east:  { t: 'frame', uv: [10, 0, 12, 1] },
    west:  { t: 'frame', uv: [10, 0, 12, 1] },
    up:    { t: 'frame', uv: [10, 0, 16, 2] },
    down:  { t: 'frame', uv: [10, 0, 16, 2] },
  } },
  { name: '破碎槽', from: [5, 5, 1], to: [11, 8, 2], faces: {
    north: { t: 'slot', uv: [5, 5, 11, 8] },     // 红石灯槽（off/on 两态）
    south: { t: 'frame', uv: [10, 0, 14, 2] },
    east:  { t: 'frame', uv: [10, 0, 12, 3] },
    west:  { t: 'frame', uv: [10, 0, 12, 3] },
    up:    { t: 'frame', uv: [10, 0, 14, 2] },
    down:  { t: 'frame', uv: [10, 0, 14, 2] },
  } },
  { name: '状态灯', from: [7, 9, 0], to: [9, 10, 2], faces: {
    north: { t: 'mouth', uv: [1, 1, 3, 2] },
    south: { t: 'frame', uv: [10, 0, 12, 1] },
    east:  { t: 'frame', uv: [10, 0, 12, 1] },
    west:  { t: 'frame', uv: [10, 0, 12, 1] },
    up:    { t: 'frame', uv: [10, 0, 12, 2] },
  } },
];

/* 炉岩碳：晶体簇（物品）。主晶柱 45° 菱形截面 + 四周三根 22.5° 外倾侧晶柱，均带尖端 */
const CARBON_CUBES = [
  { name: '主晶体', from: [7, 1, 7], to: [9, 8, 9],
    rotation: { angle: 45, axis: 'y', origin: [8, 4.5, 8] },
    faces: {
      north: { t: 'crystal', uv: [0, 0, 2, 7] },
      south: { t: 'crystal', uv: [0, 0, 2, 7] },
      east:  { t: 'crystal', uv: [0, 0, 2, 7] },
      west:  { t: 'crystal', uv: [0, 0, 2, 7] },
      up:    { t: 'crystal', uv: [0, 0, 2, 2] },
    } },
  { name: '主晶体·尖', from: [7.5, 8, 7.5], to: [8.5, 10, 8.5],
    rotation: { angle: 45, axis: 'y', origin: [8, 9, 8] },
    faces: {
      north: { t: 'crystal', uv: [0, 0, 1, 2] },
      south: { t: 'crystal', uv: [0, 0, 1, 2] },
      east:  { t: 'crystal', uv: [0, 0, 1, 2] },
      west:  { t: 'crystal', uv: [0, 0, 1, 2] },
    } },
  { name: '侧晶体·西', from: [5, 1, 7], to: [7, 7, 9],
    rotation: { angle: 22.5, axis: 'z', origin: [7, 2, 8] },
    faces: {
      north: { t: 'crystal', uv: [0, 0, 2, 6] },
      south: { t: 'crystal', uv: [0, 0, 2, 6] },
      east:  { t: 'crystal', uv: [0, 0, 2, 6] },
      west:  { t: 'crystal', uv: [0, 0, 2, 6] },
      up:    { t: 'crystal', uv: [0, 0, 2, 2] },
    } },
  { name: '侧晶体·西·尖', from: [5.5, 7, 7.5], to: [6.5, 8.5, 8.5],
    rotation: { angle: 22.5, axis: 'z', origin: [7, 2, 8] },
    faces: {
      north: { t: 'crystal', uv: [0, 0, 1, 2] },
      south: { t: 'crystal', uv: [0, 0, 1, 2] },
      east:  { t: 'crystal', uv: [0, 0, 1, 2] },
      west:  { t: 'crystal', uv: [0, 0, 1, 2] },
    } },
  { name: '侧晶体·东', from: [9, 1, 7], to: [11, 7, 9],
    rotation: { angle: -22.5, axis: 'z', origin: [9, 2, 8] },
    faces: {
      north: { t: 'crystal', uv: [0, 0, 2, 6] },
      south: { t: 'crystal', uv: [0, 0, 2, 6] },
      east:  { t: 'crystal', uv: [0, 0, 2, 6] },
      west:  { t: 'crystal', uv: [0, 0, 2, 6] },
      up:    { t: 'crystal', uv: [0, 0, 2, 2] },
    } },
  { name: '侧晶体·东·尖', from: [9.5, 7, 7.5], to: [10.5, 8.5, 8.5],
    rotation: { angle: -22.5, axis: 'z', origin: [9, 2, 8] },
    faces: {
      north: { t: 'crystal', uv: [0, 0, 1, 2] },
      south: { t: 'crystal', uv: [0, 0, 1, 2] },
      east:  { t: 'crystal', uv: [0, 0, 1, 2] },
      west:  { t: 'crystal', uv: [0, 0, 1, 2] },
    } },
  { name: '侧晶体·北', from: [7, 1, 4], to: [9, 5, 7],
    rotation: { angle: -22.5, axis: 'x', origin: [8, 2, 7] },
    faces: {
      north: { t: 'crystal', uv: [0, 0, 2, 4] },
      south: { t: 'crystal', uv: [0, 0, 2, 4] },
      east:  { t: 'crystal', uv: [0, 0, 3, 4] },
      west:  { t: 'crystal', uv: [0, 0, 3, 4] },
      up:    { t: 'crystal', uv: [0, 0, 2, 3] },
    } },
  { name: '侧晶体·北·尖', from: [7.5, 5, 4.5], to: [8.5, 6.5, 5.5],
    rotation: { angle: -22.5, axis: 'x', origin: [8, 2, 7] },
    faces: {
      north: { t: 'crystal', uv: [0, 0, 1, 2] },
      south: { t: 'crystal', uv: [0, 0, 1, 2] },
      east:  { t: 'crystal', uv: [0, 0, 1, 2] },
      west:  { t: 'crystal', uv: [0, 0, 1, 2] },
    } },
];

/* 装备保护石：赤晶菱宝石（物品）。七段轴对齐阶梯菱形（宽 2/4/6/8/6/4/2），
   正面为完整平面：平涂分面（亮冠部 -> 暗亭部）+ 侧面连续渐变，棱线列为烈焰粉描边；
   腰部三带正面/背面整片展开贴图，中央平贴缩小的五段阶梯菱形钻石晶核
   （呼应旧版"钻石中核+烈焰粉余烬"），无旋转、无凹凸、无透明像素 */
const GEM_RED = { glow: [248, 92, 88], light: [208, 54, 60], mid: [146, 28, 42], dark: [94, 16, 28], deep: [60, 10, 20] };
const GEM_CYAN = { glow: [204, 255, 246], light: [126, 235, 216], mid: [58, 196, 178], dark: [26, 148, 132], deep: [14, 100, 90] };

function mixCol(a, b, t) {
  const k = Math.max(0, Math.min(1, t));
  return [
    Math.round(a[0] + (b[0] - a[0]) * k),
    Math.round(a[1] + (b[1] - a[1]) * k),
    Math.round(a[2] + (b[2] - a[2]) * k),
  ];
}

// 主贴图纵向渐变行色（关键点线性插值，锚点对齐七段晶带 uv 边界：
// 0/1.14/3.43/5.71/8/10.29/12.57/16），冠部保持明亮，变暗沿下部亭部平缓展开
function gemRowColorFn(pal) {
  const stops = [
    [0, pal.glow], [1.14, pal.glow], [3.43, pal.light],
    [5.71, mixCol(pal.light, pal.mid, 0.15)], [8, mixCol(pal.light, pal.mid, 0.42)],
    [10.29, pal.mid], [12.57, mixCol(pal.mid, pal.dark, 0.75)],
    [14, pal.dark], [15.2, pal.deep], [16, pal.deep],
  ];
  return (v) => {
    for (let i = 0; i < stops.length - 1; i++) {
      const [y0, c0] = stops[i], [y1, c1] = stops[i + 1];
      if (v >= y0 && v <= y1) return mixCol(c0, c1, (v - y0) / (y1 - y0));
    }
    return stops[stops.length - 1][1];
  };
}

// 烈焰粉描边：左右棱线列（tx 0/1 与 14/15）整列橙焰渐变 + 少量高亮余烬斑点。
// baseAtRow(ty) 返回该行底色，用于描边列向内渐融
function paintEmberEdges(c, baseAtRow) {
  for (let ty = 0; ty < 16; ty++) {
    const base = baseAtRow(ty);
    const t = ty / 15;
    const emberHi = mixCol([238, 140, 58], [142, 60, 26], t);   // 受光侧焰边
    const emberLo = mixCol([190, 96, 40], [108, 46, 20], t);    // 背光侧焰边
    for (const [tx, col] of [
      [0, emberHi],
      [1, mixCol(emberHi, base, 0.3)],
      [14, mixCol(emberLo, base, 0.3)],
      [15, emberLo],
    ]) {
      fillRect(c, tx * T, ty * T, tx * T + T - 1, ty * T + T - 1, col);
    }
  }
  // 高亮余烬斑点（只散在外缘整列上，模烈焰粉颗粒感）
  const rng = mulberry32(8123);
  for (let i = 0; i < 6; i++) {
    const ty = Math.floor(rng() * 16);
    const tx = rng() < 0.5 ? 0 : 15;
    fillRect(c, tx * T + 4, ty * T + 4, tx * T + 11, ty * T + 11, [255, 178, 88]);
  }
}

// 中性棱线：左亮右暗（无烈焰粉，用于钻石晶核等小件）
function paintNeutralEdges(c, baseAtRow) {
  for (let ty = 0; ty < 16; ty++) {
    const base = baseAtRow(ty);
    for (const [tx, col] of [
      [0, mixCol(base, [255, 248, 244], 0.4)],
      [1, mixCol(base, [255, 248, 244], 0.18)],
      [14, mixCol(base, [18, 6, 10], 0.18)],
      [15, mixCol(base, [18, 6, 10], 0.4)],
    ]) {
      fillRect(c, tx * T, ty * T, tx * T + T - 1, ty * T + T - 1, col);
    }
  }
}

// 宝石渐变贴图：整张纵向渐变底 + 棱线列（style: 'ember' 烈焰粉描边 | 'neutral' 中性亮暗棱线）
function texGemGradient(pal, opts = {}) {
  const { style = 'ember' } = opts;
  const c = canvas();
  const rowColor = gemRowColorFn(pal);
  for (let ty = 0; ty < 16; ty++) {
    fillRect(c, 0, ty * T, TEX_PX - 1, ty * T + T - 1, rowColor(ty + 0.5));
  }
  if (style === 'ember') paintEmberEdges(c, (ty) => rowColor(ty + 0.5));
  else paintNeutralEdges(c, (ty) => rowColor(ty + 0.5));
  return c;
}

// 钻石晶核嵌层贴图：腰部三带（晶带 2/3/4，世界 y 6..10.5）正/背面整片展开（完整平面）。
// 三带 uv 窗口各取 1/3 高度且均为整幅 u 0..16，世界坐标换算：
// x = 8 + (u-8)*带宽/16，y = 带顶 - (v-v0)/带高*1.5。
// 中央画缩小的五段阶梯菱形晶核（宽 1.25/2.5/3.25/2.5/1.25、高 3.25，中心 (8, 8.25)），
// 阶梯分段与主晶晶带呼应，晶核外为红晶底色，各带棱线列为烈焰粉描边
function texCharmCore(gemPal, corePal) {
  const c = canvas();
  const gemRow = gemRowColorFn(gemPal);
  const vGemOf = (y) => ((13.5 - y) / 10.5) * 16;   // 世界 y -> 主贴图渐变行
  const BAND_V = 16 / 3;
  const BAND_TOP = [10.5, 9, 7.5];                  // 晶带 4/3/2 的顶缘世界 y
  const BAND_W = [6, 8, 6];
  const STEPS = [                                    // 阶梯菱形：[y顶缘, 半区宽]，自上而下
    [9.875, 1.25], [9.225, 2.5], [8.575, 3.25], [7.925, 2.5], [7.275, 1.25],
  ];
  const STEP_COL = [                                 // 各段平涂色（上亮下暗）
    corePal.light,
    mixCol(corePal.light, corePal.mid, 0.35),
    corePal.mid,
    mixCol(corePal.mid, corePal.dark, 0.6),
    corePal.dark,
  ];
  const stepAt = (y) => {
    for (let s = 0; s < STEPS.length; s++) if (y > STEPS[s][0] - 0.65 && y <= STEPS[s][0]) return s;
    return -1;
  };
  for (let ty = 0; ty < 16; ty++) {
    for (let tx = 0; tx < 16; tx++) {
      const u = tx + 0.5, v = ty + 0.5;
      const bi = Math.min(2, Math.max(0, Math.floor(v / BAND_V)));
      const y = BAND_TOP[bi] - ((v - bi * BAND_V) / BAND_V) * 1.5;
      const x = 8 + (u - 8) * BAND_W[bi] / 16;
      const s = stepAt(y);
      let col;
      if (s >= 0 && Math.abs(x - 8) <= STEPS[s][1] / 2) {
        col = STEP_COL[s];
        if (STEPS[s][1] / 2 - Math.abs(x - 8) < 0.3) col = mixCol(col, [10, 40, 38], 0.45);  // 阶梯外缘描边
        else if (x < 8) col = mixCol(col, [255, 248, 244], 0.12);                             // 左棱微亮
        else col = mixCol(col, [18, 6, 10], 0.12);                                            // 右棱微暗
      } else {
        col = gemRow(vGemOf(y));                                       // 晶核外：红晶底色
      }
      fillRect(c, tx * T, ty * T, tx * T + T - 1, ty * T + T - 1, col);
    }
  }
  paintEmberEdges(c, (ty) => {
    const v = ty + 0.5;
    const bi = Math.min(2, Math.max(0, Math.floor(v / BAND_V)));
    const y = BAND_TOP[bi] - ((v - bi * BAND_V) / BAND_V) * 1.5;
    return gemRow(vGemOf(y));
  });
  return c;
}

// 七段阶梯菱宝石方块列表：正面每带平涂一条窄 uv 窗口（分面感），
// 侧面按整宝石高度比例开连续 uv 窗口（轮廓明暗顺滑）；
// 腰部三带（第 2/3/4 带）正面/背面整片映射晶核嵌层贴图（正面完整平面，中央平贴阶梯菱形晶核）
function charmGemCubes(opts = {}) {
  const { yBot = 3, yTop = 13.5, depth = 3, zMid = 8, inlay = [2, 3, 4] } = opts;
  const widths = [2, 4, 6, 8, 6, 4, 2]; // 自底向上
  const H = yTop - yBot, bh = H / widths.length;
  const vOf = (y) => ((yTop - y) / H) * 16;
  return widths.map((w, i) => {
    const y1 = yBot + i * bh, y2 = y1 + bh;
    const cy = vOf((y1 + y2) / 2);
    const isInlay = inlay.includes(i);
    const v0 = (4 - i) * (16 / 3);   // 晶带 4/3/2 在嵌层贴图中的窗口起点
    return {
      name: '晶带' + i,
      from: [8 - w / 2, y1, zMid - depth / 2], to: [8 + w / 2, y2, zMid + depth / 2],
      faces: {
        north: isInlay
          ? { t: 'core', uv: [0, v0, 16, v0 + 16 / 3] }
          : { t: 'gem', uv: [0, cy - 0.35, 16, cy + 0.35] },
        south: isInlay
          ? { t: 'core', uv: [0, v0, 16, v0 + 16 / 3] }
          : { t: 'gem', uv: [0, cy - 0.35, 16, cy + 0.35] },
        east:  { t: 'gem', uv: [0, vOf(y2), 16, vOf(y1)] },
        west:  { t: 'gem', uv: [0, vOf(y2), 16, vOf(y1)] },
        up:    { t: 'gem', uv: [0, 1.5, 16, 3] },
        down:  { t: 'gem', uv: [0, 13, 16, 14.5] },
      },
    };
  });
}

const CHARM_GEM_CUBES = charmGemCubes();

const TEX_REFS = {
  body: 'dnfenhance:block/enhancement_furnace_body',
  body_back: 'dnfenhance:block/enhancement_furnace_body_back',
  base: 'dnfenhance:block/enhancement_furnace_base',
  frame: 'dnfenhance:block/enhancement_furnace_frame',
  hazard: 'dnfenhance:block/enhancement_furnace_hazard',
  grille: 'dnfenhance:block/enhancement_furnace_grille',
  chimney: 'dnfenhance:block/enhancement_furnace_chimney',
};

// 分解机贴图变量（机体部位直接复用强化炉的贴图文件）
const DECOMP_TEX_VARS = {
  body: TEX_REFS.body,
  body_back: TEX_REFS.body_back,
  base: TEX_REFS.base,
  frame: TEX_REFS.frame,
  hazard: TEX_REFS.hazard,
  trim: 'dnfenhance:block/decomposer_trim',
  slot: 'dnfenhance:block/decomposer_slot_off',
  mouth: 'dnfenhance:block/enhancement_furnace_mouth_off',
  particle: TEX_REFS.body,
};

function buildModel(cubes, texVars, comment) {
  return {
    __comment: comment,
    parent: 'minecraft:block/block',
    textures: texVars,
    elements: cubes.map((cube) => ({
      name: cube.name,
      from: cube.from,
      to: cube.to,
      rotation: cube.rotation ? { origin: cube.rotation.origin, axis: cube.rotation.axis, angle: cube.rotation.angle } : undefined,
      faces: Object.fromEntries(Object.entries(cube.faces).map(([dir, f]) => [
        dir, { texture: '#' + f.t, uv: f.uv },
      ])),
    })),
  };
}

/* ---------------- bbmodel（Blockbench 工程，内嵌贴图） ---------------- */
const TEX_LIST = ['body', 'body_back', 'base', 'frame', 'hazard', 'grille', 'chimney', 'mouth_off', 'mouth_on', 'trim', 'slot_off', 'slot_on'];
const FILE_OF = {  // 贴图短名 → 资源文件名（不含扩展名）
  body: 'enhancement_furnace_body',
  body_back: 'enhancement_furnace_body_back',
  base: 'enhancement_furnace_base',
  frame: 'enhancement_furnace_frame',
  hazard: 'enhancement_furnace_hazard',
  grille: 'enhancement_furnace_grille',
  chimney: 'enhancement_furnace_chimney',
  mouth_off: 'enhancement_furnace_mouth_off',
  mouth_on: 'enhancement_furnace_mouth_on',
  trim: 'decomposer_trim',
  slot_off: 'decomposer_slot_off',
  slot_on: 'decomposer_slot_on',
};

function buildBBModel(texBuffers, cubes, varFileMap, bbName, texFiles = TEX_LIST, fileNames = null) {
  const uuid = () => crypto.randomUUID();
  const fileOf = (v) => varFileMap[v] || v;
  const fileNameOf = (t) => fileNames ? fileNames[t] : FILE_OF[t] + '.png';
  const elements = cubes.map((cube) => ({
    name: cube.name,
    box_uv: false, rescale: false, locked: false, render_order: 'default',
    allow_mirror_modeling: true,
    from: cube.from, to: cube.to,
    autouv: 0, color: 7,
    origin: cube.rotation ? cube.rotation.origin : [8, 8, 8],
    rotation: cube.rotation ? [
      cube.rotation.axis === 'x' ? cube.rotation.angle : 0,
      cube.rotation.axis === 'y' ? cube.rotation.angle : 0,
      cube.rotation.axis === 'z' ? cube.rotation.angle : 0,
    ] : [0, 0, 0],
    faces: Object.fromEntries(Object.entries(cube.faces).map(([dir, f]) => [
      dir, { uv: f.uv, texture: texFiles.indexOf(fileOf(f.t)) },
    ])),
    type: 'cube', uuid: uuid(),
  }));
  const groupUuid = uuid();
  return {
    meta: { format_version: '4.5', model_format: 'java_block', box_uv: false },
    name: bbName,
    model_identifier: '',
    visible_box: [1, 1, 0],
    variable_placeholders: '',
    variable_placeholder_buttons: [],
    timeline_setups: [],
    unhandled_root_fields: {},
    resolution: { width: 16, height: 16 },
    elements,
    outliner: [{
      name: bbName, origin: [8, 8, 8], color: 0, uuid: groupUuid,
      export: true, mirror_uv: false, isOpen: true, locked: false, visibility: true,
      autouv: false, children: elements.map((e) => e.uuid),
    }],
    textures: texFiles.map((t, i) => ({
      path: '',
      name: fileNameOf(t),
      folder: 'block',
      namespace: 'dnfenhance',
      id: String(i),
      width: TEX_PX,
      height: TEX_PX,
      uv_width: 16,
      uv_height: 16,
      particle: t === 'body',
      render_mode: 'default',
      rendered_mode: 'default',
      visible: true,
      internal: true,
      saved: false,
      uuid: uuid(),
      relative_path: '',
      sync_to_project: '',
      source: 'data:image/png;base64,' + encodePNG(TEX_PX, TEX_PX, texBuffers[t].data).toString('base64'),
    })),
  };
}

/* ---------------- 等距预览渲染 ---------------- */
const NORMALS = {
  north: [0, 0, -1], south: [0, 0, 1], east: [1, 0, 0],
  west: [-1, 0, 0], up: [0, 1, 0], down: [0, -1, 0],
};
const SHADE = { north: 0.8, south: 0.8, east: 0.6, west: 0.6, up: 1.0, down: 0.5 };

function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
function norm(v) { const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; }

function rotDir(v, rot) {  // 方向向量绕轴旋转（线性部分）
  const a = (rot.angle * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
  if (rot.axis === 'x') return [v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c];
  if (rot.axis === 'y') return [v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c];
  return [v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]];
}
function rotPoint(p, rot) {  // 点绕轴旋转
  const d = rotDir([p[0] - rot.origin[0], p[1] - rot.origin[1], p[2] - rot.origin[2]], rot);
  return [d[0] + rot.origin[0], d[1] + rot.origin[1], d[2] + rot.origin[2]];
}
function buildFaces(cubes) {
  const faces = [];
  for (const cube of cubes) {
    const [x1, y1, z1] = cube.from;
    const [x2, y2, z2] = cube.to;
    for (const [dir, f] of Object.entries(cube.faces)) {
      let P00, Eu, Ev;
      switch (dir) {
        case 'north': P00 = [x1, y2, z1]; Eu = [x2 - x1, 0, 0]; Ev = [0, y1 - y2, 0]; break;
        case 'south': P00 = [x2, y2, z2]; Eu = [x1 - x2, 0, 0]; Ev = [0, y1 - y2, 0]; break;
        case 'east':  P00 = [x2, y2, z2]; Eu = [0, 0, z1 - z2]; Ev = [0, y1 - y2, 0]; break;
        case 'west':  P00 = [x1, y2, z1]; Eu = [0, 0, z2 - z1]; Ev = [0, y1 - y2, 0]; break;
        case 'up':    P00 = [x1, y2, z1]; Eu = [x2 - x1, 0, 0]; Ev = [0, 0, z2 - z1]; break;
        case 'down':  P00 = [x1, y1, z1]; Eu = [x2 - x1, 0, 0]; Ev = [0, 0, z2 - z1]; break;
      }
      let P00v = P00, Euv = Eu, Evv = Ev, nv = NORMALS[dir];
      let cv = add(P00, [Eu[0] / 2 + Ev[0] / 2, Eu[1] / 2 + Ev[1] / 2, Eu[2] / 2 + Ev[2] / 2]);
      if (cube.rotation) {  // 预览支持旋转元素（晶体等）
        P00v = rotPoint(P00, cube.rotation);
        Euv = rotDir(Eu, cube.rotation);
        Evv = rotDir(Ev, cube.rotation);
        nv = rotDir(NORMALS[dir], cube.rotation);
        cv = rotPoint(cv, cube.rotation);
      }
      faces.push({
        P00: P00v, Eu: Euv, Ev: Evv, uv: f.uv, tex: f.t, n: nv,
        shade: SHADE[dir],
        center: cv,
      });
    }
  }
  return faces;
}

function renderStrip(texMapOff, texMapOn, faces) {
  const S = 16, PAD = 16;
  const views = [
    { state: 'off', c: [-1, 1, -1], r: [-1, 0, 1], u: [1, 2, 1] },   // 左前 45°（接近物品栏视角）
    { state: 'off', c: [1, 1, -1], r: [-1, 0, -1], u: [-1, 2, 1] },  // 右前 45°
    { state: 'on',  c: [-1, 1, -1], r: [-1, 0, 1], u: [1, 2, 1] },   // 左前·工作状态
    { state: 'off', c: [1, 1, 1], r: [1, 0, -1], u: [-1, 2, -1] },   // 背面
  ];
  const corners = [];
  for (const x of [0, 16]) for (const y of [0, 16]) for (const z of [0, 16]) corners.push([x, y, z]);

  // 计算每个视图包围盒
  const layouts = views.map((v) => {
    const rn = norm(v.r), un = norm(v.u);
    const pts = corners.map((p) => [dot(p, rn), dot(p, un)]);
    return {
      ...v, rn, un,
      minSx: Math.min(...pts.map((p) => p[0])), maxSx: Math.max(...pts.map((p) => p[0])),
      minSy: Math.min(...pts.map((p) => p[1])), maxSy: Math.max(...pts.map((p) => p[1])),
    };
  });
  const W = layouts.reduce((acc, l) => acc + Math.ceil((l.maxSx - l.minSx) * S) + PAD * 2, PAD);
  const H = Math.max(...layouts.map((l) => Math.ceil((l.maxSy - l.minSy) * S))) + PAD * 2;
  const img = Buffer.alloc(W * H * 4);
  for (let i = 0; i < W * H * 4; i += 4) {
    img[i] = 22; img[i + 1] = 24; img[i + 2] = 28; img[i + 3] = 255;
  }

  let ox = PAD;
  for (const l of layouts) {
    const texMap = l.state === 'on' ? texMapOn : texMapOff;
    const cn = norm(l.c);
    const visible = faces
      .filter((f) => dot(f.n, cn) > 0.001)
      .sort((a, b) => dot(a.center, cn) - dot(b.center, cn)); // 远 -> 近
    const oy = PAD;
    const projX = (sx) => ox + (sx - l.minSx) * S;
    const projY = (sy) => oy + (l.maxSy - sy) * S;
    const zbuf = new Float32Array(W * H).fill(-Infinity);     // 逐像素深度（沿 cn，越大越近）

    for (const f of visible) {
      const A = [dot(f.P00, l.rn), dot(f.P00, l.un)];
      const Bp = [dot(add(f.P00, f.Eu), l.rn), dot(add(f.P00, f.Eu), l.un)];
      const Dp = [dot(add(f.P00, f.Ev), l.rn), dot(add(f.P00, f.Ev), l.un)];
      const E1 = [Bp[0] - A[0], Bp[1] - A[1]];
      const E2 = [Dp[0] - A[0], Dp[1] - A[1]];
      const det = E1[0] * E2[1] - E2[0] * E1[1];
      if (Math.abs(det) < 1e-9) continue;
      const C = [A[0] + E1[0] + E2[0], A[1] + E1[1] + E2[1]];
      const xs = [A[0], Bp[0], Dp[0], C[0]], ys = [A[1], Bp[1], Dp[1], C[1]];
      const px0 = Math.max(0, Math.floor(projX(Math.min(...xs))) - 1);
      const px1 = Math.min(W - 1, Math.ceil(projX(Math.max(...xs))) + 1);
      const py0 = Math.max(0, Math.floor(projY(Math.max(...ys))) - 1);
      const py1 = Math.min(H - 1, Math.ceil(projY(Math.min(...ys))) + 1);
      const tex = texMap[f.tex];
      const [u1, v1, u2, v2] = f.uv;

      for (let py = py0; py <= py1; py++) {
        for (let px = px0; px <= px1; px++) {
          const cx = l.minSx + (px + 0.5 - ox) / S;
          const cy = l.maxSy - (py + 0.5 - oy) / S;
          const dx = cx - A[0], dy = cy - A[1];
          const su = (dx * E2[1] - E2[0] * dy) / det;
          const sv = (E1[0] * dy - dx * E1[1]) / det;
          if (su < 0 || su >= 1 || sv < 0 || sv >= 1) continue;
          // 逐像素深度（面片上该点的视线深度），实现 z-buffer 遮挡
          const depth = dot(add(add(f.P00, [su * f.Eu[0], su * f.Eu[1], su * f.Eu[2]]),
            [sv * f.Ev[0], sv * f.Ev[1], sv * f.Ev[2]]), cn);
          const zi = py * W + px;
          if (depth < zbuf[zi] - 1e-4) continue;   // 被更近的面遮挡
          zbuf[zi] = depth;
          const tw = tex.size;
          const tx = Math.max(0, Math.min(tw - 1, Math.floor((u1 + su * (u2 - u1)) / 16 * tw)));
          const ty = Math.max(0, Math.min(tw - 1, Math.floor((v1 + sv * (v2 - v1)) / 16 * tw)));
          const ti = (ty * tw + tx) * 4;
          const ii = (py * W + px) * 4;
          const a = tex.data[ti + 3] / 255;
          img[ii] = Math.min(255, Math.round(tex.data[ti] * f.shade * a + img[ii] * (1 - a)));
          img[ii + 1] = Math.min(255, Math.round(tex.data[ti + 1] * f.shade * a + img[ii + 1] * (1 - a)));
          img[ii + 2] = Math.min(255, Math.round(tex.data[ti + 2] * f.shade * a + img[ii + 2] * (1 - a)));
          img[ii + 3] = 255;
        }
      }
    }
    ox += Math.ceil((l.maxSx - l.minSx) * S) + PAD * 2;
  }
  return { img, W, H };
}

/* ---------------- 主流程 ---------------- */
function writeJSON(file, obj) {
  fs.writeFileSync(file, JSON.stringify(obj, null, 2) + '\n');
}

function main() {
  fs.mkdirSync(TEXDIR, { recursive: true });
  fs.mkdirSync(MODELDIR, { recursive: true });
  fs.mkdirSync(PREVIEWDIR, { recursive: true });

  const texBuffers = {
    body: texBody(),
    body_back: texBodyBack(),
    base: texBase(),
    frame: texFrame(),
    hazard: texHazard(),
    grille: texGrille(),
    chimney: texChimney(),
    mouth_off: texMouth(false),
    mouth_on: texMouth(true),
    trim: texTrim(),
    slot_off: texSlot(false),
    slot_on: texSlot(true),
  };
  for (const [name, tex] of Object.entries(texBuffers)) {
    writePNG(path.join(TEXDIR, FILE_OF[name] + '.png'), tex.size, tex.size, tex.data);
  }

  // 强化炉
  const furnaceVars = { ...TEX_REFS, mouth: 'dnfenhance:block/enhancement_furnace_mouth_off', particle: TEX_REFS.body };
  const furnaceOff = buildModel(CUBES, furnaceVars, 'DNF 强化机 — 由 tools/furnace_build.js 生成，修改几何请改脚本或用 Blockbench 调整后同步');
  const furnaceOn = {
    parent: 'dnfenhance:block/enhancement_furnace',
    textures: { mouth: 'dnfenhance:block/enhancement_furnace_mouth_on' },
  };
  writeJSON(path.join(MODELDIR, 'enhancement_furnace.json'), furnaceOff);
  writeJSON(path.join(MODELDIR, 'enhancement_furnace_on.json'), furnaceOn);
  writeJSON(path.join(ROOT, 'DNF强化机.json'), furnaceOff);
  writeJSON(path.join(ROOT, 'DNF强化机.bbmodel'), buildBBModel(texBuffers, CUBES, { mouth: 'mouth_off' }, 'DNF强化机'));

  // 分解机
  const decomposerOff = buildModel(DECOMPOSER_CUBES, DECOMP_TEX_VARS, 'DNF 分解机 — 由 tools/furnace_build.js 生成');
  const decomposerOn = {
    parent: 'dnfenhance:block/decomposer',
    textures: {
      slot: 'dnfenhance:block/decomposer_slot_on',
      mouth: 'dnfenhance:block/enhancement_furnace_mouth_on',
    },
  };
  writeJSON(path.join(MODELDIR, 'decomposer.json'), decomposerOff);
  writeJSON(path.join(MODELDIR, 'decomposer_on.json'), decomposerOn);
  writeJSON(path.join(ROOT, 'DNF分解机.json'), decomposerOff);
  writeJSON(path.join(ROOT, 'DNF分解机.bbmodel'), buildBBModel(texBuffers, DECOMPOSER_CUBES, { mouth: 'mouth_off', slot: 'slot_off' }, 'DNF分解机'));

  // 炉岩碳（物品：晶体簇）
  const itemTexBuffers = {
    crystal_red: texCrystal(CRYSTAL_RED),
    crystal_gold: texCrystal(CRYSTAL_GOLD),
  };
  fs.mkdirSync(ITEMTEXDIR, { recursive: true });
  const itemFileNames = { crystal_red: 'furnace_carbon_crystal_red.png', crystal_gold: 'furnace_carbon_crystal_gold.png' };
  for (const [name, tex] of Object.entries(itemTexBuffers)) {
    writePNG(path.join(ITEMTEXDIR, itemFileNames[name]), tex.size, tex.size, tex.data);
  }
  const carbonVars = {
    crystal: 'dnfenhance:item/furnace_carbon_crystal_red',
    particle: 'dnfenhance:item/furnace_carbon_crystal_red',
  };
  writeJSON(path.join(ITEMMODELDIR, 'furnace_carbon.json'), buildModel(CARBON_CUBES, carbonVars, 'DNF 炉岩碳 — 晶体簇（由 tools/furnace_build.js 生成）'));
  writeJSON(path.join(ITEMMODELDIR, 'advanced_furnace_carbon.json'), {
    parent: 'dnfenhance:item/furnace_carbon',
    textures: { crystal: 'dnfenhance:item/furnace_carbon_crystal_gold' },
  });
  writeJSON(path.join(ROOT, 'DNF炉岩碳.bbmodel'), buildBBModel(itemTexBuffers, CARBON_CUBES, { crystal: 'crystal_red' }, 'DNF炉岩碳', ['crystal_red', 'crystal_gold'], itemFileNames));

  // 装备保护石（物品：赤晶菱宝石 + 平贴钻石晶核镶嵌 + 烈焰粉描边）
  const luckTexBuffers = {
    gem: texGemGradient(GEM_RED),
    core: texCharmCore(GEM_RED, GEM_CYAN),
  };
  fs.mkdirSync(ITEMTEXDIR, { recursive: true });
  const luckFileNames = { gem: 'luck_charm_gem.png', core: 'luck_charm_core.png' };
  for (const [name, tex] of Object.entries(luckTexBuffers)) {
    writePNG(path.join(ITEMTEXDIR, luckFileNames[name]), tex.size, tex.size, tex.data);
  }
  // 旧版贴图（钻石块+金块+绿棱面）不再使用，清理
  for (const stale of ['luck_charm_diamond.png', 'luck_charm_gold.png', 'luck_charm_facet_top.png']) {
    fs.rmSync(path.join(ITEMTEXDIR, stale), { force: true });
  }
  const luckVars = {
    gem: 'dnfenhance:item/luck_charm_gem',
    core: 'dnfenhance:item/luck_charm_core',
    particle: 'dnfenhance:item/luck_charm_gem',
  };
  writeJSON(path.join(ITEMMODELDIR, 'luck_charm.json'), buildModel(CHARM_GEM_CUBES, luckVars, 'DNF 装备保护石 — 赤晶菱宝石（由 tools/furnace_build.js 生成）'));
  writeJSON(path.join(ROOT, 'DNF保护石.bbmodel'), buildBBModel(luckTexBuffers, CHARM_GEM_CUBES, {}, 'DNF保护石', ['gem', 'core'], luckFileNames));

  // 预览（左前 45° / 右前 45° / 工作状态 / 背面）
  const furnaceFaces = buildFaces(CUBES);
  const decompFaces = buildFaces(DECOMPOSER_CUBES);
  const furnOff = { ...texBuffers, mouth: texBuffers.mouth_off };
  const furnOn = { ...texBuffers, mouth: texBuffers.mouth_on };
  const decompOff = { ...furnOff, slot: texBuffers.slot_off };
  const decompOn = { ...furnOn, slot: texBuffers.slot_on };
  const pf = renderStrip(furnOff, furnOn, furnaceFaces);
  writePNG(path.join(PREVIEWDIR, 'enhancement_furnace_preview.png'), pf.W, pf.H, pf.img);
  const pd = renderStrip(decompOff, decompOn, decompFaces);
  writePNG(path.join(PREVIEWDIR, 'decomposer_preview.png'), pd.W, pd.H, pd.img);
  const pl = renderStrip(luckTexBuffers, luckTexBuffers, buildFaces(CHARM_GEM_CUBES));
  writePNG(path.join(PREVIEWDIR, 'luck_charm_preview.png'), pl.W, pl.H, pl.img);
  const carbOff = { ...itemTexBuffers, crystal: itemTexBuffers.crystal_red };
  const carbOn = { ...itemTexBuffers, crystal: itemTexBuffers.crystal_gold };
  const pc = renderStrip(carbOff, carbOn, buildFaces(CARBON_CUBES));
  writePNG(path.join(PREVIEWDIR, 'carbon_preview.png'), pc.W, pc.H, pc.img);

  console.log('已生成：');
  console.log('  贴图 ' + Object.keys(texBuffers).length + ' 张(方块 256x) + ' + Object.keys(itemTexBuffers).length + ' 张(物品 256x) -> ' + TEXDIR + ' / ' + ITEMTEXDIR);
  console.log('  模型 enhancement_furnace(+_on) / decomposer(+_on) -> ' + MODELDIR);
  console.log('  物品模型 furnace_carbon / advanced_furnace_carbon -> ' + ITEMMODELDIR);
  console.log('  DNF强化机 / DNF分解机 / DNF炉岩碳 (.json + .bbmodel) -> ' + ROOT);
  console.log('  预览图 -> generated-images/');
}

main();

'use strict';
// 原版贴图检查器：解码 PNG（支持调色板/全部滤波）并输出亮度图
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const DIR = path.resolve(__dirname, 'vanilla_textures');

function decodePNG(file) {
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
    } else if (type === 'PLTE') {
      palette = data;
    } else if (type === 'tRNS') {
      trns = data;
    } else if (type === 'IDAT') {
      idat.push(data);
    }
    pos += 12 + len;
    if (type === 'IEND') break;
  }
  if (![1, 2, 4, 8].includes(bitDepth)) throw new Error('unsupported bit depth ' + bitDepth + ' in ' + file);
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const channels = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[colorType];
  const pixelsPerByte = 8 / bitDepth;
  const stride = Math.ceil(w * channels / pixelsPerByte);
  const unpack = (line, x) => { // 取第 x 像素的子通道值
    const byte = line[Math.floor(x / pixelsPerByte)];
    const shift = bitDepth * (pixelsPerByte - 1 - (x % pixelsPerByte));
    const mask = (1 << bitDepth) - 1;
    return (byte >> shift) & mask;
  };
  const out = Buffer.alloc(w * h * 4);
  const prev = Buffer.alloc(stride);
  const bpp = channels;
  for (let y = 0; y < h; y++) {
    const filter = raw[y * (stride + 1)];
    const line = raw.slice(y * (stride + 1) + 1, (y + 1) * (stride + 1));
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? line[x - bpp] : 0;
      const b = prev[x];
      const c = x >= bpp ? prev[x - bpp] : 0;
      let v = line[x];
      if (filter === 1) v = (v + a) & 0xff;
      else if (filter === 2) v = (v + b) & 0xff;
      else if (filter === 3) v = (v + ((a + b) >> 1)) & 0xff;
      else if (filter === 4) {
        const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
        v = (v + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c)) & 0xff;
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
      } else if (colorType === 6) {
        out[i] = line[x * 4]; out[i + 1] = line[x * 4 + 1]; out[i + 2] = line[x * 4 + 2]; out[i + 3] = line[x * 4 + 3];
      } else if (colorType === 2) {
        out[i] = line[x * 3]; out[i + 1] = line[x * 3 + 1]; out[i + 2] = line[x * 3 + 2]; out[i + 3] = 255;
      } else if (colorType === 0) {
        const v = Math.round(unpack(line, x) * 255 / ((1 << bitDepth) - 1));
        out[i] = out[i + 1] = out[i + 2] = v; out[i + 3] = 255;
      }
    }
  }
  return { w, h, data: out };
}

const RAMP = ' .:-=+*#%@';
function show(name) {
  const t = decodePNG(path.join(DIR, name + '.png'));
  console.log('== ' + name + ' (' + t.w + 'x' + t.h + ') ==');
  for (let y = 0; y < t.h; y++) {
    let row = '';
    for (let x = 0; x < t.w; x++) {
      const i = (y * t.w + x) * 4;
      const lum = Math.round((t.data[i] * 0.3 + t.data[i + 1] * 0.59 + t.data[i + 2] * 0.11) / 255 * 9);
      row += t.data[i + 3] < 128 ? '×' : RAMP[lum];
    }
    console.log(String(y).padStart(2) + ' ' + row);
  }
  const colors = new Map();
  for (let i = 0; i < t.data.length; i += 4) {
    const k = t.data.slice(i, i + 3).join(',');
    colors.set(k, (colors.get(k) || 0) + 1);
  }
  console.log('颜色: ' + [...colors.entries()].sort((a, b) => b[1] - a[1]).slice(0, 10).map(([c, n]) => c + '×' + n).join('  '));
}

for (const n of process.argv.slice(2)) show(n);

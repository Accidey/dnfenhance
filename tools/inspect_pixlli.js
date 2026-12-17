'use strict';
// Pixlli 贴图定位工具：把任意大图按网格降采样，输出亮度图 + 每格平均色
// 用法：node tools/inspect_pixlli.js <贴图名> [网格数]
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const DIR = path.resolve(__dirname, 'pixlli_textures');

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
    } else if (type === 'PLTE') palette = data;
    else if (type === 'tRNS') trns = data;
    else if (type === 'IDAT') idat.push(data);
    pos += 12 + len;
    if (type === 'IEND') break;
  }
  if (![1, 2, 4, 8].includes(bitDepth)) throw new Error('unsupported bit depth ' + bitDepth);
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const channels = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[colorType];
  const bpp = channels;
  const pixelsPerByte = 8 / bitDepth;
  const stride = Math.ceil(w * bpp / pixelsPerByte);
  const unpack = (line, x) => {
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
      } else if (colorType === 6) {
        out[i] = line[x * 4]; out[i + 1] = line[x * 4 + 1]; out[i + 2] = line[x * 4 + 2]; out[i + 3] = line[x * 4 + 3];
      } else if (colorType === 2) {
        out[i] = line[x * 3]; out[i + 1] = line[x * 3 + 1]; out[i + 2] = line[x * 3 + 2]; out[i + 3] = 255;
      } else {
        out[i] = out[i + 1] = out[i + 2] = unpack(line, x); out[i + 3] = 255;
      }
    }
  }
  return { w, h, data: out };
}

const RAMP = ' .:-=+*#%@';
function show(name, grid) {
  const t = decodePNG(path.join(DIR, name + '.png'));
  console.log(`== ${name} (${t.w}x${t.h}, 网格 ${grid}x${grid}, 每格 ${t.w / grid}px) ==`);
  const cell = t.w / grid;
  for (let gy = 0; gy < grid; gy++) {
    let row = '';
    for (let gx = 0; gx < grid; gx++) {
      let r = 0, g = 0, b = 0, n = 0;
      for (let y = gy * cell; y < (gy + 1) * cell; y += 4) {
        for (let x = gx * cell; x < (gx + 1) * cell; x += 4) {
          const i = (y * t.w + x) * 4;
          r += t.data[i]; g += t.data[i + 1]; b += t.data[i + 2]; n++;
        }
      }
      r /= n; g /= n; b /= n;
      const lum = Math.round((r * 0.3 + g * 0.59 + b * 0.11) / 255 * 9);
      row += RAMP[lum];
    }
    console.log(String(gy).padStart(2) + ' ' + row);
  }
  if (grid === 16) { // 关键格子的平均色（找熔炉口/火焰位置用）
    const cells = [];
    for (let gy = 0; gy < grid; gy++) for (let gx = 0; gx < grid; gx++) {
      let r = 0, g = 0, b = 0, n = 0;
      for (let y = gy * cell; y < (gy + 1) * cell; y += 4) {
        for (let x = gx * cell; x < (gx + 1) * cell; x += 4) {
          const i = (y * t.w + x) * 4;
          r += t.data[i]; g += t.data[i + 1]; b += t.data[i + 2]; n++;
        }
      }
      cells.push(`(${gx},${gy})=${Math.round(r / n)},${Math.round(g / n)},${Math.round(b / n)}`);
    }
    console.log(cells.join(' '));
  }
}

const name = process.argv[2];
const grid = parseInt(process.argv[3] || '16', 10);
show(name, grid);

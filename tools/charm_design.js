'use strict';
/**
 * 装备保护石外观重设计 — 候选方案原型预览（v2）
 *
 * 三款候选外观（物品栏 45° 视角 + 正面视角）：
 *  - 方案 A「赤晶菱宝石」：45° 侧旋菱形薄板红晶，四分切面贴图（纯宝石）
 *  - 方案 B「金镶菱晶」：金背托菱框 + 红晶 + 顶部小金环（护身符吊坠）
 *  - 方案 C「守护盾徽」：金边赤纹盾牌 + 中央金托红晶（盾章）
 *
 * 菱形实现：立方体绕 z 轴旋转 45°，正面贴图四角透明，仅保留内切菱形 →
 * 游戏内呈现标准 ◆ 切面轮廓（透明像素按 cutout 渲染）。
 *
 * 产物：
 *  - generated-images/charm_option_A/B/C.png  （单方案大图）
 *  - generated-images/charm_options.png       （三方案对比小图）
 *
 * 运行：node tools/charm_design.js
 */
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const ROOT = path.resolve(__dirname, '..');
const PREVIEWDIR = path.join(ROOT, 'generated-images');

/* ---------------- PNG 编码 ---------------- */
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

/* ---------------- 256x256 画布（16 纹素 × 16px） ---------------- */
const TEX_PX = 256;
const T = 16;
const pxOf = (t) => t * T;
function canvas() { return { size: TEX_PX, data: Buffer.alloc(TEX_PX * TEX_PX * 4) }; }
function setPx(c, x, y, rgb) {
  if (x < 0 || y < 0 || x >= c.size || y >= c.size) return;
  const i = (y * c.size + x) * 4;
  c.data[i] = rgb[0]; c.data[i + 1] = rgb[1]; c.data[i + 2] = rgb[2];
  c.data[i + 3] = rgb.length > 3 ? rgb[3] : 255;
}
function fillRect(c, x0, y0, x1, y1, rgb) {
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) setPx(c, x, y, rgb);
}
function mix(a, b, t) {
  const k = Math.max(0, Math.min(1, t));
  return [
    Math.round(a[0] + (b[0] - a[0]) * k),
    Math.round(a[1] + (b[1] - a[1]) * k),
    Math.round(a[2] + (b[2] - a[2]) * k),
  ];
}

/* ---------------- 贴图绘制 ---------------- */
const WHITE = [255, 248, 244];
const BLACK = [18, 6, 10];

// 菱形切面贴图（整张 16x16 纹素即一个方块面）：
// 四角透明，内切 ◆ 分四个三角切面（上亮下暗）+ 对角棱线 + 左上闪光 + 深色描边
function texGemPlate(pal) {
  const c = canvas();
  for (let ty = 0; ty < 16; ty++) {
    for (let tx = 0; tx < 16; tx++) {
      const dx = tx + 0.5 - 8, dy = ty + 0.5 - 8;
      const d = Math.abs(dx) + Math.abs(dy);   // 菱形距离（0 中心 -> 8 角）
      if (d > 7.3) continue;                   // 四角透明
      let col;
      if (d > 6.35) col = pal.edge;            // 外圈描边
      else {
        const t = d / 6.35;                    // 0 中心 -> 1 边缘
        if (dy < 0 && Math.abs(dx) < Math.abs(dy)) col = mix(pal.glow, pal.light, t * 0.85);        // 上切面
        else if (dy >= 0 && Math.abs(dx) < Math.abs(dy)) col = mix(pal.mid, pal.deep, t);           // 下切面
        else if (dx < 0) col = mix(pal.light, pal.mid, t * 0.9);                                    // 左切面
        else col = mix(pal.mid, pal.dark, t * 0.9);                                                 // 右切面
        if (Math.abs(Math.abs(dx) - Math.abs(dy)) < 0.55) col = mix(col, BLACK, 0.3);               // 对角棱线
        if (dx < -1 && dy < -1 && dx + dy > -4.6 && dx + dy < -3.2) col = mix(col, WHITE, 0.62);    // 左上闪光
        if ((dx === -2.5 && dy === -1.5) || (dx === 0.5 && dy === -2.5)) col = mix(col, WHITE, 0.8); // 星点
      }
      fillRect(c, tx * T, ty * T, tx * T + T - 1, ty * T + T - 1, col);
    }
  }
  return c;
}

// 金色菱形背托贴图（同几何，更宽的描边）
function texGoldPlate(pal) {
  const c = canvas();
  for (let ty = 0; ty < 16; ty++) {
    for (let tx = 0; tx < 16; tx++) {
      const dx = tx + 0.5 - 8, dy = ty + 0.5 - 8;
      const d = Math.abs(dx) + Math.abs(dy);
      if (d > 7.3) continue;
      let col;
      if (d > 6.0) col = pal.deep;             // 外圈描边（更宽）
      else {
        const t = d / 6.0;
        if (dy < 0 && Math.abs(dx) < Math.abs(dy)) col = mix(pal.glow, pal.light, t * 0.85);
        else if (dy >= 0 && Math.abs(dx) < Math.abs(dy)) col = mix(pal.light, pal.dark, t * 0.75);
        else if (dx < 0) col = mix(pal.light, pal.mid, t);
        else col = mix(pal.mid, pal.dark, t);
        if (Math.abs(Math.abs(dx) - Math.abs(dy)) < 0.55) col = mix(col, BLACK, 0.22);
        if (dx < -1 && dy < -1 && dx + dy > -4.6 && dx + dy < -3.2) col = mix(col, WHITE, 0.55);
      }
      fillRect(c, tx * T, ty * T, tx * T + T - 1, ty * T + T - 1, col);
    }
  }
  return c;
}

// 宝石正面贴图：纵向渐变 + 左右棱线 + 腰部棱线（girdle，纹素行 8）+ 两道斜向闪光与星点
// （uv 按宝石高度取带时，腰线恰好落在腰部晶带，闪光落在上部晶带）
function texGemFace(pal) {
  const c = texEdge(pal);
  for (let ty = 2; ty <= 6; ty++) {          // 斜向闪光带（上部）
    const tx = 10 - (ty - 2) * 2;
    for (let w = 0; w < 2; w++) {
      const cx = tx + w;
      if (cx <= 0 || cx >= 15 || ty === 8) continue;
      fillRect(c, cx * T, ty * T, cx * T + T - 1, ty * T + T - 1, w === 0 ? mix(pal.glow, WHITE, 0.35) : mix(pal.glow, WHITE, 0.12));
    }
  }
  for (let ty = 10; ty <= 12; ty++) {         // 下部弱闪光
    const tx = 4 - (ty - 10);
    if (tx <= 0 || tx >= 14) continue;
    fillRect(c, tx * T, ty * T, tx * T + T - 1, ty * T + T - 1, mix(pal.light, WHITE, 0.3));
  }
  for (const [tx, ty] of [[3, 2], [11, 4], [2, 6]]) { // 星点
    fillRect(c, tx * T + 4, ty * T + 4, tx * T + 11, ty * T + 11, mix(pal.glow, WHITE, 0.7));
  }
  return c;
}

// 棱边/晶面基础贴图：纵向亮->暗渐变（关键点线性插值，过渡避开晶带边界）+ 左右棱线。
// 插值锚点对齐七段晶带的 uv 窗口边界（0/1.14/3.43/5.71/8/10.29/12.57/16），
// 亮->中的过渡放在腰部晶带（v 5.71..8）内部，避免最宽一圈出现"暗带"
function texEdge(pal, hiLo = [0.3, 0.15, 0.4, 0.2]) {
  const c = canvas();
  // 锚点对齐七段晶带 uv 边界（0/1.14/3.43/5.71/8/10.29/12.57/16）：
  // 冠部（上三带）保持明亮，腰部晶带仅略暗，变暗沿下部亭部平缓展开
  const stops = [
    [0, pal.glow], [1.14, pal.glow], [3.43, pal.light],
    [5.71, mix(pal.light, pal.mid, 0.15)], [8, mix(pal.light, pal.mid, 0.42)],
    [10.29, pal.mid], [12.57, mix(pal.mid, pal.dark, 0.75)],
    [14, pal.dark], [15.2, pal.deep], [16, pal.deep],
  ];
  const rowColor = (y) => {
    for (let i = 0; i < stops.length - 1; i++) {
      const [y0, c0] = stops[i], [y1, c1] = stops[i + 1];
      if (y >= y0 && y <= y1) return mix(c0, c1, (y - y0) / (y1 - y0));
    }
    return stops[stops.length - 1][1];
  };
  for (let ty = 0; ty < 16; ty++) {
    const base = rowColor(ty + 0.5);
    for (let tx = 0; tx < 16; tx++) {
      let col = base;
      if (tx === 0 || tx === 1) col = mix(base, WHITE, tx === 0 ? hiLo[0] : hiLo[1]);
      else if (tx === 15 || tx === 14) col = mix(base, BLACK, tx === 15 ? hiLo[2] : hiLo[3]);
      fillRect(c, tx * T, ty * T, tx * T + T - 1, ty * T + T - 1, col);
    }
  }
  return c;
}

// 盾面贴图：赤红底盘 + 金色包边（沿轮廓连续）+ 内衬暗线
function texShieldField(pal, gold) {
  const c = canvas();
  const rows = [
    pal.light, pal.light, pal.light, pal.mid, pal.mid, pal.mid, pal.mid, pal.mid,
    pal.mid, pal.dark, pal.dark, pal.dark, pal.dark, pal.deep, pal.deep, pal.deep,
  ];
  for (let ty = 0; ty < 16; ty++) fillRect(c, 0, ty * T, TEX_PX - 1, ty * T + T - 1, rows[ty]);
  for (const i of [1, 14]) {  // 内衬暗线
    fillRect(c, i * T, 0, i * T + T - 1, TEX_PX - 1, mix(pal.deep, BLACK, 0.35));
    fillRect(c, 0, i * T, TEX_PX - 1, i * T + T - 1, mix(pal.deep, BLACK, 0.35));
  }
  for (const i of [0, 15]) {  // 金色包边
    fillRect(c, i * T, 0, i * T + T - 1, TEX_PX - 1, gold.light);
    fillRect(c, 0, i * T, TEX_PX - 1, i * T + T - 1, gold.light);
  }
  return c;
}

const GEM_RED = { glow: [248, 92, 88], light: [208, 54, 60], mid: [146, 28, 42], dark: [94, 16, 28], deep: [60, 10, 20], edge: [50, 8, 16] };
const GOLD = { glow: [255, 250, 200], light: [250, 214, 108], mid: [228, 152, 52], dark: [184, 108, 32], deep: [138, 74, 20] };

/* ---------------- 几何定义 ---------------- */
// 阶梯菱宝石：7 段轴对齐堆叠（自底向上 2/4/6/8/6/4/2 宽），无旋转。
// 侧面/正面按整宝石高度比例开 uv 窗口 → 连续明暗渐变覆盖整个菱形轮廓
function gemCubeList(opts = {}) {
  const { yBot = 3, yTop = 13.5, depth = 3, zMid = 8, tex = 'gem', edge = 'edge', facet = true } = opts;
  const widths = [2, 4, 6, 8, 6, 4, 2]; // 自底向上
  const H = yTop - yBot, bh = H / widths.length;
  const vOf = (y) => ((yTop - y) / H) * 16;
  return widths.map((w, i) => {
    const y1 = yBot + i * bh, y2 = y1 + bh;
    // 正面：每带平涂一条窄窗口（分面感，u 收窄避开左右棱线列）；侧面：连续渐变（轮廓明暗顺滑）
    const front = facet
      ? [2, vOf((y1 + y2) / 2) - 0.35, 14, vOf((y1 + y2) / 2) + 0.35]
      : [0, vOf(y2), 16, vOf(y1)];
    return {
      name: '晶带' + i,
      from: [8 - w / 2, y1, zMid - depth / 2], to: [8 + w / 2, y2, zMid + depth / 2],
      faces: {
        north: { t: tex, uv: front },
        south: { t: tex, uv: front },
        east:  { t: edge, uv: [0, vOf(y2), 16, vOf(y1)] },
        west:  { t: edge, uv: [0, vOf(y2), 16, vOf(y1)] },
        up:    { t: edge, uv: [0, 1.5, 16, 3] },
        down:  { t: edge, uv: [0, 13, 16, 14.5] },
      },
    };
  });
}

// 金色配件（镶座/爪/环）：小方块，正面按金棱贴图纵向取带
function goldPart(name, from, to, band) {
  return {
    name, from, to,
    faces: {
      north: { t: 'gold', uv: [0, band[0], 16, band[1]] },
      south: { t: 'gold', uv: [0, band[0], 16, band[1]] },
      east:  { t: 'gold', uv: [0, band[0], 16, band[1]] },
      west:  { t: 'gold', uv: [0, band[0], 16, band[1]] },
      up:    { t: 'gold', uv: [0, 1, 16, 3] },
      down:  { t: 'gold', uv: [0, 13, 16, 15] },
    },
  };
}

// 方案 A「赤晶菱宝石」：纯红晶阶梯菱形切面（正面平涂分面 + 侧面连续渐变）
const DESIGN_A = {
  key: 'A', name: '赤晶菱宝石（纯宝石·阶梯切面）',
  textures: { gem: texEdge(GEM_RED), edge: texEdge(GEM_RED) },
  cubes: gemCubeList({ yBot: 3, yTop: 13.5, depth: 3 }),
};

// 方案 B「金镶菱晶」：红晶菱形 + 金爪镶 + 金底座 + 顶部吊环（护身符）
const DESIGN_B = {
  key: 'B', name: '金镶菱晶（宝石+金爪镶座+吊环）',
  textures: { gem: texGemFace(GEM_RED), edge: texEdge(GEM_RED), gold: texEdge(GOLD) },
  cubes: [
    ...gemCubeList({ yBot: 2.5, yTop: 13, depth: 3 }),
    goldPart('金底座', [5.5, 1.7, 6.3], [10.5, 3.3, 9.7], [2, 7]),    // 托住下角
    goldPart('金爪·西', [3.7, 6.3, 6.7], [4.5, 9.3, 9.3], [5, 11]),   // 腰部左爪
    goldPart('金爪·东', [11.5, 6.3, 6.7], [12.3, 9.3, 9.3], [5, 11]), // 腰部右爪
    goldPart('吊环', [7.25, 12.8, 6.9], [8.75, 14.8, 7.9], [1, 9]),   // 顶部挂环
  ],
};

// 方案 C「守护盾徽」：金边赤纹盾牌 + 中央金托红晶
const DESIGN_C = (() => {
  const X0 = 3, X1 = 13, Y0 = 1, Y1 = 14.5, Z0 = 7, Z1 = 9;
  const bands = [ // [y底, y顶, x0, x1]
    [13, 14.5, 4.5, 11.5],   // 顶缘
    [11.5, 13, 3, 13],       // 肩部
    [8, 11.5, 3, 13],        // 盾面
    [5.5, 8, 4, 12],         // 收腰
    [3, 5.5, 5.5, 10.5],     // 下收
    [1, 3, 7, 9],            // 盾尖
  ];
  const uOf = (x) => ((x - X0) / (X1 - X0)) * 16;
  const vOf = (y) => ((Y1 - y) / (Y1 - Y0)) * 16;
  const cubes = bands.map(([yb, yt, bx0, bx1], i) => ({
    name: ['顶缘', '肩部', '盾面', '收腰', '下收', '盾尖'][i],
    from: [bx0, yb, Z0], to: [bx1, yt, Z1],
    faces: {
      north: { t: 'field', uv: [uOf(bx0), vOf(yt), uOf(bx1), vOf(yb)] },
      south: { t: 'field', uv: [uOf(bx0), vOf(yt), uOf(bx1), vOf(yb)] },
      east:  { t: 'gedge', uv: [0, 3, 16, 10] },
      west:  { t: 'gedge', uv: [0, 3, 16, 10] },
      up:    { t: 'gedge', uv: [0, 1, 16, 4] },
      down:  { t: 'gedge', uv: [0, 12, 16, 15] },
    },
  }));
  // 中央金托 + 红晶（凸出于盾面之前，贴图透明角出菱形）
  cubes.push({
    name: '金托',
    from: [5.75, 6.75, 5.5], to: [10.25, 11.25, 7.1],
    faces: {
      north: { t: 'gold', uv: [0, 0, 16, 16] },
      south: { t: 'gold', uv: [0, 0, 16, 16] },
      east:  { t: 'gedge', uv: [0, 3, 16, 10] },
      west:  { t: 'gedge', uv: [0, 3, 16, 10] },
      up:    { t: 'gedge', uv: [0, 1, 16, 4] },
      down:  { t: 'gedge', uv: [0, 12, 16, 15] },
    },
  });
  cubes.push({
    name: '中央红晶',
    from: [6.25, 7.25, 3.8], to: [9.75, 10.75, 5.6],
    faces: {
      north: { t: 'gem', uv: [0, 0, 16, 16] },
      south: { t: 'gem', uv: [0, 0, 16, 16] },
      east:  { t: 'edge', uv: [0, 3, 16, 10] },
      west:  { t: 'edge', uv: [0, 3, 16, 10] },
      up:    { t: 'edge', uv: [0, 1, 16, 4] },
      down:  { t: 'edge', uv: [0, 12, 16, 15] },
    },
  });
  return {
    key: 'C', name: '守护盾徽（金边盾牌+红晶）',
    textures: { field: texShieldField(GEM_RED, GOLD), gold: texGoldPlate(GOLD), gedge: texEdge(GOLD), gem: texGemPlate(GEM_RED), edge: texEdge(GEM_RED) },
    cubes,
  };
})();

/* ---------------- 等距预览渲染（单视图） ---------------- */
const NORMALS = {
  north: [0, 0, -1], south: [0, 0, 1], east: [1, 0, 0],
  west: [-1, 0, 0], up: [0, 1, 0], down: [0, -1, 0],
};
const SHADE = { north: 0.8, south: 0.8, east: 0.6, west: 0.6, up: 1.0, down: 0.5 };

function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
function norm(v) { const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; }
function rotDir(v, rot) {
  const a = (rot.angle * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
  if (rot.axis === 'x') return [v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c];
  if (rot.axis === 'y') return [v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c];
  return [v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]];
}
function rotPoint(p, rot) {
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
      if (cube.rotation) {
        P00v = rotPoint(P00, cube.rotation);
        Euv = rotDir(Eu, cube.rotation);
        Evv = rotDir(Ev, cube.rotation);
        nv = rotDir(NORMALS[dir], cube.rotation);
        cv = rotPoint(cv, cube.rotation);
      }
      faces.push({ P00: P00v, Eu: Euv, Ev: Evv, uv: f.uv, tex: f.t, n: nv, shade: SHADE[dir], center: cv });
    }
  }
  return faces;
}

// 单视图软件渲染（正交投影 + 方向明暗 + 纹理采样含透明混合）
function renderView(texMap, faces, view, S, bg) {
  const rn = norm(view.r), un = norm(view.u), cn = norm(view.c);
  const corners = [];
  for (const x of [0, 16]) for (const y of [0, 16]) for (const z of [0, 16]) corners.push([x, y, z]);
  const pts = corners.map((p) => [dot(p, rn), dot(p, un)]);
  const minSx = Math.min(...pts.map((p) => p[0])), maxSx = Math.max(...pts.map((p) => p[0]));
  const minSy = Math.min(...pts.map((p) => p[1])), maxSy = Math.max(...pts.map((p) => p[1]));
  const PAD = 8;
  const W = Math.ceil((maxSx - minSx) * S) + PAD * 2;
  const H = Math.ceil((maxSy - minSy) * S) + PAD * 2;
  const img = Buffer.alloc(W * H * 4);
  for (let i = 0; i < W * H * 4; i += 4) {
    img[i] = bg[0]; img[i + 1] = bg[1]; img[i + 2] = bg[2]; img[i + 3] = 255;
  }
  const projX = (sx) => PAD + (sx - minSx) * S;
  const projY = (sy) => PAD + (maxSy - sy) * S;
  const visible = faces
    .filter((f) => dot(f.n, cn) > 0.001)
    .sort((a, b) => dot(a.center, cn) - dot(b.center, cn));
  for (const f of visible) {
    const A = [dot(f.P00, rn), dot(f.P00, un)];
    const Bp = [dot(add(f.P00, f.Eu), rn), dot(add(f.P00, f.Eu), un)];
    const Dp = [dot(add(f.P00, f.Ev), rn), dot(add(f.P00, f.Ev), un)];
    const E1 = [Bp[0] - A[0], Bp[1] - A[1]];
    const E2 = [Dp[0] - A[0], Dp[1] - A[1]];
    const det = E1[0] * E2[1] - E2[0] * E1[1];
    if (Math.abs(det) < 1e-9) continue;
    const xs = [A[0], Bp[0], Dp[0], A[0] + E1[0] + E2[0]];
    const ys = [A[1], Bp[1], Dp[1], A[1] + E1[1] + E2[1]];
    const px0 = Math.max(0, Math.floor(projX(Math.min(...xs))) - 1);
    const px1 = Math.min(W - 1, Math.ceil(projX(Math.max(...xs))) + 1);
    const py0 = Math.max(0, Math.floor(projY(Math.max(...ys))) - 1);
    const py1 = Math.min(H - 1, Math.ceil(projY(Math.min(...ys))) + 1);
    const tex = texMap[f.tex];
    const [u1, v1, u2, v2] = f.uv;
    for (let py = py0; py <= py1; py++) {
      for (let px = px0; px <= px1; px++) {
        const cx = minSx + (px + 0.5 - PAD) / S;
        const cy = maxSy - (py + 0.5 - PAD) / S;
        const dx = cx - A[0], dy = cy - A[1];
        const su = (dx * E2[1] - E2[0] * dy) / det;
        const sv = (E1[0] * dy - dx * E1[1]) / det;
        if (su < 0 || su >= 1 || sv < 0 || sv >= 1) continue;
        const tw = tex.size;
        const tx = Math.max(0, Math.min(tw - 1, Math.floor((u1 + su * (u2 - u1)) / 16 * tw)));
        const ty = Math.max(0, Math.min(tw - 1, Math.floor((v1 + sv * (v2 - v1)) / 16 * tw)));
        const ti = (ty * tw + tx) * 4;
        const ii = (py * W + px) * 4;
        const a = tex.data[ti + 3] / 255;
        const sh = f.shade;
        for (let k = 0; k < 3; k++) {
          const lit = Math.min(255, Math.round(tex.data[ti + k] * sh));
          img[ii + k] = Math.round(img[ii + k] * (1 - a) + lit * a);
        }
        img[ii + 3] = 255;
      }
    }
  }
  return { W, H, img };
}

/* ---------------- 组装输出 ---------------- */
const BG = [22, 24, 28];
const VIEWS = [
  { tag: 'gui', view: { c: [-1, 1, -1], r: [-1, 0, 1], u: [1, 2, 1] } },   // 物品栏 45° 视角
  { tag: 'front', view: { c: [0, 0, -1], r: [-1, 0, 0], u: [0, 1, 0] } },  // 正面
];

function renderRow(design, S) {
  const faces = buildFaces(design.cubes);
  return VIEWS.map((v) => renderView(design.textures, faces, v.view, S, BG));
}

function pasteRow(img, W, row, ox0, oy) {
  let ox = ox0;
  for (const view of row) {
    for (let y = 0; y < view.H; y++) {
      const so = (y * view.W) * 4, doff = ((y + oy) * W + ox) * 4;
      view.img.copy(img, doff, so, so + view.W * 4);
    }
    ox += view.W + 24;
  }
}

function main() {
  const designs = [DESIGN_A, DESIGN_B, DESIGN_C];
  fs.mkdirSync(PREVIEWDIR, { recursive: true });

  // 单方案大图：物品栏视角 + 正面（S=34）
  for (const d of designs) {
    const row = renderRow(d, 34);
    const H = Math.max(...row.map((v) => v.H)) + 24;
    const W = row.reduce((acc, r) => acc + r.W, 0) + 24 * (row.length + 1);
    const img = Buffer.alloc(W * H * 4);
    for (let i = 0; i < W * H * 4; i += 4) { img[i] = BG[0]; img[i + 1] = BG[1]; img[i + 2] = BG[2]; img[i + 3] = 255; }
    pasteRow(img, W, row, 24, 12);
    writePNG(path.join(PREVIEWDIR, `charm_option_${d.key}.png`), W, H, img);
  }

  // 对比小图：三行（A/B/C）× 两视图（S=20）
  const rows = designs.map((d) => renderRow(d, 20));
  const W = rows[0].reduce((acc, r) => acc + r.W, 0) + 24 * (rows[0].length + 1);
  const H = rows.reduce((acc, r) => acc + Math.max(...r.map((v) => v.H)), 0) + 24 * (rows.length + 1);
  const img = Buffer.alloc(W * H * 4);
  for (let i = 0; i < W * H * 4; i += 4) { img[i] = BG[0]; img[i + 1] = BG[1]; img[i + 2] = BG[2]; img[i + 3] = 255; }
  let oy = 24;
  for (const row of rows) {
    const rh = Math.max(...row.map((v) => v.H));
    pasteRow(img, W, row, 24, oy + Math.round((rh - Math.max(...row.map((v) => v.H))) / 2));
    oy += rh + 24;
  }
  writePNG(path.join(PREVIEWDIR, 'charm_options.png'), W, H, img);

  for (const d of designs) console.log('方案 ' + d.key + '：' + d.name);
  console.log('已输出 generated-images/charm_option_A|B|C.png 与 charm_options.png');
}

main();

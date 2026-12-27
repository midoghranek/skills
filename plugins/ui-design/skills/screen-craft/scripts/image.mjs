#!/usr/bin/env node
// Two optional checks on a rendered PNG. Node only, no dependencies.
//
//   node image.mjs blur <in.png> <out.png> [width]
//     Shrinks the picture to [width] pixels wide (default 40) and scales it back up.
//     Look at the result: the one thing should still be what you find first.
//
//   node image.mjs contrast <in.png> <x> <y> <w> <h> <text color> [more groups of five]
//     Contrast of a text color against the worst pixel inside a region of the picture.
//     Render the screen with its text hidden first, so the region holds only the background.
//     Coordinates are in image pixels: a 2x screenshot needs CSS pixels times 2.
//     Colors: #rgb, #rgba, #rrggbb, #rrggbbaa.
//
// Reads 8-bit and 16-bit PNG files that are not interlaced. Transparent pixels are placed on white.
import { readFileSync, writeFileSync } from 'node:fs';
import { inflateSync, deflateSync } from 'node:zlib';

const fail = (message) => { console.error(message); process.exit(2); };

function readPng(path) {
  const file = readFileSync(path);
  if (file.length < 8 || file.readUInt32BE(0) !== 0x89504e47 || file.readUInt32BE(4) !== 0x0d0a1a0a) throw new Error(`Not a PNG file: ${path}`);
  let pos = 8, head = null, palette = null, paletteAlpha = null;
  const data = [];
  while (pos + 8 <= file.length) {
    const length = file.readUInt32BE(pos);
    const type = file.toString('latin1', pos + 4, pos + 8);
    const body = file.subarray(pos + 8, pos + 8 + length);
    if (type === 'IHDR') head = { width: body.readUInt32BE(0), height: body.readUInt32BE(4), depth: body[8], kind: body[9], interlace: body[12] };
    else if (type === 'PLTE') palette = body;
    else if (type === 'tRNS') paletteAlpha = body;
    else if (type === 'IDAT') data.push(body);
    else if (type === 'IEND') break;
    pos += 12 + length;
  }
  if (!head) throw new Error(`No image header: ${path}`);
  if (head.interlace) throw new Error('Interlaced PNG files are not supported. Save it again without interlacing.');
  const channels = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[head.kind];
  if (!channels || ![1, 2, 4, 8, 16].includes(head.depth)) throw new Error(`Unsupported PNG format: ${path}`);
  const { width, height, depth, kind } = head;
  const bytesPerPixel = Math.max(1, (channels * depth) >> 3);
  const stride = Math.ceil((width * channels * depth) / 8);
  const raw = inflateSync(Buffer.concat(data));
  if (raw.length < (stride + 1) * height) throw new Error(`Image data is cut short: ${path}`);
  const lines = Buffer.alloc(stride * height);
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)];
    const from = y * (stride + 1) + 1, to = y * stride, up = to - stride;
    for (let i = 0; i < stride; i++) {
      const a = i >= bytesPerPixel ? lines[to + i - bytesPerPixel] : 0;
      const b = y ? lines[up + i] : 0;
      const c = y && i >= bytesPerPixel ? lines[up + i - bytesPerPixel] : 0;
      let add = 0;
      if (filter === 1) add = a;
      else if (filter === 2) add = b;
      else if (filter === 3) add = (a + b) >> 1;
      else if (filter === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); add = pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      else if (filter !== 0) throw new Error(`Bad row filter in ${path}`);
      lines[to + i] = (raw[from + i] + add) & 255;
    }
  }
  // One sample of one pixel, scaled to 0-255 (palette entries stay as indexes).
  const sample = (y, index) => {
    const row = y * stride;
    if (depth === 8) return lines[row + index];
    if (depth === 16) return lines[row + index * 2];
    const bit = index * depth;
    const value = (lines[row + (bit >> 3)] >> (8 - depth - (bit & 7))) & ((1 << depth) - 1);
    return kind === 3 ? value : Math.round((value * 255) / ((1 << depth) - 1));
  };
  const rgb = new Float32Array(width * height * 3);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    let r, g, b, alpha = 255;
    if (kind === 3) {
      const i = sample(y, x);
      if (!palette || i * 3 + 2 >= palette.length) throw new Error(`Bad palette in ${path}`);
      [r, g, b] = [palette[i * 3], palette[i * 3 + 1], palette[i * 3 + 2]];
      if (paletteAlpha && i < paletteAlpha.length) alpha = paletteAlpha[i];
    } else if (kind === 0 || kind === 4) {
      r = g = b = sample(y, x * channels);
      if (kind === 4) alpha = sample(y, x * channels + 1);
    } else {
      [r, g, b] = [sample(y, x * channels), sample(y, x * channels + 1), sample(y, x * channels + 2)];
      if (kind === 6) alpha = sample(y, x * channels + 3);
    }
    const k = alpha / 255, o = (y * width + x) * 3;
    rgb[o] = r * k + 255 * (1 - k); rgb[o + 1] = g * k + 255 * (1 - k); rgb[o + 2] = b * k + 255 * (1 - k);
  }
  return { width, height, rgb };
}

const crcTable = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
const crc = (buffer) => { let c = 0xffffffff; for (const byte of buffer) c = crcTable[(c ^ byte) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
function writePng(path, { width, height, rgb }) {
  const chunk = (type, body) => {
    const out = Buffer.alloc(12 + body.length);
    out.writeUInt32BE(body.length, 0); out.write(type, 4, 'latin1'); body.copy(out, 8);
    out.writeUInt32BE(crc(out.subarray(4, 8 + body.length)), 8 + body.length);
    return out;
  };
  const head = Buffer.alloc(13);
  head.writeUInt32BE(width, 0); head.writeUInt32BE(height, 4); head[8] = 8; head[9] = 2;
  const raw = Buffer.alloc((width * 3 + 1) * height);
  for (let y = 0; y < height; y++) for (let i = 0; i < width * 3; i++) raw[y * (width * 3 + 1) + 1 + i] = Math.max(0, Math.min(255, Math.round(rgb[y * width * 3 + i])));
  writeFileSync(path, Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk('IHDR', head), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}

function blur(image, smallWidth) {
  const { width, height, rgb } = image;
  const sw = Math.max(1, Math.min(smallWidth, width)), sh = Math.max(1, Math.round((height * sw) / width));
  const small = new Float32Array(sw * sh * 3);
  for (let sy = 0; sy < sh; sy++) for (let sx = 0; sx < sw; sx++) {
    const x0 = Math.floor((sx * width) / sw), x1 = Math.max(x0 + 1, Math.floor(((sx + 1) * width) / sw));
    const y0 = Math.floor((sy * height) / sh), y1 = Math.max(y0 + 1, Math.floor(((sy + 1) * height) / sh));
    const sum = [0, 0, 0];
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) for (let k = 0; k < 3; k++) sum[k] += rgb[(y * width + x) * 3 + k];
    for (let k = 0; k < 3; k++) small[(sy * sw + sx) * 3 + k] = sum[k] / ((x1 - x0) * (y1 - y0));
  }
  const out = new Float32Array(width * height * 3);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const fx = Math.max(0, Math.min(sw - 1, ((x + 0.5) * sw) / width - 0.5)), fy = Math.max(0, Math.min(sh - 1, ((y + 0.5) * sh) / height - 0.5));
    const xa = Math.floor(fx), ya = Math.floor(fy), xb = Math.min(sw - 1, xa + 1), yb = Math.min(sh - 1, ya + 1), tx = fx - xa, ty = fy - ya;
    for (let k = 0; k < 3; k++) {
      const top = small[(ya * sw + xa) * 3 + k] * (1 - tx) + small[(ya * sw + xb) * 3 + k] * tx;
      const bottom = small[(yb * sw + xa) * 3 + k] * (1 - tx) + small[(yb * sw + xb) * 3 + k] * tx;
      out[(y * width + x) * 3 + k] = top * (1 - ty) + bottom * ty;
    }
  }
  return { width, height, rgb: out };
}

const parseColor = (input) => {
  let hex = input.replace(/^#/, '');
  if (/^[0-9a-f]{3,4}$/i.test(hex)) hex = [...hex].map((c) => c + c).join('');
  if (!/^([0-9a-f]{6}|[0-9a-f]{8})$/i.test(hex)) throw new Error(`Not a hex color: ${input}`);
  const n = hex.match(/../g).map((h) => parseInt(h, 16));
  return { rgb: n.slice(0, 3), a: n.length === 4 ? n[3] / 255 : 1 };
};
const luminance = (rgb) => {
  const [r, g, b] = rgb.map((v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const toHex = (rgb) => '#' + rgb.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');

// Lowest contrast between the text color and any pixel of the region. Each pixel is averaged
// with its eight neighbors first, because a letter stroke is wider than one pixel.
function worstContrast(image, x, y, w, h, text) {
  const { width, height, rgb } = image;
  if (w < 1 || h < 1 || x < 0 || y < 0 || x + w > width || y + h > height) throw new Error(`Region ${x} ${y} ${w} ${h} is outside the ${width}x${height} picture`);
  let worst = null;
  for (let py = y; py < y + h; py++) for (let px = x; px < x + w; px++) {
    const mean = [0, 0, 0]; let count = 0;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      const qx = px + dx, qy = py + dy;
      if (qx < 0 || qy < 0 || qx >= width || qy >= height) continue;
      for (let k = 0; k < 3; k++) mean[k] += rgb[(qy * width + qx) * 3 + k];
      count++;
    }
    const back = mean.map((v) => v / count);
    const mixed = text.rgb.map((v, k) => v * text.a + back[k] * (1 - text.a));
    const [hi, lo] = [luminance(mixed), luminance(back)].sort((a, b) => b - a);
    const ratio = (hi + 0.05) / (lo + 0.05);
    if (!worst || ratio < worst.ratio) worst = { ratio, x: px, y: py, back };
  }
  return worst;
}

const [command, ...args] = process.argv.slice(2);
try {
  if (command === 'blur' && (args.length === 2 || args.length === 3)) {
    const smallWidth = args[2] === undefined ? 40 : Number(args[2]);
    if (!Number.isInteger(smallWidth) || smallWidth < 1) throw new Error(`Width must be a whole number above zero: ${args[2]}`);
    writePng(args[1], blur(readPng(args[0]), smallWidth));
    console.log(`Wrote ${args[1]}. Open it and check what you find first.`);
  } else if (command === 'contrast' && args.length >= 6 && (args.length - 1) % 5 === 0) {
    const image = readPng(args[0]);
    let failed = false;
    for (let i = 1; i < args.length; i += 5) {
      const [x, y, w, h] = args.slice(i, i + 4).map(Number);
      if (![x, y, w, h].every(Number.isInteger)) throw new Error(`Region must be four whole numbers: ${args.slice(i, i + 4).join(' ')}`);
      const worst = worstContrast(image, x, y, w, h, parseColor(args[i + 4]));
      const verdict = worst.ratio >= 4.5 ? 'pass' : worst.ratio >= 3 ? 'large text and graphics only' : 'FAIL';
      if (worst.ratio < 3) failed = true;
      console.log(`${args[i + 4]} in ${x},${y} ${w}x${h}  ${(Math.floor(worst.ratio * 100) / 100).toFixed(2)}:1  ${verdict}  (worst pixel ${toHex(worst.back)} at ${worst.x},${worst.y})`);
    }
    process.exit(failed ? 1 : 0);
  } else {
    fail("Usage:\n  node image.mjs blur <in.png> <out.png> [width]\n  node image.mjs contrast <in.png> <x> <y> <w> <h> '<text color>' [more groups of five]");
  }
} catch (error) {
  fail(error.message);
}

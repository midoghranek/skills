#!/usr/bin/env node
// WCAG contrast for text/background pairs. No dependencies.
// node contrast.mjs '#667085' '#ffffff' ['#fff8' '#123456' ...]
// Colors: #rgb, #rgba, #rrggbb, #rrggbbaa. A transparent text color is blended over its background.
const parse = (input) => {
  let hex = input.replace(/^#/, '');
  if (/^[0-9a-f]{3,4}$/i.test(hex)) hex = [...hex].map((c) => c + c).join('');
  if (!/^([0-9a-f]{6}|[0-9a-f]{8})$/i.test(hex)) throw new Error(`Not a hex color: ${input}`);
  const n = hex.match(/../g).map((h) => parseInt(h, 16));
  return { rgb: n.slice(0, 3), a: n.length === 4 ? n[3] / 255 : 1 };
};
const luminance = (rgb) => {
  const [r, g, b] = rgb.map((v) => {
    const c = v / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

const args = process.argv.slice(2);
if (!args.length || args.length % 2) {
  console.error("Usage: node contrast.mjs '<text>' '<background>' [more pairs]");
  process.exit(2);
}
let failed = false;
try {
  for (let i = 0; i < args.length; i += 2) {
    const text = parse(args[i]);
    const back = parse(args[i + 1]);
    if (back.a < 1) throw new Error(`Background must be opaque: ${args[i + 1]}`);
    const mixed = text.rgb.map((v, k) => v * text.a + back.rgb[k] * (1 - text.a));
    const [hi, lo] = [luminance(mixed), luminance(back.rgb)].sort((a, b) => b - a);
    const ratio = (hi + 0.05) / (lo + 0.05);
    const verdict = ratio >= 4.5 ? 'pass' : ratio >= 3 ? 'large text and graphics only' : 'FAIL';
    if (ratio < 3) failed = true;
    console.log(`${args[i]} on ${args[i + 1]}  ${(Math.floor(ratio * 100) / 100).toFixed(2)}:1  ${verdict}`);
  }
} catch (error) {
  console.error(error.message);
  process.exit(2);
}
process.exit(failed ? 1 : 0);

// Monmochon film kit — shared helpers (style: monmochon-data/visual-style-brief.md)
const OUT = '#141018';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ss = (a, b, t) => { if (b <= a) return t >= b ? 1 : 0; const x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x); };
const lerp = (a, b, k) => a + (b - a) * k;
const f = (n) => (Math.round(n * 100) / 100).toString();
const P = (pts) => pts.map((p) => `${f(p[0])},${f(p[1])}`).join(' ');
function rng(seed) { let s = seed % 2147483647 || 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
function blinkAt(t, seed = 1, every = 3.7, d = 0.14) {
  // deterministic blinks: one every ~every s, jittered per seed
  const r = rng(seed * 97 + 13);
  let at = r() * every;
  while (at < t + 1) { if (t >= at && t <= at + d) return 1 - Math.sin(((t - at) / d) * Math.PI); at += every * (0.7 + 0.6 * r()); }
  return 1;
}
function mix(c1, c2, k) {
  const a = parseInt(c1.slice(1), 16), b = parseInt(c2.slice(1), 16);
  const ch = (s) => Math.round(lerp((a >> s) & 255, (b >> s) & 255, k));
  return '#' + ((1 << 24) | (ch(16) << 16) | (ch(8) << 8) | ch(0)).toString(16).slice(1);
}
const shade = (c, k = 0.2) => mix(c, '#000000', k);
const tint = (c, k = 0.2) => mix(c, '#ffffff', k);

function defs() {
  return `<defs>
  <filter id="ol" x="-20%" y="-20%" width="140%" height="140%"><feMorphology in="SourceAlpha" operator="dilate" radius="3.5" result="d"/><feFlood flood-color="${OUT}"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="soft" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="soft2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="sil" x="-10%" y="-10%" width="120%" height="120%"><feFlood flood-color="#0b0e14"/><feComposite in2="SourceAlpha" operator="in"/></filter>
  <radialGradient id="glowW"><stop offset="0" stop-color="#ffc37a" stop-opacity=".55"/><stop offset=".5" stop-color="#e8954a" stop-opacity=".16"/><stop offset="1" stop-color="#e8954a" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowC"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".5"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowPhone"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".4"/><stop offset=".35" stop-color="#cfe0ff" stop-opacity=".12"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient>
  <radialGradient id="vig" cx="50%" cy="50%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#05070b" stop-opacity=".6"/></radialGradient>
  <radialGradient id="vigMem" cx="50%" cy="50%" r="70%"><stop offset=".35" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#05070b" stop-opacity=".85"/></radialGradient>
  <pattern id="checkBlue" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#56616d"/><rect width="14" height="3" fill="#6f7b88"/><rect width="3" height="14" fill="#6f7b88"/><rect y="7" width="14" height="1.5" fill="#414a55"/><rect x="7" width="1.5" height="14" fill="#414a55"/></pattern>
  <pattern id="checkOlive" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="16" height="16" fill="#6b6a55"/><rect width="16" height="3" fill="#7d7c66"/><rect width="3" height="16" fill="#7d7c66"/><rect y="8" width="16" height="1.5" fill="#55543f"/></pattern>
  <pattern id="checkLungi" width="18" height="18" patternUnits="userSpaceOnUse"><rect width="18" height="18" fill="#3c4a58"/><rect width="18" height="4" fill="#4b5b6a"/><rect width="4" height="18" fill="#4b5b6a"/><rect y="10" width="18" height="1.5" fill="#2e3945"/></pattern>
  <pattern id="checkBrown" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#6a5545"/><rect width="14" height="3" fill="#7c6553"/><rect width="3" height="14" fill="#7c6553"/></pattern>
  <pattern id="gamchha" width="20" height="20" patternUnits="userSpaceOnUse"><rect width="20" height="20" fill="#3b5157"/><rect width="20" height="5" fill="#58434a"/><rect width="5" height="20" fill="#4a5d4f"/></pattern>
</defs>`;
}

// Lighting looks. Applied in screen space over set + actors.
// Each: list of overlay layers {color, op, blend}
const LOOKS = {
  day: [],
  noon: [{ c: '#fff2d6', o: 0.08, b: 'soft-light' }],
  morning: [{ c: '#cfd8e0', o: 0.10, b: 'multiply' }],
  afternoon: [{ c: '#e8b878', o: 0.16, b: 'soft-light' }],
  evening: [{ c: '#b9784a', o: 0.30, b: 'multiply' }, { c: '#ffb46a', o: 0.12, b: 'soft-light' }],
  dusk: [{ c: '#6d6a8a', o: 0.40, b: 'multiply' }, { c: '#e39a5a', o: 0.10, b: 'soft-light' }],
  night: [{ c: '#23304d', o: 0.80, b: 'multiply' }],
  nightDeep: [{ c: '#18223a', o: 0.88, b: 'multiply' }],
  dawn: [{ c: '#6f7fa6', o: 0.55, b: 'multiply' }, { c: '#f0b8a0', o: 0.10, b: 'soft-light' }],
  nightInsert: [{ c: '#4a5878', o: 0.62, b: 'multiply' }],
  warm: [{ c: '#c99a62', o: 0.45, b: 'multiply' }, { c: '#ffe0b0', o: 0.15, b: 'soft-light' }],
  cold: [{ c: '#3d5a8a', o: 0.78, b: 'multiply' }, { c: '#9fb8e0', o: 0.10, b: 'screen' }],
  lampNight: [{ c: '#33324a', o: 0.62, b: 'multiply' }],
  lampInsert: [{ c: '#6a5446', o: 0.42, b: 'multiply' }],
  kupiNight: [{ c: '#272c44', o: 0.66, b: 'multiply' }],
  desat: [{ c: '#8a8a8a', o: 1, b: 'saturation' }, { c: '#7d8796', o: 0.35, b: 'multiply' }],
};
function look(name) {
  const L = LOOKS[name] || [];
  return L.map((l) => `<rect width="1920" height="1080" fill="${l.c}" opacity="${l.o}" style="mix-blend-mode:${l.b}"/>`).join('');
}

// Camera: world point (cx,cy) to screen centre, zoom z.
function camAt(cam, t, dur, clamp) {
  const k = ss(0, dur, t);
  const z = lerp(cam.z0 ?? cam.z ?? 1, cam.z1 ?? cam.z ?? 1, cam.move === false ? 0 : k);
  let cx = lerp(cam.x0 ?? cam.x ?? 960, cam.x1 ?? cam.x ?? 960, k);
  let cy = lerp(cam.y0 ?? cam.y ?? 540, cam.y1 ?? cam.y ?? 540, k);
  if (clamp) { // keep the frame inside the 1920x1080 set
    cx = z <= 1 ? 960 : cl(cx, 960 / z, 1920 - 960 / z);
    cy = z <= 1 ? 540 : cl(cy, 540 / z, 1080 - 540 / z);
  }
  return { z, cx, cy, tr: `translate(960,540) scale(${f(z)}) translate(${f(-cx)},${f(-cy)})`, pt: (x, y) => [960 + (x - cx) * z, 540 + (y - cy) * z] };
}

// ---- text on screen ----
function captionSVG(text) {
  return `<text x="960" y="1018" text-anchor="middle" font-family="Hind Siliguri" font-weight="600" font-size="56" fill="#ffffff" stroke="${OUT}" stroke-width="9" stroke-linejoin="round" paint-order="stroke">${text}</text>`;
}
function textW(s, size) { return [...s].reduce((a, ch) => a + (/[\u0981-\u0983\u09BC\u09C1-\u09C4\u09CD\u09E2\u09E3]/.test(ch) ? 0 : (/[\u09BE-\u09CC\u09D7]/.test(ch) ? 0.32 : (/\s/.test(ch) ? 0.28 : 0.56))), 0) * size; }
function bubbleSVG(lines, k, box, tip) {
  // box: {x,y} centre in screen px; tip: [x,y] speaker point in screen px; k: seconds since shown, out: seconds left
  const size = 44, lh = 54;
  const w = Math.max(...lines.map((l) => textW(l, size))) + 80, h = lines.length * lh + 44;
  const pop = k.in < 0.12 ? lerp(0.4, 1.08, k.in / 0.12) : k.in < 0.24 ? lerp(1.08, 1, (k.in - 0.12) / 0.12) : (k.out < 0.1 ? lerp(0.6, 1, k.out / 0.1) : 1);
  const { x: cx, y: cy } = box;
  const below = tip[1] > cy;           // tail direction
  const ey = below ? cy + h / 2 - 4 : cy - h / 2 + 4;
  const bx = cl(tip[0], cx - w / 2 + 50, cx + w / 2 - 50);
  let s = `<g transform="translate(${f(cx)},${f(cy)}) scale(${f(pop)}) translate(${f(-cx)},${f(-cy)})">`;
  s += `<path d="M${f(bx - 26)},${f(ey)} L${f(tip[0])},${f(tip[1])} L${f(bx + 12)},${f(ey)} Z" fill="#F8F6F2" stroke="#1C1A24" stroke-width="3" stroke-linejoin="round"/>`;
  s += `<rect x="${f(cx - w / 2)}" y="${f(cy - h / 2)}" width="${f(w)}" height="${f(h)}" rx="32" fill="#F8F6F2" stroke="#1C1A24" stroke-width="3"/>`;
  s += `<rect x="${f(bx - 24)}" y="${f(below ? ey - 8 : ey)}" width="34" height="8" fill="#F8F6F2"/>`;
  lines.forEach((ln, i) => { s += `<text x="${f(cx)}" y="${f(cy - h / 2 + 22 + 40 + i * lh)}" text-anchor="middle" font-family="Hind Siliguri" font-weight="600" font-size="${size}" fill="#1C1A24">${ln}</text>`; });
  return s + '</g>';
}
function cardSVG(text, k) {
  // small dark label with amber edge, top-left-ish band (never over faces)
  const a = Math.min(ss(0, 0.35, k.in), ss(0, 0.35, k.out));
  const size = 40, w = textW(text, size) + 64, h = 70, x = 80, y = 84;
  return `<g opacity="${f(a)}"><rect x="${x}" y="${y}" width="${f(w)}" height="${h}" rx="8" fill="#141C28" fill-opacity=".82" stroke="#FFD166" stroke-width="2.5"/><text x="${f(x + w / 2)}" y="${y + 47}" text-anchor="middle" font-family="Hind Siliguri" font-weight="600" font-size="${size}" fill="#ffffff">${text}</text></g>`;
}

module.exports = { OUT, cl, ss, lerp, f, P, rng, blinkAt, mix, shade, tint, defs, look, LOOKS, camAt, captionSVG, bubbleSVG, cardSVG, textW };

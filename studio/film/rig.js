// Monmochon character rig: flat 2D vector, adult proportions, 3/4 front or back view.
// Local units: a standing adult is about 600 tall; origin = between the feet (stand) or on the seat (sit/floor).
const core = require('./core.js');
const { OUT, f, P, lerp, tint, mix } = core;
const shade = (c, k) => (c && c[0] === '#' ? core.shade(c, k) : c);

// Arm presets: offsets from the shoulder for elbow e and hand h; x is outward (+) / inward (-).
const ARMS = {
  down: { e: [8, 98], h: [10, 192] },
  relax: { e: [4, 96], h: [-6, 186] },
  hold: { e: [14, 100], h: [-44, 150] },       // hands together at the waist
  lap: { e: [16, 96], h: [-30, 150] },          // seated, hands in the lap
  phone: { e: [24, 50], h: [-8, -66] },        // hand at the ear
  chest: { e: [16, 92], h: [-46, 44] },
  face: { e: [18, 84], h: [-44, -30] },
  raise: { e: [56, 26], h: [66, -66] },         // stop gesture
  reach: { e: [42, 62], h: [96, 74] },
  show: { e: [18, 92], h: [-18, 66] },          // holding something out in front
  grip: { e: [14, 90], h: [24, 170] },          // holding a stick at the side
  bar: { e: [22, 70], h: [10, 30] },            // gripping a bar at chest height
  door: { e: [40, 40], h: [74, -10] },          // hand on a door frame
  work: { e: [24, 96], h: [-20, 118] },         // hands busy on a table / machine
  hip: { e: [44, 70], h: [10, 120] },
};

const SKIN_LINE = '#5b4232';

function armPath(a, b, c) { return `M${f(a[0])},${f(a[1])} L${f(b[0])},${f(b[1])} L${f(c[0])},${f(c[1])}`; }

function holdProp(kind, H, side, u, C) {
  const lw = 2.4 * u;
  switch (kind) {
    case 'phone': // the Hero Prop: muted red back
      return `<rect x="${f(H[0] - 9)}" y="${f(H[1] - 26)}" width="18" height="34" rx="4" fill="#8e2f2b" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    case 'phoneScreen':
      return `<rect x="${f(H[0] - 10)}" y="${f(H[1] - 30)}" width="20" height="36" rx="4" fill="#1d2330" stroke="${OUT}" stroke-width="${f(lw)}"/><rect x="${f(H[0] - 7)}" y="${f(H[1] - 27)}" width="14" height="26" rx="2" fill="#bcd0ec"/>`;
    case 'blackphone':
      return `<rect x="${f(H[0] - 9)}" y="${f(H[1] - 26)}" width="18" height="34" rx="4" fill="#1b1c20" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    case 'torch':
      return `<g transform="translate(${f(H[0])},${f(H[1])}) rotate(${side > 0 ? 100 : 80})"><rect x="-10" y="-5" width="34" height="10" rx="2" fill="#2d3238" stroke="${OUT}" stroke-width="${f(lw)}"/><rect x="22" y="-7" width="8" height="14" rx="2" fill="#80878f" stroke="${OUT}" stroke-width="${f(lw)}"/></g>`;
    case 'stick':
      return `<line x1="${f(H[0])}" y1="${f(H[1] - 30)}" x2="${f(H[0] + side * 12)}" y2="0" stroke="${OUT}" stroke-width="${f(10 + 2 * lw)}" stroke-linecap="round"/><line x1="${f(H[0])}" y1="${f(H[1] - 30)}" x2="${f(H[0] + side * 12)}" y2="0" stroke="#6b4a2e" stroke-width="10" stroke-linecap="round"/>`;
    case 'tasbih': {
      let s = '';
      for (let i = 0; i < 12; i++) { const a = (i / 11) * Math.PI; s += `<circle cx="${f(H[0] + Math.sin(a) * 12)}" cy="${f(H[1] + 6 + (1 - Math.cos(a)) * 22)}" r="3.4" fill="#3d2a20"/>`; }
      return s;
    }
    case 'glass':
      return `<path d="M${f(H[0] - 9)},${f(H[1] - 24)} L${f(H[0] + 9)},${f(H[1] - 24)} L${f(H[0] + 7)},${f(H[1] + 6)} L${f(H[0] - 7)},${f(H[1] + 6)} Z" fill="#b9c6c8" fill-opacity=".8" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    case 'book':
      return `<rect x="${f(H[0] - 30)}" y="${f(H[1] - 20)}" width="60" height="40" rx="3" fill="#4c6a80" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    case 'bag':
      return `<path d="M${f(H[0] - 40)},${f(H[1])} L${f(H[0] + 40)},${f(H[1])} L${f(H[0] + 34)},${f(H[1] + 60)} L${f(H[0] - 34)},${f(H[1] + 60)} Z" fill="#7a6a52" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    case 'pouch': // story 003 Hero Prop: red cloth pay pouch, black thick stitches on the strap
      return `<g transform="translate(${f(H[0])},${f(H[1])})"><path d="M-17,-14 L17,-14 L20,20 Q0,27 -20,20 Z" fill="#8e2f2b" stroke="${OUT}" stroke-width="${f(lw)}"/><path d="M-12,-14 Q0,-30 12,-14" stroke="${OUT}" stroke-width="${f(lw + 1.5)}" fill="none"/><path d="M-12,-14 Q0,-30 12,-14" stroke="#6d2522" stroke-width="2.4" fill="none"/><path d="M-5,-25 l3,4 M1,-26 l3,4" stroke="#141018" stroke-width="1.6"/></g>`;
    case 'towel':
      return `<path d="M${f(H[0] - 26)},${f(H[1] - 10)} L${f(H[0] + 26)},${f(H[1] - 10)} L${f(H[0] + 22)},${f(H[1] + 30)} L${f(H[0] - 22)},${f(H[1] + 30)} Z" fill="#efebe2" stroke="${OUT}" stroke-width="${f(lw)}"/><path d="M${f(H[0] - 14)},${f(H[1] + 20)} l14,0" stroke="#3d5a80" stroke-width="2.4"/>`;
    case 'tiffin':
      return `<rect x="${f(H[0] - 16)}" y="${f(H[1] - 6)}" width="32" height="40" rx="5" fill="#a9b0b4" stroke="${OUT}" stroke-width="${f(lw)}"/><path d="M${f(H[0] - 16)},${f(H[1] + 8)} L${f(H[0] + 16)},${f(H[1] + 8)} M${f(H[0] - 16)},${f(H[1] + 22)} L${f(H[0] + 16)},${f(H[1] + 22)}" stroke="#7d868b" stroke-width="2"/><path d="M${f(H[0] - 8)},${f(H[1] - 6)} Q${f(H[0])},${f(H[1] - 22)} ${f(H[0] + 8)},${f(H[1] - 6)}" stroke="#7d868b" stroke-width="3" fill="none"/>`;
    case 'papers':
      return `<rect x="${f(H[0] - 22)}" y="${f(H[1] - 30)}" width="44" height="56" fill="#e8e2d2" stroke="${OUT}" stroke-width="${f(lw)}" transform="rotate(-8,${f(H[0])},${f(H[1])})"/><path d="M${f(H[0] - 14)},${f(H[1] - 16)} l26,-4 M${f(H[0] - 13)},${f(H[1] - 6)} l26,-4 M${f(H[0] - 12)},${f(H[1] + 4)} l20,-3" stroke="#9aa6b0" stroke-width="2"/>`;
    case 'needle':
      return `<path d="M${f(H[0] - 4)},${f(H[1] - 30)} L${f(H[0] + 2)},${f(H[1] + 6)}" stroke="#c9ccd0" stroke-width="2.6"/><path d="M${f(H[0] - 4)},${f(H[1] - 30)} Q${f(H[0] - 40)},${f(H[1] - 10)} ${f(H[0] - 30)},${f(H[1] + 30)}" stroke="#c2a878" stroke-width="2" fill="none"/>`;
    case 'cup':
      return `<path d="M${f(H[0] - 10)},${f(H[1] - 14)} L${f(H[0] + 10)},${f(H[1] - 14)} L${f(H[0] + 8)},${f(H[1] + 6)} L${f(H[0] - 8)},${f(H[1] + 6)} Z" fill="#e8e2d6" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    default: return '';
  }
}

function drawArm(C, side, S, arm, u, sleeveC, sleeve) {
  const lw = 2.6 * u;
  const w = C.male ? 24 : 21;
  const E = [S[0] + side * arm.e[0], S[1] + arm.e[1]];
  const H = [S[0] + side * arm.h[0], S[1] + arm.h[1]];
  const sl = sleeve === 'full' ? 0.86 : sleeve === 'short' ? 0 : 0.5; // part of forearm covered
  const M = [lerp(E[0], H[0], sl), lerp(E[1], H[1], sl)];
  const fw = w * 0.7;
  let s = '';
  // outline first (two widths), then sleeve and skin
  s += `<path d="${armPath(S, E, M)}" stroke="${OUT}" stroke-width="${f(w + 2 * lw)}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
  s += `<path d="M${f(M[0])},${f(M[1])} L${f(H[0])},${f(H[1])}" stroke="${OUT}" stroke-width="${f(fw + 2 * lw)}" stroke-linecap="round" fill="none"/>`;
  if (sleeve === 'short') {
    const U = [lerp(S[0], E[0], 0.55), lerp(S[1], E[1], 0.55)];
    s += `<path d="M${f(U[0])},${f(U[1])} L${f(E[0])},${f(E[1])} L${f(H[0])},${f(H[1])}" stroke="${C.skin}" stroke-width="${f(fw)}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
    s += `<path d="M${f(S[0])},${f(S[1])} L${f(U[0])},${f(U[1])}" stroke="${sleeveC}" stroke-width="${w}" stroke-linecap="round" fill="none"/>`;
  } else {
    s += `<path d="M${f(M[0])},${f(M[1])} L${f(H[0])},${f(H[1])}" stroke="${C.skin}" stroke-width="${f(fw)}" stroke-linecap="round" fill="none"/>`;
    s += `<path d="${armPath(S, E, M)}" stroke="${sleeveC}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
    s += `<path d="${armPath(S, E, M)}" stroke="#000" stroke-opacity=".08" stroke-width="${f(w * 0.45)}" transform="translate(${f(side * w * 0.22)},0)" stroke-linecap="round" fill="none"/>`;
  }
  return { svg: s, H, E };
}
function hand(H, E, u, C) {
  const ang = Math.atan2(H[1] - E[1], H[0] - E[0]) * 180 / Math.PI - 90;
  return `<ellipse cx="${f(H[0])}" cy="${f(H[1])}" rx="${C.male ? 10 : 9}" ry="${C.male ? 12.5 : 11.5}" transform="rotate(${f(ang)},${f(H[0])},${f(H[1])})" fill="${C.skin}" stroke="${OUT}" stroke-width="${f(2.4 * u)}"/>`;
}

// ---------- head ----------
function head(C, st, hc, u) {
  const rx = C.male ? 35 : 33, ry = 41;
  const turn = st.turn ?? 0.35, back = st.view === 'back';
  const dx = turn * rx * 0.38;
  const lw = 2.4 * u;
  const expr = st.expr || 'neutral';
  let s = '';
  const [x, y] = hc;
  // hair / cover behind the head
  if (C.cover && (C.cover.type === 'orna' || C.cover.type === 'ghomta')) {
    s += `<path d="M${f(x - rx - 12)},${f(y + 6)} Q${f(x - rx - 16)},${f(y - ry - 18)} ${f(x)},${f(y - ry - 20)} Q${f(x + rx + 16)},${f(y - ry - 18)} ${f(x + rx + 12)},${f(y + 6)} L${f(x + rx + 10)},${f(y + 48)} L${f(x - rx - 10)},${f(y + 48)} Z" fill="${C.cover.color}"/>`;
  } else if (C.hair === 'plaits') {
    // braids hang behind the shoulders (back) or come forward (front)
  }
  if (C.hair === 'bun' && !C.cover) s += `<circle cx="${f(x - 6 * (turn > 0 ? 1 : -1) * rx * 0.5)}" cy="${f(y + 18)}" r="16" fill="${C.hairColor}"/>`;
  // ears
  if (!back) {
    if (turn < 0.55) s += `<ellipse cx="${f(x - rx + 1)}" cy="${f(y + 2)}" rx="5" ry="8" fill="${shade(C.skin, 0.08)}" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    if (turn > -0.55) s += `<ellipse cx="${f(x + rx - 1)}" cy="${f(y + 2)}" rx="5" ry="8" fill="${shade(C.skin, 0.08)}" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
  }
  // skull / face
  const faceC = back ? (C.hairColor) : C.skin;
  s += `<path d="M${f(x - rx)},${f(y - 4)} Q${f(x - rx)},${f(y - ry)} ${f(x)},${f(y - ry)} Q${f(x + rx)},${f(y - ry)} ${f(x + rx)},${f(y - 4)} Q${f(x + rx - 2)},${f(y + 24)} ${f(x + dx * 0.5)},${f(y + ry)} Q${f(x - rx + 2)},${f(y + 24)} ${f(x - rx)},${f(y - 4)} Z" fill="${faceC}" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
  if (!back) {
    // far-side shade
    const sd = turn >= 0 ? 1 : -1;
    s += `<path d="M${f(x + sd * rx * 0.55)},${f(y - ry + 6)} Q${f(x + sd * (rx - 1))},${f(y - 6)} ${f(x + sd * (rx - 4))},${f(y + 16)} Q${f(x + sd * rx * 0.5)},${f(y + ry - 4)} ${f(x + sd * rx * 0.3)},${f(y + ry - 2)} Q${f(x + sd * rx * 0.8)},${f(y + 6)} ${f(x + sd * rx * 0.55)},${f(y - ry + 6)} Z" fill="#000" opacity=".12"/>`;
    if (C.stubble) s += `<path d="M${f(x - rx + 4)},${f(y + 6)} Q${f(x - rx + 6)},${f(y + 28)} ${f(x + dx * 0.5)},${f(y + ry - 1)} Q${f(x + rx - 6)},${f(y + 28)} ${f(x + rx - 4)},${f(y + 6)} Q${f(x + dx)},${f(y + 30)} ${f(x - rx + 4)},${f(y + 6)} Z" fill="#2a2420" opacity=".28"/>`;
    // eyes
    const open0 = expr === 'tired' || expr === 'sad' ? 0.72 : expr === 'down' ? 0.35 : expr === 'closed' ? 0 : expr === 'dread' ? 1.25 : 1;
    const open = open0 * (st.blink ?? 1);
    const lx = (st.lookX ?? turn * 0.6) * 1.6, ly = (st.lookY ?? (expr === 'down' ? 1 : 0)) * 1.6;
    const ey = y - 2 + (st.bow || 0) * 3;
    for (const sgn of [-1, 1]) {
      const far = (sgn > 0) === (turn > 0) && Math.abs(turn) > 0.05;
      const ex = x + dx + sgn * 11 * (far ? 1 - 0.3 * Math.abs(turn) : 1);
      const erx = 3.8 * (far ? 1 - 0.25 * Math.abs(turn) : 1);
      if (expr === 'dread' && open > 0.08) { // wide eyes: whites, and a soft shadow underneath
        s += `<ellipse cx="${f(ex)}" cy="${f(ey + 0.5)}" rx="${f(erx + 3.2)}" ry="${f(4.4 * open)}" fill="#efe9df"/>`;
        s += `<path d="M${f(ex - erx - 3)},${f(ey + 6.5)} Q${f(ex)},${f(ey + 9.5)} ${f(ex + erx + 3)},${f(ey + 6.5)}" stroke="${SKIN_LINE}" stroke-width="1.3" fill="none" opacity=".75"/>`;
      }
      if (open > 0.08) {
        s += `<ellipse cx="${f(ex + lx)}" cy="${f(ey + ly)}" rx="${f(erx)}" ry="${f(3 * Math.min(open, 1))}" fill="#17110d"/>`;
        if (open > 0.5) s += `<circle cx="${f(ex + lx + 1)}" cy="${f(ey + ly - 1)}" r="0.9" fill="#fff" opacity=".7"/>`;
      }
      // upper lid
      s += `<path d="M${f(ex - erx - 2)},${f(ey - 3 * open + 0.6)} Q${f(ex)},${f(ey - 3 * open - 2.2)} ${f(ex + erx + 2)},${f(ey - 3 * open + 0.6)}" stroke="#1c1512" stroke-width="1.8" fill="none" stroke-linecap="round"/>`;
      // brows
      const inner = expr === 'dread' ? -5.2 : expr === 'sad' || expr === 'worried' ? -3.4 : expr === 'hard' ? 3 : expr === 'soft' ? -1 : 0;
      const lift = expr === 'dread' ? -3 : expr === 'worried' ? -2 : expr === 'surprised' ? -4 : 0;
      const bx0 = ex - sgn * 7, bx1 = ex + sgn * 7; // inner -> outer
      s += `<path d="M${f(bx0)},${f(ey - 11 + inner + lift)} Q${f(ex)},${f(ey - 14 + lift + inner * 0.3)} ${f(bx1)},${f(ey - 11 + lift)}" stroke="${C.browColor || '#1d1714'}" stroke-width="${C.age > 0.6 ? 2.2 : 2.6}" fill="none" stroke-linecap="round"/>`;
      if (C.age > 0.4) s += `<path d="M${f(ex - 4)},${f(ey + 6)} Q${f(ex)},${f(ey + 8)} ${f(ex + 4)},${f(ey + 6)}" stroke="${SKIN_LINE}" stroke-width="1" fill="none" opacity=".7"/>`;
    }
    // nose
    s += `<path d="M${f(x + dx + 1)},${f(y + 2)} L${f(x + dx + 2.5 + 2 * turn)},${f(y + 13)} L${f(x + dx - 2)},${f(y + 14)}" stroke="${SKIN_LINE}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
    // mouth
    const mx = x + dx * 0.9, my = y + 23 + (st.bow || 0) * 2;
    const m = st.mouth || 0;
    if (m > 0.05) {
      s += `<ellipse cx="${f(mx)}" cy="${f(my + 1)}" rx="${f(5.5 - m)}" ry="${f(1 + m * 4)}" fill="#3a1f1c"/>`;
    } else if (expr === 'dread') { // tense, slightly parted lips
      s += `<path d="M${f(mx - 6)},${f(my + 0.5)} Q${f(mx)},${f(my - 1.6)} ${f(mx + 6)},${f(my + 0.5)} Q${f(mx)},${f(my + 3.4)} ${f(mx - 6)},${f(my + 0.5)} Z" fill="#3a1f1c" stroke="#4a2f27" stroke-width="1.2" stroke-linejoin="round"/>`;
    } else if (expr === 'sad' || expr === 'hard' || expr === 'down') {
      s += `<path d="M${f(mx - 6)},${f(my + 1.5)} Q${f(mx)},${f(my - 1)} ${f(mx + 6)},${f(my + 1.5)}" stroke="#4a2f27" stroke-width="1.8" fill="none" stroke-linecap="round"/>`;
    } else if (expr === 'soft' || expr === 'smile') {
      s += `<path d="M${f(mx - 6)},${f(my)} Q${f(mx)},${f(my + 2)} ${f(mx + 6)},${f(my)}" stroke="#4a2f27" stroke-width="1.8" fill="none" stroke-linecap="round"/>`;
    } else {
      s += `<path d="M${f(mx - 6)},${f(my)} L${f(mx + 6)},${f(my)}" stroke="#4a2f27" stroke-width="1.8" stroke-linecap="round"/>`;
    }
    if (C.age > 0.5) s += `<path d="M${f(x + dx - 13)},${f(y + 12)} Q${f(x + dx - 15)},${f(y + 20)} ${f(x + dx - 11)},${f(y + 26)} M${f(x + dx + 13)},${f(y + 12)} Q${f(x + dx + 15)},${f(y + 20)} ${f(x + dx + 11)},${f(y + 26)}" stroke="${SKIN_LINE}" stroke-width="1.1" fill="none" opacity=".75"/>`;
    if (C.beard === 'white') {
      s += `<path d="M${f(x - rx + 3)},${f(y + 2)} Q${f(x - rx + 1)},${f(y + 42)} ${f(x + dx * 0.5)},${f(y + 58)} Q${f(x + rx - 1)},${f(y + 42)} ${f(x + rx - 3)},${f(y + 2)} Q${f(x + rx - 8)},${f(y + 22)} ${f(mx + 10)},${f(my + 4)} Q${f(mx)},${f(my + 8)} ${f(mx - 10)},${f(my + 4)} Q${f(x - rx + 8)},${f(y + 22)} ${f(x - rx + 3)},${f(y + 2)} Z" fill="#e4e0d6" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
      s += `<path d="M${f(mx - 11)},${f(my - 2)} Q${f(mx)},${f(my - 7)} ${f(mx + 11)},${f(my - 2)} Q${f(mx)},${f(my - 3)} ${f(mx - 11)},${f(my - 2)} Z" fill="#e4e0d6" stroke="${OUT}" stroke-width="${f(lw * 0.7)}"/>`;
    }
    if (C.glasses) {
      for (const sgn of [-1, 1]) s += `<circle cx="${f(x + dx + sgn * 11)}" cy="${f(y - 2)}" r="8" fill="#cfe0ee" fill-opacity=".12" stroke="#1d1d1d" stroke-width="1.8"/>`;
      s += `<line x1="${f(x + dx - 3)}" y1="${f(y - 3)}" x2="${f(x + dx + 3)}" y2="${f(y - 3)}" stroke="#1d1d1d" stroke-width="1.8"/>`;
    }
  }
  // hair on top
  const hc2 = C.hairColor;
  if (!C.cover || C.cover.type === 'tupi') {
    if (C.hair === 'short' || C.hair === 'grey' || C.hair === 'messy' || C.cover?.type === 'tupi') {
      s += `<path d="M${f(x - rx - 1)},${f(y - 2)} Q${f(x - rx - 4)},${f(y - ry - 10)} ${f(x + 2)},${f(y - ry - 8)} Q${f(x + rx + 4)},${f(y - ry - 8)} ${f(x + rx + 1)},${f(y - 2)} Q${f(x + rx - 4)},${f(y - ry + 6)} ${f(x + dx + 8)},${f(y - ry + 10)} Q${f(x - 10)},${f(y - ry + 4)} ${f(x - rx + 3)},${f(y - ry + 18)} Q${f(x - rx + 1)},${f(y - 10)} ${f(x - rx - 1)},${f(y - 2)} Z" fill="${hc2}" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
      if (C.hair === 'messy') s += `<path d="M${f(x - 10)},${f(y - ry - 6)} l-6,-9 M${f(x + 4)},${f(y - ry - 8)} l3,-9 M${f(x + 16)},${f(y - ry - 4)} l8,-6" stroke="${hc2}" stroke-width="5" stroke-linecap="round"/>`;
    } else if (C.hair === 'plaits' || C.hair === 'bun') {
      s += `<path d="M${f(x - rx - 1)},${f(y + 4)} Q${f(x - rx - 3)},${f(y - ry - 9)} ${f(x)},${f(y - ry - 8)} Q${f(x + rx + 3)},${f(y - ry - 9)} ${f(x + rx + 1)},${f(y + 4)} Q${f(x + rx - 3)},${f(y - ry + 10)} ${f(x + dx + 2)},${f(y - ry + 6)} Q${f(x - rx + 3)},${f(y - ry + 10)} ${f(x - rx - 1)},${f(y + 4)} Z" fill="${hc2}" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
      s += `<path d="M${f(x + dx + 2)},${f(y - ry - 7)} L${f(x + dx + 2)},${f(y - ry + 6)}" stroke="${shade(hc2, 0.4)}" stroke-width="1.4"/>`;
    }
  }
  if (C.cover?.type === 'tupi') {
    s += `<path d="M${f(x - rx + 1)},${f(y - ry + 10)} Q${f(x - rx + 2)},${f(y - ry - 16)} ${f(x)},${f(y - ry - 16)} Q${f(x + rx - 2)},${f(y - ry - 16)} ${f(x + rx - 1)},${f(y - ry + 10)} Q${f(x)},${f(y - ry + 2)} ${f(x - rx + 1)},${f(y - ry + 10)} Z" fill="${C.cover.color}" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    s += `<path d="M${f(x - rx + 6)},${f(y - ry + 1)} Q${f(x)},${f(y - ry - 5)} ${f(x + rx - 6)},${f(y - ry + 1)}" stroke="#bdb6a6" stroke-width="1.4" fill="none"/>`;
  }
  if (C.cover && (C.cover.type === 'orna' || C.cover.type === 'ghomta')) {
    const cc = C.cover.color, bc = C.cover.border;
    if (!back && C.greyFront) s += `<path d="M${f(x - rx + 6)},${f(y - ry + 12)} Q${f(x + dx)},${f(y - ry + 2)} ${f(x + rx - 6)},${f(y - ry + 12)} Q${f(x + dx)},${f(y - ry + 8)} ${f(x - rx + 6)},${f(y - ry + 12)} Z" fill="#b8b3aa"/>`;
    else if (!back) s += `<path d="M${f(x - rx + 5)},${f(y - ry + 14)} Q${f(x + dx)},${f(y - ry + 3)} ${f(x + rx - 5)},${f(y - ry + 14)} Q${f(x + dx)},${f(y - ry + 9)} ${f(x - rx + 5)},${f(y - ry + 14)} Z" fill="${hc2}"/>`;
    if (back) {
      s += `<path d="M${f(x - rx - 8)},${f(y + 30)} Q${f(x - rx - 12)},${f(y - ry - 14)} ${f(x)},${f(y - ry - 16)} Q${f(x + rx + 12)},${f(y - ry - 14)} ${f(x + rx + 8)},${f(y + 30)} Z" fill="${cc}" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
    } else {
      // band framing the face, falling to both shoulders
      s += `<path d="M${f(x - rx - 9)},${f(y + 40)} Q${f(x - rx - 14)},${f(y - ry - 14)} ${f(x + dx * 0.4)},${f(y - ry - 16)} Q${f(x + rx + 14)},${f(y - ry - 14)} ${f(x + rx + 9)},${f(y + 40)} L${f(x + rx + 1)},${f(y + 34)} Q${f(x + rx + 1)},${f(y - ry + 4)} ${f(x + dx * 0.4)},${f(y - ry + 1)} Q${f(x - rx - 1)},${f(y - ry + 4)} ${f(x - rx - 1)},${f(y + 34)} Z" fill="${cc}" stroke="${OUT}" stroke-width="${f(lw)}"/>`;
      s += `<path d="M${f(x - rx + 1)},${f(y + 30)} Q${f(x - rx + 1)},${f(y - ry + 6)} ${f(x + dx * 0.4)},${f(y - ry + 3)} Q${f(x + rx - 1)},${f(y - ry + 6)} ${f(x + rx - 1)},${f(y + 30)}" stroke="${bc}" stroke-width="3" fill="none"/>`;
    }
  }
  return s;
}

// ---------- body ----------
function figure(C, st, u = 1) {
  const pose = st.pose || 'stand';
  if (pose === 'lie') return lying(C, st, u);
  const lw = 2.6 * u;
  const b = C.build || 1;
  const male = !!C.male;
  const sw = (male ? 58 : 50) * b, wx = (male ? 47 : 40) * b, hw = (male ? 48 : 52) * b;
  const hy = pose === 'stand' ? -300 : -22;
  const floorY = pose === 'sit' ? 150 : pose === 'floor' ? 22 : 0;
  const shY = hy - 180;
  const br = st.breath ?? 1;
  const back = st.view === 'back';
  const top = C.top, bot = C.bottom;
  let s = '';
  const O = `stroke="${OUT}" stroke-width="${f(lw)}"`;
  // ----- lower body -----
  if (pose === 'stand') {
    if (bot.type === 'sari') {
      s += `<path d="M${f(-wx - 4)},${f(hy - 60)} L${f(wx + 4)},${f(hy - 60)} L${f(hw + 30)},-4 Q0,6 ${f(-hw - 26)},-4 Z" fill="${bot.color}" ${O}/>`;
      s += `<path d="M${f(hw * 0.25)},${f(hy - 40)} L${f(hw * 0.4)},-2 M${f(hw * 0.45)},${f(hy - 40)} L${f(hw * 0.7)},-3" stroke="${shade(bot.color, 0.12)}" stroke-width="2.4"/>`;
      if (bot.border) s += `<path d="M${f(-hw - 25)},-8 Q0,2 ${f(hw + 29)},-8" stroke="${bot.border}" stroke-width="6" fill="none"/>`;
      s += `<ellipse cx="-16" cy="2" rx="16" ry="5" fill="${shade(C.skin, 0.2)}"/><ellipse cx="18" cy="2" rx="16" ry="5" fill="${shade(C.skin, 0.25)}"/>`;
    } else {
      const legTop = bot.type === 'salwar' || bot.type === 'pajama' ? hy + 100 : hy + 6;
      if (bot.type === 'lungi') {
        s += `<path d="M${f(-hw - 2)},${f(hy + 4)} L${f(hw + 2)},${f(hy + 4)} L${f(hw + 10)},-38 L${f(-hw - 10)},-38 Z" fill="${bot.fill || bot.color}" ${O}/>`;
        s += `<rect x="-26" y="-40" width="16" height="34" fill="${C.skin}" ${O}/><rect x="10" y="-40" width="16" height="34" fill="${C.skin}" ${O}/>`;
      } else {
        const wide = bot.type === 'salwar' ? 1.15 : 1;
        s += `<path d="M${f(-hw * wide)},${f(legTop)} L${f(-4)},${f(legTop)} L${f(-8)},-10 L${f(-34)},-10 Z" fill="${bot.color}" ${O}/>`;
        s += `<path d="M${f(4)},${f(legTop)} L${f(hw * wide)},${f(legTop)} L${f(34)},-10 L${f(8)},-10 Z" fill="${shade(bot.color, 0.08)}" ${O}/>`;
      }
      s += `<path d="M-40,-8 L-6,-8 L-4,2 L-42,2 Z" fill="${C.shoe || '#3a2c24'}" ${O}/><path d="M6,-8 L40,-8 L42,2 L4,2 Z" fill="${C.shoe || '#3a2c24'}" ${O}/>`;
    }
  } else if (pose === 'sit') {
    const lc = bot.type === 'sari' ? bot.color : (top.type === 'kameez' || top.type === 'panjabi') ? top.color : (bot.fill || bot.color);
    if (bot.type === 'sari') {
      s += `<path d="M${f(-hw - 6)},${f(hy - 14)} Q${f(-hw - 22)},${f(hy + 30)} ${f(-hw - 14)},${f(hy + 52)} L${f(-hw - 22)},${f(floorY - 4)} Q0,${f(floorY + 6)} ${f(hw + 22)},${f(floorY - 4)} L${f(hw + 14)},${f(hy + 52)} Q${f(hw + 22)},${f(hy + 30)} ${f(hw + 6)},${f(hy - 14)} Z" fill="${lc}" ${O}/>`;
      s += `<path d="M0,${f(hy + 50)} L2,${f(floorY - 6)}" stroke="${shade(lc, 0.15)}" stroke-width="2.5"/>`;
      if (bot.border) s += `<path d="M${f(-hw - 5)},${f(floorY - 8)} Q0,${f(floorY)} ${f(hw + 5)},${f(floorY - 8)}" stroke="${bot.border}" stroke-width="6" fill="none"/>`;
    } else {
      const shin = bot.type === 'lungi' ? (bot.fill || bot.color) : bot.color;
      s += `<rect x="-40" y="${f(hy + 30)}" width="32" height="${f(floorY - hy - 40)}" fill="${shin}" ${O}/><rect x="8" y="${f(hy + 30)}" width="32" height="${f(floorY - hy - 40)}" fill="${shade(shin, 0.08)}" ${O}/>`;
      s += `<path d="M${f(-hw - 8)},${f(hy - 12)} L${f(hw + 8)},${f(hy - 12)} Q${f(hw + 20)},${f(hy + 40)} ${f(hw + 10)},${f(hy + 52)} Q${f(hw * 0.5)},${f(hy + 58)} 4,${f(hy + 50)} Q${f(-hw * 0.5)},${f(hy + 58)} ${f(-hw - 10)},${f(hy + 52)} Q${f(-hw - 20)},${f(hy + 40)} ${f(-hw - 8)},${f(hy - 12)} Z" fill="${lc}" ${O}/>`;
      s += `<path d="M2,${f(hy + 8)} L4,${f(hy + 48)}" stroke="${shade(lc, 0.2)}" stroke-width="2.5"/>`;
    }
    s += `<path d="M-44,${f(floorY - 8)} L-6,${f(floorY - 8)} L-4,${f(floorY + 2)} L-46,${f(floorY + 2)} Z" fill="${C.shoe || '#3a2c24'}" ${O}/><path d="M6,${f(floorY - 8)} L44,${f(floorY - 8)} L46,${f(floorY + 2)} L4,${f(floorY + 2)} Z" fill="${C.shoe || '#3a2c24'}" ${O}/>`;
  } else if (pose === 'floor') {
    const lc = bot.type === 'sari' ? bot.color : (top.type === 'kameez' ? top.color : bot.color);
    s += `<path d="M${f(-hw - 64)},${f(floorY)} Q${f(-hw - 70)},${f(hy - 24)} 0,${f(hy - 26)} Q${f(hw + 70)},${f(hy - 24)} ${f(hw + 64)},${f(floorY)} Z" fill="${lc}" ${O}/>`;
    if (bot.type !== 'sari') s += `<path d="M${f(-hw - 50)},${f(floorY - 6)} Q0,${f(floorY - 30)} ${f(hw + 50)},${f(floorY - 6)}" stroke="${shade(bot.color, 0.1)}" stroke-width="16" fill="none" stroke-linecap="round"/>`;
    if (bot.border) s += `<path d="M${f(-hw - 62)},${f(floorY - 4)} L${f(hw + 62)},${f(floorY - 4)}" stroke="${bot.border}" stroke-width="5"/>`;
  }
  if (!back) s += `<rect x="-11" y="${f(hy - 216)}" width="22" height="40" fill="${shade(C.skin, 0.1)}" ${O}/>`;
  // ----- torso (breathing) -----
  s += `<g transform="translate(0,${f(hy)}) scale(1,${f(br)}) translate(0,${f(-hy)})">`;
  const hemY = pose === 'stand' ? (top.type === 'shirt' ? hy + 26 : top.type === 'panjabi' ? hy + 160 : hy + 130) : hy + 4;
  const flare = top.type === 'shirt' ? 6 : 16;
  const tfill = top.fill || top.color;
  if (top.type === 'sari') {
    s += `<path d="M${f(-sw)},${f(shY + 8)} Q0,${f(shY - 8)} ${f(sw)},${f(shY + 8)} L${f(wx + 4)},${f(hy - 50)} L${f(-wx - 4)},${f(hy - 50)} Z" fill="${top.color}" ${O}/>`;
    // pallu diagonal from the far shoulder to the near hip
    if (!back) {
      s += `<path d="M${f(-sw + 6)},${f(shY + 4)} L${f(-sw + 40)},${f(shY - 2)} L${f(wx + 8)},${f(hy - 40)} L${f(wx - 14)},${f(hy - 18)} Z" fill="${tint(top.color, 0.05)}" ${O}/>`;
      if (top.border) s += `<path d="M${f(-sw + 40)},${f(shY - 2)} L${f(wx + 8)},${f(hy - 40)}" stroke="${top.border}" stroke-width="5"/>`;
    }
  } else {
    s += `<path d="M${f(-sw)},${f(shY + 8)} Q0,${f(shY - 8)} ${f(sw)},${f(shY + 8)} L${f(wx + 4)},${f(hy - 70)} L${f(hw + flare)},${f(hemY)} L${f(-hw - flare)},${f(hemY)} L${f(-wx - 4)},${f(hy - 70)} Z" fill="${tfill}" ${O}/>`;
    s += `<path d="M${f(sw * 0.25)},${f(shY + 2)} Q${f(sw * 0.8)},${f(shY + 4)} ${f(sw)},${f(shY + 8)} L${f(wx + 4)},${f(hy - 70)} L${f(hw + flare)},${f(hemY)} L${f(hw * 0.35)},${f(hemY)} Z" fill="#000" opacity=".12"/>`;
    if (!back && (top.type === 'shirt' || top.type === 'panjabi')) {
      s += `<path d="M-11,${f(shY - 4)} L0,${f(shY + 22)} L11,${f(shY - 4)}" stroke="${shade(top.color, 0.3)}" stroke-width="3" fill="none"/>`;
      s += `<line x1="0" y1="${f(shY + 22)}" x2="0" y2="${f(top.type === 'shirt' ? hemY - 4 : shY + 110)}" stroke="${shade(top.color, 0.25)}" stroke-width="2"/>`;
    }
    if (top.belt) s += `<rect x="${f(-wx - 3)}" y="${f(hy - 78)}" width="${f(2 * wx + 6)}" height="14" fill="${top.belt}" ${O}/>`;
    if (top.type === 'kameez' && pose === 'stand') s += `<path d="M${f(-hw - 10)},${f(hy + 40)} L${f(-hw - 14)},${f(hemY)} M${f(hw + 10)},${f(hy + 40)} L${f(hw + 14)},${f(hemY)}" stroke="${shade(top.color, 0.25)}" stroke-width="2"/>`;
  }
  s += `</g>`;
  // ----- orna / ghomta drapes over the shoulders -----
  if (C.cover && (C.cover.type === 'orna' || C.cover.type === 'ghomta')) {
    const cc = C.cover.color;
    const hx = 0, hcy = hy - 240;
    if (back) {
      s += `<path d="M${f(-sw - 12)},${f(shY + 20)} Q${f(-sw - 16)},${f(shY - 40)} ${f(hx)},${f(hcy + 40)} Q${f(sw + 16)},${f(shY - 40)} ${f(sw + 12)},${f(shY + 20)} L${f(sw + 8)},${f(hy - 90)} Q0,${f(hy - 66)} ${f(-sw - 8)},${f(hy - 90)} Z" fill="${cc}" ${O}/>`;
      if (C.cover.border) s += `<path d="M${f(sw + 8)},${f(hy - 90)} Q0,${f(hy - 66)} ${f(-sw - 8)},${f(hy - 90)}" stroke="${C.cover.border}" stroke-width="3" fill="none"/>`;
    } else {
      for (const sg of [-1, 1]) {
        s += `<path d="M${f(sg * 36)},${f(hcy + 26)} Q${f(sg * (sw + 14))},${f(shY - 6)} ${f(sg * (sw + 8))},${f(shY + 30)} L${f(sg * (sw + 2))},${f(hy - 120)} Q${f(sg * (sw - 14))},${f(hy - 112)} ${f(sg * (sw - 26))},${f(hy - 122)} L${f(sg * (sw - 22))},${f(shY + 24)} Q${f(sg * 26)},${f(shY - 8)} ${f(sg * 22)},${f(hcy + 34)} Z" fill="${sg > 0 ? shade(cc, 0.1) : cc}" ${O}/>`;
        if (C.cover.border) s += `<path d="M${f(sg * (sw + 2))},${f(hy - 120)} Q${f(sg * (sw - 14))},${f(hy - 112)} ${f(sg * (sw - 26))},${f(hy - 122)}" stroke="${C.cover.border}" stroke-width="3" fill="none"/>`;
      }
    }
  }
  // plaits (front)
  if (C.hair === 'plaits' && !back) {
    for (const sg of [-1, 1]) {
      const x0 = sg * 24, y0 = hy - 236;
      let p = '';
      for (let i = 0; i < 7; i++) p += `<ellipse cx="${f(x0 + sg * (6 + i * 1.2))}" cy="${f(y0 + 20 + i * 15)}" rx="8" ry="9" fill="${C.hairColor}" ${O}/>`;
      s += p + `<path d="M${f(x0 + sg * 14 - 10)},${f(y0 + 128)} l8,8 l8,-8 l-8,22 Z" fill="${C.ribbon || '#e8e4da'}" ${O}/>`;
    }
  }
  // ----- neck + head -----
  const tilt = st.tilt || 0, bow = st.bow || 0;
  const hcY = hy - 246 + bow * 10;
  s += `<g transform="rotate(${f(tilt)},0,${f(hy - 205)})">${head(C, st, [0, hcY], u)}</g>`;
  if (C.glasses && C.glassString && !back) s += `<path d="M-40,${f(hcY)} Q-42,${f(hcY + 46)} -14,${f(shY + 14)} Q0,${f(shY + 20)} 14,${f(shY + 14)} Q42,${f(hcY + 46)} 40,${f(hcY)}" stroke="#9a948a" stroke-width="1.2" fill="none"/>`;
  // ----- arms + held props -----
  const sleeve = C.sleeve || 'full';
  const sleeveC = top.type === 'sari' ? top.color : (top.fill || top.color);
  const L = st.armL || ARMS.down, R = st.armR || ARMS.down;
  const SL = [-sw + 6, shY + 12], SR = [sw - 6, shY + 12];
  const a1 = drawArm(C, -1, SL, L, u, sleeveC, sleeve), a2 = drawArm(C, 1, SR, R, u, sleeveC, sleeve);
  const pL = st.holdL ? holdProp(st.holdL, a1.H, -1, u, C) : '', pR = st.holdR ? holdProp(st.holdR, a2.H, 1, u, C) : '';
  const behindHead = (a) => a.H[1] < hy - 200;     // phone at the ear: draw over the head
  s += a1.svg + pL + hand(a1.H, a1.E, u, C) + a2.svg + pR + hand(a2.H, a2.E, u, C);
  return s;
}

function lying(C, st, u) {
  // on her side, back to camera, facing the wall; origin = middle of the body on the bed surface
  const lw = 2.6 * u, O = `stroke="${OUT}" stroke-width="${f(lw)}"`;
  const br = st.breath ?? 1;
  let s = `<g transform="scale(1,${f(br)})">`;
  s += `<path d="M-250,0 Q-262,-70 -190,-96 Q-60,-112 40,-86 Q160,-70 240,-40 Q262,-20 250,0 Z" fill="${C.top.color}" ${O}/>`;
  if (C.top.border) s += `<path d="M-240,-6 L246,-6" stroke="${C.top.border}" stroke-width="5"/>`;
  s += `<path d="M-120,-100 Q-40,-80 40,-86" stroke="${shade(C.top.color, 0.15)}" stroke-width="3" fill="none"/>`;
  s += `</g>`;
  // head covered by the sari, toward the left (pillow)
  s += `<ellipse cx="-270" cy="-56" rx="46" ry="40" fill="${C.cover ? C.cover.color : C.hairColor}" ${O}/>`;
  if (C.cover?.border) s += `<path d="M-300,-20 Q-262,-4 -226,-28" stroke="${C.cover.border}" stroke-width="4" fill="none"/>`;
  return s;
}

// ---------- the cast (story 002) ----------
const CAST = {
  rehanaSari: { name: 'রেহানা', skin: '#a87d60', hair: 'bun', hairColor: '#17120f', top: { type: 'sari', color: '#b4b8b8', border: '#8a9296' }, bottom: { type: 'sari', color: '#a9adad', border: '#8a9296' }, cover: { type: 'ghomta', color: '#b4b8b8', border: '#8a9296' }, sleeve: 'full', age: 0.2 },
  rehana: { name: 'রেহানা', skin: '#a87d60', hair: 'bun', hairColor: '#17120f', top: { type: 'kameez', color: '#6a403b' }, bottom: { type: 'salwar', color: '#573532' }, cover: { type: 'orna', color: '#5b6870', border: '#c08a4e' }, sleeve: '34', age: 0.2 },
  rehanaYoung: { skin: '#b08466', hair: 'bun', hairColor: '#17120f', top: { type: 'sari', color: '#7a6a3a', border: '#c9a24e' }, bottom: { type: 'sari', color: '#7a6a3a', border: '#c9a24e' }, cover: { type: 'ghomta', color: '#7a6a3a', border: '#c9a24e' }, sleeve: 'full', age: 0 },
  jobeda: { name: 'জোবেদা', skin: '#9c785e', hair: 'grey', hairColor: '#b8b3aa', greyFront: true, top: { type: 'sari', color: '#ddd6c7', border: '#4c6a4b' }, bottom: { type: 'sari', color: '#d4cdbd', border: '#4c6a4b' }, cover: { type: 'ghomta', color: '#d6cfbf', border: '#4c6a4b' }, glasses: true, glassString: true, sleeve: 'full', age: 1, build: 0.92, browColor: '#6b625a' },
  nasir: { name: 'নাসির', male: true, skin: '#92705a', hair: 'messy', hairColor: '#141414', stubble: true, top: { type: 'shirt', color: '#56616d', fill: 'url(#checkBlue)' }, bottom: { type: 'pants', color: '#2c3038' }, sleeve: 'full', build: 0.86, shoe: '#5a4636' },
  mitu: { name: 'মিতু', skin: '#a98063', hair: 'plaits', hairColor: '#17120f', ribbon: '#e8e4da', top: { type: 'kameez', color: '#e4e0d5', belt: '#3d5a80' }, bottom: { type: 'salwar', color: '#d8d3c6' }, sleeve: 'short', build: 0.88, age: 0 },
  mituHome: { skin: '#a98063', hair: 'plaits', hairColor: '#17120f', ribbon: '#c9c2b2', top: { type: 'kameez', color: '#6f7a5a' }, bottom: { type: 'salwar', color: '#5a634a' }, sleeve: '34', build: 0.88, age: 0 },
  baramama: { name: 'বড় মামা', male: true, skin: '#9a765c', hair: 'grey', hairColor: '#cfcac0', beard: 'white', top: { type: 'panjabi', color: '#d9d2c0' }, bottom: { type: 'lungi', color: '#3c4a58', fill: 'url(#checkLungi)' }, cover: { type: 'tupi', color: '#efebe2' }, sleeve: 'full', age: 1, build: 1.06, browColor: '#d8d3c8' },
  mizan: { name: 'মিজান', male: true, skin: '#9a7559', hair: 'short', hairColor: '#151515', top: { type: 'shirt', color: '#6b6a55', fill: 'url(#checkOlive)' }, bottom: { type: 'pants', color: '#2f3640' }, sleeve: 'full', build: 0.98 },
  rashidma: { skin: '#9e7a5f', hair: 'grey', hairColor: '#2a2522', top: { type: 'sari', color: '#4e6b6b', border: '#c9b48a' }, bottom: { type: 'sari', color: '#46605f', border: '#c9b48a' }, cover: { type: 'ghomta', color: '#4e6b6b', border: '#c9b48a' }, sleeve: 'full', age: 0.6 },
  neighbour: { skin: '#a07a5c', hair: 'bun', hairColor: '#1a1512', top: { type: 'sari', color: '#7d6e5a', border: '#4a5a6a' }, bottom: { type: 'sari', color: '#74664f', border: '#4a5a6a' }, cover: { type: 'ghomta', color: '#7d6e5a', border: '#4a5a6a' }, sleeve: 'full', age: 0.4 },
  cousin1: { male: true, skin: '#94715a', hair: 'short', hairColor: '#151515', top: { type: 'panjabi', color: '#8a9298' }, bottom: { type: 'pajama', color: '#d6d0c2' }, sleeve: 'full' },
  cousin2: { male: true, skin: '#8d6b54', hair: 'short', hairColor: '#151515', stubble: true, top: { type: 'shirt', color: '#6a5545', fill: 'url(#checkBrown)' }, bottom: { type: 'lungi', color: '#3c4a58', fill: 'url(#checkLungi)' }, sleeve: 'full' },
  woman1: { skin: '#a07a5c', hair: 'bun', hairColor: '#1a1512', top: { type: 'sari', color: '#c9c3b6', border: '#8a8a7a' }, bottom: { type: 'sari', color: '#c2bcaf', border: '#8a8a7a' }, cover: { type: 'ghomta', color: '#c9c3b6', border: '#8a8a7a' }, sleeve: 'full', age: 0.5 },
  woman2: { skin: '#9a765c', hair: 'bun', hairColor: '#1a1512', top: { type: 'sari', color: '#5d6873', border: '#a89a7a' }, bottom: { type: 'sari', color: '#56616b', border: '#a89a7a' }, cover: { type: 'ghomta', color: '#5d6873', border: '#a89a7a' }, sleeve: 'full', age: 0.3 },
  // ---- story 003 «শেষ ডাক» ----
  anowara: { name: 'আনোয়ারা', skin: '#a07a5c', hair: 'bun', hairColor: '#1a1512', top: { type: 'sari', color: '#6f7a80', border: '#8a6a4a' }, bottom: { type: 'sari', color: '#66717a', border: '#8a6a4a' }, cover: { type: 'ghomta', color: '#6f7a80', border: '#8a6a4a' }, sleeve: 'full', age: 0.45 },
  rasel: { name: 'রাসেল', male: true, skin: '#9a7559', hair: 'short', hairColor: '#141414', top: { type: 'shirt', color: '#5a6470' }, bottom: { type: 'pants', color: '#2c3038' }, sleeve: 'full', build: 0.9, shoe: '#3a2c24' },
  raselJacket: { name: 'রাসেল', male: true, skin: '#9a7559', hair: 'short', hairColor: '#141414', top: { type: 'shirt', color: '#2f3a46' }, bottom: { type: 'pants', color: '#2c3038' }, sleeve: 'full', build: 0.94, shoe: '#3a2c24' },
  harun: { name: 'হারুন', male: true, skin: '#8f6d55', hair: 'grey', hairColor: '#9a958c', stubble: true, top: { type: 'shirt', color: '#8a8274' }, bottom: { type: 'lungi', color: '#3c4a58', fill: 'url(#checkLungi)' }, sleeve: 'full', age: 0.8, build: 0.92, browColor: '#8a857c' },
  kulsum: { name: 'কুলসুম', skin: '#9c785e', hair: 'bun', hairColor: '#2a2522', top: { type: 'sari', color: '#5e6a5c', border: '#a08a5a' }, bottom: { type: 'sari', color: '#56614f', border: '#a08a5a' }, cover: { type: 'ghomta', color: '#5e6a5c', border: '#a08a5a' }, sleeve: 'full', age: 0.55 },
  bappi: { name: 'বাপ্পী', male: true, skin: '#8e6a52', hair: 'messy', hairColor: '#151515', top: { type: 'shirt', color: '#6a7466' }, bottom: { type: 'pants', color: '#3a3e44' }, sleeve: 'full', build: 0.9 },
  hok: { name: 'হক সাহেব', male: true, skin: '#9a765c', hair: 'grey', hairColor: '#cfcac0', beard: 'white', top: { type: 'panjabi', color: '#d9d2c0' }, bottom: { type: 'pajama', color: '#cfc8b6' }, cover: { type: 'tupi', color: '#efebe2' }, sleeve: 'full', age: 0.9, build: 1.08, browColor: '#d8d3c8' },
  boyBappi: { male: true, skin: '#8e6a52', hair: 'messy', hairColor: '#151515', top: { type: 'shirt', color: '#8a8a7a' }, bottom: { type: 'pants', color: '#4a4e54' }, sleeve: 'short', build: 0.72 },
  boyRasel: { male: true, skin: '#9a7559', hair: 'short', hairColor: '#141414', top: { type: 'shirt', color: '#7a8a9a' }, bottom: { type: 'pants', color: '#3a3e44' }, sleeve: 'short', build: 0.72 },
  anowaraYoung: { skin: '#a88060', hair: 'bun', hairColor: '#17120f', top: { type: 'sari', color: '#7a7a5a', border: '#a07a4a' }, bottom: { type: 'sari', color: '#70704f', border: '#a07a4a' }, cover: { type: 'ghomta', color: '#7a7a5a', border: '#a07a4a' }, sleeve: 'full', age: 0.1 },
  conductor: { male: true, skin: '#8e6a52', hair: 'short', hairColor: '#151515', top: { type: 'shirt', color: '#7a6a55' }, bottom: { type: 'pants', color: '#3a3e44' }, sleeve: 'short', build: 0.88 },
  rehanaMother: { skin: '#9e7a5f', hair: 'grey', hairColor: '#2a2522', top: { type: 'sari', color: '#7a5f4a', border: '#c9b48a' }, bottom: { type: 'sari', color: '#70573f', border: '#c9b48a' }, cover: { type: 'ghomta', color: '#7a5f4a', border: '#c9b48a' }, sleeve: 'full', age: 0.8 },
  man1: { male: true, skin: '#8d6b54', hair: 'short', hairColor: '#151515', top: { type: 'panjabi', color: '#cfc9bb' }, bottom: { type: 'pajama', color: '#cfc9bb' }, cover: { type: 'tupi', color: '#efebe2' }, sleeve: 'full' },
};

module.exports = { figure, ARMS, CAST, holdProp };

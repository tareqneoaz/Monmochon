// Monmochon sets for story 003 «শেষ ডাক». World = 1920×1080, daylight colours;
// the shot's look (core.LOOKS) and light sources set the time of day. No outlines on backgrounds.
const { f, P, rng, mix, shade, tint } = require('./core.js');

const r = (x, y, w, h, c, extra = '') => `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${c}" ${extra}/>`;
const poly = (pts, c, extra = '') => `<polygon points="${P(pts)}" fill="${c}" ${extra}/>`;
function treeMass(x, y, w, h, c, seed) {
  const R = rng(seed ?? Math.round(x * 7 + y));
  let s = '';
  for (let i = 0; i < 9; i++) s += `<ellipse cx="${f(x + R() * w)}" cy="${f(y + R() * h * 0.6)}" rx="${f(w * (0.18 + R() * 0.15))}" ry="${f(h * (0.25 + R() * 0.2))}" fill="${c}"/>`;
  return s;
}
function palmS(x, y, h, lean, c) {
  const tx = x + lean, ty = y - h;
  let s = `<path d="M${f(x - 6)},${f(y)} Q${f(x + lean * 0.3)},${f(y - h * 0.5)} ${f(tx - 3)},${f(ty)} L${f(tx + 3)},${f(ty)} Q${f(x + lean * 0.3 + 9)},${f(y - h * 0.5)} ${f(x + 6)},${f(y)} Z" fill="${c}"/>`;
  for (const [dx, dy] of [[-120, 30], [-90, -25], [-40, -50], [30, -48], [85, -20], [120, 35], [60, 45], [-60, 50]]) s += `<path d="M${f(tx)},${f(ty)} Q${f(tx + dx * 0.5)},${f(ty + dy * 0.6 - 25)} ${f(tx + dx)},${f(ty + dy)} Q${f(tx + dx * 0.55)},${f(ty + dy * 0.6 - 12)} ${f(tx)},${f(ty + 4)} Z" fill="${c}"/>`;
  return s;
}
// fog: soft horizontal veils (screen-space within the set)
function fog(k = 1, y0 = 380) {
  let s = '';
  for (let i = 0; i < 5; i++) s += `<rect x="-200" y="${y0 + i * 90}" width="2320" height="${140 + i * 20}" fill="#dfe3e6" opacity="${f(0.18 * k)}" filter="url(#soft2)"/>`;
  return s + `<rect width="1920" height="1080" fill="#d6dbe0" opacity="${f(0.22 * k)}"/>`;
}
// jute sack, flat-ish lying pile element
function sack(x, y, w, h, rot = 0, c = '#a88d62') {
  return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)})"><path d="M${f(-w / 2)},${f(-h / 2 + 6)} Q0,${f(-h / 2 - 6)} ${f(w / 2)},${f(-h / 2 + 6)} L${f(w / 2 - 4)},${f(h / 2)} Q0,${f(h / 2 + 8)} ${f(-w / 2 + 4)},${f(h / 2)} Z" fill="${c}"/>` +
    `<path d="M${f(-w / 2 + 10)},${f(-h / 6)} L${f(w / 2 - 10)},${f(-h / 6)} M${f(-w / 2 + 10)},${f(h / 6)} L${f(w / 2 - 10)},${f(h / 6)}" stroke="${shade(c, 0.15)}" stroke-width="3"/></g>`;
}

// ---------- H1 Anowara's house: the one room (night, lamp) ----------
// Harun's chouki left (seat ~ y 700, x 300–760), Rasel's cot right (x 1250–1800, mattress top y 676),
// suitcase on the floor centre (x 880–1160, y 860), jute sack pile by the door (left edge), lamp on the shelf (x 960, y 430), mirror on the right wall (x 1180).
function house(o = {}) {
  let s = '';
  s += r(0, 0, 1920, 790, '#b7a88e');                              // lime-washed mud wall
  s += r(0, 600, 1920, 190, '#9a8b72');                            // darker lower band
  s += r(0, 0, 1920, 90, '#5a5148');                               // tin roof underside
  for (let x = 0; x < 1920; x += 48) s += r(x, 0, 6, 90, '#4a423a');
  s += r(0, 86, 1920, 14, '#3e352d');                              // beam
  // door (left): open to the dark yard
  s += r(40, 230, 190, 560, o.day ? '#d9cfb6' : '#141922') + r(28, 218, 214, 14, '#4e3e30') + r(28, 218, 14, 572, '#4e3e30') + r(228, 218, 14, 572, '#4e3e30');
  // window (centre back) with wooden bars
  s += r(560, 260, 240, 200, '#4e3e30') + r(576, 276, 208, 168, o.day ? '#c6d0d2' : '#1b2232');
  for (let i = 1; i < 5; i++) s += r(576 + i * 41.6 - 3, 276, 6, 168, '#3b3028');
  // shelf with the hurricane lamp, a tin box, a calendar-less hook
  s += r(880, 450, 300, 14, '#5d4a3a') + r(890, 464, 10, 24, '#4e3e30') + r(1160, 464, 10, 24, '#4e3e30');
  s += r(1100, 404, 50, 46, '#6c7a80') + r(1100, 404, 50, 8, '#7d8b91');
  if (!o.noLamp) s += `<rect x="948" y="396" width="24" height="10" fill="#3a3530"/><ellipse cx="960" cy="425" rx="20" ry="26" fill="#f0c27a" opacity=".9"/><rect x="944" y="446" width="32" height="6" fill="#3a3530"/><path d="M944,400 Q960,380 976,400" stroke="#3a3530" stroke-width="3" fill="none"/>`;
  // mirror on the wall (right of the shelf)
  s += r(1196, 300, 96, 130, '#5d4a3a') + r(1204, 308, 80, 114, o.day ? '#aebbc0' : '#55606c');
  s += `<path d="M1212,320 L1240,312 M1214,340 L1262,326" stroke="#c9d3d8" stroke-width="3" opacity=".5"/>`;
  // clothes line on the wall pegs with a gamchha
  s += `<path d="M1380,250 Q1560,280 1760,250" stroke="#3a3a3a" stroke-width="2" fill="none"/><path d="M1460,262 L1530,266 L1526,360 L1462,354 Z" fill="url(#gamchha)"/>`;
  // floor (beaten earth) + mat
  s += r(0, 790, 1920, 290, '#8f8170') + r(0, 790, 1920, 8, '#7d705f');
  s += `<path d="M620,900 L1420,900 L1480,1050 L560,1050 Z" fill="#a89464" opacity=".55"/>`;
  // Harun's chouki (left)
  s += r(300, 690, 470, 24, '#6a5240') + r(300, 714, 470, 46, '#5a4434') + r(312, 760, 16, 70, '#4a382a') + r(742, 760, 16, 70, '#4a382a');
  s += `<path d="M310,690 Q450,672 600,684 L600,694 L310,694 Z" fill="#7d6e5e"/>`;
  // Rasel's cot (right), mattress + kantha
  if (!o.noCot) {
    s += r(1250, 700, 560, 22, '#6a5240') + r(1250, 722, 560, 40, '#5a4434') + r(1262, 762, 16, 70, '#4a382a') + r(1782, 762, 16, 70, '#4a382a');
    s += `<path d="M1258,700 L1258,676 Q1258,664 1272,664 L1790,664 Q1804,664 1804,676 L1804,700 Z" fill="#c9c0ae"/>`;     // mattress (toshok)
    s += `<path d="M1258,688 L1804,688" stroke="#b2a894" stroke-width="3"/>`;
    s += `<ellipse cx="1730" cy="660" rx="60" ry="18" fill="#ddd5c4"/>`;
  }
  // jute sack pile by the door (always: her work)
  s += sack(330, 640, 200, 60, -4) + sack(300, 600, 190, 56, 6, '#b09668') + sack(350, 560, 180, 54, -2, '#9e845a');
  return s;
}
house.front = (o = {}) => {
  let s = '';
  if (o.suitcase !== false) {      // the new suitcase on the floor, lid open or shut
    const x = o.scX ?? 1020, y = o.scY ?? 900;
    if (o.scOpen) s += `<g filter="url(#ol)"><path d="M${x - 150},${y - 10} L${x + 150},${y - 10} L${x + 140},${y + 60} L${x - 140},${y + 60} Z" fill="#2e3a48"/><path d="M${x - 140},${y - 6} L${x + 140},${y - 6} L${x + 130},${y + 40} L${x - 130},${y + 40} Z" fill="#1d252e"/><path d="M${x - 150},${y - 10} L${x + 150},${y - 10} L${x + 170},${y - 150} L${x - 130},${y - 150} Z" fill="#3a4858"/>` +
      `<path d="M${x - 110},${y - 4} L${x + 20},${y - 4} L${x + 16},${y + 22} L${x - 106},${y + 22} Z" fill="url(#checkBlue)"/><path d="M${x + 30},${y - 6} L${x + 120},${y - 6} L${x + 114},${y + 20} L${x + 26},${y + 20} Z" fill="#efebe2"/></g>`;
    else s += `<g filter="url(#ol)"><rect x="${x - 120}" y="${y - 150}" width="240" height="160" rx="12" fill="#2e3a48"/><rect x="${x - 120}" y="${y - 150}" width="240" height="20" rx="8" fill="#3a4858"/><path d="M${x - 40},${y - 150} L${x - 40},${y - 176} L${x + 40},${y - 176} L${x + 40},${y - 150}" stroke="#1d252e" stroke-width="10" fill="none"/></g>`;
  }
  if (o.basket) s += basketSVG(o.basket[0], o.basket[1], o.basket[2] || 1);
  return s;
};
house.lights = (o = {}) => (o.day ? [] : [{ x: 960, y: 430, r: 1000, k: o.lamp ?? 0.85 }]);

// the sewing basket: cane, full of jute twine bundles (no outline filter here: the caller wraps it)
function basketSVG(x, y, s = 1) {
  return `<g filter="url(#ol)"><g transform="translate(${f(x)},${f(y)}) scale(${f(s)})"><path d="M-80,-50 L80,-50 L66,10 L-66,10 Z" fill="#9c7a4a"/>` +
    `<path d="M-76,-34 L76,-34 M-72,-18 L72,-18 M-69,-2 L69,-2" stroke="#7d5f36" stroke-width="3"/><ellipse cx="0" cy="-50" rx="80" ry="14" fill="#8a6a3e"/>` +
    `<ellipse cx="-30" cy="-58" rx="30" ry="12" fill="#c2a878"/><ellipse cx="22" cy="-60" rx="34" ry="13" fill="#b89c6a"/><path d="M-50,-60 q20,-10 40,0" stroke="#d6c296" stroke-width="3" fill="none"/></g></g>`;
}

// ---------- R1 the fog crossroads at dawn ----------
// road runs left–right at y 700–900; the side road goes up to the vanishing point at x 1180; bus comes from the right/back.
function crossroads(o = {}) {
  let s = r(0, 0, 1920, 640, '#c4ccd2');
  s += treeMass(0, 260, 760, 320, '#8a968c', 3) + treeMass(1300, 220, 620, 360, '#86928a', 4);
  s += palmS(260, 640, 360, -30, '#7c897e') + palmS(1640, 640, 420, 26, '#76847a');
  // far fields
  s += r(0, 600, 1920, 60, '#a2aa96');
  // shuttered tea stall (left)
  s += poly([[160, 460], [620, 460], [650, 510], [130, 510]], '#6e7a7c') + r(170, 510, 440, 150, '#7a6c58');
  for (let y = 520; y < 650; y += 16) s += r(180, y, 420, 6, '#6a5c4a');
  s += r(640, 600, 200, 16, '#6b5644') + r(650, 616, 10, 44, '#5a4636') + r(820, 616, 10, 44, '#5a4636');   // bench
  // electric pole + wire
  s += r(1460, 200, 12, 470, '#5a5d60') + r(1420, 230, 92, 8, '#5a5d60');
  s += `<path d="M0,250 Q700,290 1466,234 Q1700,214 1920,240" stroke="#4a4a4a" stroke-width="2" fill="none"/>`;
  // road
  s += r(0, 660, 1920, 24, '#9a978e') + r(0, 684, 1920, 230, '#7a7b77') + r(0, 914, 1920, 166, '#a3998a');
  s += poly([[1100, 660], [1260, 660], [1500, 600], [1420, 600]], '#7a7b77');                     // side road into the fog
  for (let x = 60; x < 1920; x += 280) s += r(x, 796, 150, 8, '#d8d4c8', 'opacity=".5"');
  // the bus far in the fog (optional): a dim box with one headlight
  if (o.busFar) {
    const k = o.busFar;                          // 0..1 how close
    const bx = 1460 - 260 * k, by = 600 + 60 * k, sc = 0.35 + 0.65 * k;
    s += `<g opacity="${f(0.35 + 0.5 * k)}"><rect x="${f(bx - 120 * sc)}" y="${f(by - 150 * sc)}" width="${f(240 * sc)}" height="${f(150 * sc)}" rx="${f(10 * sc)}" fill="#4a5a58"/></g>`;
  }
  if (o.bus) {        // the bus stopped at the crossroads (right), door open
    s += r(1180, 380, 800, 330, '#4f6b62', 'rx="18"') + r(1200, 420, 760, 110, '#a9b7b6') ;
    for (let i = 1; i < 7; i++) s += r(1200 + i * 108, 420, 8, 110, '#3d544d');
    s += r(1260, 540, 120, 170, '#22302c') + r(1180, 660, 800, 22, '#3d544d');
    s += `<circle cx="1330" cy="712" r="46" fill="#1d1f20"/><circle cx="1800" cy="712" r="46" fill="#1d1f20"/>`;
  }
  s += fog(o.fog ?? 1, 420);
  return s;
}
crossroads.lights = (o = {}) => {
  const L = [];
  if (o.busFar) { const k = o.busFar, bx = 1460 - 260 * k, by = 600 + 60 * k; L.push({ x: bx, y: by - 40 * (0.35 + 0.65 * k), r: 120 + 260 * k, k: 0.55 + 0.4 * k }); }
  if (o.bus) L.push({ x: 1250, y: 620, r: 260, k: 0.5 });
  return L;
};

// ---------- K1 Kulsum's veranda, 2:30 a.m., kupi on the floor ----------
function veranda(o = {}) {
  let s = r(0, 0, 1920, 1080, '#7b8290');                          // night air
  s += treeMass(0, 60, 1920, 380, '#4f5a52', 9);
  // house front
  s += r(260, 140, 1500, 640, '#a6987e');
  s += poly([[200, 160], [1820, 160], [1760, 110], [260, 110]], '#5a5148');   // tin eave
  for (let x = 260; x < 1760; x += 40) s += r(x, 110, 5, 50, '#4a423a');
  s += r(820, 300, 200, 480, '#2a241e') + r(810, 290, 220, 12, '#4e3e30');   // door, dark inside
  s += r(1240, 330, 200, 170, '#2a241e');
  for (let i = 1; i < 5; i++) s += r(1240 + i * 40 - 3, 330, 6, 170, '#4e3e30');
  for (const x of [300, 760, 1300, 1700]) s += r(x, 160, 26, 620, '#7a6c56');   // posts
  // veranda floor (plinth) + its face
  s += r(220, 760, 1560, 30, '#9c8e74') + r(220, 790, 1560, 70, '#857860');
  // yard / path in front
  s += r(0, 860, 1920, 220, '#77705f');
  s += `<path d="M0,980 Q600,940 1100,960 Q1500,980 1920,940" stroke="#8a8270" stroke-width="40" fill="none" opacity=".6"/>`;
  return s;
}
veranda.front = (o = {}) => o.kupi ? `<g filter="url(#ol)"><path d="M${o.kupi[0] - 16},${o.kupi[1]} L${o.kupi[0] + 16},${o.kupi[1]} L${o.kupi[0] + 10},${o.kupi[1] - 26} L${o.kupi[0] - 10},${o.kupi[1] - 26} Z" fill="#6a6a6a"/><rect x="${o.kupi[0] - 2}" y="${o.kupi[1] - 34}" width="4" height="8" fill="#3a3a3a"/></g><path d="M${o.kupi[0]},${o.kupi[1] - 60} q10,14 0,26 q-10,-12 0,-26 Z" fill="#ffd27a"/>` : '';
veranda.lights = (o = {}) => (o.kupi ? [{ x: o.kupi[0], y: o.kupi[1] - 46, r: 640, k: 0.95 }] : []);

// ---------- M1 Hok Rice Mill: office veranda, morning ----------
function mill(o = {}) {
  let s = r(0, 0, 1920, 1080, '#c9ccc6');
  s += r(0, 0, 1920, 120, '#8a9096');
  // mill shed behind (corrugated)
  s += r(1100, 120, 820, 560, '#8d9498');
  for (let x = 1100; x < 1920; x += 30) s += r(x, 120, 8, 560, '#7d8488');
  s += r(1300, 360, 380, 320, '#3a3d40');                            // shed opening
  for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) s += sack(1350 + i * 90, 640 - j * 50, 96, 50, (i + j) % 2 ? 3 : -3, '#b8a27a');
  // office building (left) + veranda
  s += r(0, 160, 1080, 620, '#b8ae98');
  s += poly([[0, 170], [1120, 170], [1100, 130], [0, 130]], '#6a625a');
  s += r(380, 300, 180, 480, '#4a3c30') + r(700, 330, 240, 180, '#3a4048');
  for (let i = 1; i < 6; i++) s += r(700 + i * 40 - 3, 330, 6, 180, '#5a5048');
  for (const x of [120, 640, 1040]) s += r(x, 170, 28, 610, '#8a7c66');
  s += r(0, 760, 1120, 30, '#a59880') + r(0, 790, 1120, 60, '#8a7e6a');
  s += r(0, 850, 1920, 230, '#a69c88');                              // yard
  // a plain board, no text, by the door
  s += r(580, 240, 240, 44, '#e7e2d4');
  return s;
}
mill.front = (o = {}) => o.chair ? `<g filter="url(#ol)"><rect x="${o.chair[0] - 60}" y="${o.chair[1] - 10}" width="120" height="16" fill="#6a5240"/><rect x="${o.chair[0] - 56}" y="${o.chair[1] - 110}" width="12" height="230" fill="#5a4434"/><rect x="${o.chair[0] + 44}" y="${o.chair[1]}" width="12" height="120" fill="#5a4434"/><rect x="${o.chair[0] - 56}" y="${o.chair[1]}" width="12" height="120" fill="#5a4434"/></g>` : '';

// ---------- T1 police station gate (no insignia) ----------
function thana(o = {}) {
  let s = r(0, 0, 1920, 640, '#cfd4d2');
  s += treeMass(1200, 120, 720, 380, '#7f8d70', 11);
  s += r(0, 300, 1920, 360, '#c2b8a2') + r(0, 290, 1920, 16, '#a59a84');       // boundary wall
  s += r(660, 220, 60, 440, '#8a8272') + r(1200, 220, 60, 440, '#8a8272');      // gate pillars
  s += r(720, 300, 480, 360, '#3e4448');                                       // gate open: courtyard beyond
  for (let x = 720; x < 1200; x += 40) s += r(x, 300, 6, 40, '#5a6064');
  s += r(0, 660, 1920, 420, '#a69c88') + r(0, 660, 1920, 12, '#8a826e');
  return s;
}

// ---------- H2 Anowara's doorstep, a week later, afternoon ----------
function doorstep(o = {}) {
  let s = r(0, 0, 1920, 1080, '#c9d0cc');
  s += treeMass(1100, 80, 820, 420, '#7d8b6f', 13) + palmS(1700, 620, 420, 30, '#66755a');
  s += r(0, 60, 1200, 700, '#b7a88e') + poly([[0, 80], [1260, 80], [1220, 30], [0, 30]], '#5a5148');
  for (let x = 0; x < 1220; x += 40) s += r(x, 30, 5, 50, '#4a423a');
  s += r(380, 220, 240, 540, '#2a241e') + r(368, 208, 264, 14, '#4e3e30') + r(368, 208, 14, 552, '#4e3e30') + r(618, 208, 14, 552, '#4e3e30');
  s += r(0, 740, 1260, 30, '#a59880') + r(0, 770, 1260, 60, '#8a7e6a');
  s += r(0, 830, 1920, 250, '#b2a487');
  const R = rng(21); for (let i = 0; i < 50; i++) s += `<ellipse cx="${f(R() * 1920)}" cy="${f(860 + R() * 200)}" rx="${f(2 + R() * 4)}" ry="${f(1 + R() * 2)}" fill="#9a8a6e" opacity=".5"/>`;
  s += sack(760, 720, 220, 64, 4) + sack(800, 680, 200, 60, -3, '#b09668');
  return s;
}

module.exports = { house, crossroads, veranda, mill, thana, doorstep, basketSVG, sack };

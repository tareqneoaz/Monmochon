// Monmochon sets for story 002. World = 1920×1080, drawn in daylight colours;
// the shot's look (core.LOOKS) and light sources set the time of day. No outlines on backgrounds.
const { f, P, rng, mix, shade, tint, lerp } = require('./core.js');

const r = (x, y, w, h, c, extra = '') => `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${c}" ${extra}/>`;
const poly = (pts, c, extra = '') => `<polygon points="${P(pts)}" fill="${c}" ${extra}/>`;

function bars(x, y, w, h, n, c) { let s = ''; for (let i = 1; i < n; i++) s += r(x + (w * i) / n - 3, y, 6, h, c); return s; }
function plank(x, y, w, h, c) { return r(x, y, w, h, c) + r(x, y, w, 3, tint(c, 0.15)) + r(x, y + h - 4, w, 4, shade(c, 0.2)); }
function treeMass(x, y, w, h, c) {
  const R = rng(Math.round(x * 7 + y));
  let s = '';
  for (let i = 0; i < 9; i++) s += `<ellipse cx="${f(x + R() * w)}" cy="${f(y + R() * h * 0.6)}" rx="${f(w * (0.18 + R() * 0.15))}" ry="${f(h * (0.25 + R() * 0.2))}" fill="${c}"/>`;
  return s;
}
function banana(x, y, s0 = 1, c = '#6e7d5c') {
  let s = `<rect x="${f(x - 8 * s0)}" y="${f(y - 220 * s0)}" width="${f(16 * s0)}" height="${f(220 * s0)}" fill="${shade(c, 0.15)}"/>`;
  for (const [dx, dy, rot] of [[-90, -260, -30], [80, -270, 25], [-60, -330, -60], [50, -340, 55], [0, -360, 5]]) s += `<ellipse cx="${f(x + dx * s0)}" cy="${f(y + dy * s0)}" rx="${f(110 * s0)}" ry="${f(26 * s0)}" transform="rotate(${rot},${f(x + dx * s0)},${f(y + dy * s0)})" fill="${c}"/>`;
  return s;
}
function palmS(x, y, h, lean, c) {
  const tx = x + lean, ty = y - h;
  let s = `<path d="M${f(x - 6)},${f(y)} Q${f(x + lean * 0.3)},${f(y - h * 0.5)} ${f(tx - 3)},${f(ty)} L${f(tx + 3)},${f(ty)} Q${f(x + lean * 0.3 + 9)},${f(y - h * 0.5)} ${f(x + 6)},${f(y)} Z" fill="${c}"/>`;
  for (const [dx, dy] of [[-120, 30], [-90, -25], [-40, -50], [30, -48], [85, -20], [120, 35], [60, 45], [-60, 50]]) s += `<path d="M${f(tx)},${f(ty)} Q${f(tx + dx * 0.5)},${f(ty + dy * 0.6 - 25)} ${f(tx + dx)},${f(ty + dy)} Q${f(tx + dx * 0.55)},${f(ty + dy * 0.6 - 12)} ${f(tx)},${f(ty + 4)} Z" fill="${c}"/>`;
  return s;
}

function machine(o = {}) {
  let s = '';
    s += r(600, 700, 420, 22, '#5d4332') + r(612, 722, 396, 58, '#6a4c38');   // top + drawer panel
    s += r(640, 740, 140, 26, '#5d4332') + r(840, 740, 140, 26, '#5d4332');
    s += `<path d="M640,780 L670,780 L700,920 L660,920 Z M980,780 L950,780 L920,920 L960,920 Z" fill="#2b2b2e"/>`;  // iron legs
    s += r(700, 880, 220, 20, '#2b2b2e') + `<circle cx="810" cy="850" r="44" fill="none" stroke="#2b2b2e" stroke-width="10"/>`;  // treadle + flywheel
    // machine body
    s += `<path d="M690,700 L690,620 Q690,592 718,592 L900,592 Q924,592 924,616 L924,646 L800,646 L800,700 Z" fill="#26272b"/>`;
    s += r(690, 680, 40, 20, '#26272b') + r(704, 606, 120, 6, '#b9a46a', 'opacity=".8"');
    s += `<circle cx="944" cy="632" r="38" fill="none" stroke="#3a3b40" stroke-width="9"/><circle cx="944" cy="632" r="8" fill="#3a3b40"/>`;
    // cloth under the needle
    s += `<path d="M700,698 L820,694 L840,704 L700,706 Z" fill="${o.cloth || '#8a7a9a'}"/>`;
  
  return s;
}

// ---------- L01 Rehana's room ----------
function room(o = {}) {
  const night = !!o.night;
  let s = '';
  s += r(0, 0, 1920, 780, '#c9bca4');                       // plastered wall
  s += r(0, 540, 1920, 240, '#8c9792') + r(0, 536, 1920, 6, '#7a8580');     // painted lower band
  s += r(0, 0, 1920, 70, '#4b4139');                         // roof beam
  for (let x = 40; x < 1920; x += 160) s += r(x, 0, 14, 70, '#3b332c');
  // window with bars and shutters
  const sky = night ? '#1b2436' : '#bfcdd2';
  s += r(170, 240, 290, 290, '#5a4636') + r(190, 260, 250, 250, sky);
  if (!night) s += treeMass(180, 380, 270, 150, '#8a9a7a');
  s += bars(190, 260, 250, 250, 6, '#3b3b3b');
  s += r(110, 250, 70, 270, '#6d5a47') + r(450, 250, 70, 270, '#6d5a47');
  // shelf with Mitu's books
  s += plank(560, 330, 220, 16, '#6b5644');
  [[570, '#4c6a80'], [600, '#7d8a6a'], [628, '#a08a6a'], [655, '#5d6b7a'], [690, '#8a7a5a']].forEach(([x, c], i) => { s += r(x, 250 + (i % 2) * 8, 24, 80 - (i % 2) * 8, c); });
  // doorway to the courtyard (right)
  s += r(1690, 250, 170, 530, night ? '#151a24' : '#d9cfb6') + r(1680, 240, 190, 14, '#5a4636') + r(1680, 240, 14, 540, '#5a4636') + r(1856, 240, 14, 540, '#5a4636');
  if (!night) s += r(1700, 600, 150, 180, '#b5a588');
  s += `<path d="M1694,256 Q1730,420 1700,620 L1780,620 Q1760,420 1760,256 Z" fill="#5f7a7a" opacity=".9"/>`;  // curtain
  // floor
  s += r(0, 780, 1920, 300, '#a1968a') + r(0, 780, 1920, 8, '#8a8073');
  s += `<path d="M240,880 L900,880 L960,1040 L180,1040 Z" fill="#b39b74" opacity=".55"/>`; // jute mat
  // chouki (bed)
  if (!o.noBed) {
    s += r(1160, 690, 520, 26, '#6a5240') + r(1160, 716, 520, 54, '#5a4434');
    s += r(1170, 770, 18, 80, '#4a382a') + r(1652, 770, 18, 80, '#4a382a');
    s += `<path d="M1180,690 Q1300,660 1440,676 L1440,692 L1180,692 Z" fill="#8f7d6a"/>`;   // kantha
    s += `<ellipse cx="1600" cy="676" rx="70" ry="22" fill="#d8d0bf"/>`;
  }
  // tin trunk, corner
  if (!o.noTrunk) {
    s += r(1440, 812, 250, 120, '#5e7682') + r(1440, 812, 250, 26, '#6c8692') + r(1440, 860, 250, 6, '#4b616c');
    s += r(1552, 836, 26, 26, '#b8a374') + r(1440, 928, 250, 6, '#3d4d55');
  }
  if (!o.noMachine && !o.atMachine) s += machine(o);
  if (o.mat) s += `<path d="M300,900 L1100,900 L1150,1010 L250,1010 Z" fill="#9b8a64"/>`;
  return s;
}
room.front = (o = {}) => (o.atMachine ? machine(o) : '') + (o.trunkOpen ? '' : '');
room.lights = (o = {}) => (o.night ? [{ x: 960, y: 120, r: 900, k: o.bulb ?? 0.75 }] : []);

// ---------- L02 courtyard: veranda view ----------
function courtyard(o = {}) {
  let s = '';
  s += r(0, 0, 1920, 600, '#c7d1d3');
  s += treeMass(1000, 250, 900, 330, '#7d8b6f') + treeMass(1300, 160, 600, 300, '#6f7e63');
  s += palmS(1520, 560, 380, 40, '#5f6e55') + palmS(1150, 560, 320, -30, '#66755a');
  // neighbour roof beyond the fence
  s += poly([[1380, 520], [1560, 440], [1760, 520]], '#7d7a72') + r(1400, 520, 340, 60, '#8c857a');
  // bamboo fence along the back
  s += r(1050, 500, 870, 290, '#a48d62');
  for (let x = 1050; x < 1920; x += 22) s += r(x, 500, 4, 290, '#8a7550');
  s += r(1050, 560, 870, 8, '#8a7550') + r(1050, 700, 870, 8, '#8a7550');
  // house + veranda (left)
  s += r(0, 0, 1060, 700, '#b8ab92');
  s += r(0, 0, 1100, 120, '#5a5048') + poly([[0, 120], [1100, 120], [1120, 150], [0, 150]], '#4a423b');
  for (let x = 0; x < 1100; x += 18) s += `<line x1="${x}" y1="120" x2="${x + 6}" y2="150" stroke="#3e3731" stroke-width="3"/>`;
  s += r(140, 330, 170, 370, '#3d322a') + r(130, 320, 190, 12, '#5a4636');                 // door
  s += r(560, 360, 170, 170, '#2f2a26') + bars(560, 360, 170, 170, 6, '#5a4636') + `<rect x="556" y="356" width="178" height="178" fill="none" stroke="#5a4636" stroke-width="8"/>`;
  for (const x of [420, 860, 1040]) s += r(x, 150, 34, 550, '#8a7c66') + r(x, 150, 10, 550, '#a29379');
  s += r(0, 690, 1110, 24, '#a59880') + r(0, 714, 1110, 40, '#8a7e6a');                   // veranda floor + face
  s += r(560, 754, 300, 22, '#9a8d76') + r(540, 776, 340, 22, '#8a7e6a');                 // steps
  // cot (chouki) on the veranda
  if (o.cot !== false) {
    s += r(180, 610, 400, 20, '#6a5240') + r(180, 630, 400, 30, '#5a4434') + r(192, 660, 14, 32, '#4a382a') + r(552, 660, 14, 32, '#4a382a');
    s += r(190, 598, 380, 14, '#a99a86');
  }
  // yard
  s += r(0, 750, 1920, 330, '#b6a588');
  const R = rng(5); for (let i = 0; i < 60; i++) s += `<ellipse cx="${f(R() * 1920)}" cy="${f(800 + R() * 280)}" rx="${f(2 + R() * 4)}" ry="${f(1 + R() * 2)}" fill="#9a8a6e" opacity=".5"/>`;
  // tube well
  s += r(1640, 640, 22, 160, '#4a5258') + r(1600, 630, 90, 22, '#4a5258') + `<path d="M1690,640 L1760,612" stroke="#4a5258" stroke-width="10" stroke-linecap="round"/>` + r(1600, 790, 110, 20, '#8e8a80');
  s += banana(1850, 800, 0.9);
  // clothesline
  s += `<path d="M1060,300 Q1300,340 1580,310" stroke="#3a3a3a" stroke-width="2" fill="none"/>` + `<path d="M1150,318 L1215,322 L1210,420 L1152,414 Z" fill="url(#gamchha)"/>` + `<path d="M1300,326 L1400,328 L1396,400 L1304,396 Z" fill="#8a8274"/>`;
  if (o.mat) s += `<path d="M640,880 L1320,880 L1380,990 L580,990 Z" fill="#a89464"/><path d="M640,880 L1320,880 L1380,990 L580,990 Z" fill="none" stroke="#8a7550" stroke-width="4"/>`;
  return s;
}
courtyard.front = (o = {}) => {
  if (!o.fenceFront) return '';
  let s = r(1050, 640, 870, 150, '#a48d62');
  for (let x = 1050; x < 1920; x += 22) s += r(x, 640, 4, 150, '#8a7550');
  return s + r(1050, 700, 870, 8, '#8a7550');
};
courtyard.lights = (o = {}) => (o.night ? [{ x: 300, y: 200, r: 900, k: 0.8 }] : []);

// ---------- L02 courtyard: fence view (neighbour side) ----------
function fenceYard(o = {}) {
  let s = r(0, 0, 1920, 560, '#c9d2d2');
  s += treeMass(0, 200, 1920, 360, '#7f8d70') + palmS(400, 520, 360, -40, '#66755a') + palmS(1500, 520, 400, 30, '#5f6e55');
  s += poly([[700, 470], [900, 390], [1100, 470]], '#7d7a72') + r(720, 470, 360, 90, '#8c857a');
  // neighbour's line
  s += `<path d="M300,330 Q900,380 1600,340" stroke="#3a3a3a" stroke-width="2" fill="none"/>`;
  [[420, '#7a8a9a'], [560, '#b0a48a'], [1180, '#6a7a6a'], [1320, '#9a8a7a']].forEach(([x, c]) => { s += `<path d="M${x},${342 + (x - 300) * 0.03} L${x + 90},${344 + (x - 300) * 0.03} L${x + 86},${460} L${x + 4},${456} Z" fill="${c}"/>`; });
  s += r(0, 560, 1920, 240, '#b2a083');
  return s;
}
fenceYard.front = (o = {}) => {            // drawn after people standing beyond the fence
  let s = r(0, 600, 1920, 230, '#a48d62');
  for (let x = 0; x < 1920; x += 22) s += r(x, 600, 4, 230, '#8a7550');
  s += r(0, 640, 1920, 8, '#8a7550') + r(0, 760, 1920, 8, '#8a7550');
  s += r(0, 830, 1920, 250, '#b6a588');
  // tube well and bucket
  s += r(300, 760, 22, 170, '#4a5258') + r(260, 750, 90, 22, '#4a5258') + `<path d="M350,760 L420,732" stroke="#4a5258" stroke-width="10" stroke-linecap="round"/>` + r(258, 920, 130, 22, '#8e8a80');
  s += `<path d="M420,960 L470,960 L462,1010 L428,1010 Z" fill="#6a7d8a"/>`;
  s += banana(1780, 900, 1.0);
  if (o.coffin) {
    s += r(640, 840, 40, 120, '#5a4434') + r(1240, 840, 40, 120, '#5a4434');
    s += r(600, 790, 720, 70, '#7a5f45');
    s += `<path d="M590,790 Q960,740 1330,790 L1336,830 Q960,800 584,830 Z" fill="#e9e6de"/>`;
  }
  return s;
};

// ---------- L04 Jobeda's room ----------
function jroom(o = {}) {
  let s = r(0, 0, 1920, 780, '#9a907e') + r(0, 0, 1920, 60, '#3b332c');
  s += r(0, 560, 1920, 220, '#7d8580');
  // window, right: yard-bulb light comes through it
  s += r(1420, 260, 260, 260, '#5a4636') + r(1440, 280, 220, 220, o.dawn ? '#5a6a8a' : '#2a2f3a') + bars(1440, 280, 220, 220, 5, '#3b3b3b');
  // bed (khat)
  s += r(560, 640, 860, 30, '#5d4332') + r(560, 670, 860, 70, '#4e382a');
  s += r(570, 520, 22, 260, '#4e382a') + r(1388, 520, 22, 260, '#4e382a');
  s += `<path d="M590,640 Q900,612 1390,630 L1390,646 L590,646 Z" fill="#cfc8b8"/>`;
  s += `<ellipse cx="680" cy="626" rx="86" ry="26" fill="#e2dccd"/>`;
  s += r(0, 780, 1920, 300, '#8a8070');
  if (o.trunk) s += r(1460, 820, 240, 110, '#5e7682') + r(1460, 820, 240, 24, '#6c8692') + r(1566, 842, 24, 24, '#b8a374');
  if (o.lamp) s += `<ellipse cx="1300" cy="600" rx="16" ry="10" fill="#e8b45a"/>` + r(1294, 600, 12, 30, '#6a5a3a');
  return s;
}
jroom.front = (o = {}) => (o.doorFrame ? r(0, 0, 210, 1080, '#3a2e26') + r(170, 0, 40, 1080, '#4a3c30') + r(0, 0, 1920, 40, '#3a2e26') : '');
jroom.lights = (o = {}) => [
  ...(o.dawn ? [] : [{ x: 1520, y: 420, r: 260, k: 0.4, poly: [[1440, 300], [1660, 300], [1430, 640], [1010, 640]] }]),
  ...(o.lamp ? [{ x: 1300, y: 600, r: 700, k: 0.85 }] : []),
];

// ---------- L05 bus stand ----------
function busStand(o = {}) {
  let s = r(0, 0, 1920, 620, '#cdd3cf');
  s += treeMass(0, 180, 700, 320, '#7f8d70') + treeMass(1300, 150, 620, 360, '#7a886b');
  for (let x = 120; x < 1920; x += 520) s += r(x, 120, 10, 520, '#5a5a5a');
  s += `<path d="M0,170 Q400,200 800,175 Q1200,150 1920,182" stroke="#3a3a3a" stroke-width="2" fill="none"/>`;
  // shop row (far side)
  s += r(0, 420, 1920, 220, '#a89b84');
  // tea stall (left)
  s += poly([[60, 400], [640, 400], [680, 460], [20, 460]], '#6a7a7a') + r(80, 460, 540, 180, '#7a6a55');
  s += r(120, 520, 120, 70, '#3b3b3b') + `<ellipse cx="180" cy="512" rx="40" ry="14" fill="#8a8a8a"/>` + r(160, 470, 40, 40, '#9a9a9a');
  s += r(300, 560, 300, 20, '#6b5644') + r(310, 580, 12, 60, '#5a4636') + r(578, 580, 12, 60, '#5a4636');  // bench
  // agent shop (right): small, shutter up, no brand
  s += r(1150, 360, 560, 290, '#8d9a8e') + r(1150, 340, 560, 30, '#5a6a62');
  s += r(1180, 400, 500, 160, '#3c3c3a') + r(1180, 540, 500, 110, '#6a5a48');
  for (let y = 420; y < 540; y += 40) s += r(1190, y, 480, 6, '#5a5048');
  [[1200, '#c9a14a'], [1260, '#6a8aa0'], [1330, '#a05a4a'], [1420, '#7a9a6a'], [1500, '#c9c0a0']].forEach(([x, c]) => { s += r(x, 424, 40, 30, c) + r(x + 10, 464, 36, 28, mix(c, '#888', 0.3)); });
  s += r(1240, 380, 200, 16, '#e7e2d4');            // plain sign board, no text
  // road
  s += r(0, 650, 1920, 20, '#8a8a86') + r(0, 670, 1920, 230, '#6e6f6c') + r(0, 900, 1920, 180, '#a3998a');
  for (let x = 40; x < 1920; x += 260) s += r(x, 780, 140, 8, '#d8d4c8', 'opacity=".6"');
  if (o.bus) s += r(-80, 470, 520, 260, '#5f7a6a') + r(-60, 500, 470, 90, '#b8c6c6') + bars(-60, 500, 470, 90, 6, '#4a5a52') + `<circle cx="60" cy="740" r="40" fill="#222"/><circle cx="340" cy="740" r="40" fill="#222"/>`;
  return s;
}
// shop counter close (Mizan behind it)
function shop(o = {}) {
  let s = r(0, 0, 1920, 1080, '#7d8a80');
  s += r(0, 0, 1920, 80, '#4a524c');
  for (let y = 180; y < 700; y += 150) { s += r(200, y, 1520, 14, '#5a5048'); [[240, '#c9a14a'], [360, '#6a8aa0'], [520, '#a05a4a'], [700, '#7a9a6a'], [1200, '#c9c0a0'], [1400, '#8a7aa0'], [1560, '#6a8a7a']].forEach(([x, c], i) => { s += r(x, y - 70 - (i % 2) * 10, 90, 70 + (i % 2) * 10, c); }); }
  s += `<path d="M1500,140 L1700,140 L1700,320 L1500,320 Z" fill="#b9a46a"/><circle cx="1600" cy="230" r="50" fill="#8a6a4a"/>`;   // poster, no text
  if (o.dusk) s += r(0, 0, 1920, 1080, '#000', 'opacity=".05"');
  return s;
}
shop.front = (o = {}) => r(0, 720, 1920, 360, '#6a5a48') + r(0, 720, 1920, 26, '#8a7660') + r(0, 746, 1920, 6, '#4a3e32') + (o.ledger ? `<path d="M1000,700 L1330,692 L1340,730 L990,738 Z" fill="#3e4a5a"/><path d="M1010,696 L1320,690 L1322,700 L1012,706 Z" fill="#e8e2d2"/>` : '') + (o.phone ? r(860, 706, 30, 14, '#222', 'rx="3"') : '');

// ---------- bus interior ----------
function bus(o = {}, t = 0) {
  let s = r(0, 0, 1920, 1080, '#6f7a76');
  // window with passing fields
  s += `<clipPath id="win"><rect x="160" y="200" width="1100" height="420" rx="20"/></clipPath><g clip-path="url(#win)">`;
  s += r(160, 200, 1100, 420, '#d9c9b0') + r(160, 420, 1100, 200, '#9aa682');
  const off = (t * 90) % 600;
  for (let i = -1; i < 4; i++) s += treeMass(160 + i * 600 - off, 330, 300, 140, '#6f7e63');
  for (let i = -1; i < 6; i++) s += r(160 + i * 300 - (t * 400) % 300, 200, 24, 420, '#3d4a46');
  s += `</g>`;
  s += `<rect x="160" y="200" width="1100" height="420" rx="20" fill="none" stroke="#4d5753" stroke-width="22"/>`;
  s += bars(160, 200, 1100, 210, 4, '#4d5753');
  // seat backs
  s += `<path d="M1320,420 Q1320,340 1400,340 L1700,340 Q1780,340 1780,420 L1780,1080 L1320,1080 Z" fill="#5a6a7a"/>`;
  s += r(0, 820, 1920, 260, '#4a5452');
  return s;
}

// ---------- L06 Saudi site (memory, cold) ----------
function site(o = {}) {
  let s = r(0, 0, 1920, 1080, '#7a8aa8');
  s += r(0, 700, 1920, 380, '#4a5266');
  // skyline
  [[0, 520, 200], [180, 460, 160], [320, 560, 220], [1500, 480, 180], [1660, 420, 260]].forEach(([x, y, w]) => { s += r(x, y, w, 700 - y, '#56607a'); });
  // building under construction + scaffold
  s += r(620, 140, 640, 560, '#626c84');
  for (let i = 0; i <= 12; i++) s += r(600, 140 + i * 46, 680, 5, '#3c4458');
  for (let x = 600; x <= 1280; x += 68) s += r(x, 140, 5, 560, '#3c4458');
  for (let i = 0; i < 12; i++) s += `<line x1="${600 + (i % 10) * 68}" y1="${140 + i * 46}" x2="${668 + (i % 10) * 68}" y2="${186 + i * 46}" stroke="#3c4458" stroke-width="3"/>`;
  // crane
  s += r(1380, 60, 14, 640, '#3c4458') + r(1100, 60, 520, 12, '#3c4458') + `<line x1="1180" y1="72" x2="1180" y2="300" stroke="#3c4458" stroke-width="2"/>`;
  if (o.gap) s += r(870, 280, 200, 60, '#7a8aa8');     // the missing section (no people)
  if (o.workLight) s += `<circle cx="${o.workLight[0]}" cy="${o.workLight[1]}" r="10" fill="#fff4d0"/>`;
  return s;
}
site.lights = (o = {}) => (o.workLight ? [{ x: o.workLight[0], y: o.workLight[1], r: 420, k: 0.7, cold: false }] : []);

// ---------- pond bank (memory) ----------
function pond(o = {}) {
  let s = r(0, 0, 1920, 560, '#c4cccc') + treeMass(0, 160, 1920, 400, '#76856a') + palmS(1600, 560, 420, 40, '#5f6e55');
  s += r(0, 560, 1920, 160, '#8a9a7a');
  s += `<path d="M0,720 Q960,680 1920,720 L1920,1080 L0,1080 Z" fill="#6f8a8e"/>`;
  for (let i = 0; i < 8; i++) s += `<path d="M${200 + i * 210},${820 + (i % 3) * 60} l80,0" stroke="#8aa2a6" stroke-width="3"/>`;
  s += poly([[1100, 600], [1500, 600], [1560, 760], [1060, 760]], '#9a9282') + r(1060, 760, 500, 30, '#86806f');  // ghat steps
  return s;
}

// ---------- memory: inside the house, janaza day ----------
function janazaRoom(o = {}) { return room({ noMachine: true, noTrunk: true, noBed: true, mat: true }); }

busStand.front = (o = {}) => '';
module.exports = { machine, room, courtyard, fenceYard, jroom, busStand, shop, bus, site, pond, janazaRoom };

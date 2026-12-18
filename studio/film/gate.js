// Monmochon prototype — story 002, gate scene (sentences 226–231).
// One SVG frame per call: scene(t), t = seconds into the 15 s clip
// (clip starts at 576.8 s of the narration).
// Style: Mature Cinematic 2D Vector — muted navy / charcoal / beige, amber accent.

const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ss = (a, b, t) => { const x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x); };
const lerp = (a, b, k) => a + (b - a) * k;
const P = (pts) => pts.map((p) => p.join(',')).join(' ');
function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
const R = rng(11);
const STARS = [...Array(70)].map(() => [R() * 1920, R() * 470, R() * 1.3 + 0.4, R() * 6.28, R() * 0.5 + 0.2]);
const PEBBLES = [...Array(90)].map(() => [R() * 1920, 870 + R() * 210, R() * 3 + 1, R() * 0.18 + 0.05]);

// ---- timeline (clip seconds) ----
const T = {
  nods: [0.25, 2.3, 5.35, 14.35],   // Rehana starts a sentence
  step: [7.04, 8.3],                // Nasir comes up to the gate
  grip: [7.5, 8.5],                 // hand to the bar
  bow: [8.5, 9.9],                  // head down
  drop: 10.36,                      // torch slips
};

function blink(t, times, d = 0.14) {
  for (const b of times) { if (t >= b && t <= b + d) return 1 - Math.sin(((t - b) / d) * Math.PI); }
  return 1;
}

// ---------- background ----------
function sky(t) {
  let s = `<rect width="1920" height="620" fill="url(#sky)"/>`;
  for (const [x, y, r, ph, a] of STARS) s += `<circle cx="${x}" cy="${y}" r="${r}" fill="#cfd6e4" opacity="${(a * (0.75 + 0.25 * Math.sin(t * 1.3 + ph))).toFixed(3)}"/>`;
  // thin moon
  s += `<g transform="translate(1640,130)"><circle r="30" fill="#d8d3c3" opacity=".9"/><circle cx="11" cy="-6" r="28" fill="#0f1828"/></g>`;
  s += `<circle cx="1640" cy="130" r="120" fill="url(#moonGlow)"/>`;
  return s;
}
function palm(x, y, h, lean, c) {
  const top = [x + lean, y - h];
  let s = `<path d="M${x - 5},${y} Q${x + lean * 0.3},${y - h * 0.5} ${top[0] - 3},${top[1]} L${top[0] + 3},${top[1]} Q${x + lean * 0.3 + 8},${y - h * 0.5} ${x + 5},${y} Z" fill="${c}"/>`;
  const fr = [[-120, 30], [-90, -25], [-40, -50], [30, -48], [85, -20], [120, 35], [60, 45], [-60, 50]];
  for (const [dx, dy] of fr) s += `<path d="M${top[0]},${top[1]} Q${top[0] + dx * 0.5},${top[1] + dy * 0.6 - 25} ${top[0] + dx},${top[1] + dy} Q${top[0] + dx * 0.55},${top[1] + dy * 0.6 - 12} ${top[0]},${top[1] + 4} Z" fill="${c}"/>`;
  return s;
}
function far() {
  let s = '';
  s += `<path d="M1460,575 L1460,470 L1580,430 L1720,470 L1720,575 Z" fill="#131b28"/>`;      // neighbour's tin roof
  s += `<path d="M1700,575 L1700,495 L1800,462 L1920,492 L1920,575 Z" fill="#111824"/>`;
  s += `<path d="M560,575 C600,470 700,440 760,470 C820,420 930,440 960,500 C990,470 1040,490 1050,575 Z" fill="#111925"/>`; // bushes/trees mass
  s += palm(1380, 575, 300, -30, '#0e1520');
  s += palm(1820, 575, 360, 40, '#0d141e');
  s += palm(880, 575, 250, 25, '#101823');
  // lane beyond the gate (seen through bars)
  s += `<polygon points="1092,560 1488,560 1488,858 1092,858" fill="#1a2230"/>`;
  s += `<polygon points="1180,560 1400,560 1488,858 1092,858" fill="#232b38"/>`;
  s += `<rect x="1092" y="548" width="396" height="18" fill="#141b27"/>`;   // far wall opposite
  return s;
}
function wall() {
  let s = '';
  for (const [a, b] of [[520, 1050], [1530, 1920]]) {
    s += `<rect x="${a}" y="575" width="${b - a}" height="285" fill="url(#wallG)"/>`;
    s += `<rect x="${a}" y="566" width="${b - a}" height="14" fill="#47525f"/>`;
    s += `<rect x="${a}" y="580" width="${b - a}" height="6" fill="#28303c" opacity=".7"/>`;
  }
  // plaster wear
  s += `<path d="M640,640 l14,22 l-6,18 M930,700 l-10,30 l12,20 M1640,620 l8,26 l-12,22" stroke="#2a323e" stroke-width="2" fill="none"/>`;
  s += `<rect x="700" y="760" width="120" height="70" fill="#2e3743" opacity=".5"/>`;
  // posts
  for (const x of [1050, 1488]) {
    s += `<rect x="${x}" y="458" width="42" height="402" fill="#3b4553"/>`;
    s += `<rect x="${x - 6}" y="446" width="54" height="14" fill="#4d5866"/>`;
    s += `<rect x="${x + 30}" y="458" width="12" height="402" fill="#2c343f"/>`;
  }
  return s;
}
function gate(torchLit) {
  let s = '';
  const top = 478, bot = 848;
  // tin header plate
  s += `<rect x="1092" y="${top}" width="396" height="46" fill="#3f4a58"/>`;
  for (let x = 1096; x < 1488; x += 8) s += `<rect x="${x}" y="${top}" width="3" height="46" fill="#333d4a"/>`;
  s += `<rect x="1092" y="${top + 20}" width="396" height="5" fill="#5a4a3e" opacity=".45"/>`;   // rust line
  // rails
  for (const [y, h] of [[524, 8], [690, 7], [838, 10]]) s += `<rect x="1092" y="${y}" width="396" height="${h}" fill="#1c222b"/><rect x="1092" y="${y}" width="396" height="2" fill="#4a5563"/>`;
  // bars
  for (let x = 1100; x < 1484; x += 22) {
    if (Math.abs(x - 1290) < 10) continue;
    s += `<rect x="${x}" y="532" width="5" height="306" fill="#1a1f27"/><rect x="${x}" y="532" width="1.2" height="306" fill="#56616f"/>`;
    if (torchLit > 0) {
      const d = Math.abs(x - 1222);
      const k = torchLit * cl(1 - d / 220);
      if (k > 0) s += `<rect x="${x}" y="780" width="5" height="58" fill="url(#barLit)" opacity="${k.toFixed(3)}"/>`;
    }
  }
  s += `<rect x="1286" y="${top}" width="9" height="${bot - top}" fill="#1a1f27"/><rect x="1286" y="${top}" width="2" height="${bot - top}" fill="#4d5866"/>`;
  s += `<rect x="1302" y="640" width="10" height="22" rx="2" fill="#2a3038"/>`; // latch
  return s;
}
function veranda(t) {
  let s = '';
  s += `<rect x="0" y="0" width="560" height="760" fill="#3a332d"/>`;                          // house wall
  s += `<rect x="0" y="0" width="560" height="760" fill="url(#bulbWall)"/>`;
  // door, ajar, warm line
  s += `<rect x="96" y="390" width="150" height="370" fill="#1c1714"/>`;
  s += `<rect x="96" y="390" width="150" height="370" fill="none" stroke="#2b241f" stroke-width="10"/>`;
  s += `<rect x="168" y="400" width="7" height="356" fill="#d6964a" opacity=".55"/>`;
  // barred window
  s += `<rect x="300" y="420" width="120" height="140" fill="#14110f"/>`;
  for (let x = 312; x < 420; x += 18) s += `<rect x="${x}" y="420" width="4" height="140" fill="#463d35"/>`;
  s += `<rect x="296" y="416" width="128" height="148" fill="none" stroke="#4a4038" stroke-width="7"/>`;
  // roof & beam
  s += `<polygon points="0,0 640,0 640,118 0,150" fill="#1b1a1c"/>`;
  for (let x = 0; x < 640; x += 14) s += `<line x1="${x}" y1="${118 + (640 - x) * 0.05}" x2="${x + 6}" y2="${120 + (640 - x) * 0.05}" stroke="#2e2c2e" stroke-width="3"/>`;
  s += `<rect x="0" y="140" width="610" height="16" fill="#2a2521"/>`;
  // pillar
  s += `<rect x="488" y="150" width="44" height="612" fill="#4b433b"/><rect x="488" y="150" width="12" height="612" fill="#6a5a49" opacity=".7"/><rect x="520" y="150" width="12" height="612" fill="#332d28"/>`;
  // floor, edge, steps
  s += `<rect x="0" y="742" width="600" height="20" fill="#6a5f52"/>`;
  s += `<rect x="0" y="760" width="600" height="38" fill="#463f37"/>`;
  s += `<rect x="0" y="798" width="640" height="10" fill="#5e554a"/><rect x="0" y="808" width="640" height="26" fill="#3e3731"/>`;
  s += `<rect x="0" y="834" width="680" height="10" fill="#554c42"/><rect x="0" y="844" width="680" height="22" fill="#38322c"/>`;
  s += `<rect x="0" y="742" width="680" height="124" fill="url(#bulbFloor)"/>`;
  // slippers on step
  s += `<ellipse cx="560" cy="804" rx="16" ry="5" fill="#2b4540"/><ellipse cx="582" cy="806" rx="16" ry="5" fill="#2b4540"/>`;
  // bulb
  const bx = 300, by = 205;
  s += `<line x1="${bx}" y1="150" x2="${bx}" y2="${by - 14}" stroke="#141313" stroke-width="2"/>`;
  s += `<rect x="${bx - 5}" y="${by - 18}" width="10" height="8" fill="#2a2a2a"/>`;
  s += `<ellipse cx="${bx}" cy="${by}" rx="10" ry="13" fill="#ffd994"/><ellipse cx="${bx}" cy="${by}" rx="5" ry="7" fill="#fff4d6"/>`;
  // moths
  for (let i = 0; i < 3; i++) {
    const a = t * (2.1 + i * 0.7) + i * 2.1, r = 26 + i * 14;
    const mx = bx + Math.cos(a) * r, my = by + Math.sin(a * 1.3) * r * 0.6;
    s += `<circle cx="${mx.toFixed(1)}" cy="${my.toFixed(1)}" r="1.8" fill="#e9d8b0" opacity=".8"/>`;
  }
  return s;
}
function clothesline() {
  let s = `<path d="M532,330 Q800,372 1052,350" stroke="#151515" stroke-width="2" fill="none"/>`;
  // gamchha hanging
  s += `<path d="M640,346 L700,352 L696,450 L642,444 Z" fill="#3b5157"/>`;
  for (let y = 360; y < 446; y += 14) s += `<line x1="641" y1="${y}" x2="698" y2="${y + 5}" stroke="#58434a" stroke-width="3" opacity=".7"/>`;
  s += `<path d="M820,358 L905,360 L900,420 L824,416 Z" fill="#6b6258"/>`;
  return s;
}
function ground() {
  let s = `<rect x="0" y="858" width="1920" height="222" fill="url(#groundG)"/>`;
  for (const [x, y, r, a] of PEBBLES) s += `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="${r}" ry="${(r * 0.45).toFixed(1)}" fill="#151210" opacity="${a.toFixed(2)}"/>`;
  s += `<ellipse cx="360" cy="900" rx="520" ry="110" fill="url(#bulbPool)"/>`;
  s += `<rect x="1092" y="855" width="396" height="6" fill="#111" opacity=".5"/>`;
  return s;
}

// ---------- characters ----------
function nasir(t, part) {
  // part: 'body' (behind bars) or 'front' (hand on bar)
  const step = ss(T.step[0], T.step[1], t);
  const grip = ss(T.grip[0], T.grip[1], t);
  const bow = ss(T.bow[0], T.bow[1], t);
  const sc = 0.93 * (1 + 0.05 * step);
  const tx = 1205, ty = 857 + 5 * step;
  const breath = 1 + 0.008 * Math.sin(t * 2 * Math.PI / 3.6);
  const W2 = (x, y) => [tx + x * sc, ty + y * sc * 1];
  let s = `<g transform="translate(${tx},${ty}) scale(${sc})">`;
  if (part === 'body') {
    // legs + sandals
    s += `<path d="M-22,-150 L-20,-8 L-4,-8 L-2,-150 Z" fill="#262a31"/><path d="M2,-150 L5,-8 L21,-8 L22,-150 Z" fill="#23272e"/>`;
    s += `<path d="M-24,-8 L-1,-8 L0,0 L-26,0 Z" fill="#6e5440"/><path d="M4,-8 L25,-8 L27,0 L3,0 Z" fill="#6e5440"/>`;
    s += `<rect x="-26" y="-2" width="27" height="3" fill="#1c1c1c"/><rect x="3" y="-2" width="25" height="3" fill="#1c1c1c"/>`;
    // shirt (a size too big)
    s += `<g transform="translate(0,-132) scale(1,${breath}) translate(0,132)">`;
    s += `<path d="M-44,-266 Q0,-276 44,-266 L50,-200 L44,-128 Q0,-122 -44,-128 L-50,-200 Z" fill="url(#check)"/>`;
    s += `<path d="M-44,-266 Q0,-276 44,-266 L50,-200 L44,-128 Q0,-122 -44,-128 L-50,-200 Z" fill="#000" opacity=".18"/>`;
    s += `<path d="M14,-262 L44,-266 L50,-200 L44,-128 L22,-126 Z" fill="#000" opacity=".18"/>`;
    s += `<path d="M-9,-272 L0,-252 L9,-272" stroke="#2f363f" stroke-width="3" fill="none"/><line x1="0" y1="-252" x2="0" y2="-130" stroke="#3a424c" stroke-width="2"/>`;
    s += `</g>`;
    // neck
    s += `<rect x="-7" y="-286" width="14" height="18" fill="#7d5f49"/>`;
    // arms
    const ah = [lerp(-50, -34, grip), lerp(-150, -226, grip)];
    const ae = [lerp(-50, -58, grip), lerp(-206, -214, grip)];
    s += `<path d="M-40,-260 L${ae[0]},${ae[1]} L${ah[0]},${ah[1] + 8}" stroke="url(#check)" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
    s += `<path d="M-40,-260 L${ae[0]},${ae[1]} L${ah[0]},${ah[1] + 8}" stroke="#000" stroke-opacity=".22" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
    if (grip < 0.5) s += `<ellipse cx="${ah[0]}" cy="${ah[1]}" rx="7" ry="9" fill="#7d5f49"/>`;
    const sag = 10 * bow;
    s += `<path d="M40,-260 L50,-206 L46,${-158 + sag}" stroke="url(#check)" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
    s += `<path d="M40,-260 L50,-206 L46,${-158 + sag}" stroke="#000" stroke-opacity=".3" stroke-width="20" stroke-linecap="round" fill="none"/>`;
    const opened = t > T.drop ? 1 : 0;
    s += `<ellipse cx="46" cy="${-148 + sag}" rx="${7 + opened}" ry="${9 - opened}" fill="#7d5f49"/>`;
    // head (bows around the neck)
    s += `<g transform="translate(0,${(9 * bow).toFixed(2)}) translate(0,-284) scale(1,${(1 - 0.12 * bow).toFixed(3)}) translate(0,284)">`;
    s += `<ellipse cx="-19" cy="-305" rx="3.5" ry="6" fill="#74584a"/><ellipse cx="19" cy="-305" rx="3.5" ry="6" fill="#6a4f42"/>`;
    s += `<ellipse cx="0" cy="-305" rx="19" ry="23" fill="#8a6a52" stroke="#141018" stroke-width="2.5"/>`;
    s += `<path d="M6,-326 Q19,-318 18,-292 Q12,-284 6,-283 Z" fill="#000" opacity=".15"/>`;
    s += `<path d="M-15,-292 Q0,-280 15,-292 Q13,-284 0,-282 Q-13,-284 -15,-292 Z" fill="#2a2420" opacity=".35"/>`; // stubble
    s += `<path d="M-20,-308 Q-22,-334 -2,-332 Q18,-336 21,-312 Q18,-322 6,-324 Q-6,-320 -14,-324 Q-18,-318 -20,-308 Z" fill="#141414"/>`;
    s += `<path d="M-8,-330 l-5,-6 M2,-333 l3,-6" stroke="#141414" stroke-width="3"/>`;
    const bl = blink(t, [1.6, 5.9, 12.6]) * (1 - 0.8 * bow);
    s += `<g transform="translate(0,${(5 * bow).toFixed(2)})">`;
    s += `<ellipse cx="-7" cy="-306" rx="2.6" ry="${(1.8 * bl + 0.25).toFixed(2)}" fill="#151210"/><ellipse cx="7" cy="-306" rx="2.6" ry="${(1.8 * bl + 0.25).toFixed(2)}" fill="#151210"/>`;
    s += `<path d="M-11,-312 L-3,-314 M3,-314 L11,-312" stroke="#1d1815" stroke-width="2" stroke-linecap="round"/>`;
    s += `<path d="M0,-304 L1.5,-296 L-1,-295" stroke="#5e4535" stroke-width="1.5" fill="none"/>`;
    s += `<path d="M-5,-289 Q0,-290.5 5,-289" stroke="#4e3a2e" stroke-width="1.6" fill="none"/>`;
    s += `</g></g>`;
  } else if (grip > 0.5) {
    const ah = [lerp(-50, -34, grip), lerp(-150, -226, grip)];
    s += `<ellipse cx="${ah[0]}" cy="${ah[1]}" rx="8" ry="10" fill="#80614b"/>`;
    s += `<path d="M${ah[0] - 7},${ah[1] - 3} h14 M${ah[0] - 7},${ah[1] + 2} h14 M${ah[0] - 7},${ah[1] + 6} h13" stroke="#5c4535" stroke-width="1.2"/>`;
  }
  s += `</g>`;
  return { svg: s, hand: W2(46, -148 + 10 * bow) };
}

function torch(t, hand) {
  // returns { svg, beam(behind bars), lit }
  let x, y, ang, lit = 0, beam = '', land = T.drop + 0.31;
  if (t < T.drop) {
    x = hand[0] - 2; y = hand[1] + 4; ang = 112;            // pointing down-forward
  } else if (t < land) {
    const dt = t - T.drop;
    x = hand[0] - 2 - dt * 30; y = hand[1] + 4 + 0.5 * 3000 * dt * dt; ang = lerp(112, 200, dt / 0.31);
    y = Math.min(y, 855);
  } else {
    const dt = t - land;
    const b = dt < 0.25 ? Math.sin(dt / 0.25 * Math.PI) * 6 * (1 - dt / 0.25) : 0;
    x = hand[0] - 11 - 10 * ss(0, 0.5, dt); y = 855 - b; ang = lerp(200, 182, ss(0, 0.6, dt));
    lit = cl(dt / 0.12) * (dt < 0.3 ? 0.75 + 0.25 * Math.sin(dt * 60) : 1);
  }
  const rad = ang * Math.PI / 180, hx = x + Math.cos(rad) * 15, hy = y + Math.sin(rad) * 15;
  if (t < T.drop) {
    const spot = [1090 + (hand[0] - 1248), 915 + (hand[1] - 720) * 0.6];
    beam += `<polygon points="${P([[hx - 3, hy], [hx + 3, hy], [spot[0] + 120, spot[1] - 6], [spot[0] - 110, spot[1] + 8]])}" fill="url(#coneG)" opacity=".55"/>`;
    beam += `<ellipse cx="${spot[0]}" cy="${spot[1]}" rx="130" ry="26" fill="url(#spotG)"/>`;
  } else if (t < land) {
    beam += `<circle cx="${hx}" cy="${hy}" r="26" fill="url(#spotG)" opacity=".6"/>`;
  } else {
    // light lying sideways on the ground, bar shadows across it
    beam += `<g opacity="${lit.toFixed(3)}">`;
    beam += `<polygon points="${P([[hx, hy - 3], [640, 872], [560, 985], [hx, hy + 5]])}" fill="url(#wedgeG)" filter="url(#soft)"/>`;
    for (let i = 0; i < 9; i++) {
      const k = i / 8;
      beam += `<line x1="${hx - 18}" y1="${hy + 1}" x2="${lerp(640, 560, k)}" y2="${lerp(872, 985, k)}" stroke="#0d0b0a" stroke-width="${3 + 5 * k}" opacity=".28"/>`;
    }
    beam += `<circle cx="${hx}" cy="${hy}" r="40" fill="url(#spotG)"/>`;
    beam += `</g>`;
  }
  const svg = `<g transform="translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${ang.toFixed(1)})">
     <rect x="-14" y="-4" width="26" height="8" rx="2" fill="#2d3238"/><rect x="10" y="-5.5" width="7" height="11" rx="1.5" fill="#7f868e"/>
     <rect x="16" y="-4" width="2" height="8" fill="#fff2c4" opacity="${t < T.drop || lit > 0 ? 1 : 0.6}"/></g>`;
  return { svg, beam, lit };
}

function rehana(t, lit) {
  let nod = 0;
  for (const n of T.nods) if (t >= n && t < n + 0.9) nod += Math.sin((t - n) / 0.9 * Math.PI) * 2.2;
  const look = 4.5 * ss(T.drop + 0.2, T.drop + 1.6, t);
  const breath = 1 + 0.006 * Math.sin(t * 2 * Math.PI / 4.2);
  let s = `<g transform="translate(790,1078)">`;
  // salwar + feet
  s += `<path d="M-54,-200 L-60,-14 L-14,-14 L-4,-200 Z" fill="#4a302d"/><path d="M4,-200 L12,-14 L56,-14 L52,-200 Z" fill="#442b29"/>`;
  s += `<path d="M-60,-16 L-14,-16 L-12,0 L-64,0 Z" fill="#3a2a24"/><path d="M12,-16 L56,-16 L60,0 L10,0 Z" fill="#33251f"/>`;
  s += `<g transform="translate(0,-180) scale(1,${breath}) translate(0,180)">`;
  // kameez
  s += `<path d="M-66,-500 Q0,-516 62,-498 L58,-390 L76,-172 L-82,-172 L-58,-390 Z" fill="#5f3b37"/>`;
  s += `<path d="M12,-505 Q40,-503 62,-498 L58,-390 L76,-172 L22,-172 Z" fill="#000" opacity=".2"/>`;
  s += `<path d="M-30,-380 L-38,-176 M18,-370 L26,-176 M-4,-300 L-6,-176" stroke="#4b2f2c" stroke-width="3" fill="none" opacity=".7"/>`;
  s += `<path d="M-82,-172 L76,-172" stroke="#3f2826" stroke-width="4"/>`;
  // arms
  s += `<path d="M-64,-484 Q-84,-420 -78,-312" stroke="#141018" stroke-width="35" stroke-linecap="round" fill="none"/><path d="M-64,-484 Q-84,-420 -78,-312" stroke="#573734" stroke-width="30" stroke-linecap="round" fill="none"/>`;
  s += `<path d="M60,-484 Q78,-420 72,-316" stroke="#141018" stroke-width="33" stroke-linecap="round" fill="none"/><path d="M60,-484 Q78,-420 72,-316" stroke="#4c302d" stroke-width="28" stroke-linecap="round" fill="none"/>`;
  s += `<ellipse cx="-78" cy="-298" rx="11" ry="16" fill="#8f6a52" stroke="#141018" stroke-width="2.5"/><ellipse cx="72" cy="-302" rx="10" ry="15" fill="#6f523f" stroke="#141018" stroke-width="2.5"/>`;
  // orna: over the head, across both shoulders, wide hem at mid-back
  s += `<path d="M-46,-566 Q-86,-520 -84,-470 Q-86,-430 -80,-392 Q-20,-368 30,-376 Q62,-384 70,-400 Q72,-440 68,-480 Q60,-530 40,-566 Z" fill="#55626a"/>`;
  s += `<path d="M14,-566 Q60,-530 68,-480 Q72,-440 70,-400 Q52,-382 30,-376 Q40,-460 14,-566 Z" fill="#000" opacity=".22"/>`;
  s += `<path d="M-80,-392 Q-20,-368 30,-376 Q62,-384 70,-400" stroke="#c08a4e" stroke-width="3" fill="none" opacity=".8"/>`;
  s += `<path d="M-64,-500 Q-20,-470 30,-430 M-70,-440 Q-30,-420 6,-392" stroke="#45515a" stroke-width="3" fill="none"/>`;
  s += `</g>`;
  // head: lost profile toward the gate (right), under the orna
  s += `<g transform="rotate(${(nod + look).toFixed(2)},4,-530)">`;
  s += `<path d="M32,-590 Q46,-566 42,-546 Q40,-530 30,-520 L20,-520 Z" fill="#8a664f"/>`;          // cheek edge
  s += `<path d="M41,-560 l5,-2" stroke="#1a1412" stroke-width="2"/>`;                               // lashes
  s += `<path d="M-40,-560 Q-46,-620 0,-632 Q40,-628 42,-586 Q38,-560 30,-530 Q12,-508 -14,-512 Q-40,-524 -40,-560 Z" fill="#5b6870"/>`;
  s += `<ellipse cx="-14" cy="-528" rx="22" ry="15" fill="#56636b"/>`;                              // bun under cloth
  s += `<path d="M-40,-560 Q-46,-620 0,-632 Q40,-628 42,-586" stroke="#c08a4e" stroke-width="3" fill="none" opacity=".8"/>`;
  s += `<path d="M-20,-622 Q-36,-580 -26,-540 M8,-628 Q-6,-590 0,-546" stroke="#47535b" stroke-width="3" fill="none" opacity=".8"/>`;
  s += `</g>`;
  // warm rim from the bulb (left), torch glow on the right after the drop
  s += `<path d="M-42,-590 Q-60,-560 -82,-500 Q-88,-450 -82,-400 M-82,-380 Q-94,-340 -88,-300" stroke="#e7a35a" stroke-width="3" fill="none" opacity=".45"/>`;
  if (lit > 0) s += `<path d="M14,-16 L56,-16" stroke="#f0d79a" stroke-width="3" opacity="${(0.4 * lit).toFixed(2)}"/>`;
  s += `</g>`;
  return s;
}

function jobeda(t) {
  // standing on the veranda step (script: "জোবেদা বারান্দার সিঁড়িতে এসে দাঁড়ালেন")
  const freeze = t > T.drop + 0.1;
  const look = ss(T.drop + 0.1, T.drop + 1.2, t);
  const bl = blink(t, [3.1, 8.0, 13.2]);
  const breath = 1 + 0.005 * Math.sin(t * 2 * Math.PI / 4.6 + 1);
  const O = 'stroke="#141018" stroke-width="2.5"';
  let s = `<g transform="translate(440,802) scale(0.8)">`;
  s += `<ellipse cx="-14" cy="0" rx="13" ry="5" fill="#6d5241"/><ellipse cx="16" cy="0" rx="13" ry="5" fill="#5e4638"/>`;
  s += `<g transform="translate(0,-150) scale(1,${breath}) translate(0,150)">`;
  s += `<path d="M-38,-292 Q-4,-306 34,-292 L44,-180 L52,-6 Q0,4 -52,-6 L-44,-180 Z" fill="#d6d0c2"/>`;
  s += `<path d="M14,-298 Q30,-296 34,-292 L44,-180 L52,-6 Q36,-2 22,-2 Z" fill="#000" opacity=".14"/>`;
  s += `<path d="M-52,-6 Q0,4 52,-6" stroke="#4c6a4b" stroke-width="6" fill="none"/>`;
  s += `<path d="M6,-160 L12,-4 M18,-160 L26,-4" stroke="#b9b2a3" stroke-width="2.5"/><path d="M-2,-160 L0,-4" stroke="#4c6a4b" stroke-width="4"/>`;
  // pallu: from the head down across the chest to the right hip
  s += `<path d="M-38,-292 Q10,-250 44,-180 L40,-150 Q0,-210 -40,-250 Z" fill="#cdc6b6" ${O}/>`;
  s += `<path d="M44,-180 L40,-150" stroke="#4c6a4b" stroke-width="5"/>`;
  s += `<path d="M-44,-280 Q-54,-200 -46,-120" stroke="#e8a85c" stroke-width="3" fill="none" opacity=".45"/>`;
  // arms (covered by the sari) to clasped hands
  s += `<path d="M-34,-280 L-44,-206 L-6,-172" stroke="#141018" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
  s += `<path d="M-34,-280 L-44,-206 L-6,-172" stroke="#d2cbbb" stroke-width="17" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
  s += `<path d="M30,-280 L40,-206 L16,-172" stroke="#141018" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
  s += `<path d="M30,-280 L40,-206 L16,-172" stroke="#c6bfaf" stroke-width="17" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
  const step = freeze ? Math.floor((T.drop + 0.1) / 1.4) : Math.floor(t / 1.4);
  const frac = freeze ? 0 : ss(0, 0.25, (t % 1.4));
  for (let i = 0; i < 11; i++) {
    const a = ((i + step + frac) / 11) * Math.PI * 1.1 + 0.2;
    const bx = 6 + Math.sin(a) * 14, by = -164 + (1 - Math.cos(a)) * 26;
    s += `<circle cx="${bx.toFixed(1)}" cy="${by.toFixed(1)}" r="3.2" fill="#3d2a20"/>`;
  }
  s += `<ellipse cx="-2" cy="-170" rx="12" ry="9" fill="#8e6b54" ${O}/><ellipse cx="14" cy="-168" rx="11" ry="8.5" fill="#9a765d" ${O}/>`;
  s += `</g>`;
  // head, 3/4 toward the gate; drops a little toward the torch light
  s += `<g transform="translate(-6,-59) rotate(${(6 * look).toFixed(2)},4,-236) translate(0,${(3 * look).toFixed(1)})">`;
  s += `<path d="M-30,-262 Q-34,-318 6,-322 Q40,-320 40,-284 L42,-236 Q10,-226 -30,-236 Z" fill="#d6d0c2" ${O}/>`;
  s += `<ellipse cx="12" cy="-266" rx="22" ry="27" fill="#8a6a54" ${O}/>`;
  s += `<path d="M-8,-290 Q12,-300 32,-288 Q20,-292 -8,-286 Z" fill="#b8b3aa"/>`;
  s += `<path d="M-28,-262 Q-30,-310 6,-314 Q36,-312 38,-286" stroke="#4c6a4b" stroke-width="4" fill="none"/>`;
  s += `<path d="M-14,-268 Q-30,-250 -26,-236" stroke="#c9c2b2" stroke-width="10" fill="none"/>`;
  const ey = -270 + 3 * look, eyR = (1.7 * bl + 0.2).toFixed(2);
  s += `<ellipse cx="14" cy="${ey}" rx="2.4" ry="${eyR}" fill="#16110e"/><ellipse cx="28" cy="${ey}" rx="2.2" ry="${eyR}" fill="#16110e"/>`;
  s += `<circle cx="14" cy="-270" r="7" fill="none" stroke="#1d1d1d" stroke-width="1.6"/><circle cx="29" cy="-270" r="6.5" fill="none" stroke="#1d1d1d" stroke-width="1.6"/><line x1="21" y1="-271" x2="22.5" y2="-271" stroke="#1d1d1d" stroke-width="1.6"/>`;
  s += `<path d="M7,-268 Q-4,-250 2,-226" stroke="#9a948a" stroke-width="1" fill="none"/>`;
  s += `<path d="M24,-266 L27,-256 L23,-255" stroke="#5c4434" stroke-width="1.5" fill="none"/>`;
  s += `<path d="M17,-246 Q23,-247.5 28,-246" stroke="#4e392d" stroke-width="1.6" fill="none"/>`;
  s += `<path d="M30,-252 q3,4 1,8 M5,-252 q-2,4 0,8 M9,-279 q6,-2 10,0" stroke="#6a4f3e" stroke-width="1" fill="none"/>`;
  s += `</g></g>`;
  return s;
}

// ---------- text on screen (Hind Siliguri) ----------
// narration captions for the clip (clip seconds), from captions.srt cues 226–231; cue 228 is shown as a bubble
const CUES = [
  [0.0, 2.12, 'সেদিনও নিজের ইচ্ছাতেই নিয়েছিলেন।'],
  [2.133, 5.16, 'আমার স্বামী কাজ করতে গিয়েছিল, কারো জন্য মরতে না।'],
  [7.04, 10.28, 'নাসির এগিয়ে এসে গেটের শিক ধরে মাথা নিচু করল।'],
  [10.36, 14.04, 'টর্চটা হাত থেকে পড়ে গিয়ে মাটিতে একপাশে আলো ফেলে রইল।'],
  [14.31, 15.75, 'টাকা আর পাঠাবেন না।'],
];
const BUBBLE = { from: 5.24, to: 7.0, lines: ['আপনার দোষ', 'আমি রাখি না।'] };
function chunks(text, from, to) {
  const w = text.split(/\s+/);
  const n = Math.ceil(w.length / 4), per = Math.ceil(w.length / n);
  const parts = [];
  for (let i = 0; i < w.length; i += per) parts.push(w.slice(i, i + per).join(' '));
  const total = parts.reduce((a, p) => a + p.length, 0);
  let t0 = from; return parts.map((p) => { const d = (to - from) * p.length / total; const r = [t0, t0 + d, p]; t0 += d; return r; });
}
const CAPS = CUES.flatMap(([a, b, txt]) => chunks(txt, a, b));
function captions(t) {
  if (t >= BUBBLE.from && t < BUBBLE.to) return '';     // captions pause while the bubble shows the line
  const c = CAPS.find(([a, b]) => t >= a && t < b);
  if (!c) return '';
  return `<text x="960" y="1012" text-anchor="middle" font-family="Hind Siliguri" font-weight="600" font-size="58" fill="#ffffff" stroke="#141018" stroke-width="9" stroke-linejoin="round" paint-order="stroke">${c[2]}</text>`;
}
function bubble(t, cam, ox, oy) {
  if (t < BUBBLE.from || t >= BUBBLE.to) return '';
  const k = t - BUBBLE.from;
  const pop = k < 0.12 ? lerp(0.4, 1.08, k / 0.12) : k < 0.24 ? lerp(1.08, 1, (k - 0.12) / 0.12) : (BUBBLE.to - t < 0.1 ? lerp(0.6, 1, (BUBBLE.to - t) / 0.1) : 1);
  const head = [ox + (812 - ox) * cam, oy + (450 - oy) * cam];   // Rehana's head (world → screen)
  const cx = 1000, cy = 300, w = 330, h = 150;
  let s = `<g transform="translate(${cx},${cy}) scale(${pop.toFixed(3)}) translate(${-cx},${-cy})">`;
  s += `<path d="M${cx - 70},${cy + h / 2 - 6} L${head[0] + 10},${head[1] - 26} L${cx - 20},${cy + h / 2 - 6} Z" fill="#F8F6F2" stroke="#1C1A24" stroke-width="3" stroke-linejoin="round"/>`;
  s += `<rect x="${cx - w / 2}" y="${cy - h / 2}" width="${w}" height="${h}" rx="34" fill="#F8F6F2" stroke="#1C1A24" stroke-width="3"/>`;
  s += `<rect x="${cx - 69}" y="${cy + h / 2 - 8}" width="48" height="8" fill="#F8F6F2"/>`;
  BUBBLE.lines.forEach((ln, i) => { s += `<text x="${cx}" y="${cy - 10 + i * 54}" text-anchor="middle" font-family="Hind Siliguri" font-weight="600" font-size="44" fill="#1C1A24">${ln}</text>`; });
  return s + `</g>`;
}

function defs() {
  return `<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a111d"/><stop offset=".75" stop-color="#18233a"/><stop offset="1" stop-color="#22304a"/></linearGradient>
  <radialGradient id="moonGlow"><stop offset="0" stop-color="#9fb0cc" stop-opacity=".25"/><stop offset="1" stop-color="#9fb0cc" stop-opacity="0"/></radialGradient>
  <linearGradient id="wallG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a4452"/><stop offset="1" stop-color="#262d38"/></linearGradient>
  <linearGradient id="groundG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2622"/><stop offset="1" stop-color="#181513"/></linearGradient>
  <radialGradient id="bulbWall" cx="300" cy="205" r="620" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffbd6b" stop-opacity=".38"/><stop offset=".45" stop-color="#d98d45" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
  <radialGradient id="bulbFloor" cx="300" cy="760" r="460" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffb35c" stop-opacity=".30"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
  <radialGradient id="bulbPool"><stop offset="0" stop-color="#e59a4e" stop-opacity=".22"/><stop offset="1" stop-color="#e59a4e" stop-opacity="0"/></radialGradient>
  <radialGradient id="bulbAir" cx="300" cy="205" r="140" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffd58a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd58a" stop-opacity="0"/></radialGradient>
  <linearGradient id="coneG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1c8" stop-opacity=".5"/><stop offset="1" stop-color="#fff1c8" stop-opacity=".04"/></linearGradient>
  <radialGradient id="spotG"><stop offset="0" stop-color="#ffeec2" stop-opacity=".45"/><stop offset="1" stop-color="#ffeec2" stop-opacity="0"/></radialGradient>
  <linearGradient id="wedgeG" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff0c4" stop-opacity=".55"/><stop offset=".5" stop-color="#f3d99c" stop-opacity=".2"/><stop offset="1" stop-color="#f3d99c" stop-opacity="0"/></linearGradient>
  <linearGradient id="barLit" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e9cf8e"/><stop offset="1" stop-color="#e9cf8e" stop-opacity="0"/></linearGradient>
  <radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#05070b" stop-opacity=".72"/></radialGradient>
  <filter id="ol" x="-15%" y="-15%" width="130%" height="130%"><feMorphology in="SourceAlpha" operator="dilate" radius="3.5" result="d"/><feFlood flood-color="#141018"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="soft" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="5"/></filter>
  <pattern id="check" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#56616d"/><rect width="14" height="3" fill="#6f7b88"/><rect width="3" height="14" fill="#6f7b88"/><rect y="7" width="14" height="1.5" fill="#414a55"/><rect x="7" width="1.5" height="14" fill="#414a55"/></pattern>
</defs>`;
}

function scene(t) {
  const cam = 1 + 0.075 * ss(0, 15, t);
  const ox = 1080, oy = 640;
  const n = nasir(t, 'body');
  const tr = torch(t, n.hand);
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${defs()}`;
  s += `<g transform="translate(${ox},${oy}) scale(${cam}) translate(${-ox},${-oy})">`;
  s += sky(t) + far() + wall() + clothesline() + ground();
  s += `<g filter="url(#ol)">${n.svg}</g>` + tr.beam + `<g filter="url(#ol)">${tr.svg}</g>`;
  s += gate(tr.lit) + `<g filter="url(#ol)">${nasir(t, 'front').svg}</g>`;
  s += veranda(t);
  s += `<circle cx="300" cy="205" r="140" fill="url(#bulbAir)"/>`;
  s += `<g filter="url(#ol)">${jobeda(t)}</g><g filter="url(#ol)">${rehana(t, tr.lit)}</g>`;
  s += `</g><rect width="1920" height="1080" fill="url(#vig)"/>`;
  s += bubble(t, cam, ox, oy) + captions(t);
  // fade in / out
  const fade = Math.max(1 - ss(0, 0.5, t), ss(14.3, 15, t));
  if (fade > 0) s += `<rect width="1920" height="1080" fill="#000" opacity="${fade.toFixed(3)}"/>`;
  return s + `</svg>`;
}


// ---- film use: the night gate world (approved prototype), parameterised ----
// o.pt: prototype time driving Nasir and the torch (defaults to t)
// o.nasir: 'proto' | 'sil' (nameless silhouette) | 'none';  o.rehana, o.jobeda: show the prototype figures
function gateDefs() { return defs().replace('<defs>', '').replace('</defs>', ''); }
function world(t, o = {}) {
  const pt = o.pt ?? t;
  let s = sky(t) + far() + wall() + clothesline() + ground();
  let tr = { beam: '', svg: '', lit: 0 }, n = { svg: '', hand: [0, 0] };
  if (o.nasir !== 'none') {
    n = nasir(pt, 'body');
    tr = torch(pt, n.hand);
    const flt = o.nasir === 'sil' ? 'url(#sil)' : 'url(#ol)';
    s += `<g filter="${flt}">${n.svg}</g>` + tr.beam + `<g filter="url(#ol)">${tr.svg}</g>`;
  }
  s += gate(tr.lit);
  if (o.nasir === 'proto') s += `<g filter="url(#ol)">${nasir(pt, 'front').svg}</g>`;
  s += veranda(t);
  s += `<circle cx="300" cy="205" r="140" fill="url(#bulbAir)"/>`;
  if (o.jobeda) s += `<g filter="${o.jobedaSil ? 'url(#sil)' : 'url(#ol)'}">${jobeda(o.jt ?? pt)}</g>`;
  if (o.rehana) s += `<g filter="url(#ol)">${rehana(o.rt ?? pt, tr.lit)}</g>`;
  return s;
}
module.exports = { world, gateDefs, T };

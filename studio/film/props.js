// Insert shots (close-ups of hands and objects), screen space 1920×1080.
// Each returns { base, lit }: base is lit by the shot's look; lit (phone screens) is drawn after it.
const { OUT, f, P, ss, lerp, cl, rng, shade, tint } = require('./core.js');
const T = (x, y, txt, size = 56, c = '#1C1A24', w = 600, anchor = 'middle') => `<text x="${f(x)}" y="${f(y)}" text-anchor="${anchor}" font-family="Hind Siliguri" font-weight="${w}" font-size="${size}" fill="${c}">${txt}</text>`;
const O = `stroke="${OUT}" stroke-width="3.5"`;
const SKIN = '#a87d60', SKIN_OLD = '#9c785e';

function wood(y = 560) { return `<rect width="1920" height="1080" fill="#5a4535"/><rect y="${y}" width="1920" height="${1080 - y}" fill="#6a4f3c"/>` + [0, 1, 2, 3, 4, 5].map((i) => `<path d="M0,${y + 60 + i * 80} Q960,${y + 40 + i * 82} 1920,${y + 70 + i * 80}" stroke="#5a4232" stroke-width="3" fill="none"/>`).join(''); }
function bigHand(x, y, rot, sc, skin = SKIN, pose = 'flat', sleeve = null) {
  let s = `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)}) scale(${f(sc)})">`;
  if (sleeve) s += `<rect x="-70" y="120" width="140" height="300" fill="${sleeve}" ${O}/>`;
  s += `<path d="M-60,140 L-62,20 Q-60,-20 -20,-24 L40,-24 Q66,-20 64,20 L60,140 Z" fill="${skin}" ${O}/>`;
  if (pose === 'flat') { for (let i = 0; i < 4; i++) s += `<rect x="${-54 + i * 29}" y="-100" width="26" height="${90 - Math.abs(i - 1.5) * 10}" rx="13" fill="${skin}" ${O}/>`; s += `<rect x="58" y="-10" width="24" height="70" rx="12" transform="rotate(-30,70,40)" fill="${skin}" ${O}/>`; }
  if (pose === 'grip') { for (let i = 0; i < 4; i++) s += `<rect x="${-54 + i * 29}" y="-50" width="26" height="46" rx="13" fill="${shade(skin, 0.05)}" ${O}/>`; s += `<rect x="50" y="-40" width="24" height="60" rx="12" transform="rotate(-50,62,-10)" fill="${skin}" ${O}/>`; }
  if (pose === 'pinch') { s += `<rect x="-40" y="-110" width="26" height="96" rx="13" transform="rotate(10,-27,-60)" fill="${skin}" ${O}/><rect x="-10" y="-90" width="26" height="70" rx="13" fill="${skin}" ${O}/><rect x="20" y="-60" width="24" height="44" rx="12" fill="${skin}" ${O}/><rect x="54" y="-60" width="24" height="70" rx="12" transform="rotate(-40,66,-20)" fill="${skin}" ${O}/>`; }
  return s + '</g>';
}
function phoneBody(x, y, w, h, rot = 0, back = false, color = '#8e2f2b') {
  return `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)})"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${w * 0.12}" fill="${back ? color : '#1a1d24'}" ${O}/>` + (back ? `<circle cx="${-w * 0.25}" cy="${-h * 0.36}" r="${w * 0.07}" fill="#2a2a2a"/>` : `<rect x="${-w / 2 + 3}" y="${-h / 2 + 3}" width="${w - 6}" height="${h - 6}" rx="${w * 0.1}" fill="none" stroke="${color}" stroke-width="5"/>`) + '</g>';
}
// a held phone, screen to camera (red edge = the Hero Prop)
function screenPhone(content, t, o = {}) {
  const x = 960, y = 560, w = 520, h = 900;
  let base = wood(o.tableY ?? 2000);
  if (o.bg) base = o.bg;
  base += `<g filter="url(#ol)">${phoneBody(x, y + 60, w, h, o.rot || 0, false, o.color || '#8e2f2b')}</g>`;
  base += `<g filter="url(#ol)">${bigHand(x + 230, y + 420, -30, 1.4, o.skin || SKIN, 'grip')}</g>`;
  let lit = `<g transform="rotate(${f(o.rot || 0)},${x},${y + 60})"><rect x="${x - w / 2 + 22}" y="${y + 60 - h / 2 + 40}" width="${w - 44}" height="${h - 80}" rx="30" fill="${o.screenC || '#e9edf2'}"/>`;
  lit += content(x, y - 300 + 60, w - 44) + '</g>';
  return { base, lit };
}

const INSERTS = {
  phoneTable(t, o) {   // red phone buzzing on the machine table
    let base = wood(520);
    base += `<path d="M-40,520 L1100,520 L1100,140 Q1100,60 1020,60 L-40,60 Z" fill="#26272b"/><rect x="0" y="200" width="900" height="16" fill="#b9a46a" opacity=".6"/>`;
    const buzz = o.buzz && t > (o.buzzAt ?? 0.3) && t < (o.buzzTo ?? 2.6) ? Math.sin(t * 90) * 4 : 0;
    base += `<g filter="url(#ol)">${phoneBody(1420 + buzz, 780, 220, 400, 74 + buzz * 0.4, !o.face, '#8e2f2b')}</g>`;
    if (o.book) base += `<g filter="url(#ol)"><rect x="160" y="660" width="560" height="380" rx="6" fill="#4c6a80" transform="rotate(-6,440,850)"/><rect x="190" y="690" width="500" height="320" rx="4" fill="none" stroke="#7d93a3" stroke-width="6" transform="rotate(-6,440,850)"/><path d="M300,760 L420,720 L540,800 Z" fill="#c9b48a" transform="rotate(-6,440,850)"/></g>`;
    let lit = '';
    if (o.face && o.lit) lit += `<g transform="rotate(74,1420,780)"><rect x="1328" y="602" width="184" height="356" rx="16" fill="#cfe0f4" opacity="${f(o.lit)}"/></g>`;
    if (buzz) lit += `<g opacity=".5"><path d="M1240,640 q-20,30 0,60 M1210,620 q-30,50 0,100 M1600,900 q20,-30 0,-60 M1630,920 q30,-50 0,-100" stroke="#e8e2d2" stroke-width="5" fill="none"/></g>`;
    return { base, lit };
  },
  sms(t, o) {
    return screenPhone((x, y, w) => {
      const a = ss(0.3, 0.8, t);
      return `<g opacity="${f(a)}"><rect x="${x - w / 2 + 30}" y="${y + 120}" width="${w - 60}" height="230" rx="24" fill="#ffffff" stroke="#c9d0da" stroke-width="3"/>` +
        T(x, y + 200, '০১•••••••••', 40, '#6a7484', 500) + T(x, y + 290, '৳৬,০০০ ক্যাশ ইন', 54, '#1C1A24', 700) + '</g>';
    }, t, o);
  },
  missed(t, o) {
    return screenPhone((x, y, w) => `<circle cx="${x}" cy="${y + 200}" r="70" fill="#c9d0da"/><path d="M${x - 30},${y + 180} l60,40 M${x + 30},${y + 180} l-60,40" stroke="#6a7484" stroke-width="10"/>` + T(x, y + 360, '৪ মিসড কল', 60, '#1C1A24', 700), t, o);
  },
  contact(t, o) {
    const n = Math.floor(cl((t - 0.3) / 1.6) * 11);
    return screenPhone((x, y, w) => {
      let s = T(x, y + 220, '•'.repeat(n), 54, '#1C1A24', 600);
      if (t > (o.nameAt ?? 2.2)) s += `<g opacity="${f(ss(o.nameAt ?? 2.2, (o.nameAt ?? 2.2) + 0.4, t))}"><rect x="${x - w / 2 + 40}" y="${y + 300}" width="${w - 80}" height="120" rx="20" fill="#ffffff" stroke="#c9d0da" stroke-width="3"/>` + T(x, y + 380, 'নাসির রুম', 60, '#1C1A24', 700) + '</g>';
      return s;
    }, t, o);
  },
  ringing(t, o) {
    const pulse = 0.5 + 0.5 * Math.sin(t * 8);
    return screenPhone((x, y, w) => `<circle cx="${x}" cy="${y + 220}" r="${f(80 + pulse * 14)}" fill="#c9e0cf" opacity=".7"/><circle cx="${x}" cy="${y + 220}" r="70" fill="#5a9a6a"/><path d="M${x - 28},${y + 200} q10,50 56,40" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round"/>` + T(x, y + 400, 'নাসির', 72, '#1C1A24', 700), t, { ...o, bg: o.bg || `<rect width="1920" height="1080" fill="#2a2620"/>` });
  },
  send(t, o) {
    return screenPhone((x, y, w) => T(x, y + 240, '৳৬,০০০', 76, '#1C1A24', 700) + `<path d="M${x - 60},${y + 320} L${x + 60},${y + 320} M${x + 30},${y + 290} L${x + 60},${y + 320} L${x + 30},${y + 350}" stroke="#4a6a8a" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`, t, o);
  },
  lock(t, o) {
    const { figure, CAST } = require('./rig.js');
    return screenPhone((x, y, w) => `<rect x="${x - w / 2}" y="${y - 20}" width="${w}" height="${740}" rx="30" fill="#b8c6cc"/><clipPath id="lk"><rect x="${x - w / 2}" y="${y - 20}" width="${w}" height="740" rx="30"/></clipPath><g clip-path="url(#lk)"><g filter="url(#ol)"><g transform="translate(${x},${y + 1060}) scale(1.75)">${figure(CAST.mitu, { turn: 0.15, expr: 'soft', armL: { e: [8, 98], h: [10, 192] }, armR: { e: [8, 98], h: [10, 192] } }, 1 / 1.75)}</g></g></g>`, t, { ...o, color: '#1b1c20' });
  },
  book(t, o) { return INSERTS.phoneTable(t, { ...o, book: true }); },
  wheel(t, o) {
    let base = `<rect width="1920" height="1080" fill="#8c9792"/><rect y="760" width="1920" height="320" fill="#5d4332"/>`;
    const k = ss(o.stopAt ?? 0.8, (o.stopAt ?? 0.8) + 0.5, t);
    const ang = (t < (o.stopAt ?? 0.8) ? t * 720 : (o.stopAt ?? 0.8) * 720 + k * 90);
    base += `<g filter="url(#ol)"><path d="M0,760 L0,320 Q0,240 80,240 L700,240 L700,760 Z" fill="#26272b"/><g transform="translate(1000,520) rotate(${f(ang)})"><circle r="260" fill="none" stroke="#3a3b40" stroke-width="44"/><circle r="50" fill="#3a3b40"/>${[0, 60, 120, 180, 240, 300].map((a) => `<rect x="-8" y="-250" width="16" height="200" fill="#3a3b40" transform="rotate(${a})"/>`).join('')}</g></g>`;
    base += `<g filter="url(#ol)">${bigHand(lerp(1500, 1230, ss(0, o.stopAt ?? 0.8, t)), 420, -100, 1.5, SKIN, 'flat', '#6a403b')}</g>`;
    return { base, lit: '' };
  },
  tea(t, o) {
    let base = `<rect width="1920" height="1080" fill="#b8ab92"/><rect y="560" width="1920" height="520" fill="#6a5240"/><rect y="560" width="1920" height="30" fill="#7d6450"/>`;
    base += `<g filter="url(#ol)"><path d="M800,500 L1120,500 L1090,760 L830,760 Z" fill="#e8e2d6"/><path d="M1120,560 Q1220,580 1110,690" stroke="#e8e2d6" stroke-width="30" fill="none"/><ellipse cx="960" cy="500" rx="160" ry="26" fill="#9a6a42"/><ellipse cx="960" cy="780" rx="230" ry="40" fill="#e0dacb"/></g>`;
    const st = (i) => `<path d="M${920 + i * 40},${470 - ((t * 40 + i * 30) % 120)} q20,-30 0,-60 q-20,-30 0,-60" stroke="#fff" stroke-width="6" fill="none" opacity="${f(0.35 * (1 - ((t * 40 + i * 30) % 120) / 120))}"/>`;
    base += st(0) + st(1) + st(2);
    return { base, lit: '' };
  },
  jati(t, o) {
    let base = `<rect width="1920" height="1080" fill="#a59880"/><rect y="700" width="1920" height="380" fill="#8a7e6a"/>`;
    const cut = Math.abs(Math.sin(t * 2.6));
    base += `<g filter="url(#ol)"><ellipse cx="960" cy="860" rx="360" ry="70" fill="#7a5a3a"/>${[...Array(9)].map((_, i) => `<ellipse cx="${700 + i * 60}" cy="${850 + (i % 2) * 20}" rx="26" ry="18" fill="#9a6a4a"/>`).join('')}</g>`;
    base += `<g filter="url(#ol)"><g transform="translate(1000,620) rotate(${f(-14 + cut * 18)})"><path d="M-300,-20 L60,-8 L60,8 L-300,20 Z" fill="#5a5a60"/><path d="M60,-10 L360,-30 L360,0 L60,10 Z" fill="#6a4a30"/></g><g transform="translate(1000,660) rotate(8)"><path d="M-300,-12 L60,-6 L60,6 L-300,12 Z" fill="#6a4a30"/></g></g>`;
    base += `<g filter="url(#ol)">${bigHand(1400, 600 - cut * 30, -80, 1.3, SKIN_OLD, 'grip', '#ddd6c7')}${bigHand(560, 780, 60, 1.2, SKIN_OLD, 'pinch', '#ddd6c7')}</g>`;
    return { base, lit: '' };
  },
  ribbon(t, o) {
    let base = `<rect width="1920" height="1080" fill="#6f7a5a"/>`;
    base += `<g filter="url(#ol)"><path d="M700,0 Q760,500 720,1080 L1200,1080 Q1160,500 1220,0 Z" fill="#17120f"/>${[...Array(8)].map((_, i) => `<ellipse cx="${960 + (i % 2) * 14}" cy="${180 + i * 100}" rx="70" ry="60" fill="#1d1713"/>`).join('')}</g>`;
    const wrap = ss(0.3, 1.8, t);
    base += `<g filter="url(#ol)"><path d="M960,700 Q${1100 + wrap * 100},${640} ${1200},${760 - wrap * 80} Q${1260},${840} ${1150 - wrap * 60},${880}" stroke="#e8e4da" stroke-width="26" fill="none"/></g>`;
    base += `<g filter="url(#ol)">${bigHand(1260, 760, -120 + Math.sin(t * 3) * 6, 1.3, SKIN, 'pinch', '#6a403b')}</g>`;
    return { base, lit: '' };
  },
  ledger(t, o) {
    let base = `<rect width="1920" height="1080" fill="#7d8a80"/><rect y="560" width="1920" height="520" fill="#8a7660"/>`;
    const k = ss(0.4, 1.2, t);
    base += `<g filter="url(#ol)"><rect x="560" y="620" width="800" height="360" rx="8" fill="#e8e2d2"/>${[...Array(8)].map((_, i) => `<line x1="600" y1="${670 + i * 36}" x2="${1320}" y2="${670 + i * 36}" stroke="#9aa6b0" stroke-width="3"/>`).join('')}<path d="M960,620 L${f(lerp(1360, 560, k))},${f(620 - Math.sin(k * Math.PI) * 120)} L${f(lerp(1360, 560, k))},${f(980 - Math.sin(k * Math.PI) * 120)} L960,980 Z" fill="#3e4a5a"/></g>`;
    base += `<g filter="url(#ol)">${bigHand(lerp(1380, 700, k), 760 - Math.sin(k * Math.PI) * 140, -70, 1.2, '#9a7559', 'flat', '#6b6a55')}</g>`;
    return { base, lit: '' };
  },
  trunk(t, o) {
    let base = `<rect width="1920" height="1080" fill="#3a3430"/>`;
    base += `<g filter="url(#ol)"><path d="M260,300 L1660,300 L1600,1080 L320,1080 Z" fill="#5e7682"/><path d="M330,360 L1590,360 L1550,1080 L370,1080 Z" fill="#2a2e32"/></g>`;
    base += `<g filter="url(#ol)"><path d="M420,420 L1200,440 L1180,640 L440,620 Z" fill="url(#checkLungi)"/><ellipse cx="1360" cy="520" rx="150" ry="90" fill="#efebe2"/><path d="M1220,520 Q1360,440 1500,520" stroke="#bdb6a6" stroke-width="5" fill="none"/></g>`;
    const k = ss(0.8, 2.0, t);
    base += `<g filter="url(#ol)">${phoneBody(860, 820, 170, 320, 80, false, '#1b1c20')}</g>`;
    base += `<g filter="url(#ol)">${bigHand(lerp(1700, 1020, k), lerp(1100, 860, k), -60, 1.3, SKIN, 'flat', '#6a403b')}</g>`;
    return { base, lit: '' };
  },
  charger(t, o) {
    let base = `<rect width="1920" height="1080" fill="#2e2a26"/>`;
    base += `<g filter="url(#ol)">${phoneBody(760, 560, 320, 600, 0, false, '#1b1c20')}</g>`;
    // the pin misses twice, then goes in
    const tries = [0.4, 1.0, 1.6];
    let px = 760, py = 1000, ok = t > 1.9;
    for (let i = 0; i < 3; i++) { const a = tries[i]; if (t > a && t < a + 0.6) { const k = Math.sin(((t - a) / 0.6) * Math.PI); px = 760 + (i < 2 ? (i ? -40 : 46) * k : 0); py = 1000 - k * 120; } }
    if (ok) { px = 760; py = 880; }
    base += `<g filter="url(#ol)"><rect x="${f(px - 22)}" y="${f(py)}" width="44" height="90" rx="6" fill="#e8e4dc"/><rect x="${f(px - 8)}" y="${f(py - 22)}" width="16" height="24" fill="#9a9a9a"/><path d="M${f(px)},${f(py + 90)} Q${f(px + 200)},1100 ${f(px + 400)},1080" stroke="#e8e4dc" stroke-width="14" fill="none"/></g>`;
    base += `<g filter="url(#ol)">${bigHand(px + 120, py + 120, -40, 1.3, SKIN, 'pinch', '#6a403b')}</g>`;
    const on = ss(o.onAt ?? 2.3, (o.onAt ?? 2.3) + 0.4, t);
    const lit = on > 0 ? `<rect x="620" y="282" width="280" height="556" rx="28" fill="#cfe0f4" opacity="${f(on * 0.95)}"/><circle cx="760" cy="560" r="${f(40 + 20 * on)}" fill="#ffffff" opacity="${f(on * 0.5)}"/>` : '';
    return { base, lit };
  },
  bolt(t, o) {
    let base = `<rect width="1920" height="1080" fill="#7a8aa8"/>`;
    base += `<g filter="url(#ol)"><rect x="0" y="420" width="1920" height="120" fill="#4a5266"/><rect x="900" y="0" width="120" height="1080" fill="#56607a"/><rect x="840" y="380" width="240" height="200" rx="10" fill="#6a7488"/></g>`;
    const sl = ss(0.5, 3, t) * 40;
    base += `<g filter="url(#ol)"><g transform="translate(${f(1110 + sl)},480)"><rect x="-10" y="-22" width="140" height="44" fill="#8a94a8"/><polygon points="-40,-46 0,-46 20,0 0,46 -40,46 -60,0" fill="#9aa4b8"/>${[0, 1, 2, 3, 4].map((i) => `<line x1="${20 + i * 22}" y1="-22" x2="${32 + i * 22}" y2="22" stroke="#6a7488" stroke-width="5"/>`).join('')}</g></g>`;
    return { base, lit: '' };
  },
  tasbih(t, o) {
    let base = `<rect width="1920" height="1080" fill="#3a352e"/><rect y="640" width="1920" height="440" fill="#cfc8b8"/>`;
    const stop = o.stopAt ?? 1.0, go = o.goAt ?? 2.4;
    const moving = t < stop || t > go;
    const step = moving ? (t < stop ? t : t - (go - stop)) : stop;
    const ph = (step % 0.9) / 0.9;
    let beads = '';
    for (let i = 0; i < 16; i++) { const a = (i - ph) / 15 * Math.PI * 1.2 - 0.3; beads += `<circle cx="${f(960 + Math.sin(a) * 260)}" cy="${f(380 + (1 - Math.cos(a)) * 300)}" r="26" fill="#4a3226"/>`; }
    base += `<g filter="url(#ol)">${beads}</g>`;
    base += `<g filter="url(#ol)">${bigHand(1080, 480, -95, 1.4, SKIN_OLD, 'pinch', '#ddd6c7')}</g>`;
    return { base, lit: '' };
  },
  pillow(t, o) {
    let base = `<rect width="1920" height="1080" fill="#3a352e"/>`;
    base += `<g filter="url(#ol)"><ellipse cx="760" cy="560" rx="560" ry="240" fill="#e2dccd"/><rect x="0" y="720" width="1920" height="360" fill="#cfc8b8"/></g>`;
    const k = ss(0.3, 1.6, t);
    let beads = ''; for (let i = 0; i < 16; i++) { const a = i / 15 * Math.PI * 1.6; beads += `<circle cx="${f(1320 + Math.cos(a) * 120)}" cy="${f(lerp(520, 800, k) + Math.sin(a) * 50)}" r="20" fill="#4a3226"/>`; }
    base += `<g filter="url(#ol)">${beads}</g><g filter="url(#ol)">${bigHand(1360, lerp(400, 700, k), -150, 1.3, SKIN_OLD, 'pinch', '#ddd6c7')}</g>`;
    return { base, lit: '' };
  },
  bag(t, o) {
    let base = `<rect width="1920" height="1080" fill="#c9bca4"/><rect y="760" width="1920" height="320" fill="#a1968a"/><rect x="1300" y="80" width="400" height="760" fill="#5a4636"/><rect x="1330" y="110" width="340" height="730" fill="#3a2e26"/>`;
    base += `<g filter="url(#ol)"><path d="M560,560 L1100,560 L1140,900 L520,900 Z" fill="#6a7a6a"/><path d="M700,560 Q830,420 960,560" stroke="#4a5a4a" stroke-width="24" fill="none"/><rect x="600" y="640" width="500" height="20" fill="#5a6a5a"/></g>`;
    return { base, lit: '' };
  },
  doorbolt(t, o) {
    let base = `<rect width="1920" height="1080" fill="#4a3c30"/>`;
    base += `<g filter="url(#ol)"><rect x="200" y="0" width="760" height="1080" fill="#5d4a3a"/><rect x="960" y="0" width="760" height="1080" fill="#574535"/><rect x="1500" y="440" width="120" height="160" fill="#3a3a3a"/><rect x="340" y="440" width="120" height="160" fill="#3a3a3a"/></g>`;
    const k = ss(o.at ?? 0.2, (o.at ?? 0.2) + 0.3, t);
    base += `<g filter="url(#ol)"><rect x="300" y="${f(lerp(380, 480, k))}" width="1380" height="70" rx="8" fill="#6a5240" transform="rotate(${f(lerp(-6, 0, k))},400,${f(lerp(380, 480, k))})"/></g>`;
    return { base, lit: '' };
  },
  anchal(t, o) {
    let base = `<rect width="1920" height="1080" fill="#b6a588"/>`;
    const k = ss(0.3, 0.9, t);
    base += `<g filter="url(#ol)"><path d="M300,0 L1500,0 Q1560,600 1400,1080 L500,1080 Q360,600 300,0 Z" fill="#5b6870"/><path d="M500,1080 Q360,600 300,0" stroke="#c08a4e" stroke-width="10" fill="none"/></g>`;
    base += `<g filter="url(#ol)">${bigHand(lerp(260, 520, k), 620, 80, 1.4, '#a98063', k > 0.6 ? 'grip' : 'flat', '#6f7a5a')}</g>`;
    if (k > 0.6) base += `<path d="M470,560 Q520,620 470,700" stroke="#4a555c" stroke-width="10" fill="none"/>`;
    return { base, lit: '' };
  },
  paan(t, o) {
    let base = `<rect width="1920" height="1080" fill="#a59880"/><rect y="640" width="1920" height="440" fill="#8a7e6a"/>`;
    // lid: closes at closeAt, opens at openAt, paan placed on the lid at placeAt
    const c = ss(o.closeAt ?? 0.6, (o.closeAt ?? 0.6) + 0.5, t), op = ss(o.openAt ?? 2.2, (o.openAt ?? 2.2) + 0.5, t);
    const lid = cl(c - op);            // 1 = closed
    base += `<g filter="url(#ol)"><path d="M560,620 L1360,620 L1400,900 L520,900 Z" fill="#b39a5a"/><ellipse cx="960" cy="620" rx="400" ry="50" fill="#6a5a3a"/>${lid < 0.5 ? '<ellipse cx="820" cy="610" rx="70" ry="22" fill="#5e7a3e"/><ellipse cx="1060" cy="606" rx="40" ry="16" fill="#e8e2d2"/>' : ''}</g>`;
    const lx = lerp(1500, 960, lid), ly = lerp(560, 600, lid), rot = lerp(-60, 0, lid);
    base += `<g filter="url(#ol)"><ellipse cx="${f(lx)}" cy="${f(ly)}" rx="410" ry="56" transform="rotate(${f(rot)},${f(lx)},${f(ly)})" fill="#c9ae6a"/><circle cx="${f(lx)}" cy="${f(ly - 40)}" r="22" fill="#9a8040" transform="rotate(${f(rot)},${f(lx)},${f(ly)})"/></g>`;
    const pl = ss(o.placeAt ?? 99, (o.placeAt ?? 99) + 0.6, t);
    if (pl > 0) base += `<g filter="url(#ol)"><path d="M${f(lerp(1500, 1040, pl))},${f(lerp(300, 520, pl))} l70,-30 l40,40 l-70,30 Z" fill="#5e7a3e"/></g>`;
    base += `<g filter="url(#ol)">${bigHand(lerp(1600, 1200, Math.max(1 - Math.abs(lid - 0.5) * 2, pl * (1 - ss((o.placeAt ?? 99) + 0.8, (o.placeAt ?? 99) + 1.4, t)))), 420, -120, 1.2, SKIN_OLD, 'pinch', '#ddd6c7')}</g>`;
    return { base, lit: '' };
  },
  copybook(t, o) {
    let base = wood(300);
    base += `<g filter="url(#ol)"><rect x="300" y="360" width="900" height="620" rx="6" fill="#f0ece2" transform="rotate(-4,750,670)"/></g>`;
    for (let i = 0; i < 12; i++) base += `<line x1="340" y1="${420 + i * 46}" x2="1160" y2="${400 + i * 46}" stroke="#9fb0c0" stroke-width="3"/>`;
    for (let i = 0; i < 7; i++) base += `<path d="M${380 + (i % 3) * 240},${470 + Math.floor(i / 3) * 140} l40,-20 l20,40 l50,-30" stroke="#3a4a6a" stroke-width="5" fill="none"/>`;
    base += `<g filter="url(#ol)">${phoneBody(1520, 640, 220, 400, 12, true, '#8e2f2b')}</g>`;
    base += `<g filter="url(#ol)">${bigHand(900, 900, -20, 1.2, SKIN, 'pinch', '#6a403b')}</g>`;
    return { base, lit: '' };
  },
};

module.exports = { INSERTS };

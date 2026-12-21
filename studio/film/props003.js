// Story 003 «শেষ ডাক» insert shots (hands and objects), screen space 1920×1080.
// Each returns { base, lit }: base is lit by the shot's look; lit (screens, flame) is drawn after it.
// Red appears only on the Hero Prop: the mill's pay pouch, mended by Anowara with thick black stitches.
const { OUT, f, ss, lerp, cl, rng, shade } = require('./core.js');
const O = `stroke="${OUT}" stroke-width="3.5"`;
const SKIN = '#a07a5c', SKIN_M = '#9a7559', SKIN_K = '#9c785e', SLEEVE = '#6f7a80', SLEEVE_K = '#5e6a5c';
const T = (x, y, txt, size = 56, c = '#1C1A24', w = 600) => `<text x="${f(x)}" y="${f(y)}" text-anchor="middle" font-family="Hind Siliguri" font-weight="${w}" font-size="${size}" fill="${c}">${txt}</text>`;

function bigHand(x, y, rot, sc, skin = SKIN, pose = 'flat', sleeve = null) {
  let s = `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)}) scale(${f(sc)})">`;
  if (sleeve) s += `<rect x="-70" y="120" width="140" height="300" fill="${sleeve}" ${O}/>`;
  s += `<path d="M-60,140 L-62,20 Q-60,-20 -20,-24 L40,-24 Q66,-20 64,20 L60,140 Z" fill="${skin}" ${O}/>`;
  if (pose === 'flat') { for (let i = 0; i < 4; i++) s += `<rect x="${-54 + i * 29}" y="-100" width="26" height="${90 - Math.abs(i - 1.5) * 10}" rx="13" fill="${skin}" ${O}/>`; s += `<rect x="58" y="-10" width="24" height="70" rx="12" transform="rotate(-30,70,40)" fill="${skin}" ${O}/>`; }
  if (pose === 'grip') { for (let i = 0; i < 4; i++) s += `<rect x="${-54 + i * 29}" y="-50" width="26" height="46" rx="13" fill="${shade(skin, 0.05)}" ${O}/>`; s += `<rect x="50" y="-40" width="24" height="60" rx="12" transform="rotate(-50,62,-10)" fill="${skin}" ${O}/>`; }
  if (pose === 'pinch') { s += `<rect x="-40" y="-110" width="26" height="96" rx="13" transform="rotate(10,-27,-60)" fill="${skin}" ${O}/><rect x="-10" y="-90" width="26" height="70" rx="13" fill="${skin}" ${O}/><rect x="20" y="-60" width="24" height="44" rx="12" fill="${skin}" ${O}/><rect x="54" y="-60" width="24" height="70" rx="12" transform="rotate(-40,66,-20)" fill="${skin}" ${O}/>`; }
  if (pose === 'thumb') { for (let i = 0; i < 4; i++) s += `<rect x="${-54 + i * 29}" y="-56" width="26" height="52" rx="13" fill="${shade(skin, 0.05)}" ${O}/>`; s += `<rect x="40" y="-120" width="26" height="110" rx="13" transform="rotate(-20,53,-10)" fill="${skin}" ${O}/>`; }
  return s + '</g>';
}
// the pouch, big: a cloth pay pouch (potli), gathered at the neck by a cord; the cord's band tore
// and Anowara joined it with dense black stitches, finished with a knot on the reverse.
function pouch(x, y, sc = 1, rot = 0, o = {}) {
  let s = `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)}) scale(${f(sc)})">`;
  // body: soft sack, wide at the bottom
  s += `<path d="M-70,-90 Q-150,-40 -190,60 Q-210,170 -120,200 Q0,226 120,200 Q210,170 190,60 Q150,-40 70,-90 Z" fill="#8e2f2b" ${O}/>`;
  s += `<path d="M-40,-70 Q-90,40 -70,190 M30,-70 Q60,60 40,200 M-120,-10 Q-150,90 -130,180 M110,-10 Q140,100 120,180" stroke="#76231f" stroke-width="5" fill="none"/>`;
  if (o.bulge) s += `<ellipse cx="0" cy="110" rx="130" ry="60" fill="#9a3632" opacity=".7"/>`;
  // gathered neck band (where the mend is)
  s += `<path d="M-86,-128 Q0,-146 86,-128 L80,-84 Q0,-98 -80,-84 Z" fill="#7d2724" ${O}/>`;
  for (let i = -3; i <= 3; i++) s += `<path d="M${i * 22},-138 L${i * 24},-88" stroke="#6a1f1c" stroke-width="3"/>`;
  // ruffle above the band
  s += `<path d="M-70,-140 Q-80,-190 -40,-196 Q-20,-170 0,-200 Q20,-170 40,-196 Q80,-190 70,-140 Z" fill="#8e2f2b" ${O}/>`;
  // the cord, tied in a bow, ends hanging
  s += `<path d="M60,-112 Q140,-150 150,-90 Q120,-80 70,-104 M60,-112 Q150,-60 170,10 M58,-108 Q110,-30 120,40" stroke="${OUT}" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M60,-112 Q140,-150 150,-90 Q120,-80 70,-104 M60,-112 Q150,-60 170,10 M58,-108 Q110,-30 120,40" stroke="#5a1a17" stroke-width="7" fill="none" stroke-linecap="round"/>`;
  // the mend: a seam across the band, crossed by dense black stitches
  s += `<path d="M-50,-140 L-34,-86" stroke="#4a1512" stroke-width="4"/>`;
  for (let i = 0; i < 7; i++) s += `<path d="M${-62 + i * 2},${-138 + i * 8} L${-24 + i * 2},${-130 + i * 8}" stroke="#141018" stroke-width="5.5" stroke-linecap="round"/>`;
  if (o.knot) s += `<circle cx="-18" cy="-80" r="9" fill="#141018"/><path d="M-18,-80 q8,14 2,26" stroke="#141018" stroke-width="4" fill="none"/>`;
  return s + '</g>';
}
function notes(x, y, n, sc = 1, rot = 0) {   // plain, undesigned notes: no real currency artwork
  let s = `<g transform="translate(${f(x)},${f(y)}) rotate(${f(rot)}) scale(${f(sc)})">`;
  for (let i = 0; i < n; i++) s += `<rect x="${-150 + i * 2}" y="${-70 - i * 5}" width="300" height="140" rx="6" fill="${i % 2 ? '#b9b6a2' : '#a9ae9c'}" ${O}/><rect x="${-120 + i * 2}" y="${-44 - i * 5}" width="240" height="88" rx="4" fill="none" stroke="#8a8f7e" stroke-width="3"/>`;
  return s + '</g>';
}
function lampGlow(x, y, r, k) { return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="url(#glowW)" opacity="${f(k)}" style="mix-blend-mode:screen"/>`; }

const INSERTS = {
  // s49–52: the hand lifts the mattress edge; the red pouch underneath; her own stitches
  mattress(t, o) {
    let base = `<rect width="1920" height="1080" fill="#4a382c"/>`;
    for (let i = 0; i < 6; i++) base += `<rect x="0" y="${560 + i * 90}" width="1920" height="80" fill="${i % 2 ? '#6a5240' : '#634b3a'}"/>`;   // cot planks
    const lift = ss(0.2, 1.2, t) * (o.lift ?? 1);
    base += `<g filter="url(#ol)">${pouch(860, 800, 0.95, -10, { knot: o.knot ?? true, bulge: true })}</g>`;
    // the mattress: thick cotton edge, lifted from the right
    const yl = 420 - lift * 330, yr = 420 - lift * 120;
    base += `<g filter="url(#ol)"><path d="M-60,${f(yl)} L1980,${f(yr)} L1980,${f(yr + 190)} L-60,${f(yl + 190)} Z" fill="#d4ccbb"/><path d="M-60,${f(yl + 150)} L1980,${f(yr + 150)}" stroke="#b9af9b" stroke-width="5"/>${[0, 1, 2, 3, 4, 5, 6].map((i) => `<circle cx="${140 + i * 280}" cy="${f(lerp(yl, yr, (140 + i * 280) / 1920) + 80)}" r="7" fill="#a99f8a"/>`).join('')}</g>`;
    base += `<g filter="url(#ol)">${bigHand(1560, lerp(780, 560, lift), -160, 1.5, SKIN, 'grip', SLEEVE)}</g>`;
    return { base, lit: lampGlow(1500, 200, 1100, 0.55) };
  },
  // s51–52 / 123: the mend itself, very close; thumb moves over the stitches (o.thumb)
  stitch(t, o) {
    let base = `<rect width="1920" height="1080" fill="#4a3a30"/>`;
    base += `<g filter="url(#ol)">${pouch(1100, 820, 3.4, 0, { knot: true })}</g>`;
    if (o.thumb) { const k = ss(0.3, 2.4, t); base += `<g filter="url(#ol)">${bigHand(lerp(560, 1080, k), lerp(560, 430, Math.sin(k * Math.PI) * 0.4 + k * 0.5), -70, 1.5, SKIN, 'thumb', SLEEVE)}</g>`; }
    return { base, lit: lampGlow(1400, 120, 1200, 0.5) };
  },
  // s53–56: counting the notes from the pouch
  count(t, o) {
    let base = `<rect width="1920" height="1080" fill="#5a4434"/><rect y="640" width="1920" height="440" fill="#c9c0ae"/>`;
    base += `<g filter="url(#ol)">${pouch(420, 720, 0.8, -20, {})}</g>`;
    const flick = Math.floor(t * 3) % 2;
    base += `<g filter="url(#ol)">${notes(1080, 760, 6, 1.4, -6)}</g>`;
    base += `<g filter="url(#ol)"><rect x="${f(960 + flick * 30)}" y="${f(560 - flick * 20)}" width="300" height="140" rx="6" fill="#b9b6a2" transform="rotate(${f(-20 - flick * 12)},${f(1110 + flick * 30)},630)" ${O}/></g>`;
    base += `<g filter="url(#ol)">${bigHand(1300, 600, -110, 1.3, SKIN, 'pinch', SLEEVE)}${bigHand(820, 880, 40, 1.3, SKIN, 'grip', SLEEVE)}</g>`;
    return { base, lit: lampGlow(1500, 160, 1100, 0.55) };
  },
  // s11 / 72–73 / 280: the white towel, «রাসেল» in blue thread
  towel(t, o) {
    let base = `<rect width="1920" height="1080" fill="#2e3a48"/>`;
    base += `<g filter="url(#ol)"><path d="M180,140 L1760,180 L1720,1000 L220,960 Z" fill="#efebe2"/><path d="M220,880 L1724,920" stroke="#dcd6ca" stroke-width="10"/></g>`;
    base += `<g transform="rotate(1.5,960,560)">${T(1060, 700, 'রাসেল', 170, '#3d5a80', 500)}<path d="M820,740 q240,30 480,0" stroke="#3d5a80" stroke-width="5" fill="none" stroke-dasharray="14 10"/></g>`;
    if (o.finger) { const k = ss(0.4, 2.2, t); base += `<g filter="url(#ol)">${bigHand(lerp(700, 1200, k), 760, -60, 1.4, SKIN, 'thumb', SLEEVE)}</g>`; }
    return { base, lit: o.day ? '' : lampGlow(1500, 100, 1300, 0.45) };
  },
  // s28–29 / 126–127: the phone screen «জসিম ভাই» (black phone: not the Hero Prop)
  jasim(t, o) {
    const x = 960, y = 560, w = 460, h = 820;
    let base = `<rect width="1920" height="1080" fill="${o.night ? '#1e1c1a' : '#4a3c30'}"/>`;
    base += `<g filter="url(#ol)"><rect x="${x - w / 2}" y="${y - h / 2 + 60}" width="${w}" height="${h}" rx="50" fill="#1b1c20"/></g>`;
    base += `<g filter="url(#ol)">${bigHand(x + 210, y + 420, -30, 1.4, o.skin || SKIN_M, 'grip', o.sleeve || '#5a6470')}</g>`;
    const pulse = 0.5 + 0.5 * Math.sin(t * 8);
    let lit = `<rect x="${x - w / 2 + 20}" y="${y - h / 2 + 96}" width="${w - 40}" height="${h - 72}" rx="34" fill="#e9edf2"/>`;
    lit += `<circle cx="${x}" cy="${y - 40}" r="${f(74 + pulse * 12)}" fill="#c9e0cf" opacity=".7"/><circle cx="${x}" cy="${y - 40}" r="64" fill="#5a9a6a"/><path d="M${x - 26},${y - 60} q10,46 52,36" stroke="#fff" stroke-width="13" fill="none" stroke-linecap="round"/>`;
    lit += T(x, y + 140, 'জসিম ভাই', 68, '#1C1A24', 700);
    return { base, lit };
  },
  // s61: pouch pushed under the twine in the basket
  hide(t, o) {
    let base = `<rect width="1920" height="1080" fill="#5a4434"/>`;
    base += `<g filter="url(#ol)"><path d="M160,260 L1760,260 L1600,1080 L320,1080 Z" fill="#9c7a4a"/><ellipse cx="960" cy="260" rx="800" ry="90" fill="#7d5f36"/></g>`;
    const k = ss(0.3, 1.8, t);
    base += `<g filter="url(#ol)">${pouch(960, lerp(380, 640, k), 0.7, 12, {})}</g>`;
    const done = t > 50;
    const R = rng(4); let tw = ''; for (let i = 0; i < 14; i++) { const cx = 300 + R() * 1320, cy = 360 + R() * 200 + (i % 3) * 30; tw += `<ellipse cx="${f(cx)}" cy="${f(cy + (Math.abs(cx - 960) < 300 ? k * 40 : 0))}" rx="${f(120 + R() * 60)}" ry="${f(40 + R() * 16)}" fill="${i % 2 ? '#c2a878' : '#b89c6a'}"/>`; }
    base += `<g filter="url(#ol)">${tw}</g>`;
    if (!done) base += `<g filter="url(#ol)">${bigHand(lerp(1100, 1040, k), lerp(320, 560, k), 170, 1.5, SKIN, 'flat', SLEEVE)}</g>`;
    else base += `<g filter="url(#ol)"><path d="M880,470 Q960,440 1040,470 L1030,520 Q960,500 890,520 Z" fill="#8e2f2b"/></g>`;
    return { base, lit: lampGlow(1600, 100, 1200, 0.5) };
  },
  // s10: clothes go into the suitcase
  pack(t, o) {
    let base = `<rect width="1920" height="1080" fill="#5a4434"/>`;
    base += `<g filter="url(#ol)"><path d="M200,300 L1720,300 L1680,1080 L240,1080 Z" fill="#2e3a48"/><path d="M260,360 L1660,360 L1630,1080 L290,1080 Z" fill="#1d252e"/></g>`;
    base += `<g filter="url(#ol)"><path d="M320,460 L900,470 L890,700 L330,690 Z" fill="url(#checkBlue)"/><path d="M340,720 L900,730 L890,960 L350,950 Z" fill="#6a7480"/><path d="M960,470 L1580,480 L1570,940 L970,930 Z" fill="#3a4250"/><path d="M1180,470 L1260,620 L1340,470" stroke="#2a313c" stroke-width="8" fill="none"/></g>`;
    const k = ss(0.4, 1.8, t);
    base += `<g filter="url(#ol)"><path d="M${f(lerp(1000, 980, k))},${f(lerp(120, 400, k))} l560,10 l-10,180 l-560,-10 Z" fill="#7a7468"/></g>`;
    base += `<g filter="url(#ol)">${bigHand(lerp(1240, 1220, k), lerp(140, 420, k), 170, 1.4, SKIN, 'flat', SLEEVE)}</g>`;
    return { base, lit: lampGlow(1500, 80, 1200, 0.5) };
  },
  // s20–21 memory: the torn band, then her needle pulling black stitches across it
  mend(t, o) {
    let base = `<rect width="1920" height="1080" fill="#6a5240"/>`;
    base += `<g filter="url(#ol)">${pouch(1000, 860, 3.0, 0, { knot: !o.torn && t > 2.2 })}</g>`;
    if (o.torn) base += `<path d="M830,440 l40,30 l-30,30 l40,30" stroke="#3a1210" stroke-width="10" fill="none"/>`;
    else {
      const k = (t * 0.6) % 1; const nx = lerp(720, 900, k), ny = lerp(380, 520, k);
      base += `<g filter="url(#ol)"><path d="M${f(nx)},${f(ny)} L${f(nx + 140)},${f(ny - 120)}" stroke="#c9ccd0" stroke-width="9" stroke-linecap="round"/></g><path d="M${f(nx + 140)},${f(ny - 120)} Q${f(nx + 400)},${f(ny - 300)} 1600,120" stroke="#141018" stroke-width="5" fill="none"/>`;
      base += `<g filter="url(#ol)">${bigHand(nx + 220, ny - 170, -130, 1.3, SKIN, 'pinch', SLEEVE)}</g>`;
    }
    return { base, lit: '' };
  },
  // s46: she unties the knot in her anchal: the folded notes
  anchal(t, o) {
    let base = `<rect width="1920" height="1080" fill="#5a4434"/>`;
    base += `<g filter="url(#ol)"><path d="M200,0 L1500,0 Q1600,600 1460,1080 L380,1080 Q260,600 200,0 Z" fill="${SLEEVE}"/><path d="M380,1080 Q260,600 200,0" stroke="#8a6a4a" stroke-width="12" fill="none"/></g>`;
    const k = ss(0.3, 1.6, t);
    base += `<g filter="url(#ol)"><ellipse cx="760" cy="620" rx="${f(lerp(70, 170, k))}" ry="${f(lerp(60, 110, k))}" fill="#66717a"/></g>`;
    if (k > 0.5) base += `<g filter="url(#ol)">${notes(780, 600, 3, 0.75 * k, -8)}</g>`;
    base += `<g filter="url(#ol)">${bigHand(lerp(1000, 1060, k), 560, -60, 1.3, SKIN, 'pinch', SLEEVE)}${bigHand(560, 760, 50, 1.3, SKIN, 'grip', SLEEVE)}</g>`;
    return { base, lit: lampGlow(1500, 100, 1200, 0.5) };
  },
  // s90: in the basket, under the twine, the red pouch (settled)
  basket(t, o) { return INSERTS.hide(99, o); },
  // s172: fingers grip the basket rim
  rim(t, o) {
    let base = `<rect width="1920" height="1080" fill="#2c2a2e"/>`;
    base += `<g filter="url(#ol)"><path d="M0,560 Q960,470 1920,560 L1920,1080 L0,1080 Z" fill="#9c7a4a"/><path d="M0,560 Q960,470 1920,560" stroke="#7d5f36" stroke-width="40" fill="none"/>${[0, 1, 2, 3].map((i) => `<path d="M0,${640 + i * 100} Q960,${560 + i * 100} 1920,${640 + i * 100}" stroke="#7d5f36" stroke-width="5" fill="none"/>`).join('')}</g>`;
    const k = ss(0.2, 0.7, t);
    base += `<g filter="url(#ol)">${bigHand(940, lerp(470, 520, k), 175, 1.6, SKIN, k > 0.5 ? 'grip' : 'flat', SLEEVE)}</g>`;
    return { base, lit: lampGlow(1200, 1000, 900, 0.7) };
  },
  // s267: mortgage + samiti papers on the chouki, by day
  papers(t, o) {
    let base = `<rect width="1920" height="1080" fill="#6a5240"/>`;
    for (let i = 0; i < 5; i++) base += `<rect x="0" y="${i * 230}" width="1920" height="210" fill="${i % 2 ? '#6a5240' : '#634b3a'}"/>`;
    base += `<g filter="url(#ol)"><rect x="500" y="240" width="700" height="560" fill="#e8e2d2" transform="rotate(-6,850,520)"/><rect x="760" y="300" width="700" height="560" fill="#ddd6c4" transform="rotate(5,1110,580)"/></g>`;
    for (let i = 0; i < 9; i++) base += `<path d="M${820},${380 + i * 50} l560,${44}" stroke="#9aa6b0" stroke-width="4" transform="rotate(5,1110,580)"/>`;
    base += `<circle cx="1300" cy="780" r="46" fill="none" stroke="#5a6a8a" stroke-width="5" opacity=".6"/>`;
    return { base, lit: '' };
  },
  // signature: a sack needle through jute (s21 memory of the mend; s274 the two women sewing)
  jute(t, o) {
    let base = `<rect width="1920" height="1080" fill="#a88d62"/>`;
    for (let y = 0; y < 1080; y += 14) base += `<rect x="0" y="${y}" width="1920" height="5" fill="#9a7f56" opacity=".7"/>`;
    for (let x = 0; x < 1920; x += 14) base += `<rect x="${x}" y="0" width="4" height="1080" fill="#b79c70" opacity=".5"/>`;
    base += `<path d="M0,560 L1920,560" stroke="#8a7048" stroke-width="18"/>`;   // the seam being closed
    const k = (t * 0.45) % 1;
    for (let i = 0; i < 6; i++) base += `<path d="M${200 + i * 140},530 l40,60" stroke="${o.thread || '#d6c296'}" stroke-width="9" stroke-linecap="round"/>`;
    const nx = lerp(1060, 1200, k), ny = lerp(620, 470, k);
    base += `<g filter="url(#ol)"><path d="M${f(nx - 160)},${f(ny + 120)} L${f(nx)},${f(ny)}" stroke="#c9ccd0" stroke-width="10" stroke-linecap="round"/></g>`;
    base += `<path d="M${f(nx)},${f(ny)} Q${f(nx + 200)},${f(ny - 200)} 1700,200" stroke="${o.thread || '#d6c296'}" stroke-width="7" fill="none"/>`;
    base += `<g filter="url(#ol)">${bigHand(nx + 70, ny - 60, -130, 1.4, o.skin || SKIN, 'pinch', o.sleeve || SLEEVE)}</g>`;
    if (o.second) base += `<g filter="url(#ol)">${bigHand(440, 760, 50, 1.4, SKIN_K, 'flat', SLEEVE_K)}</g>`;
    return { base, lit: '' };
  },
};

module.exports = { INSERTS, pouch, notes, bigHand };

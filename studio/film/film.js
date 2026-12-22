// Monmochon film engine: one SVG frame for any time T of a story, from its shots file.
const fs = require('fs');
const core = require('./core.js');
const { f, ss, lerp, cl, look, camAt, captionSVG, bubbleSVG, cardSVG, blinkAt, OUT } = core;
const { figure, ARMS, CAST, holdProp } = require('./rig.js');
const SETS = { ...require('./sets.js'), ...require('./sets003.js') };
const INSERTS = { ...require('./props.js').INSERTS, ...require('./props003.js').INSERTS };
const GATE = require('./gate.js');

// silent hold after the last line before the final fade (the mux pads the audio to match)
const TAIL = 3.0;
function load(storyDir) {
  const tim = JSON.parse(fs.readFileSync(storyDir + '/timings.json', 'utf8'));
  const S = tim.sentences;
  const { SHOTS } = require(storyDir + '/shots.js');
  const shots = SHOTS.map((sh, i) => ({ ...sh, i }));
  shots.forEach((sh, i) => {
    // lead: the shot starts this many seconds before its sentence (a sound heard before the line)
    sh.start = i === 0 ? 0 : S[sh.s - 1].start - (sh.lead || 0);
    sh.end = i + 1 < shots.length ? S[shots[i + 1].s - 1].start - (shots[i + 1].lead || 0) : tim.duration + TAIL;
    sh.dur = sh.end - sh.start;
  });
  const caps = parseSRT(fs.readFileSync(storyDir + '/captions.srt', 'utf8'));
  const bubbles = shots.filter((sh) => sh.bubble).map((sh) => ({ from: S[sh.bubble.s - 1].start, to: S[sh.bubble.s - 1].end + 0.15 }));
  return { S, dur: tim.duration + TAIL, audioDur: tim.duration, shots, caps: chunkCaps(caps), bubbles };
}
function parseSRT(txt) {
  const tc = (x) => { const [h, m, r] = x.split(':'); const [s, ms] = r.split(','); return +h * 3600 + +m * 60 + +s + +ms / 1000; };
  return txt.trim().split(/\n\s*\n/).map((b) => { const L = b.split('\n'); const [a, z] = L[1].split(' --> '); return { a: tc(a), z: tc(z), text: L.slice(2).join(' ').replace(/["“”]/g, '').trim() }; });
}
function chunkCaps(cues) {
  const out = [];
  for (const c of cues) {
    const w = c.text.split(/\s+/);
    const n = Math.ceil(w.length / 4), per = Math.ceil(w.length / n);
    const parts = []; for (let i = 0; i < w.length; i += per) parts.push(w.slice(i, i + per).join(' '));
    const tot = parts.reduce((a, p) => a + p.length, 0);
    let t0 = c.a; for (const p of parts) { const d = (c.z - c.a) * p.length / tot; out.push({ a: t0, z: t0 + d, text: p }); t0 += d; }
  }
  return out;
}

// ---------- actors ----------
const NUM = ['x', 'y', 's', 'turn', 'bow', 'tilt', 'lookX', 'lookY', 'alpha', 'breathK'];
function lerpArm(a, b, k) { return { e: [lerp(a.e[0], b.e[0], k), lerp(a.e[1], b.e[1], k)], h: [lerp(a.h[0], b.h[0], k), lerp(a.h[1], b.h[1], k)] }; }
const armOf = (n) => (typeof n === 'object' ? n : ARMS[n] || ARMS.down);
function actorState(a, t, sh, F) {
  const st = { pose: a.pose || 'stand', view: a.view, turn: a.turn ?? 0.3, expr: a.expr || 'neutral', lookX: a.lookX, lookY: a.lookY, bow: a.bow || 0, tilt: a.tilt || 0, x: a.x, y: a.y, s: a.s || 1, alpha: a.alpha ?? 1, holdL: a.hold?.l, holdR: a.hold?.r, face: a.face || 1 };
  let L = armOf(a.arms?.l || (st.pose === 'sit' || st.pose === 'floor' ? 'lap' : 'down')), R = armOf(a.arms?.r || (st.pose === 'sit' || st.pose === 'floor' ? 'lap' : 'down'));
  for (const act of a.acts || []) {
    const at = act.on ? F.S[act.on - 1].start - sh.start + (act.delay || 0) : (act.at || 0);
    const k = ss(at, at + (act.over ?? 0.7), t);
    if (k <= 0) continue;
    for (const key of NUM) if (act[key] !== undefined) st[key] = lerp(st[key] ?? 0, act[key], k);
    if (act.arms?.l) L = lerpArm(L, armOf(act.arms.l), k);
    if (act.arms?.r) R = lerpArm(R, armOf(act.arms.r), k);
    if (k >= 0.5) for (const key of ['expr', 'view', 'pose', 'face']) if (act[key] !== undefined) st[key] = act[key];
    if (k >= 0.5 && act.hold) { if ('l' in act.hold) st.holdL = act.hold.l; if ('r' in act.hold) st.holdR = act.hold.r; }
  }
  st.armL = L; st.armR = R;
  // speaking: mouth moves only on the character's own lines
  const Tg = sh.start + t;
  st.mouth = 0;
  for (const it of a.speak || []) {
    const [n, fr] = Array.isArray(it) ? it : [it, 0];
    const sn0 = F.S[n - 1], sn = { start: sn0.start + (sn0.end - sn0.start) * fr, end: sn0.end };
    if (Tg >= sn.start && Tg <= sn.end - 0.08) { const ph = (Tg - sn.start) * 7.5; st.mouth = Math.max(0, Math.sin(ph) * 0.8 + Math.sin(ph * 2.3) * 0.25); }
  }
  st.blink = blinkAt(t + sh.start, (a.seed || 1) + sh.i * 7);
  st.breath = 1 + 0.007 * (st.breathK ?? 1) * Math.sin((t + (a.seed || 0)) * 2 * Math.PI / 4.2);
  return st;
}
function headPoint(st) {
  const hy = st.pose === 'stand' ? -300 : -22;
  return [st.x, st.y + (hy - 246) * st.s];
}
function drawActor(a, st, cam) {
  const C = CAST[a.c];
  const z = cam.z * st.s;
  const flt = a.sil ? 'url(#sil)' : 'url(#ol)';
  return `<g filter="${flt}" opacity="${f(st.alpha)}"><g transform="${cam.tr} translate(${f(st.x)},${f(st.y)}) scale(${f(st.s * st.face)},${f(st.s)})">${figure(C, st, 1 / z)}</g></g>`;
}

// ---------- small world props (outlined) ----------
function worldProp(p, cam, t) {
  const u = 1 / (cam.z * (p.s || 1));
  let g = '';
  const O = `stroke="${OUT}" stroke-width="${f(2.6 * u)}"`;
  switch (p.k) {
    case 'phone': g = `<rect x="-22" y="-11" width="44" height="22" rx="5" fill="#8e2f2b" ${O}/>`; if (p.buzz && t > (p.at || 0) && t < (p.to || 99)) g = `<g transform="translate(${f(Math.sin(t * 90) * 2)},0)">${g}</g>`; break;
    case 'phoneUp': g = `<rect x="-22" y="-11" width="44" height="22" rx="5" fill="#1d2330" ${O}/><rect x="-18" y="-8" width="36" height="16" rx="3" fill="#bcd0ec"/>`; break;
    case 'blackphone': g = `<rect x="-22" y="-11" width="44" height="22" rx="5" fill="#1b1c20" ${O}/>`; break;
    case 'book': g = `<rect x="-50" y="-10" width="100" height="20" rx="3" fill="#4c6a80" ${O}/>`; break;
    case 'copybook': g = `<rect x="-60" y="-10" width="120" height="20" rx="2" fill="#f0ece2" ${O}/>`; break;
    case 'cup': g = `<path d="M-12,-26 L12,-26 L10,0 L-10,0 Z" fill="#e8e2d6" ${O}/>`; break;
    case 'glass': g = `<path d="M-11,-30 L11,-30 L9,0 L-9,0 Z" fill="#b9c6c8" ${O}/>`; break;
    case 'paanbox': g = `<path d="M-50,-30 L50,-30 L56,0 L-56,0 Z" fill="#b39a5a" ${O}/><ellipse cx="0" cy="-30" rx="50" ry="9" fill="#c9ae6a" ${O}/>`; break;
    case 'jati': g = `<path d="M-50,-4 L40,-10 L40,0 L-50,4 Z" fill="#5a5a60" ${O}/>`; break;
    case 'tasbih': for (let i = 0; i < 10; i++) g += `<circle cx="${f(Math.cos(i / 9 * 5) * 16)}" cy="${f(Math.sin(i / 9 * 5) * 8)}" r="3.2" fill="#3d2a20"/>`; break;
    case 'bag': g = `<path d="M-60,-70 L60,-70 L66,0 L-66,0 Z" fill="#6a7a6a" ${O}/><path d="M-30,-70 Q0,-110 30,-70" stroke="#4a5a4a" stroke-width="8" fill="none"/>`; break;
    case 'stick': g = `<line x1="0" y1="0" x2="${p.len || 300}" y2="0" stroke="#6b4a2e" stroke-width="10" stroke-linecap="round"/>`; break;
    case 'prayermat': g = `<path d="M-120,-20 L120,-20 L130,10 L-130,10 Z" fill="#4e6a5a" ${O}/><path d="M-100,-12 L100,-12" stroke="#c9b48a" stroke-width="3"/>`; break;
    case 'plate': g = `<ellipse cx="0" cy="0" rx="70" ry="18" fill="#d8d4ca" ${O}/><ellipse cx="0" cy="-4" rx="40" ry="9" fill="#f0ece2"/>`; break;
    case 'torchGround': g = `<g transform="rotate(182)"><rect x="-14" y="-4" width="26" height="8" rx="2" fill="#2d3238" ${O}/><rect x="10" y="-5.5" width="7" height="11" fill="#7f868e" ${O}/></g>`; break;
    case 'trunkOpen': g = `<path d="M-130,-60 L130,-60 L120,0 L-120,0 Z" fill="#2a2e32" ${O}/><path d="M-130,-60 L130,-60 L150,-170 L-110,-170 Z" fill="#6c8692" ${O}/>`; break;
    case 'lamp': g = `<ellipse cx="0" cy="-10" rx="16" ry="10" fill="#e8b45a" ${O}/><rect x="-6" y="-10" width="12" height="20" fill="#6a5a3a" ${O}/>`; break;
    case 'cloth': g = `<path d="M-700,40 Q-300,-30 0,-10 Q300,-40 700,30 L700,200 L-700,200 Z" fill="#ece9e1" ${O}/>`; break;
    case 'blouses': g = `<path d="M-80,-30 L80,-30 L86,0 L-86,0 Z" fill="#7a6a52" ${O}/>`; break;
    // ---- story 003 ----
    case 'pouch': g = require('./props003.js').pouch(0, 0, 0.16, p.rot || 0, { knot: true, bulge: true }); break;
    case 'suitcase': g = `<rect x="-120" y="-150" width="240" height="160" rx="12" fill="#2e3a48" ${O}/><rect x="-120" y="-150" width="240" height="20" rx="8" fill="#3a4858"/><path d="M-40,-150 L-40,-176 L40,-176 L40,-150" stroke="#1d252e" stroke-width="10" fill="none"/>`; break;
    case 'basket': g = require('./sets003.js').basketSVG(0, 0, 1).replace('<g filter="url(#ol)">', '<g>'); break;
    case 'papers': g = `<rect x="-60" y="-8" width="120" height="16" fill="#e8e2d2" ${O}/><rect x="-40" y="-14" width="110" height="14" fill="#ddd6c4" ${O} transform="rotate(-6)"/>`; break;
    case 'cycle': g = `<circle cx="-90" cy="-40" r="44" fill="none" stroke="#3a3d40" stroke-width="8"/><circle cx="90" cy="-30" r="44" fill="none" stroke="#3a3d40" stroke-width="8" transform="rotate(20,90,-30)"/><path d="M-90,-40 L-20,-90 L60,-80 L90,-30 M-20,-90 L0,-40 L-90,-40 M60,-80 L50,-110" stroke="#4a6a8a" stroke-width="9" fill="none"/><path d="M30,-118 L70,-104" stroke="#1d1f20" stroke-width="10"/>`; break;
    case 'sackFull': g = `<path d="M-60,-100 Q0,-120 60,-100 L70,40 Q0,56 -70,40 Z" fill="#b09668" ${O}/><path d="M-50,-60 L50,-60 M-56,-10 L56,-10" stroke="#8a7048" stroke-width="4"/>`; break;
    case 'tiffin': g = `<rect x="-20" y="-50" width="40" height="50" rx="6" fill="#a9b0b4" ${O}/>`; break;
    case 'kupi': g = `<path d="M-16,0 L16,0 L10,-26 L-10,-26 Z" fill="#6a6a6a" ${O}/><path d="M0,-60 q10,14 0,26 q-10,-12 0,-26 Z" fill="#ffd27a"/>`; break;
    case 'sackOpen': g = `<path d="M-160,-30 Q0,-44 160,-30 L150,30 Q0,44 -150,30 Z" fill="#a88d62" ${O}/><path d="M-150,-4 L150,-4" stroke="#8a7048" stroke-width="6"/>`; break;
    default: g = '';
  }
  const flt = p.noOl ? '' : ' filter="url(#ol)"';
  return `<g${flt}><g transform="${cam.tr} translate(${f(p.x)},${f(p.y)}) rotate(${f(p.rot || 0)}) scale(${f(p.s || 1)})">${g}</g></g>`;
}

// ---------- one shot at local time t ----------
function shotSVG(sh, t, F, vt) {
  const lk = sh.look || 'day';
  if (sh.insert) {
    const ins = INSERTS[sh.insert.k](t, sh.insert);
    const z = lerp(sh.cam?.z0 ?? 1, sh.cam?.z1 ?? 1.04, ss(0, sh.dur, t));
    if (vt) vt.focus = sh.vfocus ?? 960;
    let s = `<g transform="translate(960,540) scale(${f(z)}) translate(-960,-540)">${ins.base}</g>` + look(lk);
    s += `<g transform="translate(960,540) scale(${f(z)}) translate(-960,-540)">${ins.lit}</g>`;
    return s + `<rect width="1920" height="1080" fill="url(#${/warm|cold|desat/.test(lk) ? 'vigMem' : 'vig'})"/>`;
  }
  const cam = camAt(sh.cam || {}, t, sh.dur, true);
  let s = '';
  const set = sh.gate ? null : SETS[sh.set];
  const so = sh.so || {};
  if (sh.gate) {
    const g = sh.gate; const pt = typeof g.pt === 'number' ? g.pt : g.pt === undefined ? t : g.pt.from + t;
    s += `<g transform="${cam.tr}">${GATE.world(t, { ...g, pt })}</g>`;
  } else {
    s += `<g transform="${cam.tr}">${set(so, t)}</g>`;
  }
  const states = (sh.actors || []).map((a) => [a, actorState(a, t, sh, F)]);
  if (vt) { // vertical framing: centre on the actors (or a set focus) in screen space
    const fg = states.filter(([a]) => a.layer !== 'back' && !a.noFocus);
    const pts = (fg.length ? fg : states).map(([, st]) => cam.pt(...headPoint(st))[0]);
    vt.focus = sh.vfocus !== undefined ? sh.vfocus : pts.length ? pts.reduce((x, y) => x + y, 0) / pts.length : 960;
  }
  for (const [a, st] of states) if (a.layer === 'back') s += drawActor(a, st, cam);
  if (set && set.front && sh.frontBetween !== false) s += `<g transform="${cam.tr}">${set.front(so, t)}</g>`;
  for (const p of sh.props || []) s += worldProp(p, cam, t);
  for (const [a, st] of states) if (a.layer !== 'back') s += drawActor(a, st, cam);
  for (const p of sh.fg || []) s += worldProp(p, cam, t);
  if (!sh.gate) s += look(lk);
  // light sources (screen blend, after the look)
  const lights = [...(set && set.lights ? set.lights(so) : []), ...(sh.lights || [])];
  for (const L of lights) {
    const k = typeof L.k === 'function' ? L.k(t) : L.k;
    if (L.poly) s += `<g transform="${cam.tr}"><polygon points="${L.poly.map((p) => p.join(',')).join(' ')}" fill="#ffc37a" opacity="${f(k * 0.5)}" filter="url(#soft2)" style="mix-blend-mode:screen"/></g>`;
    else s += `<g transform="${cam.tr}"><circle cx="${f(typeof L.x === 'function' ? L.x(t) : L.x)}" cy="${f(typeof L.y === 'function' ? L.y(t) : L.y)}" r="${L.r}" fill="url(#${L.c === 'phone' ? 'glowPhone' : L.c === 'cold' ? 'glowC' : 'glowW'})" opacity="${f(k)}" style="mix-blend-mode:screen"/></g>`;
  }
  s += `<rect width="1920" height="1080" fill="url(#${/warm|cold|desat/.test(lk) ? 'vigMem' : 'vig'})"/>`;
  // speech bubble (screen space)
  if (sh.bubble) {
    const sn = F.S[sh.bubble.s - 1], Tg = sh.start + t;
    if (Tg >= sn.start && Tg < sn.end + 0.15) {
      let tip;
      if (sh.bubble.tipWorld) tip = cam.pt(...sh.bubble.tipWorld);
      else { const who = states[sh.bubble.who || 0][1]; const hp = headPoint(who); tip = cam.pt(hp[0] + (sh.bubble.tipDx || 0), hp[1] - 70 * who.s); }
      if (vt) vt.bubble = { lines: sh.bubble.lines, k: { in: Tg - sn.start, out: sn.end + 0.15 - Tg }, tip };
      else s += bubbleSVG(sh.bubble.lines, { in: Tg - sn.start, out: sn.end + 0.15 - Tg }, sh.bubble.box, tip);
    }
  }
  return s;
}

function frame(Tg, F) {
  let i = F.shots.findIndex((sh) => Tg >= sh.start && Tg < sh.end);
  if (i < 0) i = F.shots.length - 1;
  const sh = F.shots[i], t = Tg - sh.start;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${core.defs().replace('</defs>', GATE.gateDefs() + '</defs>')}`;
  s += `<rect width="1920" height="1080" fill="#000"/>`;
  s += shotSVG(sh, t, F);
  // transition in
  const tr = sh.tr;
  if (tr === 'dissolve' && i > 0 && t < 0.9) s += `<g opacity="${f(1 - ss(0, 0.9, t))}">${shotSVG(F.shots[i - 1], Tg - F.shots[i - 1].start, F)}</g>`;
  if (tr === 'fade' && t < 0.6) s += `<rect width="1920" height="1080" fill="#000" opacity="${f(1 - ss(0, 0.6, t))}"/>`;
  if (sh.trOut === 'fade' && i < F.shots.length - 1) s += `<rect width="1920" height="1080" fill="#000" opacity="${f(ss(sh.dur - 0.6, sh.dur, t))}"/>`;
  if (i === 0 && t < 0.8) s += `<rect width="1920" height="1080" fill="#000" opacity="${f(1 - ss(0, 0.8, t))}"/>`;
  if (Tg > F.dur - 2.0) s += `<rect width="1920" height="1080" fill="#000" opacity="${f(ss(F.dur - 2.0, F.dur - 0.3, Tg))}"/>`;
  // text: card, captions (paused during bubbles)
  if (sh.card) s += cardSVG(sh.card, { in: t - 0.3, out: Math.min(3.4, sh.dur - 0.3) - t });
  const inBubble = F.bubbles.some((b) => Tg >= b.from && Tg < b.to);
  if (!inBubble) { const c = F.caps.find((c) => Tg >= c.a && Tg < c.z); if (c) s += captionSVG(c.text); }
  return s + '</svg>';
}

// ---------- vertical (Shorts) frame: 1080x1920, the landscape scene redrawn at 1.778x around its subject ----------
const VK = 1920 / 1080, VW = 1080 / VK; // landscape width visible in a 9:16 frame
function vCaption(text) {
  return `<text x="540" y="1390" text-anchor="middle" font-family="Hind Siliguri" font-weight="600" font-size="66" fill="#ffffff" stroke="${OUT}" stroke-width="11" stroke-linejoin="round" paint-order="stroke">${text}</text>`;
}
function vScene(sh, t, F, smooth) {
  const vt = {}; const body = shotSVG(sh, t, F, vt);
  let fx = vt.focus ?? 960; if (smooth && smooth[sh.i] !== undefined) fx = smooth[sh.i];
  const x0 = cl(fx - VW / 2, 0, 1920 - VW);
  return { svg: `<g transform="scale(${f(VK)}) translate(${f(-x0)},0)">${body}</g>`, vt, x0 };
}
function vframe(tau, F, Sh) {
  // Sh: {a, b, headline, hold}; film time runs a..b, then holds the last frame
  const Tg = cl(Sh.a + tau, Sh.t0 ?? Sh.a, Sh.t1 ?? Sh.b - 1 / 48);
  let i = F.shots.findIndex((sh) => Tg >= sh.start && Tg < sh.end); if (i < 0) i = F.shots.length - 1;
  const sh = F.shots[i], t = Tg - sh.start;
  const defs = core.defs().replace('radius="3.5"', 'radius="2"').replace('</defs>', GATE.gateDefs() + '</defs>');
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#000"/>`;
  // focus fixed per shot (taken at the shot's middle inside the clip) so the frame doesn't wander
  const mid = (Math.max(sh.start, Sh.t0 ?? Sh.a) + Math.min(sh.end, Sh.t1 ?? Sh.b)) / 2 - sh.start;
  const fx = Sh.focus?.[sh.s] ?? (() => { const vt = {}; shotSVG(sh, mid, F, vt); return vt.focus ?? 960; })();
  const sc = vScene(sh, t, F, { [sh.i]: fx });
  s += sc.svg;
  const first = F.shots.findIndex((x) => (Sh.t0 ?? Sh.a) >= x.start && (Sh.t0 ?? Sh.a) < x.end);
  if (sh.tr === 'dissolve' && i > first && t < 0.9) { const p = F.shots[i - 1]; const fp = Sh.focus?.[p.s] ?? 960; s += `<g opacity="${f(1 - ss(0, 0.9, t))}">${vScene(p, Tg - p.start, F, { [p.i]: fp }).svg}</g>`; }
  if (sh.tr === 'fade' && i > first && t < 0.6) s += `<rect width="1080" height="1920" fill="#000" opacity="${f(1 - ss(0, 0.6, t))}"/>`;
  if (tau < 0.35) s += `<rect width="1080" height="1920" fill="#000" opacity="${f(1 - ss(0, 0.35, tau))}"/>`;
  // bubble in vertical space
  if (sc.vt.bubble) {
    const B = sc.vt.bubble; const tip = [(B.tip[0] - sc.x0) * VK, B.tip[1] * VK];
    const by = cl(tip[1] - 300, 520, 1150);
    s += bubbleSVG(B.lines, B.k, { x: 540, y: by }, tip);
  }
  if (sh.card) s += cardSVG(sh.card, { in: t - 0.3, out: Math.min(3.4, sh.dur - 0.3) - t }).replace('<g ', '<g transform="translate(0,360)" ');
  const inBubble = F.bubbles.some((b) => Tg >= b.from && Tg < b.to);
  if (!inBubble && Sh.a + tau < Sh.b && Sh.a + tau >= (Sh.t0 ?? 0) - 0.05) { const c = F.caps.find((c) => Tg >= c.a && Tg < c.z); if (c) s += vCaption(c.text); }
  if (Sh.headline) { const k = 1 - ss(3.0, 3.6, tau); if (k > 0) s += `<text x="540" y="300" text-anchor="middle" font-family="Hind Siliguri" font-weight="600" font-size="92" fill="#ffffff" stroke="${OUT}" stroke-width="14" stroke-linejoin="round" paint-order="stroke" opacity="${f(k)}">${Sh.headline}</text>`; }
  return s + '</svg>';
}

module.exports = { load, frame, shotSVG, vframe, actorState, drawActor, SETS };

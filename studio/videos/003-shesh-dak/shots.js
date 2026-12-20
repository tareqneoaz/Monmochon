// Story 003 «শেষ ডাক» — VISUAL PROTOTYPE (6 key frames, not the shot list).
const cam = (z0, z1, x, y, x1, y1) => ({ z0, z1, x0: x, y0: y, x1: x1 ?? x, y1: y1 ?? y });
const still = (z, x, y) => ({ z0: z, z1: z, x0: x, y0: y, x1: x, y1: y });
const A = (c, x, y, s, o = {}) => ({ c, x, y, s, ...o });
const SHOTS = [
  // 1 cold open: nameless, fog, the bus light; red only on the pouch
  { s: 1, set: 'crossroads', so: { busFar: 0.25 }, look: 'dawn', cam: cam(1.0, 1.06, 960, 560),
    actors: [A('anowara', 820, 900, 0.62, { sil: true, turn: 0.3, arms: { l: 'chest', r: 'chest' }, seed: 1 }),
             A('rasel', 1010, 905, 0.64, { sil: true, turn: -0.3, seed: 2 })],
    fg: [{ k: 'pouch', x: 820, y: 640, s: 1.0 }, { k: 'suitcase', x: 1090, y: 905, s: 0.5 }] },
  // 2 the night before: packing; Rasel in the jacket at the mirror; Harun with the papers
  { s: 9, set: 'house', so: { scOpen: true, scX: 1080, scY: 950, lamp: 1 }, look: 'lampNight', cam: still(1.0, 960, 540),
    actors: [A('harun', 520, 700, 0.82, { pose: 'sit', turn: 0.3, expr: 'tired', lookY: 1, arms: { l: 'show', r: 'show' }, hold: { r: 'papers' }, seed: 5 }),
             A('anowara', 820, 950, 0.86, { pose: 'floor', turn: 0.4, expr: 'soft', arms: { l: 'work', r: 'show' }, hold: { r: 'towel' }, seed: 1 }),
             A('raselJacket', 1250, 880, 0.86, { turn: -0.55, lookX: -1, expr: 'smile', seed: 2 })] },
  // 3 the mattress lifted: the pouch
  { s: 49, insert: { k: 'mattress' }, look: 'lampInsert', cam: { z0: 1, z1: 1.05 } },
  // 4 her own stitch
  { s: 51, insert: { k: 'stitch' }, look: 'lampInsert' },
  // 5 Kulsum's veranda, 2:30 a.m., kupi
  { s: 161, set: 'veranda', so: { kupi: [980, 772] }, look: 'kupiNight', cam: still(1.25, 980, 600),
    actors: [A('kulsum', 840, 770, 0.8, { pose: 'floor', turn: 0.4, lookX: 1, expr: 'sad', seed: 3 }),
             A('anowara', 1130, 770, 0.8, { pose: 'floor', turn: -0.4, lookX: -0.4, lookY: 1, expr: 'dread', arms: { l: 'lap', r: 'lap' }, seed: 1 })],
    fg: [{ k: 'basket', x: 1130, y: 760, s: 0.8 }] },
  // 6 a week later: the two women sewing at the doorstep
  { s: 273, set: 'doorstep', look: 'afternoon', cam: still(1.15, 820, 620),
    actors: [A('anowara', 640, 780, 0.85, { pose: 'floor', turn: 0.35, expr: 'soft', lookY: 1, arms: { l: 'work', r: 'work' }, hold: { r: 'needle' }, seed: 1 }),
             A('kulsum', 940, 780, 0.85, { pose: 'floor', turn: -0.35, expr: 'neutral', lookY: 1, arms: { l: 'work', r: 'work' }, hold: { l: 'needle' }, seed: 3 })],
    props: [{ k: 'sackOpen', x: 790, y: 800, s: 0.9 }] },
];
module.exports = { SHOTS };

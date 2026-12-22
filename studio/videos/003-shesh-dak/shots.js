// Story 003 «শেষ ডাক»: 126 shots (approved shot list, monmochon-data/stories/003/shot-list.md).
// Each shot starts on sentence `s`; it ends where the next shot starts. World = 1920×1080 set coordinates.
const cam = (z0, z1, x, y, x1, y1) => ({ z0, z1, x0: x, y0: y, x1: x1 ?? x, y1: y1 ?? y });
const still = (z, x, y) => ({ z0: z, z1: z, x0: x, y0: y, x1: x, y1: y });
const A = (c, x, y, s, o = {}) => ({ c, x, y, s, ...o });
// head height for camera framing: standing figure vs seated/floor
const headY = (y, s, pose) => (pose === 'stand' || !pose ? y - 546 * s : y - 268 * s);
const close = (x, y, s, pose, z = 2.5, push = 0.1, dy = 40) => cam(z, z + push, x, headY(y, s, pose) + dy);
const two = (x1, x2, yh, z = 1.7, push = 0.06) => cam(z, z + push, (x1 + x2) / 2, yh);

// ---- house blocking (H1) ----
const NIGHT = { lamp: 1 }, PACK = { lamp: 1, scOpen: true, scX: 1080, scY: 950 };
const DAWN0 = { lamp: 0.45 };                     // before dawn: lamp low
const DAY = { day: true, suitcase: true, scX: 1600, scY: 960 };
const AN_FLOOR = (o = {}) => A('anowara', 820, 950, 0.86, { pose: 'floor', turn: 0.4, seed: 1, ...o });
const HARUN = (o = {}) => A('harun', 520, 700, 0.82, { pose: 'sit', turn: 0.3, seed: 5, ...o });
const RASEL_MIRROR = (o = {}) => A('raselJacket', 1250, 880, 0.86, { turn: -0.55, seed: 2, ...o });
const AN_COT = (o = {}) => A('anowara', 1480, 690, 0.82, { pose: 'sit', turn: -0.35, seed: 1, ...o });
const RASEL_WALL = (o = {}) => A('rasel', 1120, 900, 0.88, { turn: 0.45, seed: 2, ...o });
const KUL_CH = (o = {}) => A('kulsum', 420, 700, 0.82, { pose: 'sit', turn: 0.4, lookX: 1, seed: 3, ...o });
const AN_CH = (o = {}) => A('anowara', 650, 700, 0.82, { pose: 'sit', turn: -0.3, lookX: -0.6, seed: 1, ...o });
const H = (so, look = 'lampNight') => ({ set: 'house', so, look });

// ---- crossroads (R1) ----
const R = (so = {}) => ({ set: 'crossroads', so, look: 'dawn' });
const MOTHER_SIL = A('anowara', 820, 900, 0.62, { sil: true, turn: 0.3, arms: { l: 'chest', r: 'chest' }, seed: 1 });
const SON_SIL = A('rasel', 1010, 905, 0.64, { sil: true, turn: -0.3, seed: 2 });
const POUCH_CHEST = { k: 'pouch', x: 820, y: 640, s: 1.0 };
const AN_R = (o = {}) => A('anowara', 760, 900, 0.8, { turn: 0.4, seed: 1, ...o });
const RA_R = (o = {}) => A('rasel', 960, 905, 0.82, { turn: -0.35, seed: 2, ...o });
const HA_R = (o = {}) => A('harun', 560, 900, 0.8, { turn: 0.4, seed: 5, ...o });

// ---- Kulsum's veranda (K1) ----
const K = { set: 'veranda', so: { kupi: [980, 772] }, look: 'kupiNight' };
const KUL_V = (o = {}) => A('kulsum', 840, 770, 0.8, { pose: 'floor', turn: 0.4, lookX: 1, seed: 3, ...o });
const AN_V = (o = {}) => A('anowara', 1130, 770, 0.8, { pose: 'floor', turn: -0.4, lookX: -0.4, seed: 1, ...o });
const BASKET_V = { k: 'basket', x: 1130, y: 760, s: 0.8 };

const SHOTS = [
  // ===== 1 cold open =====
  { s: 1, ...R({ busFar: 0.2 }), cam: cam(1.0, 1.08, 960, 560), actors: [MOTHER_SIL, SON_SIL], fg: [POUCH_CHEST, { k: 'suitcase', x: 1090, y: 905, s: 0.5 }] },
  { s: 3, ...R({ busFar: 0.45 }), cam: cam(3.0, 3.2, 820, 650), actors: [MOTHER_SIL], fg: [POUCH_CHEST] },
  { s: 4, ...R({ busFar: 0.55 }), cam: cam(2.0, 2.1, 1040, 740), actors: [SON_SIL], fg: [{ k: 'suitcase', x: 1090, y: 905, s: 0.5 }] },
  { s: 5, ...R({ busFar: 0.6 }), cam: cam(2.6, 2.7, 920, 640), actors: [MOTHER_SIL, SON_SIL], fg: [POUCH_CHEST] },
  { s: 6, ...R({ bus: true }), cam: still(1.0, 960, 540), actors: [A('conductor', 1320, 700, 0.62, { sil: true, turn: -0.4, arms: { l: 'door', r: 'raise' }, seed: 9 }), MOTHER_SIL, SON_SIL], fg: [POUCH_CHEST, { k: 'suitcase', x: 1090, y: 905, s: 0.5 }] },
  { s: 8, ...R({ busFar: 0.1, fog: 1.6 }), cam: cam(1.15, 1.0, 960, 560), trOut: 'fade', actors: [MOTHER_SIL, SON_SIL], fg: [POUCH_CHEST] },
  // ===== 2 the night before =====
  { s: 9, ...H(PACK), tr: 'fade', card: 'আগের রাত', cam: still(1.0, 960, 540),
    actors: [HARUN({ expr: 'tired', lookY: 1, arms: { l: 'show', r: 'show' }, hold: { r: 'papers' } }), AN_FLOOR({ expr: 'soft', arms: { l: 'work', r: 'work' } })] },
  { s: 10, insert: { k: 'pack' }, look: 'lampInsert' },
  { s: 11, insert: { k: 'towel' }, look: 'lampInsert', cam: { z0: 1, z1: 1.06 } },
  { s: 12, ...H(PACK), cam: cam(1.6, 1.68, 1180, 560), actors: [RASEL_MIRROR({ expr: 'smile', speak: [14] }), AN_FLOOR({ lookX: 1, lookY: -0.6, expr: 'soft' })] },
  { s: 15, ...H(PACK), cam: two(1080, 1250, 520, 2.0), actors: [RASEL_MIRROR({ expr: 'smile' }), A('anowara', 1110, 880, 0.84, { turn: 0.5, lookX: 1, lookY: -0.5, expr: 'soft', arms: { l: 'reach', r: 'reach' }, seed: 1 })] },
  { s: 17, ...H(PACK), cam: cam(1.5, 1.5, 560, 560, 360, 560), actors: [HARUN({ expr: 'tired', lookY: 1, arms: { l: 'show', r: 'show' }, hold: { r: 'papers' } })] },
  { s: 20, insert: { k: 'mend', torn: true }, look: 'warm' },
  { s: 21, insert: { k: 'mend' }, look: 'warm' },
  { s: 23, ...H(PACK), cam: cam(1.8, 1.86, 520, 470), actors: [HARUN({ expr: 'tired', lookY: 1, arms: { l: 'show', r: 'show' }, hold: { r: 'papers' } })] },
  { s: 25, ...H(PACK), cam: close(520, 700, 0.82, 'sit', 2.6), actors: [HARUN({ expr: 'hard', lookX: 1, speak: [[26, 0.0], 27] })] },
  { s: 28, lead: 2.3, insert: { k: 'jasim', night: true }, look: 'lampInsert' },
  { s: 30, ...H(PACK), cam: still(1.0, 960, 540),
    actors: [A('rasel', 1000, 860, 0.86, { turn: -0.6, arms: { r: 'phone' }, hold: { r: 'blackphone' }, seed: 2, acts: [{ at: 0.3, x: 200, over: 2.4 }] }), HARUN({ lookX: -1 }), AN_FLOOR({ lookX: 1 })] },
  // ===== 3 the news =====
  { s: 32, ...H(PACK), cam: cam(1.7, 1.74, 330, 520),
    actors: [A('neighbour', 135, 800, 0.84, { layer: 'back', turn: 0.5, lookX: 1, arms: { l: 'door' }, speak: [[32, 0.55], 33, 34], seed: 6 }), A('anowara', 470, 900, 0.86, { turn: -0.5, lookX: -1, expr: 'worried', seed: 1 })] },
  { s: 35, ...H(PACK), cam: still(1.0, 960, 540),
    actors: [A('rasel', 1150, 950, 0.86, { pose: 'floor', turn: -0.3, expr: 'down', bow: 1, seed: 2 }), A('anowara', 880, 950, 0.86, { pose: 'floor', turn: 0.3, lookX: 1, expr: 'worried', seed: 1 }), HARUN({ lookY: 1 })],
    props: [{ k: 'plate', x: 1150, y: 990, s: 0.6 }, { k: 'plate', x: 880, y: 990, s: 0.6 }] },
  { s: 39, ...H(PACK), cam: close(880, 950, 0.86, 'floor', 2.7, 0.2), actors: [A('anowara', 880, 950, 0.86, { pose: 'floor', turn: 0.3, expr: 'dread', lookX: 0.6, seed: 1 })] },
  { s: 41, set: 'mill', look: 'desat', card: 'বারো বছর আগে', cam: still(1.1, 900, 560),
    actors: [A('hok', 1100, 900, 0.82, { turn: -0.4, lookX: -1, expr: 'hard', arms: { r: 'raise' }, seed: 8 }), A('boyBappi', 880, 900, 0.6, { turn: 0.3, bow: 1, expr: 'down', seed: 11 }), A('boyRasel', 640, 900, 0.6, { turn: 0.5, lookX: 1, expr: 'worried', seed: 12 }), A('anowaraYoung', 220, 880, 0.7, { turn: 0.6, lookX: 1, expr: 'sad', seed: 1 })],
    props: [{ k: 'cycle', x: 980, y: 905, s: 0.8 }] },
  // ===== 4 the discovery =====
  { s: 45, ...H(PACK), cam: still(1.0, 960, 540), actors: [A('rasel', 400, 860, 0.86, { turn: -0.6, seed: 2, acts: [{ at: 0.2, x: 150, over: 2.0 }] }), AN_FLOOR({ lookX: -1 })] },
  { s: 46, insert: { k: 'anchal' }, look: 'lampInsert' },
  { s: 48, ...H(PACK), cam: cam(1.3, 1.36, 1300, 600), actors: [A('anowara', 1180, 900, 0.86, { turn: 0.6, lookX: 1, expr: 'soft', seed: 1, acts: [{ at: 0.3, x: 1300, over: 2 }, { at: 2.4, arms: { r: 'reach' } }] })] },
  { s: 49, lead: 1.6, insert: { k: 'mattress' }, look: 'lampInsert', cam: { z0: 1, z1: 1.05 } },
  { s: 51, insert: { k: 'stitch' }, look: 'lampInsert', cam: { z0: 1, z1: 1.08 } },
  { s: 53, insert: { k: 'count' }, look: 'lampInsert' },
  { s: 56, ...H(PACK), cam: cam(2.6, 2.9, 1330, 450), actors: [A('anowara', 1330, 900, 0.86, { turn: 0.2, expr: 'dread', lookY: 1, arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' }, seed: 1 })] },
  { s: 57, lead: 2.1, ...H(PACK), cam: still(1.2, 1300, 600), actors: [A('anowara', 1330, 900, 0.86, { turn: 0.5, expr: 'dread', lookX: -1, arms: { r: 'reach' }, seed: 1, acts: [{ at: 1.2, lookX: 1, lookY: 1 }] })] },
  { s: 60, insert: { k: 'hide' }, look: 'lampInsert' },
  { s: 62, ...H(PACK), cam: close(820, 950, 0.86, 'floor', 2.4), actors: [AN_FLOOR({ expr: 'hard', lookY: 1, arms: { l: 'work', r: 'work' } })], fg: [{ k: 'basket', x: 700, y: 980, s: 0.9 }] },
  { s: 64, ...H(PACK), cam: two(520, 820, 560, 1.45), actors: [HARUN({ lookX: 1, expr: 'neutral', speak: [65] }), AN_FLOOR({ lookX: -1, expr: 'hard', speak: [66, 67] })], fg: [{ k: 'basket', x: 700, y: 980, s: 0.9 }] },
  { s: 68, ...H(PACK), cam: still(1.0, 960, 540), actors: [HARUN({ lookY: 1, expr: 'tired', arms: { l: 'show', r: 'show' }, hold: { r: 'papers' } }), AN_FLOOR({ lookY: 1, expr: 'sad' })], fg: [{ k: 'basket', x: 700, y: 980, s: 0.9 }] },
  { s: 71, ...H(PACK), cam: cam(1.6, 1.66, 900, 640), actors: [AN_FLOOR({ lookY: 1, expr: 'sad', arms: { l: 'show', r: 'show' }, hold: { r: 'towel' } })], fg: [{ k: 'basket', x: 700, y: 980, s: 0.9 }] },
  { s: 73, insert: { k: 'towel', finger: true }, look: 'lampInsert' },
  // ===== 5 Kulsum's visit =====
  { s: 74, lead: 1.6, ...H(NIGHT), card: 'সাড়ে দশটা', cam: cam(1.7, 1.74, 330, 520),
    actors: [A('kulsum', 135, 800, 0.84, { layer: 'back', turn: 0.5, lookX: 1, expr: 'sad', arms: { r: 'show' }, hold: { r: 'tiffin' }, seed: 3 }), A('anowara', 470, 900, 0.86, { turn: -0.5, lookX: -1, expr: 'worried', seed: 1 })] },
  { s: 77, ...H(NIGHT), cam: two(420, 650, 470, 1.9), actors: [KUL_CH({ expr: 'sad', speak: [77, 78] }), AN_CH({ expr: 'worried' })], fg: [{ k: 'basket', x: 535, y: 830, s: 0.8 }] },
  { s: 79, ...H(NIGHT), cam: still(1.25, 600, 600), actors: [KUL_CH({ expr: 'sad' }), AN_CH({ expr: 'worried' })], fg: [{ k: 'basket', x: 535, y: 830, s: 0.8 }] },
  { s: 81, ...H(NIGHT), cam: close(420, 700, 0.82, 'sit', 2.5), actors: [KUL_CH({ expr: 'worried', speak: [[81, 0], 82, 83] }), AN_CH({ expr: 'worried' })] },
  { s: 84, ...H(NIGHT), cam: close(650, 700, 0.82, 'sit', 2.6, 0.15), actors: [KUL_CH({ expr: 'sad' }), AN_CH({ expr: 'hard', lookY: 1 })] },
  { s: 85, ...H(NIGHT), cam: two(420, 650, 470, 1.9), actors: [KUL_CH({ expr: 'sad', speak: [85, 86], acts: [{ on: 87, arms: { r: 'reach' } }] }), AN_CH({ expr: 'sad', lookY: 1 })], fg: [{ k: 'basket', x: 535, y: 830, s: 0.8 }] },
  { s: 88, ...H(NIGHT), cam: close(420, 700, 0.82, 'sit', 2.5), actors: [KUL_CH({ expr: 'worried', speak: [88, 89], arms: { r: 'reach' } }), AN_CH({ expr: 'sad' })] },
  { s: 90, insert: { k: 'basket' }, look: 'lampInsert', cam: { z0: 1, z1: 1.06 } },
  { s: 91, ...H(NIGHT), cam: close(650, 700, 0.82, 'sit', 2.6), actors: [KUL_CH({ expr: 'sad' }), AN_CH({ expr: 'sad', speak: [[91, 0]] })] },
  { s: 92, ...H(NIGHT), cam: cam(1.7, 1.74, 330, 520),
    actors: [A('kulsum', 135, 800, 0.84, { layer: 'back', turn: 0.6, lookX: 1, expr: 'soft', speak: [93, 94], seed: 3 }), A('anowara', 470, 900, 0.86, { turn: -0.5, lookX: -1, expr: 'hard', seed: 1 })] },
  // ===== 6 the confrontation =====
  { s: 95, ...H({ lamp: 1, scX: 1000, scY: 960 }), card: 'সাড়ে এগারোটা', cam: still(1.0, 960, 540),
    actors: [AN_COT({ expr: 'hard', lookX: -1 }), A('rasel', 330, 900, 0.86, { turn: 0.6, lookX: 1, expr: 'surprised', seed: 2, acts: [{ at: 0.4, x: 900, over: 2.5 }] })],
    props: [{ k: 'pouch', x: 1600, y: 676, s: 1.1 }] },
  { s: 98, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: still(1.35, 1200, 600),
    actors: [AN_COT({ expr: 'hard', lookX: -1 }), A('rasel', 900, 900, 0.86, { turn: 0.5, lookX: 1, expr: 'dread', seed: 2 })], props: [{ k: 'pouch', x: 1600, y: 676, s: 1.1 }] },
  { s: 99, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: close(900, 900, 0.86, 'stand', 2.4),
    actors: [A('rasel', 900, 900, 0.86, { turn: 0.5, lookX: 1, expr: 'dread', speak: [99], seed: 2 })] },
  { s: 102, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: still(1.0, 960, 540),
    actors: [AN_COT({ expr: 'hard', lookX: -1 }), A('rasel', 900, 900, 0.86, { turn: -0.6, seed: 2, acts: [{ at: 0.2, x: 330, over: 1.6 }, { at: 1.8, arms: { l: 'door' } }, { at: 2.6, x: 1120, turn: 0.45, over: 1.8 }] })] },
  { s: 104, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: close(1120, 900, 0.88, 'stand', 2.3, 0.15), actors: [RASEL_WALL({ expr: 'worried', speak: [104, 105, 106] })] },
  { s: 107, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: two(1120, 1480, 480, 1.5), actors: [RASEL_WALL({ expr: 'down', lookY: 1, speak: [108] }), AN_COT({ expr: 'hard', lookX: -1, speak: [107] })] },
  { s: 109, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: close(1120, 900, 0.88, 'stand', 2.5), actors: [RASEL_WALL({ expr: 'down', lookY: 1, speak: [110, 111, 112] })] },
  { s: 113, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: close(1480, 690, 0.82, 'sit', 2.6), actors: [AN_COT({ expr: 'hard', lookX: -1, speak: [113] })] },
  { s: 114, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: two(1120, 1480, 480, 1.5), actors: [RASEL_WALL({ expr: 'worried', speak: [114, 115, 116] }), AN_COT({ expr: 'hard', lookY: 1 })] },
  { s: 117, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: close(1120, 900, 0.88, 'stand', 2.3, 0.2), actors: [RASEL_WALL({ expr: 'sad', speak: [[118, 0.45], 119, 120, 121] })] },
  { s: 122, insert: { k: 'stitch', thumb: true }, look: 'lampInsert' },
  { s: 124, ...H({ lamp: 1, scX: 1000, scY: 960 }), cam: close(1480, 690, 0.82, 'sit', 2.5, 0.25), actors: [AN_COT({ expr: 'sad', lookY: 1, arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' } })] },
  // ===== 7 Jasim's call =====
  { s: 126, card: 'রাত একটা', insert: { k: 'jasim', night: true }, look: 'lampInsert' },
  { s: 130, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: close(1480, 690, 0.82, 'sit', 2.5), actors: [AN_COT({ expr: 'worried', lookX: -0.5, arms: { r: 'phone' }, hold: { r: 'blackphone' } })] },
  { s: 132, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: close(1120, 900, 0.88, 'stand', 2.4), actors: [RASEL_WALL({ expr: 'dread' })] },
  { s: 135, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: two(1120, 1480, 480, 1.5), actors: [RASEL_WALL({ expr: 'down', lookY: 1 }), AN_COT({ expr: 'hard', lookX: -1, speak: [136], arms: { r: 'show' }, hold: { r: 'blackphone' } })] },
  { s: 137, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: cam(1.8, 1.85, 1120, 450), actors: [RASEL_WALL({ expr: 'worried', lookY: 1, speak: [137, 138, 139] })] },
  { s: 141, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: close(1120, 900, 0.88, 'stand', 2.4, 0.2), actors: [RASEL_WALL({ expr: 'sad', lookY: 1, speak: [141, 142, 143] })] },
  { s: 144, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: cam(2.3, 2.5, 1480, 600), actors: [AN_COT({ expr: 'hard', lookY: 1, arms: { l: 'lap', r: 'lap' }, hold: { r: 'pouch' } })] },
  { s: 148, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: close(1480, 690, 0.82, 'sit', 2.6), actors: [AN_COT({ expr: 'hard', lookX: 0.4, lookY: 0.3, hold: { r: 'pouch' } })] },
  { s: 150, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: two(1120, 1480, 480, 1.5), actors: [RASEL_WALL({ expr: 'worried' }), AN_COT({ expr: 'hard', lookX: -1, speak: [[150, 0], 151], hold: { r: 'pouch' } })] },
  { s: 152, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: close(1120, 900, 0.88, 'stand', 2.4), actors: [RASEL_WALL({ expr: 'dread', speak: [153] })] },
  { s: 154, ...H({ lamp: 0.8, scX: 1000, scY: 960 }), cam: close(1480, 690, 0.82, 'sit', 2.4, 0.3), actors: [AN_COT({ expr: 'sad', lookY: 1, hold: { r: 'pouch' } })] },
  // ===== 8 the night walk, Kulsum's veranda =====
  { s: 157, set: 'veranda', so: { kupi: [980, 772] }, look: 'kupiNight', card: 'রাত আড়াইটা', cam: cam(1.0, 1.0, 960, 540, 1000, 540),
    actors: [A('anowara', 120, 1000, 0.9, { turn: 0.6, expr: 'hard', lookY: 0.5, arms: { r: 'show' }, seed: 1, acts: [{ at: 0.2, x: 700, over: 8 }] }), KUL_V({ expr: 'sad', lookX: -1 })],
    fg: [{ k: 'basket', x: 120, y: 900, s: 0.7 }] },
  { s: 160, ...K, cam: cam(2.2, 2.3, 840, 600), actors: [KUL_V({ expr: 'sad', lookX: 0.5, lookY: 1, acts: [{ on: 162, lookX: 1, lookY: -0.2, expr: 'worried' }] })] },
  { s: 163, ...K, cam: still(1.3, 1000, 640), actors: [KUL_V({ expr: 'surprised', speak: [163, 164, 165] }), A('anowara', 1260, 980, 0.9, { turn: -0.5, lookX: -1, expr: 'dread', seed: 1 })] },
  { s: 166, ...K, cam: still(1.25, 980, 600), actors: [KUL_V({ expr: 'sad' }), AN_V({ expr: 'dread', lookY: 1 })], fg: [BASKET_V] },
  { s: 170, ...K, cam: close(840, 770, 0.8, 'floor', 2.5, 0.15), actors: [KUL_V({ expr: 'sad', lookY: 0.6, speak: [[170, 0.5]] })] },
  { s: 171, ...K, cam: close(840, 770, 0.8, 'floor', 2.75, 0.2), actors: [KUL_V({ expr: 'sad', lookY: 0.6, speak: [171] })] },
  { s: 172, insert: { k: 'rim' }, look: 'kupiNight' },
  { s: 173, ...K, cam: close(840, 770, 0.8, 'floor', 2.5), actors: [KUL_V({ expr: 'sad', speak: [173, 174, 175, 176] })], bubble: { s: 176, lines: ['ওর কপাল আমি', 'খারাপ করমু না।'], box: { x: 1340, y: 300 }, who: 0 } },
  { s: 177, ...K, cam: still(1.6, 985, 560), actors: [KUL_V({ expr: 'sad', speak: [178, 179] }), AN_V({ expr: 'dread', lookY: 1 })], fg: [BASKET_V] },
  { s: 180, ...K, cam: close(1130, 770, 0.8, 'floor', 2.5, 0.25), actors: [AN_V({ expr: 'dread', lookX: -1 })] },
  { s: 182, ...K, cam: close(840, 770, 0.8, 'floor', 2.6), actors: [KUL_V({ expr: 'worried', speak: [182, 183] })] },
  { s: 184, ...K, cam: close(1130, 770, 0.8, 'floor', 2.3, 0.35), actors: [AN_V({ expr: 'hard', lookY: 1 })], fg: [BASKET_V] },
  { s: 186, set: 'thana', look: 'desat', cam: cam(1.2, 1.26, 960, 480), actors: [A('bappi', 960, 640, 0.5, { layer: 'back', turn: 0.1, bow: 1, expr: 'down', seed: 11 })] },
  { s: 189, ...K, cam: close(1130, 770, 0.8, 'floor', 2.6), actors: [AN_V({ expr: 'sad', lookY: 1 })] },
  { s: 191, ...K, cam: close(1130, 770, 0.8, 'floor', 2.5), actors: [AN_V({ expr: 'hard', lookX: -1, speak: [191, 192] })], bubble: { s: 192, lines: ['কিছু জানি না।'], box: { x: 620, y: 260 }, who: 0 } },
  { s: 193, ...K, cam: cam(1.0, 1.0, 960, 540, 900, 540), actors: [KUL_V({ expr: 'sad', lookX: 1 }), A('anowara', 1180, 1000, 0.9, { turn: -0.6, expr: 'sad', lookY: 1, seed: 1, acts: [{ on: 194, x: 1950, over: 6 }] })], fg: [{ k: 'basket', x: 1180, y: 900, s: 0.7 }] },
  // ===== 9 Harun before Fajr =====
  { s: 195, ...H(DAWN0), look: 'nightDeep', cam: still(1.0, 960, 540),
    actors: [A('harun', 150, 860, 0.84, { turn: 0.6, lookX: 1, seed: 5, acts: [{ at: 0.3, x: 380, over: 2 }] }), A('anowara', 1200, 950, 0.86, { pose: 'floor', turn: -0.3, expr: 'hard', lookY: 1, arms: { l: 'lap', r: 'lap' }, hold: { r: 'pouch' }, seed: 1 })] },
  { s: 197, ...H(DAWN0), cam: two(800, 1200, 560, 1.5), actors: [A('harun', 800, 700, 0.82, { pose: 'sit', turn: 0.5, lookX: 1, expr: 'neutral', seed: 5 }), A('anowara', 1060, 950, 0.86, { pose: 'floor', turn: -0.4, lookX: -1, expr: 'sad', speak: [197, 198], seed: 1 })] },
  { s: 200, ...H(DAWN0), cam: cam(2.0, 2.05, 840, 520), actors: [A('harun', 800, 700, 0.82, { pose: 'sit', turn: 0.4, expr: 'hard', lookY: 1, arms: { r: 'show' }, hold: { r: 'pouch' }, seed: 5, acts: [{ at: 1.5, arms: { r: 'chest' } }, { at: 3.2, arms: { r: 'lap' } }] })] },
  { s: 201, ...H(DAWN0), cam: close(800, 700, 0.82, 'sit', 2.6), actors: [A('harun', 800, 700, 0.82, { pose: 'sit', turn: 0.4, lookX: 1, expr: 'hard', speak: [[201, 0], 202, 203, 204], seed: 5 })] },
  { s: 205, ...H(DAWN0), cam: close(1060, 950, 0.86, 'floor', 2.4, 0.3), actors: [A('anowara', 1060, 950, 0.86, { pose: 'floor', turn: -0.4, lookX: -1, expr: 'sad', seed: 1 })] },
  { s: 209, ...H(DAWN0), cam: two(800, 1060, 560, 1.7), actors: [A('harun', 800, 700, 0.82, { pose: 'sit', turn: 0.4, lookX: 1, expr: 'hard', seed: 5 }), A('anowara', 1060, 950, 0.86, { pose: 'floor', turn: -0.4, lookX: -1, expr: 'hard', speak: [[209, 0]], seed: 1 })],
    bubble: { s: 209, lines: ['বাপ্পীও কারো পোলা।'], box: { x: 1360, y: 250 }, who: 1 } },
  { s: 210, ...H(DAWN0), look: 'dawn', cam: cam(1.4, 1.46, 700, 520), actors: [A('harun', 800, 700, 0.82, { pose: 'sit', turn: -0.6, lookX: -1, expr: 'tired', seed: 5 })] },
  // ===== 10 Rasel's room =====
  { s: 213, ...H({ lamp: 0.45, scX: 1500, scY: 960 }), look: 'dawn', cam: still(1.0, 960, 540),
    actors: [A('rasel', 1300, 960, 0.86, { pose: 'floor', turn: -0.3, bow: 1, expr: 'down', seed: 2 }), A('anowara', 700, 880, 0.86, { turn: 0.6, lookX: 1, seed: 1, hold: { r: 'pouch' }, arms: { r: 'show' }, acts: [{ at: 0.3, x: 1060, over: 2.5 }] })] },
  { s: 216, ...H({ lamp: 0.45, scX: 1500, scY: 960 }), look: 'dawn', cam: two(1060, 1300, 640, 1.8), actors: [A('rasel', 1300, 960, 0.86, { pose: 'floor', turn: -0.4, lookX: -1, expr: 'worried', speak: [216], seed: 2 }), A('anowara', 1060, 960, 0.86, { pose: 'floor', turn: 0.4, lookX: 1, expr: 'sad', hold: { r: 'pouch' }, seed: 1 })] },
  { s: 218, ...H({ lamp: 0.45, scX: 1500, scY: 960 }), look: 'dawn', cam: two(1060, 1300, 640, 2.0, 0.15), actors: [A('rasel', 1300, 960, 0.86, { pose: 'floor', turn: -0.4, lookY: 1, expr: 'down', seed: 2 }), A('anowara', 1060, 960, 0.86, { pose: 'floor', turn: 0.4, lookX: 1, expr: 'hard', speak: [[218, 0.3], 219, 220], hold: { r: 'pouch' }, seed: 1 })],
    bubble: { s: 219, lines: ['আর না।'], box: { x: 640, y: 280 }, who: 1 } },
  { s: 221, ...H({ lamp: 0.45, scX: 1500, scY: 960 }), look: 'dawn', cam: close(1300, 960, 0.86, 'floor', 2.5), actors: [A('rasel', 1300, 960, 0.86, { pose: 'floor', turn: -0.4, bow: 1, expr: 'down', seed: 2, acts: [{ on: 222, bow: 0, lookX: -1, lookY: 0, expr: 'sad' }] })] },
  // ===== 11 the crossroads =====
  { s: 223, ...R({ busFar: 0.3 }), card: 'ভোর ছয়টা', cam: cam(1.0, 1.06, 960, 560), actors: [HA_R({ hold: { r: 'bag' } }), AN_R(), RA_R()], fg: [{ k: 'suitcase', x: 1060, y: 905, s: 0.55 }] },
  { s: 226, ...R({ busFar: 0.5 }), cam: two(760, 960, 470, 1.9), actors: [AN_R({ lookX: 1, expr: 'hard', arms: { r: 'show' }, hold: { r: 'pouch' }, acts: [{ at: 1.5, arms: { r: 'reach' } }] }), RA_R({ lookX: -1, expr: 'worried', acts: [{ at: 2.4, arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' } }] })] },
  { s: 227, ...R({ busFar: 0.6 }), cam: close(960, 905, 0.82, 'stand', 2.4, 0.2), actors: [RA_R({ lookY: 1, expr: 'dread', arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' } })] },
  { s: 230, ...R({ busFar: 0.7 }), cam: two(760, 960, 470, 1.9), actors: [AN_R({ lookX: 1, expr: 'hard', speak: [[230, 0], 233] }), RA_R({ lookX: -1, expr: 'worried', arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' } })] },
  { s: 233, ...R({ busFar: 0.8 }), cam: close(960, 905, 0.82, 'stand', 2.4, 0.25), actors: [RA_R({ lookX: -1, expr: 'dread', arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' } })] },
  { s: 236, lead: 2.3, ...R({ bus: true }), cam: still(1.0, 960, 540), actors: [A('conductor', 1320, 700, 0.62, { turn: -0.4, lookX: -1, arms: { l: 'door', r: 'raise' }, speak: [[237, 0.5], 238], seed: 9 }), HA_R({ hold: { r: 'bag' } }), AN_R({ lookX: 1 }), RA_R({ arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' } })], fg: [{ k: 'suitcase', x: 1060, y: 905, s: 0.55 }] },
  { s: 239, ...R({ bus: true }), cam: cam(1.5, 1.55, 800, 560), actors: [HA_R({ turn: 0.6, lookX: 1, expr: 'hard', speak: [240], acts: [{ at: 0.2, x: 900, over: 1.5 }] }), RA_R({ arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' } })] },
  { s: 241, ...R({ bus: true }), cam: two(760, 960, 470, 2.0, 0.1), actors: [AN_R({ lookX: 1, expr: 'soft', speak: [[241, 0], 242] }), RA_R({ lookX: -1, expr: 'worried', arms: { l: 'show', r: 'show' }, hold: { r: 'pouch' } })] },
  { s: 243, ...R({ bus: true }), cam: close(960, 905, 0.82, 'stand', 2.5), actors: [RA_R({ lookY: 1, expr: 'sad', arms: { l: 'chest', r: 'chest' }, hold: { r: 'pouch' } })] },
  { s: 244, ...R({ bus: true }), cam: still(1.0, 960, 540), actors: [A('conductor', 1320, 700, 0.62, { turn: -0.4, lookX: -1, arms: { l: 'door', r: 'raise' }, speak: [[245, 0.4]], seed: 9 }), HA_R({ hold: { r: 'bag' }, lookX: 1 }), AN_R({ lookX: 1 }), RA_R({ arms: { l: 'chest', r: 'chest' }, hold: { r: 'pouch' } })], fg: [{ k: 'suitcase', x: 1060, y: 905, s: 0.55 }] },
  { s: 246, ...R({ bus: true }), cam: cam(1.4, 1.45, 900, 560), actors: [AN_R({ lookX: 1, expr: 'sad' }), RA_R({ arms: { l: 'chest', r: 'chest' }, hold: { r: 'pouch' }, expr: 'sad', acts: [{ at: 0.4, x: 920, y: 925, over: 1.2 }] })] },
  { s: 247, lead: 2.5, ...R({ busFar: 0.15 }), cam: cam(1.0, 1.05, 960, 560), actors: [HA_R({ hold: { r: 'bag' }, lookX: 1 }), AN_R({ lookX: 1 }), RA_R({ arms: { l: 'chest', r: 'chest' }, hold: { r: 'pouch' }, x: 920 })], fg: [{ k: 'suitcase', x: 1060, y: 905, s: 0.55 }] },
  // ===== 12 the mill, the thana, after =====
  { s: 248, set: 'mill', so: { chair: [560, 760] }, look: 'morning', cam: still(1.15, 700, 560),
    actors: [A('hok', 560, 760, 0.8, { pose: 'sit', turn: 0.4, lookY: 1, expr: 'hard', arms: { l: 'show', r: 'show' }, seed: 8 }), A('rasel', 840, 880, 0.82, { turn: -0.5, lookX: -1, expr: 'down', seed: 2 }), A('anowara', 1000, 880, 0.8, { turn: -0.4, lookX: -1, expr: 'hard', seed: 1 })] },
  { s: 250, set: 'mill', so: { chair: [560, 760] }, look: 'morning', cam: close(840, 880, 0.82, 'stand', 2.4), actors: [A('rasel', 840, 880, 0.82, { turn: -0.5, lookX: -1, expr: 'sad', speak: [[250, 0]], seed: 2 })],
    bubble: { s: 250, lines: ['চাচা, টাকা আমি নিছিলাম।'], box: { x: 1340, y: 260 }, who: 0 } },
  { s: 252, set: 'mill', so: { chair: [560, 760] }, look: 'morning', cam: cam(1.6, 1.64, 760, 500), actors: [A('hok', 560, 760, 0.8, { pose: 'sit', turn: 0.4, lookX: 1, expr: 'hard', seed: 8 }), A('rasel', 840, 880, 0.82, { turn: -0.5, lookX: -1, expr: 'sad', speak: [252, 253, 254], seed: 2 })] },
  { s: 255, set: 'mill', so: { chair: [560, 760] }, look: 'morning', cam: close(560, 760, 0.8, 'sit', 2.6), actors: [A('hok', 560, 760, 0.8, { pose: 'sit', turn: 0.4, lookX: 1, expr: 'hard', speak: [[256, 0.3], 257], seed: 8 })] },
  { s: 258, set: 'thana', look: 'noon', cam: still(1.1, 960, 560), actors: [A('bappi', 900, 760, 0.72, { turn: 0.2, expr: 'tired', seed: 11, acts: [{ at: 0.2, y: 860, over: 2 }] }), A('kulsum', 1100, 880, 0.75, { turn: -0.4, lookX: -1, expr: 'sad', seed: 3, acts: [{ on: 259, x: 960, arms: { l: 'reach', r: 'reach' } }] })] },
  { s: 260, set: 'thana', look: 'noon', cam: still(1.0, 960, 540), actors: [A('anowara', 1700, 1000, 0.95, { view: 'back', seed: 1 }), A('bappi', 900, 860, 0.72, { turn: 0.2, expr: 'tired', seed: 11 }), A('kulsum', 960, 880, 0.75, { turn: 0.3, lookX: 1, expr: 'sad', arms: { l: 'reach', r: 'reach' }, seed: 3 })] },
  { s: 262, set: 'thana', look: 'noon', cam: cam(1.4, 1.4, 940, 560, 760, 560), actors: [A('bappi', 900, 860, 0.72, { turn: -0.4, seed: 11, acts: [{ on: 264, x: 500, over: 4 }] }), A('kulsum', 960, 880, 0.75, { turn: 0.3, lookX: 1, expr: 'hard', seed: 3, acts: [{ on: 264, turn: -0.6, lookX: -1, x: 560, over: 4 }] })] },
  { s: 265, insert: { k: 'jasim' }, look: 'day' },
  { s: 267, insert: { k: 'papers' }, look: 'day' },
  { s: 268, set: 'doorstep', look: 'afternoon', card: 'এক সপ্তাহ পরে', cam: still(1.15, 820, 620), actors: [A('anowara', 640, 780, 0.85, { pose: 'floor', turn: 0.35, expr: 'neutral', lookY: 1, arms: { l: 'work', r: 'work' }, hold: { r: 'needle' }, seed: 1 })], props: [{ k: 'sackOpen', x: 760, y: 800, s: 0.9 }] },
  { s: 270, set: 'doorstep', look: 'afternoon', cam: still(1.15, 820, 620), actors: [A('anowara', 640, 780, 0.85, { pose: 'floor', turn: 0.35, lookX: 1, lookY: -0.3, expr: 'worried', arms: { l: 'work', r: 'work' }, hold: { r: 'needle' }, seed: 1 }), A('kulsum', 1300, 900, 0.9, { turn: -0.5, lookX: -1, expr: 'neutral', seed: 3, acts: [{ at: 0.2, x: 1060, over: 2 }] })], props: [{ k: 'sackOpen', x: 760, y: 800, s: 0.9 }] },
  { s: 272, set: 'doorstep', look: 'afternoon', cam: still(1.15, 820, 620), actors: [A('anowara', 640, 780, 0.85, { pose: 'floor', turn: 0.35, lookY: 1, expr: 'soft', arms: { l: 'work', r: 'work' }, hold: { r: 'needle' }, seed: 1 }), A('kulsum', 940, 780, 0.85, { pose: 'floor', turn: -0.35, lookY: 1, expr: 'neutral', arms: { l: 'work', r: 'work' }, seed: 3, acts: [{ on: 273, hold: { l: 'needle' } }] })], props: [{ k: 'sackOpen', x: 790, y: 800, s: 0.9 }] },
  { s: 274, insert: { k: 'jute', second: true }, look: 'afternoon' },
  { s: 275, set: 'doorstep', look: 'afternoon', cam: cam(1.3, 1.0, 790, 640, 960, 540), actors: [A('anowara', 640, 780, 0.85, { pose: 'floor', turn: 0.35, lookY: 1, expr: 'soft', arms: { l: 'work', r: 'work' }, hold: { r: 'needle' }, seed: 1 }), A('kulsum', 940, 780, 0.85, { pose: 'floor', turn: -0.35, lookY: 1, arms: { l: 'work', r: 'work' }, hold: { l: 'needle' }, seed: 3 })], props: [{ k: 'sackOpen', x: 790, y: 800, s: 0.9 }] },
  { s: 276, set: 'mill', look: 'day', cam: still(1.25, 1450, 600), actors: [A('rasel', 1250, 900, 0.82, { turn: 0.5, lookY: 0.5, expr: 'tired', arms: { l: 'raise', r: 'raise' }, seed: 2, acts: [{ at: 0.2, x: 1550, over: 4 }] })], fg: [{ k: 'sackFull', x: 1300, y: 420, s: 0.7, rot: 80 }] },
  { s: 277, ...H({ day: true, suitcase: false }), look: 'day', cam: cam(1.4, 1.45, 520, 520), actors: [HARUN({ expr: 'tired', lookX: 1, lookY: 0.4 })] },
  { s: 279, ...H({ day: true, scX: 1550, scY: 960 }), look: 'day', cam: cam(1.0, 1.35, 960, 540, 1500, 760) },
  { s: 280, insert: { k: 'towel', day: true }, look: 'day', cam: { z0: 1, z1: 1.08 } },
];
module.exports = { SHOTS };

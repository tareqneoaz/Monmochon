"""Procedural builders for the remaining cues of নিখুঁত পাপ (extends assets.py; same rules).

Every builder is f(dur, seed, ctx) -> stereo float array. ctx.rel(paragraph, "start"|"end") gives a
script paragraph's time relative to the cue start (from transcript.json), for the automation notes in
the cue sheet. Shared builders with fixed seeds keep recurring props identical across cues.

Usage: python assets2.py <cue_sheet.json> <transcript.json> <out_dir> <ID|all> [...]
"""
import hashlib
import inspect
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import assets as A  # noqa: E402
import dsp  # noqa: E402
from assets import norm_lufs, norm_peak, place  # noqa: E402
from dsp import SR, secs  # noqa: E402

VERSION = 1


# ------------------------------------------------------------------ rooms
def room(name, seed=0):
    r = dsp.rng(seed or sum(ord(c) * 131 ** i for i, c in enumerate(name)) % 10 ** 6)
    spec = {
        "bedroom": (0.30, 5000, 0.004, [(0.006, 0.4, -1), (0.010, 0.35, 1)]),
        "bathroom": (0.60, 9000, 0.003, [(0.004, 0.6, -1), (0.007, 0.55, 1), (0.011, 0.5, 0)]),
        "bank": (1.6, 4000, 0.03, [(0.035, 0.4, -1), (0.052, 0.35, 1)]),
        "wedding": (1.2, 5000, 0.025, [(0.03, 0.4, -1), (0.045, 0.35, 1), (0.07, 0.3, 0)]),
        "veranda": (0.25, 8000, 0.003, [(0.005, 0.3, 0)]),
        "lane": (0.40, 6000, 0.002, [(0.012, 0.5, -1), (0.015, 0.5, 1)]),
        "road": (0.15, 7000, 0.002, []),
        "entrance": (0.5, 6000, 0.004, [(0.008, 0.5, 0)]),
    }
    if name in spec:
        rt, damp, pd, er = spec[name]
        return dsp.reverb_ir(rt, r, damp_hz=damp, predelay=pd, er=er)
    return A.room(name, 9000 + len(name))


def verb(x, name, wet):
    return dsp.convolve(x, room(name), wet=wet)


def oneshot(x, name, wet, peak=-12.0, fo=0.15):
    return norm_peak(dsp.fades(verb(x, name, wet), 0.002, fo), peak)


def burst(r, dur, lo, hi, shape="hann"):
    k = max(secs(dur), 8)
    e = np.hanning(k) if shape == "hann" else np.exp(-np.arange(k) / (k / 4))
    return dsp.bp(r.standard_normal(k) * e, lo, hi)


def add(*xs):
    """Sum arrays of different lengths (zero-padded at the end)."""
    n = max(len(x) for x in xs)
    y = np.zeros((n,) + xs[0].shape[1:])
    for x in xs:
        y[:len(x)] += x
    return y


def at(n_s, events):
    y = np.zeros(secs(n_s))
    for x, t in events:
        place(y, x, t)
    return y


def ramp_db(n, points):
    """Gain curve (linear) from [(time_s, dB), ...] breakpoints, held at the ends."""
    ts = np.array([p[0] for p in points]) * SR
    ds = np.array([p[1] for p in points])
    return dsp.undb(np.interp(np.arange(n), ts, ds))


# ------------------------------------------------------------------ shared object builders
def step(r, surface, weight=1.0, sandal=False):
    k = r.uniform(0.9, 1.1)
    heel = dsp.modal(0.15, [(90 * k, 1.0, 0.03), (160 * k, 0.5, 0.02)], r) * 0.6 * weight
    if surface in ("tile", "stairs"):
        tex = dsp.modal(0.08, [(1800 * k, 0.4, 0.01), (2900 * k, 0.3, 0.008)], r, strike_noise=0.6, strike_ms=3)
        if surface == "stairs":
            heel *= 1.3
    elif surface == "mud":
        tex = dsp.lp(r.standard_normal(secs(0.14)) * np.hanning(secs(0.14)), 1200) * 0.6
        sq = dsp.bp(r.standard_normal(secs(0.1)) * np.hanning(secs(0.1)), 300, 900)
        sq *= 1 + np.sin(2 * np.pi * 45 * np.arange(len(sq)) / SR)
        tex = np.concatenate([tex, np.zeros(secs(0.06))])
        tex[secs(0.04):secs(0.04) + len(sq)] += sq * 0.5
    else:  # dust / asphalt grit
        tex = burst(r, 0.07, 1000, 5000) * 0.4
    y = np.zeros(secs(0.3))
    place(y, heel, 0)
    place(y, tex, 0.005)
    if sandal:
        place(y, burst(r, 0.025, 800, 3000) * 0.5, 0.07 + r.uniform(-0.01, 0.01))
    return y


def footsteps(r, n, interval, surface, g0=0.0, g1=0.0, lp0=9000, lp1=9000, sandal=False, jitter=0.04, t0=0.1):
    dur = t0 + n * interval + 0.5
    y = np.zeros(secs(dur))
    for i in range(n):
        f = i / max(n - 1, 1)
        s = step(r, surface, 1.0, sandal) * dsp.undb(g0 + (g1 - g0) * f)
        s = dsp.lp(s, lp0 + (lp1 - lp0) * f)
        place(y, s, t0 + i * interval + r.uniform(-jitter, jitter))
    return y


def paper_on_glass(r):
    glass = dsp.modal(0.4, [(1900, 1.0, 0.08), (3300, 0.6, 0.06), (5200, 0.3, 0.04)], r) * 0.5
    slap = burst(r, 0.03, 500, 5000, "exp") * 1.0
    crink = paper_handle(r, 0.35, density=40) * 0.3
    return at(0.9, [(glass, 0.0), (slap, 0.0), (crink, 0.03)])


def paper_handle(r, dur, density=25):
    y = np.zeros(secs(dur))
    for _ in range(int(dur * density)):
        place(y, burst(r, r.uniform(0.003, 0.012), 1500, 8000, "exp") * r.uniform(0.2, 1.0), r.uniform(0, dur - 0.02))
    return y * np.hanning(len(y)) ** 0.3


def glass_tap(r, a=1.0):
    return add(dsp.modal(0.2, [(2100, 1.0, 0.03), (3600, 0.5, 0.02)], r) * 0.25, burst(r, 0.01, 800, 4000, "exp")) * a


def pen_stroke(r, dur):
    k = secs(dur)
    s = dsp.bp(r.standard_normal(k), 2000, 7000) * np.hanning(k) * 0.4
    return s * (1 + 0.5 * np.sin(2 * np.pi * r.uniform(20, 40) * np.arange(k) / SR))


def ballpoint_tick(r):
    return at(0.4, [(pen_stroke(r, 0.06), 0.0), (pen_stroke(r, 0.09), 0.08)])


def metal_modes(r, f0, dur=0.6, dec=0.15, a=1.0):
    return dsp.modal(dur, [(f0, 1.0, dec), (f0 * 2.31, 0.6, dec * 0.7), (f0 * 3.9, 0.35, dec * 0.5),
                           (f0 * 5.7, 0.2, dec * 0.35)], r, strike_noise=0.4, strike_ms=1.5) * a


def creak(r, dur, f_lo=30, f_hi=60, lo=400, hi=2000):
    n = secs(dur)
    f = np.linspace(f_lo, f_hi, n) * (1 + 0.15 * dsp.smooth_random(n, r, 4, 3))
    ph = np.cumsum(f) / SR
    pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
    return dsp.bp(pulses * np.hanning(n) * 3, lo, hi)


def wood_knock(r, a=1.0, hard=False):
    m = [(180, 1.0, 0.04), (340, 0.6, 0.03), (620, 0.4, 0.02)]
    if hard:
        m = [(f, g * 1.3, d * 0.8) for f, g, d in m]
    return dsp.modal(0.2, m, r, strike_noise=0.5) * a


def key_jingle(r, dur, rate=25, swing_hz=0.0):
    y = np.zeros(secs(dur))
    for _ in range(int(dur * rate)):
        t = r.uniform(0, dur - 0.1)
        a = r.uniform(0.2, 1.0) * np.exp(-t / (dur * 0.6))
        if swing_hz:
            a *= 0.5 + 0.5 * abs(np.sin(np.pi * swing_hz * t))
        place(y, metal_modes(r, r.uniform(2800, 5200), 0.15, 0.03, a), t)
    return y


def scrape(r, dur, lo=400, hi=3000, rate=60):
    n = secs(dur)
    s = dsp.bp(r.standard_normal(n), lo, hi)
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * rate * np.arange(n) / SR * (1 + 0.3 * r.standard_normal())))
    return s * am * np.hanning(n)


def thud(r, f=120, dec=0.05, a=1.0):
    return add(dsp.modal(0.3, [(f, 1.0, dec), (f * 1.7, 0.4, dec * 0.6)], r) * a, burst(r, 0.02, 200, 1500, "exp") * 0.3 * a)


def almirah_open(r):
    panel = dsp.modal(0.8, [(180, 0.6, 0.25), (420, 0.5, 0.18), (870, 0.3, 0.1)], r)
    latch = metal_modes(r, 2300, 0.2, 0.03, 0.6)
    hinge = creak(r, 0.5, 40, 70, 800, 3000) * 0.3
    return at(1.4, [(latch, 0.0), (hinge, 0.05), (panel, 0.1)])


def key_turn(r):
    return at(0.5, [(metal_modes(r, 3800, 0.1, 0.02, 0.5), 0.0), (metal_modes(r, 3300, 0.12, 0.02, 0.7), 0.18)])


def match_strike(r, blow=True):
    n = secs(0.7)
    flare = dsp.lp(r.standard_normal(n), 3000) * np.exp(-np.arange(n) / (SR * 0.15)) * 0.6
    ev = [(scrape(r, 0.08, 1000, 6000, 90) * 1.2, 0.0), (flare, 0.07)]
    if blow:
        ev.append((dsp.lp(r.standard_normal(secs(0.4)) * np.hanning(secs(0.4)), 1500) * 0.4, 1.1))
    return at(1.7 if blow else 0.9, ev)


def bubbles(n, r, rate, f_lo, f_hi, a=0.1):
    y = np.zeros(n)
    dur = n / SR
    for _ in range(int(dur * rate)):
        k = secs(0.03)
        t = np.arange(k) / SR
        f = r.uniform(f_lo, f_hi) * (1 + 0.5 * t / 0.02)
        place(y, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.012) * a * r.uniform(0.3, 1), r.uniform(0, dur))
    return y


def birds(n, r, phrase_gap=(3, 9), level=0.15):
    y = np.zeros(n)
    dur = n / SR
    t = r.uniform(0, phrase_gap[1])
    while t < dur - 1:
        f0 = r.uniform(2600, 4500)
        for _ in range(r.integers(2, 6)):
            d = r.uniform(0.04, 0.12)
            k = secs(d)
            f = np.linspace(f0, f0 * r.uniform(0.8, 1.35), k)
            place(y, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(k) * level, t)
            t += d + r.uniform(0.03, 0.12)
        t += r.uniform(*phrase_gap)
    return dsp.lp(y, 7000)


def drop_bank(r, surface, k=24):
    bank = []
    for _ in range(k):
        if surface == "tin":
            x = dsp.modal(0.12, [(r.uniform(900, 1300), 1, 0.04), (r.uniform(2100, 2500), 0.6, 0.03),
                                 (r.uniform(3500, 3900), 0.3, 0.02)], r, strike_noise=0.5)
        elif surface == "grill":
            x = dsp.modal(0.15, [(r.uniform(2400, 2800), 1, 0.05), (r.uniform(3900, 4300), 0.5, 0.04)], r)
        elif surface == "glass":
            x = dsp.modal(0.03, [(r.uniform(3200, 3800), 1, 0.006), (r.uniform(5000, 5600), 0.5, 0.004)], r,
                          strike_noise=0.6, strike_ms=1)
        elif surface == "leaves":
            x = dsp.lp(r.standard_normal(secs(0.03)) * np.hanning(secs(0.03)), 2500)
        else:
            x = burst(r, 0.01, 500, 4000, "exp")
        bank.append(x / (np.max(np.abs(x)) + 1e-9))
    return bank


def rain(n, r, rate, surface, wash=0.3, drop_level=0.3, intensity=None):
    """rate: drops/s at full intensity; intensity: optional per-sample 0..1 curve."""
    dur = n / SR
    inten = np.ones(n) if intensity is None else intensity
    bed = dsp.hp(dsp.colored(n, r, -3), 400) * wash * inten
    bank = drop_bank(r, surface)
    y = np.zeros(n)
    t = 0.0
    while t < dur - 0.2:
        t += r.exponential(1 / rate)
        i = min(secs(t), n - 1)
        if r.uniform() < inten[i]:
            place(y, bank[r.integers(len(bank))] * drop_level * r.uniform(0.2, 1.0), t)
    return bed + y


# ------------------------------------------------------------------ crowd (unintelligible formant babble)
VOWELS = [(730, 1090, 2440), (270, 2290, 3010), (530, 1840, 2480), (570, 840, 2410), (300, 870, 2240),
          (660, 1720, 2410), (440, 1020, 2240)]


def stft(x, nfft=1024, hop=256):
    w = np.sqrt(np.hanning(nfft + 1)[:-1])
    pad = np.concatenate([np.zeros(nfft), x, np.zeros(nfft)])
    nf = (len(pad) - nfft) // hop + 1
    idx = np.arange(nfft)[None, :] + hop * np.arange(nf)[:, None]
    return np.fft.rfft(pad[idx] * w, axis=1), len(x)


def istft(S, n, nfft=1024, hop=256):
    w = np.sqrt(np.hanning(nfft + 1)[:-1])
    fr = np.fft.irfft(S, nfft, axis=1) * w
    out = np.zeros(hop * (len(fr) - 1) + nfft)
    for i, f in enumerate(fr):
        out[i * hop:i * hop + nfft] += f
    return out[nfft:nfft + n] / (np.sum(w ** 2) / hop)


def babble(dur, r, voices=24, talk=0.6, f0_range=(95, 240)):
    n = secs(dur)
    hop, nfft = 256, 1024
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    acc = None
    for _ in range(voices):
        f0 = r.uniform(*f0_range) * (1 + 0.08 * (dsp.smooth_random(n, r, 2, 6) - 1))
        ph = np.cumsum(f0) / SR
        src = 2 * (ph % 1.0) - 1 + 0.3 * r.standard_normal(n)
        S, _ = stft(src, nfft, hop)
        nf = S.shape[0]
        ft = np.arange(nf) * hop / SR
        # syllables (~5/s) inside phrases (talking ~talk of the time)
        amp = np.zeros(nf)
        t = r.uniform(0, 2)
        while t < dur:
            L = r.uniform(1.0, 4.0) if r.uniform() < talk else 0
            m = (ft >= t) & (ft < t + L)
            syl = 0.5 + 0.5 * np.abs(np.sin(np.pi * ft[m] * r.uniform(4, 6)))
            amp[m] = syl * r.uniform(0.5, 1.0)
            t += L + r.uniform(0.4, 2.5)
        xs = np.arange(0, dur + 0.4, 0.2)
        vi = np.interp(ft, xs, r.integers(0, len(VOWELS), len(xs)))
        F = np.array(VOWELS)[np.clip(np.round(vi).astype(int), 0, len(VOWELS) - 1)]
        env = sum(np.exp(-0.5 * ((freqs[None, :] - F[:, j:j + 1]) / (60 + 40 * j)) ** 2) * (1.0, 0.6, 0.3)[j]
                  for j in range(3))
        V = S * env * amp[:, None]
        acc = V if acc is None else acc + V
    y = istft(acc, n, nfft, hop)
    return dsp.bp(y, 150, 5000) / (np.sqrt(np.mean(y ** 2)) + 1e-9)


# ------------------------------------------------------------------ music
MOTIF = [146.83, 174.61, 164.81, 110.0]       # D3 F3 E3 A2 — the guilt motif (D minor, unresolved)


def bowed(f0, dur, r, vib=0.004):
    n = secs(dur)
    t = np.arange(n) / SR
    vibr = 1 + vib * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.4) / 0.5, 0, 1)
    ph = 2 * np.pi * np.cumsum(f0 * vibr) / SR
    y = sum(np.sin(k * ph) / k * np.exp(-k * f0 / 2500) for k in range(1, int(5000 / f0)))
    bow = dsp.bp(r.standard_normal(n), f0 * 2, f0 * 8) * 0.03
    return (y + bow) * dsp.env_adsr(n, 0.4, 0.3, 0.85, 0.8)


def pluck(f0, r, dur=0.9):
    return dsp.modal(dur, [(f0 * k, 1 / k, 0.35 / k ** 0.7) for k in range(1, 8)], r) * 0.6


def drum(r, a=1.0):
    return add(dsp.modal(0.5, [(72, 1.0, 0.22), (140, 0.4, 0.09)], r), burst(r, 0.03, 100, 900, "exp") * 0.3) * a


def chord_pad(notes, dur, r, attack=2.0, release=2.0):
    return sum(dsp.stereo(A.pad_note(f, dur, r, attack=attack, release=release), 0, None, pan=p)
               for f, p in zip(notes, np.linspace(-0.6, 0.6, len(notes))))


def motif_line(t0, r, mult=1.0, note=1.8, pan=-0.3, n=4, inst="bowed", level=0.35):
    out = []
    for i, f in enumerate(MOTIF[:n]):
        x = bowed(f * mult, note + 0.6, r) if inst == "bowed" else A.lead_note(f * mult, note + 0.4, r)
        out.append((dsp.stereo(x * level, 0, None, pan=pan), t0 + i * note))
    return out


def score(dur, layers, seed, fin=3.0, fout=4.0, wet=0.35):
    n = secs(dur)
    y = np.zeros((n, 2))
    for x, t in layers:
        k = secs(t)
        if k >= n:
            continue
        m = min(len(x), n - k)
        y[k:k + m] += x[:m]
    y = dsp.convolve(y, A.room("hall", seed), wet=wet)[:n]
    return norm_lufs(dsp.fades(y, fin, fout))


# ------------------------------------------------------------------ CUE BUILDERS
def A01(dur, seed, ctx):
    """Living room: wall clock (motif, fixed seed shared with A09), low ceiling-fan swish, faint suburb."""
    return norm_lufs(dsp.fades(A.clock_bed(dur, seed, fan_presence=0.6), 1.5, 2.0))




def A02(dur, seed, ctx):
    """Late-autumn morning veranda: dew drips on leaves, sparse birds, light distant street; heavier from ¶71."""
    r = dsp.rng(seed)
    n = secs(dur)
    street = dsp.bp(dsp.colored(n, r, -3), 100, 900) * 0.25 * dsp.smooth_random(n, r, 0.1, 3)
    air = dsp.hp(dsp.lp(dsp.colored(n, r, -3), 6000), 150) * 0.12
    dew = rain(n, r, 0.6, "leaves", wash=0.0, drop_level=0.25)
    b = birds(n, r, (4, 11), 0.12)
    y = dsp.stereo(street + air, 0.6, r) + dsp.stereo(dew + b, 0.8, r)
    y = verb(y, "veranda", 0.2)[:n]
    k = ctx.rel(71, "start")
    if 0 < k < dur:
        i = secs(k)
        heavy = dsp.lp(y[i:], 3000) * dsp.undb(-4)
        xf = np.clip((np.arange(n - i) / SR) / 4.0, 0, 1)[:, None]
        y[i:] = y[i:] * (1 - xf) + heavy * xf
    return norm_lufs(dsp.fades(y, 1.5, 2.0))


def bedroom_bed(dur, seed):
    r = dsp.rng(seed)
    n = secs(dur)
    x = dsp.lp(dsp.colored(n, r, -4), 1200) * dsp.smooth_random(n, r, 0.05, 1)
    far = dsp.lp(dsp.colored(n, r, -3), 300) * 0.25
    return dsp.stereo(x + far, 0.5, r)


def A03(dur, seed, ctx):
    """Closed bedroom: near-silent soft-furnished room tone; outside world shut out."""
    return norm_lufs(dsp.fades(bedroom_bed(dur, 9301), 1.5, 2.0))


def A05(dur, seed, ctx):
    """Bedroom room tone returns (same room as A03)."""
    return norm_lufs(dsp.fades(bedroom_bed(dur, 9301), 1.5, 2.0))


def A04(dur, seed, ctx):
    """Memory: empty bank cash hall — distant fans, counter-room hum; band-limited 200 Hz-4 kHz, extra reverb."""
    r = dsp.rng(seed)
    n = secs(dur)
    fans = sum(A.ceiling_fan(n, dsp.rng(seed + i), 0.8) for i in range(3)) / 3
    t = np.arange(n) / SR
    hum = 0.05 * (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 150 * t))
    y = verb(dsp.stereo(fans + hum, 0.8, r), "bank", 0.7)[:n]
    return norm_lufs(dsp.fades(dsp.bp(y, 200, 4000), 2.0, 2.0))


def A06(dur, seed, ctx):
    """Dusk lane: trickling drain water near, distant old-market hum; walls close on both sides."""
    r = dsp.rng(seed)
    n = secs(dur)
    drain = bubbles(n, r, 35, 400, 1500, 0.12) + dsp.bp(dsp.colored(n, r, -3), 800, 4000) * 0.08
    market = dsp.lp(babble(min(dur, 30), r, 16) * 0.5, 800)
    market = np.resize(market, n) * 0.4 + dsp.bp(dsp.colored(n, r, -3), 120, 900) * 0.3
    y = dsp.stereo(drain, 0, None, pan=-0.4) + dsp.stereo(market, 0.8, r)
    return norm_lufs(dsp.fades(verb(y, "lane", 0.25)[:n], 1.5, 2.0))




def A11(dur, seed, ctx):
    """Habib's room again (A07 builder and seed), tighter and more tense: HF trimmed, low end firmer."""
    x = A.A07(dur, 4079852094)
    x = dsp.peak_eq(dsp.lp(x, 2500), 90, 3.0, 1.0)
    return norm_lufs(dsp.fades(x, 1.5, 2.0))


def A10(dur, seed, ctx):
    """Short CNG auto-rickshaw ride: engine idle-pass with body rattle, evening traffic, one distant horn."""
    r = dsp.rng(seed)
    n = secs(dur)
    t = np.arange(n) / SR
    f0 = 28 + 6 * np.sin(2 * np.pi * 0.08 * t) * dsp.smooth_random(n, r, 1, 2)
    ph = np.cumsum(f0) / SR
    eng = sum(np.sin(2 * np.pi * k * ph + r.uniform(0, 6)) / k ** 0.8 for k in range(1, 30))
    eng = dsp.lp(eng * (1 + 0.2 * r.standard_normal(n)), 1800)
    rattle = np.zeros(n)
    for _ in range(int(dur * 18)):
        place(rattle, metal_modes(r, r.uniform(700, 2000), 0.05, 0.01, r.uniform(0.1, 0.4)), r.uniform(0, dur))
    road = dsp.bp(dsp.colored(n, r, -3), 80, 2500) * 0.6
    horn = np.zeros(n)
    k = secs(0.35)
    hn = sum(np.sin(2 * np.pi * f * np.arange(k) / SR) for f in (420, 520)) * np.hanning(k) * 0.08
    place(horn, dsp.lp(hn, 2000), r.uniform(3, dur - 3))
    y = dsp.stereo(eng * 0.5 + rattle * 0.5, 0.3, r) + dsp.stereo(road + horn, 0.9, r)
    return norm_lufs(dsp.fades(y, 1.0, 1.5))


def A12(dur, seed, ctx):
    """First light drizzle on the lane and tin awnings."""
    r = dsp.rng(seed)
    n = secs(dur)
    inten = np.clip(np.arange(n) / (SR * 6), 0.2, 1)
    y = dsp.stereo(rain(n, r, 18, "tin", 0.15, 0.25, inten), 0.8, r) + \
        dsp.stereo(rain(n, r, 25, "ground", 0.1, 0.15, inten), 0.8, r)
    return norm_lufs(dsp.fades(verb(y, "lane", 0.2)[:n], 1.5, 2.0))


def A13(dur, seed, ctx):
    """Bathroom/bedroom interior; drizzle faintly outside, behind the wall."""
    r = dsp.rng(seed)
    n = secs(dur)
    out = dsp.lp(rain(n, r, 25, "tin", 0.25, 0.2), 1000)
    tone = dsp.hp(dsp.lp(dsp.colored(n, r, -3), 5000), 200) * 0.15
    y = verb(dsp.stereo(out, 0.7, r), "bedroom", 0.2)[:n] + dsp.stereo(tone, 0.5, r)
    return norm_lufs(dsp.fades(y, 1.5, 2.0))


def A14(dur, seed, ctx):
    """Veranda in steady rain: drops on the iron window grill near, rain mid, gutter run-off."""
    r = dsp.rng(seed)
    n = secs(dur)
    wash = dsp.stereo(rain(n, r, 60, "leaves", 0.6, 0.15), 0.9, r)
    grill = dsp.stereo(rain(n, r, 4, "grill", 0.0, 0.35), 0, None, pan=0.3)
    gutter = dsp.stereo(bubbles(n, r, 30, 300, 1100, 0.1) + dsp.lp(dsp.colored(n, r, -3), 1500) * 0.15,
                        0, None, pan=-0.5)
    return norm_lufs(dsp.fades(verb(wash + grill + gutter, "veranda", 0.2)[:n], 1.5, 2.0))


def A15(dur, seed, ctx):
    """Dining room at night: rain tapping on the window glass, very low room tone; room tone out at ¶227;
    rain thins from ¶253 and stops by ¶255."""
    r = dsp.rng(seed)
    n = secs(dur)
    a, b = ctx.rel(253, "start"), ctx.rel(255, "start")
    inten = np.interp(np.arange(n) / SR, [0, a, b], [1, 1, 0])
    taps = dsp.stereo(rain(n, r, 14, "glass", 0.0, 0.3, inten), 0, None, pan=0.35)
    wash = dsp.stereo(dsp.lp(rain(n, r, 40, "leaves", 0.4, 0.1, inten), 2500), 0.8, r) * 0.5
    tone = dsp.stereo(dsp.lp(dsp.colored(n, r, -4), 1500) * 0.2, 0.5, r)
    k = ctx.rel(227, "start")
    tone *= ramp_db(n, [(k - 0.5, 0), (k + 0.5, -60)])[:, None]
    y = verb(taps + wash, "dining", 0.25)[:n] + tone
    return norm_lufs(dsp.fades(y, 1.5, 2.0))


def A16(dur, seed, ctx):
    """Pre-dawn after rain: sparse first birds, dripping eaves (no azan, by decision)."""
    r = dsp.rng(seed)
    n = secs(dur)
    drips = rain(n, r, 1.5, "leaves", 0.0, 0.3)
    b = birds(n, r, (2.5, 7), 0.12)
    air = dsp.lp(dsp.colored(n, r, -3), 1500) * 0.1
    y = dsp.stereo(drips + b, 0.8, r) + dsp.stereo(air, 0.6, r)
    return norm_lufs(dsp.fades(verb(y, "veranda", 0.25)[:n], 2.0, 2.0))


WEDDING_SEED = 9501


def A17(dur, seed, ctx):
    """Wedding hall: crowd walla (synthetic, unintelligible), plates & spoons, light-chain hum; no music
    source; the crowd stops dead at the cue end (the shout), tail is X05."""
    r = dsp.rng(WEDDING_SEED)
    n = secs(dur)
    crowd = babble(dur, r, 28, talk=0.7)
    t = np.arange(n) / SR
    hum = 0.03 * (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t))
    clinks = np.zeros(n)
    for _ in range(int(dur * 2)):
        place(clinks, A.ceramic_clink(r, r.uniform(2400, 3600), r.uniform(0.05, 0.2)), r.uniform(0, dur))
    y = dsp.stereo(crowd, 0.9, r) + dsp.stereo(clinks, 0.8, r) + dsp.stereo(hum, 0.3, r)
    y = verb(y, "wedding", 0.45)[:n]
    return norm_lufs(dsp.fades(y, 2.0, 0.03))


def X05(dur, seed, ctx):
    """Hall decay right after the crowd stops dead (the shout itself is NOT added)."""
    r = dsp.rng(WEDDING_SEED + 1)
    crowd = babble(1.0, r, 28, talk=1.0)
    ir = room("wedding")
    full = dsp.convolve(dsp.stereo(crowd, 0.9, r), ir, wet=1.0, dry=0.0)
    tail = full[secs(1.0):secs(1.0) + secs(dur)]
    return norm_peak(dsp.fades(tail, 0.005, 0.3), -14.0)


def A18(dur, seed, ctx):
    """Hall after the shout: tense hall tone, sparse shuffles; murmur swells at ¶273, ¶293, ¶319 (commotion
    resumes); faint whispers before ¶313; murmur fully out at ¶297 and from ¶313 (pin-drop)."""
    r = dsp.rng(seed)
    n = secs(dur)
    tone = dsp.lp(dsp.colored(n, r, -4), 1500) * 0.3
    shuffles = np.zeros(n)
    for _ in range(int(dur / 4)):
        place(shuffles, scrape(r, r.uniform(0.2, 0.5), 300, 2500, 30) * r.uniform(0.05, 0.15), r.uniform(0, dur - 1))
    seg = babble(60.0, dsp.rng(WEDDING_SEED + 2), 28, talk=0.6)
    murmur = np.resize(seg, n)
    g = np.full(n, -80.0)
    t = np.arange(n) / SR

    def win(a, b, level, fi=2.0, fo=2.0):
        m = (t > a - fi) & (t < b + fo)
        up = np.clip((t - (a - fi)) / fi, 0, 1)
        dn = np.clip(((b + fo) - t) / fo, 0, 1)
        g[m] = np.maximum(g[m], level + 20 * np.log10(np.minimum(up, dn)[m] + 1e-4))

    p = ctx.rel
    win(p(273, "start"), p(273, "start") + 8, -6)
    win(p(293, "start"), p(293, "start") + 6, -8, 1.0, 1.5)
    win(p(299, "start"), p(313, "start") - 0.3, -20, 3.0, 0.3)     # faint whispers until ¶313
    win(p(319, "start"), dur, -4, 2.0, 0.1)                         # commotion resumes
    for q in (297,):
        m = (t >= p(q, "start") - 0.2) & (t <= p(q, "end"))
        g[m] = -80
    murmur *= dsp.undb(g)
    y = dsp.stereo(tone + shuffles, 0.8, r) + dsp.stereo(murmur, 0.9, r)
    y = verb(y, "wedding", 0.45)[:n]
    return norm_lufs(dsp.fades(y, 1.0, 2.0))


def A19(dur, seed, ctx):
    """Outside the gate: hall muffled behind (indistinct murmur, LP 600 Hz) fading out by ¶341; dusty road
    wind; thinning evening street. No clock."""
    r = dsp.rng(seed)
    n = secs(dur)
    hall = dsp.lp(np.resize(babble(60.0, dsp.rng(WEDDING_SEED + 3), 28, talk=0.8), n), 600)
    k = ctx.rel(341, "start")
    hall *= ramp_db(n, [(0, 0), (max(k - 20, 1), -6), (k, -60)])
    wind = dsp.bp(dsp.colored(n, r, -3), 100, 1500) * 0.3 * dsp.smooth_random(n, r, 0.15, 4)
    street = dsp.bp(dsp.colored(n, r, -3), 80, 900) * 0.3 * ramp_db(n, [(0, 0), (dur, -8)])
    y = dsp.stereo(hall, 0.5, r) * 0.8 + dsp.stereo(wind + street, 0.9, r)
    return norm_lufs(dsp.fades(verb(y, "road", 0.15)[:n], 2.0, 3.0))


# ---- foley
def F01(dur, seed, ctx):
    """Folded paper slapped onto a glass tabletop (shared builder, fixed seed — F25 is the same take)."""
    return oneshot(paper_on_glass(dsp.rng(9601)), "living", 0.25)


def F25(dur, seed, ctx):
    """Same take as F01 (paper thrown onto the glass table)."""
    return F01(dur, seed, ctx)


def F02(dur, seed, ctx):
    """Index finger tapping on paper over glass, three taps."""
    r = dsp.rng(seed)
    return oneshot(at(1.2, [(glass_tap(r, a), t) for t, a in ((0, 1), (0.33, 0.9), (0.66, 1.0))]), "living", 0.25)


def F03(dur, seed, ctx):
    """Blue ballpoint ticking a small mark in a paper ledger (shared tick builder; F40 reuses it)."""
    return oneshot(ballpoint_tick(dsp.rng(9701)), "veranda", 0.15, -16)


def F04(dur, seed, ctx):
    """Tea cup and saucer set down on a cane table."""
    r = dsp.rng(seed)
    cup = dsp.modal(0.5, [(2400, 1, 0.12), (4100, 0.5, 0.08)], r, strike_noise=0.3) * 0.5
    saucer = dsp.modal(0.5, [(3100, 1, 0.15), (5300, 0.5, 0.09)], r) * 0.4
    cane = add(scrape(r, 0.12, 300, 2000, 80) * 0.3, thud(r, 200, 0.03, 0.3))
    return oneshot(at(1.0, [(cane, 0), (cup, 0.01), (saucer, 0.03)]), "veranda", 0.15)


def F05(dur, seed, ctx):
    """Pen cap clicked on."""
    r = dsp.rng(seed)
    c = lambda a: dsp.modal(0.05, [(4000, 1, 0.005), (6100, 0.6, 0.004)], r, strike_noise=0.5, strike_ms=0.5) * a
    return oneshot(at(0.3, [(c(0.6), 0), (c(1.0), 0.035)]), "veranda", 0.1, -16)


def stairs_two(r, n=8):
    a = footsteps(r, n, 0.5, "stairs", -16, 0, 1500, 8000, sandal=True, t0=0.1)
    b = footsteps(r, n, 0.5, "stairs", -18, -2, 1500, 8000, sandal=True, t0=0.33)
    y = np.zeros(max(len(a), len(b)))
    y[:len(a)] += a
    y[:len(b)] += b * 0.8
    return y


def F06(dur, seed, ctx):
    """Two people climbing tiled stairs, approaching (far to near)."""
    return oneshot(stairs_two(dsp.rng(seed)), "stairwell", 0.35, fo=0.3)


def F24(dur, seed, ctx):
    """Two people climbing the stairs (same stairwell as F06)."""
    return oneshot(stairs_two(dsp.rng(seed)), "stairwell", 0.35, fo=0.3)


def F07(dur, seed, ctx):
    """Ledger slipping, caught and pressed on the table."""
    r = dsp.rng(seed)
    slide = scrape(r, 0.3, 1000, 4000, 40) * 0.5
    return oneshot(at(1.0, [(slide, 0), (thud(r, 150, 0.05, 1.0), 0.28), (burst(r, 0.15, 200, 1200) * 0.3, 0.4)]),
                   "veranda", 0.15)


def F08(dur, seed, ctx):
    """Wedding-card envelope handled."""
    return oneshot(paper_handle(dsp.rng(seed), 1.0, 30), "veranda", 0.15, -16)


def F09(dur, seed, ctx):
    """Glass of sharbat set on the table (glass ring, liquid slosh)."""
    r = dsp.rng(seed)
    g = dsp.modal(0.5, [(1500, 1, 0.15), (3200, 0.5, 0.1)], r, strike_noise=0.3) * 0.4
    k = secs(0.35)
    slosh = dsp.lp(r.standard_normal(k), 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * np.arange(k) / SR)) * np.hanning(k) * 0.3
    return oneshot(at(0.9, [(thud(r, 250, 0.02, 0.4), 0), (g, 0), (slosh, 0.03)]), "veranda", 0.15)


def iron_bolt(r):
    slide = scrape(r, 0.25, 1500, 5000, 50) * 0.5 + metal_modes(r, 2200, 0.25, 0.05, 0.2)
    return at(0.8, [(slide, 0), (metal_modes(r, 900, 0.4, 0.1, 1.0), 0.24)])


def F10(dur, seed, ctx):
    """Iron door bolt slid shut."""
    return oneshot(iron_bolt(dsp.rng(9801)), "bedroom", 0.2)


def F11(dur, seed, ctx):
    """Steel almirah door opening, then the small locker key turning (shared almirah builder)."""
    r = dsp.rng(9811)
    return oneshot(at(2.2, [(almirah_open(r), 0), (key_turn(r), 1.3)]), "bedroom", 0.2, fo=0.3)


def F12(dur, seed, ctx):
    """Red ribbon untied, old file paper opened."""
    r = dsp.rng(seed)
    sw = lambda: burst(r, 0.35, 500, 3000) * 0.3
    return oneshot(at(1.8, [(sw(), 0), (sw(), 0.4), (paper_handle(r, 0.8, 30), 0.9)]), "bedroom", 0.2, -16)


def F13(dur, seed, ctx):
    """Match struck, short flare, blown out (memory)."""
    return oneshot(match_strike(dsp.rng(9821)), "bedroom", 0.2, -16)


def F14(dur, seed, ctx):
    """Brass seal stamped on paper — the origin of the seal motif (memory: bank hall, band-limited)."""
    s = A.seal_thunk(dsp.rng(9201), softness=0.0)
    return norm_peak(dsp.bp(dsp.fades(verb(s, "bank", 0.35), 0.002, 0.3), 200, 4000), -12.0)


def F15(dur, seed, ctx):
    """Almirah closed and locked (same almirah)."""
    r = dsp.rng(9811)
    close = at(0.8, [(metal_modes(r, 2300, 0.2, 0.03, 0.6), 0), (dsp.modal(0.6, [(180, 0.8, 0.2), (420, 0.5, 0.15)], r), 0.01)])
    return oneshot(at(1.6, [(close, 0), (key_turn(r), 0.7)]), "bedroom", 0.2, fo=0.3)


def F16(dur, seed, ctx):
    """Footsteps on the wet muddy lane, a splash."""
    r = dsp.rng(seed)
    st = footsteps(r, 4, 0.55, "mud", 0, 0, 7000, 7000, sandal=True)
    splash = dsp.lp(r.standard_normal(secs(0.25)) * np.exp(-np.arange(secs(0.25)) / (SR * 0.06)), 4000) * 0.4
    return oneshot(at(2.8, [(st, 0), (splash + bubbles(secs(0.4), r, 60, 500, 1500, 0.2)[:secs(0.25)], 1.25)]),
                   "lane", 0.2, fo=0.3)


def F17(dur, seed, ctx):
    """Knocks on an old wooden door; muffled cough inside."""
    r = dsp.rng(seed)
    k = [(wood_knock(r, a), t) for t, a in ((0, 1), (0.28, 0.9), (0.55, 1.0))]
    cough = dsp.lp(add(babble(0.4, r, 1, 1.0) * np.hanning(secs(0.4)), burst(r, 0.25, 200, 1500) * 0.5), 700) * 0.4
    return oneshot(at(2.2, k + [(cough, 1.3)]), "lane", 0.2, fo=0.3)


def F18(dur, seed, ctx):
    """Old wooden door pushed to (Habib's door)."""
    r = dsp.rng(9901)
    return oneshot(at(1.4, [(creak(r, 0.6, 25, 45, 300, 1800) * 0.4, 0), (wood_knock(r, 0.8), 0.6),
                            (metal_modes(r, 1800, 0.2, 0.03, 0.2), 0.62)]), "habib", 0.2, fo=0.3)


def F19(dur, seed, ctx):
    """Bundle of banknotes placed down."""
    r = dsp.rng(seed)
    return oneshot(at(0.8, [(paper_handle(r, 0.3, 40), 0), (burst(r, 0.04, 800, 5000, "exp") * 0.8, 0.3),
                            (thud(r, 180, 0.02, 0.3), 0.3)]), "habib", 0.2, -15)


def F20(dur, seed, ctx):
    """Rusty tin trunk dragged from under a wooden bed, lid opened."""
    r = dsp.rng(9911)
    drag = scrape(r, 1.2, 300, 3000, 25) * 0.6
    drag += sum(metal_modes(r, f, 1.2, 0.2, 0.15) for f in (400, 950)) [:len(drag)]
    lid = at(1.2, [(metal_modes(r, 2300, 0.2, 0.03, 0.4), 0), (creak(r, 0.6, 35, 55, 800, 3000) * 0.3, 0.1),
                   (metal_modes(r, 650, 0.5, 0.12, 0.6), 0.7)])
    return oneshot(at(3.0, [(drag, 0), (lid, 1.5)]), "habib", 0.2, fo=0.3)




def F23(dur, seed, ctx):
    """Collapsible steel gate: latch and rattle."""
    r = dsp.rng(seed)
    rattle = np.zeros(secs(0.8))
    for _ in range(25):
        place(rattle, metal_modes(r, r.uniform(1200, 3500), 0.15, 0.03, r.uniform(0.1, 0.5)), r.uniform(0, 0.6))
    return oneshot(at(1.5, [(metal_modes(r, 1500, 0.4, 0.08, 1.0), 0), (rattle, 0.1),
                            (metal_modes(r, 1100, 0.4, 0.08, 0.8), 0.95)]), "entrance", 0.3, fo=0.3)


def F26(dur, seed, ctx):
    """Chair pushed back on tiles; slow footsteps on tiles to the wall."""
    r = dsp.rng(seed)
    chair = scrape(r, 0.4, 400, 3000, 70) * 0.7 + creak(r, 0.4, 50, 80, 600, 2500) * 0.2
    st = footsteps(r, 4, 0.75, "tile", 0, -6, 9000, 6000, sandal=True)
    return oneshot(at(4.2, [(chair, 0), (st, 0.6)]), "living", 0.3, fo=0.3)


def F27(dur, seed, ctx):
    """Chair taken again."""
    r = dsp.rng(seed)
    return oneshot(at(1.0, [(scrape(r, 0.25, 400, 3000, 70) * 0.5, 0), (creak(r, 0.3, 40, 60, 500, 2000) * 0.3, 0.2),
                            (thud(r, 110, 0.05, 0.6), 0.25)]), "living", 0.3)


def F28(dur, seed, ctx):
    """Paper folded and slid into a pocket; chair; footsteps away."""
    r = dsp.rng(seed)
    fold = paper_handle(r, 0.5, 35)
    pocket = burst(r, 0.3, 400, 2500) * 0.3
    chair = scrape(r, 0.3, 400, 3000, 70) * 0.5
    st = footsteps(r, 5, 0.6, "tile", 0, -14, 9000, 3000, sandal=True)
    return oneshot(at(5.0, [(fold, 0), (pocket, 0.55), (chair, 1.0), (st, 1.4)]), "living", 0.3, fo=0.5)


def F29(dur, seed, ctx):
    """Hurried hard knocks on Habib's door; the door opening."""
    r = dsp.rng(seed)
    k = [(wood_knock(r, 1.0, True), t) for t in (0, 0.18, 0.36, 0.7, 0.88)]
    return oneshot(at(2.6, k + [(creak(dsp.rng(9901), 0.7, 25, 45, 300, 1800) * 0.4, 1.5)]), "lane", 0.2, fo=0.3)


def F30(dur, seed, ctx):
    """Trunk lid, seal and pads gathered; notes pushed into a hand."""
    r = dsp.rng(9911)
    lid = metal_modes(r, 650, 0.5, 0.12, 0.6)
    return oneshot(at(2.2, [(lid, 0), (scrape(r, 0.4, 500, 3000, 50) * 0.3, 0.5), (thud(r, 300, 0.02, 0.3), 0.55),
                            (paper_handle(r, 0.5, 40), 1.3)]), "habib", 0.2, fo=0.3)


def F31(dur, seed, ctx):
    """Match struck, paper burning, toilet flush (tiled bathroom)."""
    r = dsp.rng(seed)
    burn = np.zeros(secs(2.5))
    for _ in range(80):
        place(burn, burst(r, 0.004, 1000, 9000, "exp") * r.uniform(0.1, 0.6), r.uniform(0, 2.4))
    burn += dsp.lp(r.standard_normal(len(burn)), 2000) * 0.08 * np.hanning(len(burn))
    k = secs(3.0)
    flush = dsp.bp(r.standard_normal(k), 200, 3000) * np.concatenate([np.linspace(0, 1, secs(0.3)),
                                                                     np.exp(-np.arange(k - secs(0.3)) / (SR * 1.2))])
    flush = flush * 0.5 + bubbles(k, r, 40, 200, 700, 0.15)
    return oneshot(at(7.0, [(match_strike(dsp.rng(9821), blow=False), 0), (burn, 0.8), (flush, 3.6)]),
                   "bathroom", 0.3, fo=0.5)


def F32(dur, seed, ctx):
    """Almirah and locker (same almirah); seal placed beside the file."""
    r = dsp.rng(9811)
    return oneshot(at(2.6, [(almirah_open(r), 0), (key_turn(r), 1.2), (thud(r, 260, 0.02, 0.5), 1.9)]),
                   "bedroom", 0.2, fo=0.3)


def F33(dur, seed, ctx):
    """Almirah door pushed to; the key left swinging in the lock (faint jingle) — the fatal mistake."""
    r = dsp.rng(9811)
    push = dsp.modal(0.6, [(180, 0.6, 0.2), (420, 0.4, 0.15)], r)
    return oneshot(at(2.6, [(push, 0), (key_jingle(r, 2.0, 12, 1.3) * 0.3, 0.1)]), "bedroom", 0.2, -15, fo=0.4)


def F34(dur, seed, ctx):
    """Office bag zip opened."""
    r = dsp.rng(seed)
    n = secs(0.5)
    rate = np.linspace(150, 260, n)
    ph = np.cumsum(rate) / SR
    teeth = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
    z = dsp.bp(teeth * 3 + r.standard_normal(n) * 0.05, 1500, 7000) * np.hanning(n)
    return oneshot(z, "dining", 0.2, -15)


def F35(dur, seed, ctx):
    """Khaki file and the wooden-handled seal set on the table."""
    r = dsp.rng(seed)
    file_ = add(burst(r, 0.05, 300, 4000, "exp"), thud(r, 140, 0.04, 0.7))
    seal = wood_knock(dsp.rng(9201), 0.6)
    return oneshot(at(1.2, [(file_, 0), (seal, 0.6)]), "dining", 0.2)


def F36(dur, seed, ctx):
    """Ribbon untied (same ribbon), voucher drawn out."""
    r = dsp.rng(seed)
    return oneshot(at(1.8, [(burst(r, 0.35, 500, 3000) * 0.3, 0), (burst(r, 0.3, 500, 3000) * 0.3, 0.4),
                            (scrape(r, 0.4, 1500, 6000, 30) * 0.3, 1.0)]), "dining", 0.2, -16)


def F37(dur, seed, ctx):
    """Chair pulled, a body dropping into it (collapse)."""
    r = dsp.rng(seed)
    return oneshot(at(1.4, [(scrape(r, 0.3, 400, 3000, 70) * 0.5, 0), (thud(r, 95, 0.08, 1.0), 0.35),
                            (creak(r, 0.5, 35, 55, 400, 1800) * 0.35, 0.38)]), "dining", 0.25)


def F38(dur, seed, ctx):
    """File and seal pushed across the table."""
    r = dsp.rng(seed)
    return oneshot(at(1.3, [(scrape(r, 0.7, 300, 3000, 20) * 0.5, 0), (wood_knock(dsp.rng(9201), 0.3), 0.7)]),
                   "dining", 0.2)


def F39(dur, seed, ctx):
    """Footsteps away; a door closed and bolted from inside (3-5 m)."""
    r = dsp.rng(seed)
    st = footsteps(r, 5, 0.6, "tile", -4, -12, 6000, 3500, sandal=True)
    door = wood_knock(r, 0.8)
    bolt = dsp.lp(iron_bolt(dsp.rng(9801)), 4000) * 0.5
    return oneshot(at(5.0, [(st, 0), (door, 3.3), (bolt, 3.9)]), "dining", 0.35, fo=0.5)


def F40(dur, seed, ctx):
    """Ballpoint writing digits, then the tick mark on card stock (same tick as F03)."""
    r = dsp.rng(seed)
    digits = [(pen_stroke(r, r.uniform(0.08, 0.2)), t) for t in np.cumsum(r.uniform(0.15, 0.3, 8))]
    return oneshot(at(3.2, digits + [(ballpoint_tick(dsp.rng(9701)), 2.6)]), "wedding", 0.1, -16, fo=0.3)


def F41(dur, seed, ctx):
    """Key bunch handed over."""
    r = dsp.rng(seed)
    return oneshot(key_jingle(r, 0.8, 30), "road", 0.1, -15)


def F42(dur, seed, ctx):
    """Footsteps (sandals) walking away on the dusty road, receding into the crowd."""
    r = dsp.rng(seed)
    return oneshot(footsteps(r, 9, 0.55, "dust", 0, -20, 8000, 2500, sandal=True), "road", 0.15, fo=0.5)


def F43(dur, seed, ctx):
    """Slow single footsteps (sandals) on the empty road, receding."""
    r = dsp.rng(seed)
    return oneshot(footsteps(r, 7, 0.85, "dust", 0, -16, 8000, 3000, sandal=True), "road", 0.15, fo=0.6)


# ---- sfx
def X01(dur, seed, ctx):
    """Wall clock strikes nine: soft chime bongs (same clock, living room, 3 m)."""
    r = dsp.rng(9002)
    bong = lambda: dsp.modal(2.0, [(330, 1, 1.2), (330 * 2.4, 0.4, 0.8), (330 * 3.0, 0.25, 0.6), (330 * 4.1, 0.1, 0.4)], r)
    y = at(9 * 0.75 + 2.0, [(bong() * 0.5, i * 0.75) for i in range(9)])
    return oneshot(y, "living", 0.35, fo=1.0)


def X02(dur, seed, ctx):
    """Electric calling bell from the ground-floor gate (same bell builder and processing as X03)."""
    return A.X03(dur, seed)


def X04(dur, seed, ctx):
    """Basic generic mobile ringtone (non-branded two-tone beeps), small phone speaker."""
    k = secs(0.14)
    t = np.arange(k) / SR
    beep = lambda f: np.sin(2 * np.pi * f * t) * np.hanning(k)
    y = at(1.6, [(beep(1000), 0), (beep(1333), 0.17), (beep(1000), 0.6), (beep(1333), 0.77)])
    return oneshot(dsp.bp(y, 500, 5000), "bedroom", 0.2, -12)


# ---- psychological textures
def P01(dur, seed, ctx):
    """Faint low tonal drone with slow beating (~1 Hz detune), slow swell."""
    n = secs(dur)
    t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * 73.42 * t) + np.sin(2 * np.pi * 74.42 * t) + 0.3 * np.sin(2 * np.pi * 146.8 * t))
    y = dsp.lp(y, 500) * ramp_db(n, [(0, -20), (dur * 0.6, 0), (dur, -3)])
    return norm_lufs(dsp.fades(dsp.stereo(y, 0.3, dsp.rng(seed)), 3.0, 4.0))


def P03(dur, seed, ctx):
    """Sub-low air movement + high faint shimmer (cold shiver, date reveal)."""
    r = dsp.rng(seed)
    n = secs(dur)
    sub = dsp.lp(dsp.colored(n, r, -6), 70) * dsp.smooth_random(n, r, 0.3, 6)
    sh = dsp.bp(r.standard_normal(n), 7000, 10000) * dsp.smooth_random(n, r, 1.0, 8) * 0.05
    y = dsp.fades(dsp.stereo(sub * 0.12, 0.2, r) + dsp.stereo(sh, 1.0, r), 3.0, 3.0)
    y = norm_lufs(y)
    pk = dsp.db(np.max(np.abs(y)))
    return y * dsp.undb(min(0.0, -6.0 - pk))                  # sub energy must not eat headroom


def P04(dur, seed, ctx):
    """The ceiling fan (A09's fan layer, same seed) pulled close: narrow band-pass sweep, slight detune,
    intensifying — perception distortion ('কানফাটানো')."""
    n = secs(dur)
    fan = A.ceiling_fan(int(n * 1.03) + 10, dsp.rng(9003), 2.0)
    fan = np.interp(np.arange(n) * 1.03, np.arange(len(fan)), fan)       # slight detune (+0.5 semitone)
    out = np.zeros(n)
    seg = secs(0.5)
    for i in range(0, n, seg):
        fc = 400 + 1200 * (i / n)
        out[i:i + seg] = dsp.bp(fan[max(0, i - seg):i + seg], fc * 0.7, fc * 1.4)[-len(out[i:i + seg]):]
    out *= ramp_db(n, [(0, -10), (dur * 0.8, 0), (dur, 0)])
    return norm_lufs(dsp.fades(dsp.stereo(out, 0.4, dsp.rng(seed)), 1.0, 1.5))


def P05(dur, seed, ctx):
    """Brief dizzy tonal wobble: detuned cluster with pitch wobble and slow L/R sway."""
    n = secs(dur)
    t = np.arange(n) / SR
    wob = 1 + 0.02 * np.sin(2 * np.pi * np.linspace(0.5, 2.5, n) * t)
    y = sum(np.sin(2 * np.pi * np.cumsum(f * wob) / SR) for f in (220, 233.1, 261.6)) / 3
    pan = np.sin(2 * np.pi * 0.4 * t)
    th = (pan + 1) * np.pi / 4
    st = np.stack([np.cos(th) * y, np.sin(th) * y], 1)
    return norm_lufs(dsp.fades(st, 1.5, 2.5))


def P06(dur, seed, ctx):
    """Ground-drop: low swell (downward glide) then a hard cut, faint residue."""
    r = dsp.rng(seed)
    n = secs(dur)
    sw = secs(min(3.0, dur * 0.4))
    t = np.arange(sw) / SR
    f = np.linspace(60, 35, sw)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / t[-1]) ** 2
    noise = dsp.bp(r.standard_normal(sw), 100, 1500) * (t / t[-1]) ** 3 * 0.3
    y = np.zeros(n)
    y[:sw] = sub + noise
    res = dsp.lp(r.standard_normal(n - sw), 80) * 0.03 * np.exp(-np.arange(n - sw) / (SR * 2))
    y[sw:] = res
    return norm_lufs(dsp.fades(dsp.stereo(y, 0.2, r), 0.5, 1.0))


def P07(dur, seed, ctx):
    """Faint, room-less hush (the narrator's thought turning inward)."""
    r = dsp.rng(seed)
    n = secs(dur)
    y = dsp.hp(r.standard_normal(n), 2000) * 0.2
    return norm_lufs(dsp.fades(dsp.stereo(y, 0.8, r), 1.0, 1.5))


# ---- music (all from MOTIF; procedural)
def M01(dur, seed, ctx):
    """Low bowed-string guilt motif (D-F-E-A, D minor, unresolved) over a dark Dm pad; swells into the flashback."""
    r = dsp.rng(seed)
    pad = chord_pad([73.42, 110.0, 174.61, 220.0], dur, r, 3.0, 3.0) * 0.6
    swell = ramp_db(len(pad), [(0, -6), (dur * 0.7, -6), (dur - 2, 0), (dur, 0)])[:, None]
    lay = [(pad * swell, 0.0)] + motif_line(4.0, r) + motif_line(12.5, r, 0.5, 2.0)
    return score(dur, lay, seed, 3.0, 4.0)


def M02(dur, seed, ctx):
    """Motif develops: pad + restrained pizzicato pulse (i-VI-III-VII), carries the rationalisation into
    the mid-roll CTA."""
    r = dsp.rng(seed)
    chords = [[73.42, 146.83, 174.61, 220.0], [58.27, 116.54, 174.61, 233.08],
              [87.31, 130.81, 174.61, 220.0], [65.41, 130.81, 164.81, 196.0]]
    lay = []
    t, i = 0.0, 0
    while t < dur:
        c = chords[i % 4]
        lay.append((chord_pad(c, 8.6, r, 2.0, 2.0) * 0.5, t))
        for b in range(8):                                   # quarter notes at ~72 bpm
            f = c[1] if b % 2 == 0 else c[2]
            lay.append((dsp.stereo(pluck(f, r) * 0.25, 0, None, pan=0.25), t + b * 0.833 + 0.4))
        t += 8.0
        i += 1
    for t0 in (10.0, 42.0, 74.0):
        if t0 + 8 < dur:
            lay += motif_line(t0, r, 2.0, 1.6, inst="lead", level=0.25)
    return score(dur, lay, seed, 3.0, 4.0)


def M04(dur, seed, ctx):
    """Low ostinato pulse (soft frame-drum-like thud + string tremolo on D/A), very quiet, urgency not horror."""
    r = dsp.rng(seed)
    n = secs(dur)
    lay = []
    beat = 0.8
    pattern = [1, 0, 0.6, 0.8]
    for i in range(int(dur / beat)):
        a = pattern[i % 4]
        if a:
            lay.append((dsp.stereo(drum(r, a * 0.6), 0, None, pan=0.0), i * beat))
    t = np.arange(n) / SR
    trem = (bowed(73.42, dur, r) + bowed(110.0, dur, r) * 0.7) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
    trem *= ramp_db(n, [(0, -10), (dur * 0.8, 0), (dur, -2)])
    lay.append((dsp.stereo(trem * 0.25, 0.6, r), 0.0))
    return score(dur, lay, seed, 3.0, 4.0, wet=0.3)


def M05(dur, seed, ctx):
    """Sparse pad (Bb -> Dm) with a high motif fragment under the rain (moral temptation)."""
    r = dsp.rng(seed)
    h = dur / 2
    lay = [(chord_pad([116.54, 174.61, 233.08, 293.66], h + 2, r, 3.0, 3.0) * 0.5, 0.0),
           (chord_pad([146.83, 220.0, 293.66, 349.23], h + 1, r, 3.0, 3.0) * 0.5, h)]
    lay += motif_line(6.0, r, 2.0, 2.2, n=3, inst="lead", level=0.2)
    lay += motif_line(h + 6.0, r, 2.0, 2.4, n=2, inst="lead", level=0.18)
    return score(dur, lay, seed, 4.0, 4.0)


def M06(dur, seed, ctx):
    """Long night: one sustained low D with slow pad breathing; dissolves toward dawn (a fifth appears)."""
    r = dsp.rng(seed)
    n = secs(dur)
    t = np.arange(n) / SR
    low = bowed(73.42, dur, r, vib=0.002) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.1 * t))
    pad = chord_pad([146.83, 220.0], dur, r, 6.0, 6.0) * 0.4
    pad *= ramp_db(n, [(0, -12), (dur * 0.6, -12), (dur, 0)])[:, None]
    return score(dur, [(dsp.stereo(low * 0.5, 0.3, r), 0.0), (pad, 0.0)], seed, 5.0, 6.0)


def M07(dur, seed, ctx):
    """Final statement of the motif, now resolving (D-F-E-A-D) to a major-tinged open fifth (D-A with a faint F#);
    carries the end CTA."""
    r = dsp.rng(seed)
    lay = [(chord_pad([73.42, 146.83, 174.61, 220.0], 32, r, 6, 4) * 0.5, 0.0),
           (chord_pad([58.27, 116.54, 174.61, 233.08], 34, r, 4, 4) * 0.5, 28.0),
           (chord_pad([87.31, 130.81, 174.61, 220.0], 34, r, 4, 4) * 0.5, 58.0)]
    lay += motif_line(12.0, r, 1.0, 2.2)
    lay += motif_line(40.0, r, 2.0, 2.2, inst="lead", level=0.22)
    lay += motif_line(70.0, r, 1.0, 2.4)
    lay.append((dsp.stereo(bowed(146.83, 6.0, r) * 0.35, 0, None, pan=-0.3), 70.0 + 4 * 2.4))   # resolves to D
    end = max(dur - 88.0, 30.0)
    fifth = chord_pad([73.42, 110.0, 146.83, 220.0], end, r, 6, 8) * 0.55
    f_sharp = dsp.stereo(A.pad_note(369.99, end, r, attack=8, release=8) * 0.12, 0, None, pan=0.3)
    lay += [(fifth, 86.0), (f_sharp, 92.0)]
    return score(dur, lay, seed, 4.0, 8.0)


BUILDERS = {k: v for k, v in globals().items() if len(k) == 3 and k[0] in "AFXPM" and k[1:].isdigit() and callable(v)}
OLD = {"A07", "A08", "A09", "X03", "F21", "F22", "P02", "M03"}


class Ctx:
    def __init__(self, sents, start):
        self.s, self.start = sents, start

    def rel(self, para, edge):
        ss = [x for x in self.s if x["paragraph_line"] == para]
        return (ss[0]["start"] if edge == "start" else ss[-1]["end"]) - self.start


if __name__ == "__main__":
    cs = json.load(open(sys.argv[1], encoding="utf-8"))
    sents = json.load(open(sys.argv[2], encoding="utf-8"))["sentences"]
    out_dir = Path(sys.argv[3])
    cues = {c["id"]: c for c in cs["cues"] if c["layer"] != "silence"}
    ids = sys.argv[4:]
    if ids == ["all"]:
        ids = [c for c in cues if c not in OLD]
    man_p = out_dir / "manifest.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {}
    for cid in ids:
        c = cues[cid]
        path = out_dir / f"{cid}_v{VERSION}.wav"
        if path.exists():
            print(f"skip {cid}: exists (never overwrite)", flush=True)
            continue
        dur = c["end"] - c["start"]
        seed = int(hashlib.sha256(f"{cid}-v{VERSION}".encode()).hexdigest()[:8], 16)
        x = BUILDERS[cid](dur, seed, Ctx(sents, c["start"]))
        dsp.write_wav(path, x)
        y = dsp.read_audio(path, mono=False)
        info = {"file": path.name, "cue": cid, "version": VERSION, "seed": seed, "method": "procedural (NumPy)",
                "duration_s": round(len(y) / SR, 3), "sample_rate": SR, "bit_depth": 24, "channels": 2,
                "lufs": round(dsp.lufs(y), 2), "peak_dbfs": round(float(dsp.db(np.max(np.abs(y)))), 2),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "source": inspect.getdoc(BUILDERS[cid]) or "",
                "licence": "original procedural synthesis for this project; no third-party material"}
        man[path.name] = info
        man_p.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
        print(cid, info["duration_s"], info["lufs"], info["peak_dbfs"], flush=True)

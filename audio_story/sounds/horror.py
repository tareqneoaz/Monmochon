"""Horror sound-design instruments (pure numpy/scipy synthesis; 48 kHz stereo float).

Score:   strings() - bowed ensemble (drifting voices, vibrato, bow noise, cello-body resonances),
         piano() - struck inharmonic strings for sparse motifs
Design:  boom, reverse_swell, stinger, riser, heartbeat, tinnitus, metal_scrape, glass_tone
Ambience: storm_wind (howl + whistles + tin-roof creaks), clock_tick, shutter_wind
Every generator: f(dur_seconds, seed) -> (n, 2) float32.
"""
import numpy as np
from scipy import signal

from synth import (SR, brown, filt, note, pink, reverb, smooth_random, stereo, white)


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def wide(y, ms=11):
    return stereo(y, np.roll(y, int(ms / 1000 * SR)))


def hall(y, rng, mix=0.35, secs=4.0, decay=1.4, bright=5000):
    return reverb(y, rng, secs, mix, decay, bright)


# ------------------------------------------------------------------ bowed strings
BODY = [(280, 2.5, 1.0), (650, 3.0, 0.8), (1500, 3.5, 0.5), (3000, 4.0, 0.3)]


def string_voice(f, t, rng, vib=5.0, depth=0.0035, glide=None):
    n = len(t)
    drift = smooth_random(n, 0.25, rng, -1, 1) * 0.0018
    fv = f * (1 + depth * np.sin(2 * np.pi * vib * t + rng.uniform(0, 6.28)) + drift)
    if glide is not None:
        fv = fv * glide
    ph = 2 * np.pi * np.cumsum(fv) / SR + rng.uniform(0, 6.28)
    y = np.zeros(n)
    kmax = int(min(28, 7500 / max(f, 30)))
    for k in range(1, kmax + 1):
        y += np.sin(k * ph) / k
    return y


def strings(dur, seed, chords, change=None, env=None, tremolo=None, bright=0.0, glide_to=None,
            voices=3, rev=0.35):
    """chords: list of note-name lists; change: seconds per chord (None = single chord)."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    n = len(t)
    y = np.zeros(n)
    seq = chords if change else chords[:1]
    xf = 2.2
    for i, ch in enumerate(seq * (int(dur / change) + 2 if change else 1)):
        t0 = i * change if change else 0.0
        if t0 > dur:
            break
        if change:
            seg = (t >= t0 - xf) & (t < t0 + change + xf)
            e = np.clip((t[seg] - (t0 - xf)) / xf, 0, 1) * np.clip((t0 + change + xf - t[seg]) / xf, 0, 1)
            e = np.sin(e * np.pi / 2) ** 2
        else:
            seg = np.ones(n, bool)
            e = 1.0
        ts = t[seg]
        glide = None
        if glide_to is not None:
            glide = 2 ** (glide_to / 12 * np.clip(ts / dur, 0, 1) ** 1.5)
        for nm in ch:
            f = note(nm)
            for v in range(voices):
                y[seg] += string_voice(f * (1 + rng.normal(0, 0.0025)), ts, rng, glide=glide) * e
    if tremolo is not None:                       # bowed tremolo: rate may rise over time
        r0, r1 = tremolo
        rate = r0 + (r1 - r0) * (t / dur)
        y *= 0.55 + 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR))
    bow = filt(pink(n, rng), "bandpass", [1800, 6500], 2) * 0.05 * np.abs(y).mean()
    y = y + bow
    body = np.zeros(n)
    for f, q, g in BODY:
        b, a = signal.iirpeak(f, q, fs=SR)
        body += g * signal.lfilter(b, a, y)
    y = 0.5 * y + 0.5 * body
    y = filt(y, "lowpass", 5200 + 3000 * bright, 2)
    y = filt(y, "highpass", 35, 2)
    if env is not None:
        y = y * env(t)
    return wide(hall(y, rng, rev, 4.5, 1.3, 4500 + 2000 * bright), 13)


# ------------------------------------------------------------------ piano (struck, inharmonic)
def piano(dur, seed, events, rev=0.4):
    """events: [(time_s, note_name, velocity)]"""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    y = np.zeros(len(t))
    for t0, nm, vel in events:
        f0 = note(nm)
        tt = np.maximum(t - t0, 0)
        on = t >= t0
        for k in range(1, 12):
            fk = k * f0 * np.sqrt(1 + 0.0004 * k * k)
            if fk > 9000:
                break
            d = 2.5 / k ** 0.7 * (220 / f0) ** 0.3
            y += vel * np.sin(2 * np.pi * fk * tt) * np.exp(-tt / d) / k ** 1.1 * on
        y += vel * filt(white(len(t), rng) * np.exp(-tt / 0.006) * on, "bandpass", [1500, 6000], 2) * 0.15
    return wide(hall(y, rng, rev, 3.5, 1.5, 6000), 9)


# ------------------------------------------------------------------ impacts and swells
def boom(dur, seed, at=0.0, size=1.0):
    """Deep cinematic impact: sub drop + body thud + transient + long tail."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    tt = np.maximum(t - at, 0)
    on = t >= at
    f = 28 + 46 * np.exp(-tt / 0.35)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (1.6 * size)) * on
    thud = filt(white(len(t), rng) * np.exp(-tt / 0.08) * on, "lowpass", 220, 4) * 2.0
    snap = filt(white(len(t), rng) * np.exp(-tt / 0.012) * on, "bandpass", [1500, 7000], 2) * 0.25
    y = np.tanh(1.6 * (sub + thud)) + snap
    return wide(hall(y, rng, 0.45, 5.0, 0.9, 2500), 15)


def reverse_swell(dur, seed, bright=1.0):
    """A reversed reverb tail: rises from nothing to a cut at the end."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    src = filt(white(n, rng), "bandpass", [600, 4000 + 4000 * bright], 2) * np.exp(-t / 0.05)
    src += 0.6 * filt(white(n, rng), "lowpass", 400, 2) * np.exp(-t / 0.1)
    tail = hall(src, rng, 1.0, dur, 4.0 / dur, 7000)
    y = tail[::-1]
    y *= np.linspace(0, 1, n) ** 1.6
    return wide(y, 17)


def stinger(dur, seed, hit_at, pitch="E2"):
    """Reverse swell into a hit: boom + short dissonant string stab."""
    sw = reverse_swell(hit_at, seed)
    out = np.zeros((int(dur * SR), 2), np.float32)
    out[:len(sw)] += sw * 0.9
    b = boom(dur, seed + 1, at=hit_at, size=1.2)
    out += b[:len(out)]
    stab_len = dur - hit_at
    st = strings(stab_len, seed + 2, [[pitch, "F2", "B2", "C4", "F4"]], tremolo=(14, 14), rev=0.5,
                 env=lambda t: np.exp(-t / 0.55) * np.clip(t / 0.02, 0, 1))
    s0 = int(hit_at * SR)
    out[s0:s0 + len(st)] += st[:len(out) - s0] * 0.7
    return out


def riser(dur, seed):
    """Noise sweep + rising cluster + accelerating ticks, ending in a hard cut (no fade)."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    n = len(t)
    u = t / dur
    y = np.zeros(n)
    w = white(n, rng)
    for k in range(10):                     # stepped band sweep, crossfaded
        lo = 250 * (28 ** (k / 10))
        band = filt(w, "bandpass", [lo, lo * 1.6], 2)
        y += band * np.exp(-((u - k / 10) ** 2) / 0.012)
    for f0 in (220, 233, 311):              # glissando cluster, +1 octave
        f = f0 * 2 ** (u ** 1.8)
        y += 0.08 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    rate = 2 + 22 * u ** 2                   # ticks accelerate
    ph = np.cumsum(rate) / SR
    ticks = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
    y += filt(ticks, "bandpass", [2000, 6000], 2) * 0.8
    y *= (0.05 + 0.95 * u ** 2.2)
    return wide(hall(y, rng, 0.2, 2.0, 2.0, 7000), 7)


def heartbeat(dur, seed, bpm0=60, bpm1=60):
    rng = np.random.default_rng(seed)
    t = _t(dur)
    y = np.zeros(len(t))
    bpm = bpm0 + (bpm1 - bpm0) * (t / dur) ** 1.4
    beat_ph = np.cumsum(bpm / 60) / SR
    starts = np.where(np.diff(np.floor(beat_ph), prepend=0) > 0)[0]
    m = int(0.18 * SR)
    tt = np.arange(m) / SR
    lub = np.sin(2 * np.pi * (58 - 22 * tt / 0.18) * tt) * np.exp(-tt / 0.05)
    for s in starts:
        for off, g in ((0, 1.0), (int(0.24 * SR * 60 / max(bpm[s], 1) * 1.0), 0.65)):
            a = s + off
            if a + m < len(y):
                y[a:a + m] += lub * g
    y = filt(y, "lowpass", 160, 2)
    y = np.tanh(2.0 * y)
    return stereo(y, y)


def tinnitus(dur, seed):
    t = _t(dur)
    y = 0.6 * np.sin(2 * np.pi * 6200 * t) + 0.4 * np.sin(2 * np.pi * 6231 * t)
    y *= np.exp(-t / (dur * 0.45)) * np.clip(t / 0.05, 0, 1)
    return stereo(y, y)


def metal_scrape(dur, seed):
    """A steel rod dragged over planks and tin: resonant metallic squeal + gritty rumble."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    n = len(t)
    w = white(n, rng)
    y = np.zeros(n)
    for f in (930, 1740, 2860, 4380):
        b, a = signal.iirpeak(f * (1 + 0.04 * np.sin(2 * np.pi * 0.7 * 0)), 22, fs=SR)
        y += signal.lfilter(b, a, w)
    grit = filt(brown(n, rng), "lowpass", 600, 2) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 17 * t)))
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.7 * (0.7 + 0.3 * smooth_random(n, 3, rng))
    y = (0.6 * y / (np.std(y) + 1e-9) + 0.5 * grit) * env
    return wide(hall(y, rng, 0.25, 1.5, 2.5, 6000), 9)


def glass_tone(dur, seed):
    """Bowed-glass harmonic: eerie, still, slowly beating."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    y = 0.5 * np.sin(2 * np.pi * 1046.5 * t) + 0.35 * np.sin(2 * np.pi * 1049.0 * t) + 0.25 * np.sin(2 * np.pi * 1568 * t)
    y *= np.clip(t / 3.0, 0, 1) * np.clip((dur - t) / 2.5, 0, 1) * (0.8 + 0.2 * smooth_random(len(t), 0.5, rng))
    return wide(hall(y, rng, 0.5, 4.0, 1.2, 7000), 21)


# ------------------------------------------------------------------ ambience
def storm_wind(dur, seed):
    """Wind howling through tin gaps (moving resonance), whistles, tin-roof creaks."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    n = len(t)
    ch = []
    creaks = np.zeros(n)
    tk = rng.uniform(1, 4)
    while tk < dur - 1:
        m = int(rng.uniform(0.25, 0.6) * SR)
        s = int(tk * SR)
        tt = np.arange(m) / SR
        f0 = rng.uniform(160, 320)
        tone = np.sign(np.sin(2 * np.pi * np.cumsum(f0 * (1 - 0.3 * tt / tt[-1])) / SR)) * np.sin(np.pi * tt / tt[-1]) ** 2
        creaks[s:s + m] += filt(tone, "bandpass", [200, 2500], 2) * rng.uniform(0.3, 0.8)
        tk += rng.uniform(3.5, 9.0)
    for side in range(2):
        r2 = np.random.default_rng(seed * 3 + side)
        p = pink(n, r2)
        center = 320 + 520 * smooth_random(n, 0.18, r2)
        lo = filt(p, "bandpass", [250, 450], 2)
        hi = filt(p, "bandpass", [600, 1100], 2)
        mix = np.clip((center - 320) / 520, 0, 1)
        howl = lo * (1 - mix) + hi * mix
        gust = 0.35 + 0.65 * smooth_random(n, 0.12, r2) ** 2
        whistle = np.zeros(n)
        b, a = signal.iirpeak(1450 + 200 * side, 30, fs=SR)
        whistle = signal.lfilter(b, a, p) * np.clip(smooth_random(n, 0.1, r2) - 0.55, 0, 1) * 3
        ch.append(howl * gust + 0.4 * whistle + 0.5 * creaks * (0.7 if side else 1.0))
    y = stereo(*ch)
    return y


def clock_tick(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    y = np.zeros(n)
    for k in range(int(dur)):
        s = int(k * SR + 0.01 * SR)
        m = int(0.03 * SR)
        tt = np.arange(m) / SR
        f = 3100 if k % 2 == 0 else 2300
        click = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.7 * tt)) * np.exp(-tt / 0.004)
        if s + m < n:
            y[s:s + m] += click
    y = filt(y, "highpass", 800, 2)
    return wide(hall(y, rng, 0.3, 1.2, 3.0, 8000), 3)


def shutter_wind(dur, seed):
    """Morning wind whistling under a half-open shutter, with an occasional slow metal creak."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    n = len(t)
    p = pink(n, rng)
    b, a = signal.iirpeak(880, 18, fs=SR)
    whistle = signal.lfilter(b, a, p) * (0.4 + 0.6 * smooth_random(n, 0.2, rng))
    air = filt(p, "lowpass", 900, 2) * 0.4
    creak = np.zeros(n)
    for tk in rng.uniform(2, dur - 2, 2):
        m = int(1.2 * SR)
        s = int(tk * SR)
        tt = np.arange(m) / SR
        tone = np.sign(np.sin(2 * np.pi * np.cumsum(140 * (1 + 0.2 * np.sin(np.pi * tt / 1.2))) / SR))
        creak[s:s + m] += filt(tone * np.sin(np.pi * tt / 1.2) ** 2, "bandpass", [150, 1800], 2) * 0.5
    y = whistle + air + creak
    return wide(y, 19)


# ------------------------------------------------------------------ score cues (length = cue length)
def env_swell(a=0.3, b=1.0, p=1.0, fi=2.0, fo=0.8, dur=None):
    def e(t):
        d = t[-1]
        return (a + (b - a) * (t / d) ** p) * np.clip(t / fi, 0, 1) * np.clip((d - t) / fo, 0, 1)
    return e


SCORE = {
    "S_cold_open":  lambda d, s: strings(d, s, [["E2", "F2", "B2"]], env=env_swell(0.25, 1.0, 1.3, 2.5, 0.25), tremolo=(5, 11), rev=0.4),
    "S_glass":      lambda d, s: glass_tone(d, s),
    "S_curious":    lambda d, s: piano(d, s, [(0.6, "E5", .5), (2.9, "B4", .4), (5.6, "F5", .45), (9.8, "E5", .4), (13.5, "C5", .35),
                                              (17.2, "B4", .4), (21.0, "F5", .35), (24.6, "E5", .3)]),
    "S_trust":      lambda d, s: strings(d, s, [["C3", "G3", "E4"], ["A2", "E3", "C4"]], change=6.5,
                                         env=env_swell(0.8, 1.0, 1, 2.5, 2.5), bright=0.3),
    "S_unease":     lambda d, s: strings(d, s, [["A2", "Bb2", "E3"]], env=env_swell(0.3, 1.0, 1.2, 2.0, 0.6), tremolo=(4, 8)),
    "S_grave":      lambda d, s: strings(d, s, [["D2", "A2", "D3", "F3"], ["Bb1", "F2", "D3", "F3"], ["G1", "D2", "Bb2", "G3"],
                                                ["A1", "E2", "C#3", "A3"]], change=5.8, env=env_swell(0.7, 1.0, 1, 2.5, 1.0)),
    "S_menace":     lambda d, s: strings(d, s, [["C2", "C#2", "G2"]], env=env_swell(0.4, 1.0, 1, 1.5, 1.0), tremolo=(3, 5), rev=0.3),
    "S_whisper":    lambda d, s: strings(d, s, [["B5"]], env=env_swell(0.6, 0.6, 1, 2.0, 1.0), bright=1.0, voices=2, rev=0.6),
    "S_standoff":   lambda d, s: strings(d, s, [["E2", "F2", "Bb2", "E3"]], env=env_swell(0.25, 1.0, 2.0, 2.0, 0.04),
                                         tremolo=(5, 16), glide_to=5, rev=0.3),
    "S_action":     lambda d, s: strings(d, s, [["D2", "Eb2", "A2", "D3"]], env=env_swell(0.7, 1.0, 1, 0.5, 1.5), tremolo=(14, 14), rev=0.25),
    "S_resolve":    lambda d, s: strings(d, s, [["C3", "G3", "E4"], ["F2", "C3", "A3", "F4"], ["A2", "E3", "C4"], ["G2", "D3", "B3", "G4"]],
                                         change=8.0, env=env_swell(0.8, 1.0, 1, 3.0, 1.2), bright=0.4),
    "S_tender":     lambda d, s: (strings(d, s, [["F3", "C4", "A4"], ["C3", "G3", "E4"], ["D3", "A3", "F4"], ["Bb2", "F3", "D4"]],
                                          change=8.0, env=env_swell(0.8, 1.0, 1, 2.0, 3.5), bright=0.5)
                                  + piano(d, s + 9, [(1.0, "C5", .35), (5.0, "A4", .3), (9.0, "F5", .3), (17.0, "E5", .3),
                                                     (25.0, "C5", .28), (33.0, "A4", .25)]) * 0.8),
    "H_heart_slow": lambda d, s: heartbeat(d, s, 58, 64),
    "H_heart_fast": lambda d, s: heartbeat(d, s, 62, 124),
    "H_riser":      lambda d, s: riser(d, s),
    "H_scrape":     lambda d, s: metal_scrape(d, s),
    "H_tinnitus":   lambda d, s: tinnitus(d, s),
    "H_boom":       lambda d, s: boom(d, s, at=0.02, size=1.3),
    "H_rev_swell":  lambda d, s: reverse_swell(d, s),
    "H_sting_matin": lambda d, s: stinger(d, s, hit_at=1.5),
    "H_sting_name": lambda d, s: stinger(d, s, hit_at=1.0, pitch="D#2"),
    "H_sting_home": lambda d, s: stinger(d, s, hit_at=1.4, pitch="F#2"),
    "A_storm_wind": lambda d, s: storm_wind(d, s),
    "A_clock":      lambda d, s: clock_tick(d, s),
    "A_shutter":    lambda d, s: shutter_wind(d, s),
}
LOOPED = {"A_storm_wind": 40.0, "A_clock": 30.0}

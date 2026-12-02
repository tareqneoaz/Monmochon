"""STEP 4 (audio): synthesize every cue that cue_sheet.json marks as synth -> sounds/generated/
48 kHz stereo float WAV, 2 variants per sound (a/b = different seeds/voicings), loops made
seamless by crossfading the tail into the head, DC/click-safe edges, all normalized to -23 LUFS.
Cached: an existing file is never regenerated (delete it, or pass --force <key>).
Usage: python sounds/synth.py [--force key ...]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sounds" / "generated"
TARGET_LUFS = -23.0


# ------------------------------------------------------------------ dsp helpers
def sos(kind, f, order=4):
    return signal.butter(order, f, btype=kind, fs=SR, output="sos")


def filt(x, kind, f, order=4):
    return signal.sosfilt(sos(kind, f, order), x, axis=0)


def white(n, rng):
    return rng.standard_normal(n).astype(np.float32)


def pink(n, rng):
    """Voss-free pink approximation: white through a 1/f filter (Paul Kellet coefficients)."""
    w = white(n, rng)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    p = signal.lfilter(b, a, w)
    return (p / (np.std(p) + 1e-9)).astype(np.float32)


def brown(n, rng):
    b = np.cumsum(white(n, rng))
    b = filt(b, "highpass", 15, 2)
    return (b / (np.std(b) + 1e-9)).astype(np.float32)


def smooth_random(n, rate_hz, rng, lo=0.0, hi=1.0):
    """Slow random control curve (cubic-interpolated random points)."""
    k = max(4, int(n / SR * rate_hz) + 4)
    pts = rng.uniform(lo, hi, k)
    x = np.linspace(0, k - 3, n)
    from scipy.interpolate import CubicSpline
    return CubicSpline(np.arange(k), pts)(x).astype(np.float32)


def resonators(x, freqs, q=8.0):
    out = np.zeros_like(x)
    for f in freqs:
        b, a = signal.iirpeak(f, q, fs=SR)
        out += signal.lfilter(b, a, x)
    return out


def reverb_ir(seconds, rng, decay=3.0, bright=6000):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = white(n, rng) * np.exp(-decay * t)
    ir = filt(ir, "lowpass", bright, 2)
    return ir / np.sqrt(np.sum(ir ** 2))


def reverb(x, rng, seconds=2.5, mix=0.25, decay=2.6, bright=5000):
    ir = reverb_ir(seconds, rng, decay, bright)
    wet = signal.fftconvolve(x, ir)[:len(x)]
    return x * (1 - mix) + wet * mix


def stereo(l, r):
    return np.stack([l, r], axis=1).astype(np.float32)


def seamless(y, loop_s, xf_s=2.0):
    """y longer than loop: crossfade the tail [loop, loop+xf] into the head (equal power)."""
    L, X = int(loop_s * SR), int(xf_s * SR)
    out = y[:L].copy()
    t = np.linspace(0, 1, X)[:, None]
    out[:X] = y[:X] * np.sin(t * np.pi / 2) + y[L:L + X] * np.cos(t * np.pi / 2)
    return out


def edges(y, ms=6):
    n = int(ms / 1000 * SR)
    r = np.linspace(0, 1, n)[:, None]
    y = y - y.mean(axis=0)
    y[:n] *= r
    y[-n:] *= r[::-1]
    return y


def pan(mono, p):
    """p in [-1, 1], constant power."""
    a = (p + 1) * np.pi / 4
    return stereo(mono * np.cos(a), mono * np.sin(a))


# ------------------------------------------------------------------ ambience
def tin_rain(dur, seed, density=650, heavy=1.0):
    """Rain on a corrugated tin roof heard from inside: broadband wash + metallic drop pings +
    low mass rumble + slow gusts. No thunder."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    gust = 0.75 + 0.5 * smooth_random(n, 0.12, rng)
    ch = []
    wash_c = filt(pink(n, rng), "bandpass", [300, 7000])
    for side in range(2):
        r2 = np.random.default_rng(seed * 10 + side)
        wash = 0.6 * wash_c + 0.4 * filt(pink(n, r2), "bandpass", [300, 7000])
        imp = np.zeros(n, np.float32)
        k = r2.poisson(density * dur)
        idx = r2.integers(0, n, k)
        imp[idx] += r2.lognormal(-1.2, 0.7, k).astype(np.float32)
        ping = resonators(imp, r2.uniform(1800, 5600, 6), q=r2.uniform(6, 12))
        thud = filt(imp, "lowpass", 500, 2) * 2.0
        mass = filt(brown(n, r2), "lowpass", 180, 2)
        y = (0.55 * wash + 0.9 * ping + 0.35 * thud) * gust * heavy + 0.35 * mass
        ch.append(filt(y, "lowpass", 9000, 4))
    return stereo(*ch)


def crickets(dur, seed, count=3, level=1.0, start_quiet=0.0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros((n, 2), np.float32)
    for _ in range(count):
        f = rng.uniform(4300, 5200)
        amp = rng.uniform(0.15, 0.6) * level
        p = rng.uniform(-0.8, 0.8)
        t = rng.uniform(0, 3)
        pulse_n = int(0.016 * SR)
        win = np.hanning(pulse_n) * np.sin(2 * np.pi * f * np.arange(pulse_n) / SR)
        while t < dur:
            sing = rng.uniform(3, 8)
            end = min(dur, t + sing)
            period = rng.uniform(0.55, 1.1)
            while t < end:
                for k in range(rng.integers(3, 5)):
                    s = int((t + k * 0.032) * SR)
                    if s + pulse_n < n:
                        g = amp * (min(1, (t / dur) / start_quiet) if start_quiet else 1)
                        out[s:s + pulse_n] += pan(win.astype(np.float32) * g, p)
                t += period * rng.uniform(0.9, 1.1)
            t += rng.uniform(2, 6)
    return out


def frogs(dur, seed, level=0.4):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    t = rng.uniform(1, 4)
    while t < dur - 1:
        m = int(0.28 * SR)
        tt = np.arange(m) / SR
        car = signal.sawtooth(2 * np.pi * rng.uniform(300, 420) * tt)
        am = 0.5 + 0.5 * np.sin(2 * np.pi * 26 * tt)
        env = np.sin(np.pi * tt / tt[-1]) ** 2
        s = int(t * SR)
        out[s:s + m] += (car * am * env).astype(np.float32) * rng.uniform(0.3, 1.0)
        t += rng.uniform(3, 9)
    out = filt(out, "lowpass", 1100, 2)
    out = reverb(out, rng, 1.8, 0.5)
    return pan(out * level, rng.uniform(-0.5, 0.5))


def night_powercut(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    room = stereo(*(filt(brown(n, rng), "lowpass", 250, 2) * 0.05 for _ in range(2)))
    return room + crickets(dur, seed + 1, count=3, level=0.5) + frogs(dur, seed + 2, 0.25)


def shop_roomtone(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    room = stereo(*(filt(brown(n, rng), "lowpass", 300, 2) for _ in range(2))) * 0.25
    mur = filt(pink(n, rng), "bandpass", [250, 1000])
    mur *= 0.4 + 0.6 * smooth_random(n, 0.8, rng)
    mur = filt(mur, "lowpass", 1400, 2) * 0.10
    return room + pan(mur, rng.uniform(-0.3, 0.3))


def breeze(dur, seed, level=1.0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    ch = []
    for _ in range(2):
        b = filt(pink(n, rng), "lowpass", 1400, 2)
        b *= 0.35 + 0.65 * smooth_random(n, 0.15, rng)
        ch.append(b * 0.3 * level)
    return stereo(*ch)


def fan(dur, seed, blade_hz=3.6, rattle=False):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    hum = 0.03 * np.sin(2 * np.pi * 50 * t) + 0.05 * np.sin(2 * np.pi * 100 * t) + 0.012 * np.sin(2 * np.pi * 150 * t)
    ch = []
    for side in range(2):
        air = filt(pink(n, rng), "bandpass", [200, 2000])
        mod = 1 + 0.28 * np.sin(2 * np.pi * blade_hz * t + side * 0.6) + 0.08 * smooth_random(n, 0.2, rng, -1, 1)
        ch.append(air * mod * 0.25 + hum)
    y = stereo(*ch)
    if rattle:
        rev = blade_hz / 3
        tick = np.zeros(n, np.float32)
        for k in range(int(dur * rev)):
            s = int((k / rev + rng.normal(0, 0.004)) * SR)
            if s < n:
                tick[s] = rng.uniform(0.4, 1.0)
        tick = resonators(tick, [2300, 3100], q=10) * 0.05
        y += pan(tick, 0.2)
    return y


def light_rain_drips(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    y = tin_rain(dur, seed, density=140, heavy=0.45)
    drips = np.zeros(n, np.float32)
    t = rng.uniform(0, 0.5)
    while t < dur - 0.2:
        m = int(0.09 * SR)
        tt = np.arange(m) / SR
        f0 = rng.uniform(900, 1600)
        ph = 2 * np.pi * np.cumsum(f0 * (1 - 0.2 * np.minimum(tt / 0.04, 1))) / SR
        s = int(t * SR)
        drips[s:s + m] += (np.sin(ph) * np.exp(-tt / 0.018)).astype(np.float32) * rng.uniform(0.2, 0.6)
        t += rng.uniform(0.35, 1.4)
    return y + pan(drips, rng.uniform(-0.6, 0.6)) * 0.6


def dusk(dur, seed):
    return breeze(dur, seed, 0.8) + crickets(dur, seed + 5, count=2, level=0.35, start_quiet=0.3)


# ------------------------------------------------------------------ sfx
def thunder(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    ch = []
    for side in range(2):
        r2 = np.random.default_rng(seed * 7 + side)
        x = brown(n, r2)
        env = np.zeros(n, np.float32)
        for k in range(rng.integers(3, 6)):
            t0 = rng.uniform(0.0, dur * 0.45)
            a = rng.uniform(0.2, 0.7)
            d = rng.uniform(1.0, 2.8)
            e = np.where(t < t0, 0, np.where(t < t0 + a, (t - t0) / a, np.exp(-(t - t0 - a) / d)))
            env += (e * rng.uniform(0.4, 1.0)).astype(np.float32)
        cut = 140 + 160 * np.exp(-t / 2.0)
        y = filt(x * env, "lowpass", 380, 4)
        y = 0.6 * y + 0.4 * filt(x * env, "lowpass", 160, 4)
        ch.append(y)
    y = stereo(*ch)
    return y * np.minimum(1, (dur - t) / 1.5)[:, None]


# ------------------------------------------------------------------ music
def saw(f, t, harm=40):
    y = np.zeros_like(t)
    for k in range(1, harm + 1):
        if k * f > 9000:
            break
        y += np.sin(2 * np.pi * k * f * t) / k
    return y


def voice_pad(freqs, t, rng, cutoff=1500, detune=0.003):
    y = np.zeros_like(t)
    for f in freqs:
        for d in (-detune, 0, detune):
            y += saw(f * (1 + d), t + rng.uniform(0, 1), harm=24)
    return filt(y, "lowpass", cutoff, 2)


def drone_cold_open(dur, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    root = 55.0 if seed % 2 else 58.27
    y = saw(root, t) + saw(root * 1.0058, t) + 0.5 * saw(root * 2.003, t)
    lfo = 300 + 200 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t))
    y = filt(y, "lowpass", 520, 4) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t))
    rise = 0.55 + 0.45 * (t / dur)
    y = reverb(y * rise, rng, 3.0, 0.35, 2.0, 3000)
    return stereo(y, np.roll(y, int(0.011 * SR)))


def unease_pulse(dur, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    pad = np.sin(2 * np.pi * 110 * t) + 0.8 * np.sin(2 * np.pi * (116.54 if seed % 2 else 103.83) * t)
    pad *= 0.25 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t))
    beat = np.zeros_like(t)
    bpm = 50
    for k in range(int(dur * bpm / 60) + 1):
        for off, g in ((0.0, 1.0), (0.26, 0.6)):
            s = int((k * 60 / bpm + off) * SR)
            m = int(0.22 * SR)
            if s + m < len(t):
                tt = np.arange(m) / SR
                beat[s:s + m] += g * np.sin(2 * np.pi * (52 - 14 * tt / 0.22) * tt) * np.exp(-tt / 0.07)
    y = reverb(pad + 0.8 * beat, rng, 2.0, 0.3)
    return stereo(y, y)


def chord_pad(dur, seed, chords, cutoff=1400, change=7.0, bright=0.0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    xf = 2.5
    for i, ch in enumerate(chords * 20):
        t0 = i * change
        if t0 > dur:
            break
        seg = (t >= t0 - xf) & (t < t0 + change + xf)
        if not seg.any():
            continue
        ts = t[seg]
        env = np.clip((ts - (t0 - xf)) / xf, 0, 1) * np.clip((t0 + change + xf - ts) / xf, 0, 1)
        env = np.sin(env * np.pi / 2) ** 2
        y[seg] += voice_pad(ch, ts, rng, cutoff=cutoff) * env
    if bright:
        y += bright * filt(y, "highpass", 1200, 2)
    y = reverb(y, rng, 3.5, 0.4, 1.6, 4500)
    a = y
    b = np.roll(y, int(0.013 * SR))
    return stereo(a, b)


def note(name):
    names = {"C": -9, "C#": -8, "Db": -8, "D": -7, "Eb": -6, "E": -5, "F": -4, "F#": -3, "Gb": -3,
             "G": -2, "Ab": -1, "A": 0, "Bb": 1, "B": 2, "D#": -6, "G#": -1, "A#": 1}
    m = re.match(r"([A-G][b#]?)(\d)", name)
    return 440.0 * 2 ** ((names[m.group(1)] + 12 * (int(m.group(2)) - 4)) / 12)


def chords(spec):
    return [[note(x) for x in c.split()] for c in spec]


def grave_pad(dur, seed):
    prog = chords(["D2 D3 F3 A3", "Bb1 D3 F3 Bb3", "G1 D3 G3 Bb3", "A1 C#3 E3 A3"]) if seed % 2 else \
        chords(["D2 A2 D3 F3", "G1 G2 D3 Bb3", "Bb1 F3 Bb3 D4", "A1 E3 A3 C#4"])
    return chord_pad(dur, seed, prog, cutoff=1100, change=6.0)


def menace(dur, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    y = saw(46.25, t) + saw(46.5, t) + 0.4 * saw(87.31 if seed % 2 else 92.5, t)
    y = filt(y, "lowpass", 320, 4) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * t))
    y = reverb(y, rng, 2.5, 0.3, 2.0, 2500)
    return stereo(y, np.roll(y, int(0.009 * SR)))


def standoff_build(dur, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    u = t / dur
    raw = saw(55, t) + saw(55.2, t) + 0.6 * saw(82.4, t)
    drone = filt(raw, "lowpass", 380, 4) * (1 - u) + filt(raw, "lowpass", 680, 4) * u   # filter opens slowly
    trem = 1 - 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(2 + 4 * u) / SR))
    hi_f = (880 if seed % 2 else 830) * (1 + 0.5 * u)
    hi = np.sin(2 * np.pi * np.cumsum(hi_f) / SR) * 0.05 * (0.3 + 0.7 * u)
    gain = 10 ** ((4 * u - 4) / 20)           # +4 dB crescendo over the cue
    y = reverb((drone * trem + hi) * gain, rng, 3.0, 0.3, 1.8, 3500)
    return stereo(y, np.roll(y, int(0.012 * SR)))


def resolution(dur, seed):
    prog = chords(["C3 G3 E4", "F2 C3 A3 F4", "A2 E3 C4", "G2 D3 B3 G4"]) if seed % 2 else \
        chords(["C3 G3 C4 E4", "A2 E3 C4", "F2 C3 F3 A3", "G2 D3 G3 B3"])
    return chord_pad(dur, seed, prog, cutoff=1600, change=8.0)


def tender(dur, seed):
    prog = chords(["F3 C4 A4", "C3 G3 E4", "D3 A3 F4", "Bb2 F3 D4"]) if seed % 2 else \
        chords(["F3 A3 C4 F4", "Bb2 D3 F3 Bb3", "C3 E3 G3 C4", "F3 A3 C4"])
    y = chord_pad(dur, seed, prog, cutoff=2000, change=8.0, bright=0.15)
    t = np.arange(len(y)) / SR
    return y * np.clip((dur - t) / 3.0, 0, 1)[:, None]


# ------------------------------------------------------------------ action sfx (user approved synthesis)
def modes(n, freqs, decays, amps, t0=0.0, rng=None):
    """Sum of exponentially decaying sinusoids (a struck object) starting at t0."""
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f, d, a in zip(freqs, decays, amps):
        ph = 0 if rng is None else rng.uniform(0, 2 * np.pi)
        tt = np.maximum(t - t0, 0)
        y += a * np.sin(2 * np.pi * f * tt + ph) * np.exp(-tt / d) * (t >= t0)
    return y


def burst(n, t0, dur, lo, hi, rng, amp=1.0, shape=0.004):
    """Band-limited noise burst with a fast attack and exponential decay."""
    t = np.arange(n) / SR
    tt = t - t0
    env = np.where(tt < 0, 0, np.where(tt < shape, tt / shape, np.exp(-(tt - shape) / dur)))
    return filt(white(n, rng) * env, "bandpass", [lo, hi], 2) * amp


def small_room(y, rng, mix=0.22):
    return reverb(y, rng, 0.7, mix, 6.0, 6000)


def metal_hit(n, t0, rng, base=180, count=14, spread=(1.0, 18.0), decay=(0.05, 0.6), amp=1.0):
    f = base * rng.uniform(*spread, count)
    return modes(n, f, rng.uniform(*decay, count) * (300 / np.maximum(f, 300)) ** 0.5,
                 rng.uniform(0.2, 1.0, count) * amp / count * 3, t0, rng)


def wood_hit(n, t0, rng, amp=1.0):
    f = rng.uniform(110, 700, 6)
    return modes(n, f, rng.uniform(0.03, 0.12, 6), rng.uniform(0.3, 1.0, 6) * amp / 2, t0, rng) + \
        burst(n, t0, 0.03, 200, 2500, rng, 0.5 * amp)


def tin_door_shut(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    y = metal_hit(n, 0.02, rng, base=140, count=22, decay=(0.08, 0.7), amp=1.2)
    y += burst(n, 0.02, 0.05, 60, 400, rng, 1.4)                       # thump of the sheet
    for k in range(14):                                                 # corrugated rattle
        tk = 0.06 + k * rng.uniform(0.035, 0.06)
        y += metal_hit(n, tk, rng, base=400, count=5, decay=(0.01, 0.06), amp=0.5 * np.exp(-k / 5))
    tb = 0.85
    t = np.arange(n) / SR
    slide = (t > tb) & (t < tb + 0.22)
    y += filt(white(n, rng) * slide * 0.25, "bandpass", [1500, 5000], 2)   # bolt slides
    y += metal_hit(n, tb + 0.22, rng, base=900, count=6, decay=(0.02, 0.12), amp=0.8)  # clank home
    y = small_room(y, rng)
    return stereo(y, np.roll(y, 40))


def lock_smash(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    y = burst(n, 0.01, 0.004, 2000, 12000, rng, 2.0)                    # hard transient
    y += metal_hit(n, 0.01, rng, base=1100, count=12, spread=(1.0, 5.5), decay=(0.05, 0.45), amp=1.4)  # brass ring
    y += burst(n, 0.01, 0.06, 50, 300, rng, 1.0)                        # rod thud
    for tk in (0.17, 0.26, 0.31, 0.44):                                 # lock snaps, falls
        y += metal_hit(n, tk, rng, base=1600, count=5, spread=(1.0, 3.0), decay=(0.01, 0.08), amp=0.6)
    y = small_room(y, rng, 0.18)
    return stereo(y, np.roll(y, 25))


def page_flip(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    tk = 0.03
    for _ in range(int(rng.integers(3, 5))):      # 3-4 distinct flips, small gaps between them
        if tk > dur - 0.12:
            break
        L = rng.uniform(0.09, 0.14)
        env = np.clip((t - tk) / L, 0, 1)
        env = np.sin(np.pi * env) ** 2 * ((t >= tk) & (t <= tk + L))
        y += filt(white(n, rng) * env, "bandpass", [900, 9000], 2) * rng.uniform(0.6, 1.0)
        crinkle = (rng.random(n) < 0.002) * ((t >= tk) & (t <= tk + L)) * rng.uniform(0.5, 1.5, n)
        y += filt(crinkle, "highpass", 3000, 2) * 0.6
        tk += L + rng.uniform(0.06, 0.12)
    y = small_room(y, rng, 0.12)
    return stereo(y, np.roll(y, 18))


def police_siren(dur, seed):
    """Two-tone wail approaching from a distance, muffled by walls and rain; engine idle at the end."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    period = 2.8 if seed % 2 else 3.4
    f = 700 + 550 * (0.5 - 0.5 * np.cos(2 * np.pi * t / period))      # wail sweep
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sign(np.sin(ph)) * 0.35 + np.sin(ph) * 0.65               # square-ish horn timbre
    tone += 0.3 * np.sin(2 * ph)
    u = np.clip(t / (dur * 0.6), 0, 1)                                   # approaches, then waits outside
    near = filt(tone, "lowpass", 2600, 2)
    far = filt(tone, "lowpass", 1200, 4)
    y = far * (1 - u) + near * u
    y *= (0.55 + 0.45 * u)                    # audible from the first second (on the word), louder as it nears
    idle = filt(brown(n, rng), "lowpass", 90, 2) * (np.clip((t - dur * 0.55) / 2.0, 0, 1)) * 0.6
    y = reverb(y + idle, rng, 1.6, 0.35, 2.2, 3500)
    return stereo(y, np.roll(y, int(0.004 * SR)))


def shelf_crash(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    y = burst(n, 0.04, 0.12, 40, 220, rng, 1.6)                          # body thud / heavy fall
    for tk in (0.04, 0.09, 0.16, 0.30):                                  # wood frame impacts
        y += wood_hit(n, tk, rng, amp=1.2)
    for _ in range(26):                                                  # tins and jars scatter
        tk = 0.12 + rng.exponential(0.35)
        if tk < dur - 0.1:
            if rng.random() < 0.6:
                y += metal_hit(n, tk, rng, base=rng.uniform(500, 1400), count=5, spread=(1.0, 3.5), decay=(0.02, 0.15), amp=rng.uniform(0.2, 0.6))
            else:
                y += wood_hit(n, tk, rng, amp=rng.uniform(0.2, 0.5))
    t = np.arange(n) / SR
    y += filt(white(n, rng), "bandpass", [300, 3000], 2) * np.exp(-np.maximum(t - 0.3, 0) / 0.6) * (t > 0.3) * 0.06  # settling
    y = small_room(y, rng, 0.2)
    return stereo(y, np.roll(y, 30))


def tin_door_burst(dur, seed):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    y = burst(n, 0.01, 0.05, 2000, 10000, rng, 1.2)
    y += metal_hit(n, 0.01, rng, base=120, count=26, decay=(0.1, 0.9), amp=1.6)
    y += burst(n, 0.01, 0.09, 40, 300, rng, 1.8)
    y += wood_hit(n, 0.03, rng, amp=1.0)                                 # frame cracks
    for k in range(20):
        tk = 0.05 + k * rng.uniform(0.03, 0.055)
        y += metal_hit(n, tk, rng, base=380, count=5, decay=(0.01, 0.07), amp=0.7 * np.exp(-k / 7))
    y = small_room(y, rng, 0.2)
    return stereo(y, np.roll(y, 35))


ACTION = {"tin_door_shut": tin_door_shut, "lock_smash": lock_smash, "page_flip": page_flip,
          "police_siren": police_siren, "shelf_crash": shelf_crash, "tin_door_burst": tin_door_burst}
ACTION_CUES = {"X03_tin_door_shut": "tin_door_shut", "X04_lock_smash": "lock_smash", "X05_page_flip": "page_flip",
               "X06_police_siren": "police_siren", "X07_shelf_crash": "shelf_crash", "X08_tin_door_burst": "tin_door_burst"}


# ------------------------------------------------------------------ registry
# key: (generator, length seconds or None for cue length, loop?)
SOUNDS = {
    "storm_rain":     (lambda d, s: tin_rain(d, s), 40, True),
    "night_powercut": (night_powercut, 60, True),
    "shop_roomtone":  (shop_roomtone, 40, True),
    "morning_air":    (lambda d, s: breeze(d, s, 0.9), 30, True),
    "fan_bank":       (lambda d, s: fan(d, s, 3.6), 30, True),
    "fan_home":       (lambda d, s: fan(d, s, 2.7, rattle=True), 30, True),
    "rain_easing":    (light_rain_drips, 30, True),
    "dusk_veranda":   (dusk, 45, True),
    "thunder":        (thunder, 6.0, False),
    "M01":            (drone_cold_open, None, False),
    "M02":            (unease_pulse, None, False),
    "M03":            (grave_pad, None, False),
    "M04":            (menace, None, False),
    "M05":            (standoff_build, None, False),
    "M06":            (resolution, None, False),
    "M07":            (tender, None, False),
}
for _k, _fn in ACTION.items():
    SOUNDS[_k] = (_fn, None, False)          # length = the cue's length
CUE_SOUND = {"A01_storm_shop": "storm_rain", "A07a_storm_shop_9pm": "storm_rain",
             "A07b_storm_shop_after_reveal": "storm_rain", "A02_quarters_night": "night_powercut",
             "A03_old_shop": "shop_roomtone", "A04_morning_shop": "morning_air", "A05_bank_office": "fan_bank",
             "A06_quarters_day": "fan_home", "A08_rain_easing": "rain_easing", "A10_veranda_dusk": "dusk_veranda",
             "X01_thunder_far": "thunder", "X02_thunder_9pm": "thunder"}


def lufs(path: Path) -> float:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


def main():
    force = set(sys.argv[sys.argv.index("--force") + 1:]) if "--force" in sys.argv else set()
    cues = {c["id"]: c for c in json.loads((ROOT / "cue_sheet.json").read_text(encoding="utf-8"))["cues"]}
    for cid in cues:
        if cid.startswith("M0"):
            CUE_SOUND[cid] = cid[:3]
    CUE_SOUND.update(ACTION_CUES)
    import horror                                  # sound-design instruments (horror pass)
    for k, fn in horror.SCORE.items():
        SOUNDS[k] = (fn, horror.LOOPED.get(k), k in horror.LOOPED)
    for cid, c in cues.items():
        if "sound" in c:
            CUE_SOUND[cid] = c["sound"]
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_p = OUT / "manifest.json"
    manifest = json.loads(manifest_p.read_text()) if manifest_p.exists() else {}
    for key, (fn, length, loop) in SOUNDS.items():
        if length is None:
            users = [c for cid, c in cues.items() if CUE_SOUND.get(cid) == key]
            if not users:
                continue
            length = round(max(c["end"] - c["start"] for c in users), 2)
        for var, seed in (("a", 11), ("b", 22)):
            p = OUT / f"{key}_{var}.wav"
            if p.exists() and key not in force:
                continue
            gen = length + (2.0 if loop else 0.0)
            y = fn(gen, seed if var == "a" else seed + 1).astype(np.float32)
            y = filt(y, "highpass", 25, 2).astype(np.float32)   # filter BEFORE the loop crossfade
            if loop:
                y = seamless(y, length, 2.0)
            if loop:
                y = y - y.mean(axis=0)   # loops: the crossfade already makes the wrap continuous
            else:
                y = edges(y, 6)
            y = y / (np.abs(y).max() + 1e-9) * 0.5
            wavfile.write(p, SR, y)
            g = TARGET_LUFS - lufs(p)
            y = y * 10 ** (g / 20)
            peak = np.abs(y).max()
            if peak > 0.89:                     # keep sample peaks below -1 dBFS
                y *= 0.89 / peak
            wavfile.write(p, SR, y.astype(np.float32))
            print(f"  {p.name:28} {len(y) / SR:6.1f}s  generated")
    # manifest: rebuilt from what is on disk (cached files included)
    for key, (fn, length, loop) in SOUNDS.items():
        for var in ("a", "b"):
            p = OUT / f"{key}_{var}.wav"
            if not p.exists() or (p.name in manifest and key not in force):
                continue
            sr, y = wavfile.read(p)
            manifest[p.name] = {"key": key, "variant": var, "seconds": round(len(y) / sr, 2), "loop": loop,
                                "lufs": round(lufs(p), 1), "peak_dbfs": round(float(20 * np.log10(np.abs(y).max())), 1),
                                "source": "synthesized (numpy/scipy) by sounds/synth.py, this project",
                                "license": "own work"}
    manifest_p.write_text(json.dumps(manifest, indent=1))
    (OUT / "cue_sound_map.json").write_text(json.dumps(CUE_SOUND, indent=1))


if __name__ == "__main__":
    main()

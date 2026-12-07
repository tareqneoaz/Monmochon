"""Procedural asset generator for নিখুঁত পাপ (no external models, no APIs, $0).

Each asset is a pure function of its seed, so a regenerated asset is bit-identical. Shared motifs
(clock tick, gate bell, seal thunk, paper-on-glass ...) are separate builders reused by every cue
that names them, so recurring props sound identical.

Usage: python assets.py <cue_sheet.json> <out_dir> <ID> [<ID> ...]
Writes <out_dir>/<ID>_v1.wav (48 kHz / 24-bit stereo) and appends to <out_dir>/manifest.json.
Assets are written at a nominal level (beds ~ -30 LUFS, one-shots ~ -12 dBFS peak); the mixer sets
the final gain from the cue sheet's gain_db.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import dsp  # noqa: E402
from dsp import SR, secs  # noqa: E402

VERSION = 1


# ------------------------------------------------------------------ rooms
def room(name, seed):
    r = dsp.rng(seed)
    if name == "habib":      # tiny damp one-room tenement, low ceiling, deadened
        return dsp.reverb_ir(0.30, r, damp_hz=3500, predelay=0.004,
                             er=[(0.006, 0.5, -1), (0.009, 0.4, 1), (0.013, 0.3, 0)])
    if name == "dining":     # dining area, tiled floor, window to street
        return dsp.reverb_ir(0.45, r, damp_hz=6000, predelay=0.006,
                             er=[(0.008, 0.5, -1), (0.012, 0.45, 1), (0.019, 0.3, 0)])
    if name == "living":     # small living room, plaster + tile, RT60 ~0.35 s
        return dsp.reverb_ir(0.35, r, damp_hz=7000, predelay=0.005,
                             er=[(0.007, 0.5, -1), (0.011, 0.45, 1), (0.016, 0.3, 0)])
    if name == "stairwell":  # concrete stairwell, sound from the ground-floor gate
        return dsp.reverb_ir(1.1, r, damp_hz=4000, predelay=0.02,
                             er=[(0.025, 0.4, -1), (0.041, 0.35, 1), (0.063, 0.3, 0)])
    if name == "hall":       # non-diegetic score space
        return dsp.reverb_ir(2.4, r, damp_hz=5000, predelay=0.025)
    raise KeyError(name)


def norm_lufs(x, target=-30.0):
    return x * dsp.undb(target - dsp.lufs(x))


def norm_peak(x, target_db=-12.0):
    return x * dsp.undb(target_db - dsp.db(np.max(np.abs(x))))


def place(buf, x, t):
    k = secs(t)
    if k >= len(buf):
        return
    m = min(len(x), len(buf) - k)
    buf[k:k + m] += x[:m]


# ------------------------------------------------------------------ shared builders
def clock_tick(r, tock=False):
    k = 0.9 if tock else 1.0
    return dsp.modal(0.06, [(2900 * k, 1.0, 0.012), (4300 * k, 0.6, 0.008), (6100 * k, 0.4, 0.006),
                            (950 * k, 0.5, 0.02)], r, strike_noise=0.8, strike_ms=1.5)


def ceiling_fan(n, r, presence=1.0):
    t = np.arange(n) / SR
    air = dsp.bp(dsp.colored(n, r, -3), 120, 1800)
    rot = 4.6 + 0.05 * np.sin(2 * np.pi * 0.03 * t)               # ~280 rpm
    ph = 2 * np.pi * np.cumsum(rot) / SR
    am = 1 + 0.16 * presence * np.sin(ph) + 0.06 * presence * np.sin(3 * ph)
    hum = 0.04 * (np.sin(2 * np.pi * 100 * t) + 0.4 * np.sin(2 * np.pi * 200 * t))
    return air * am + hum


def gate_bell(r):
    """Generic two-tone electronic calling bell (ding-dong), small speaker; dry, mono."""
    def tone(f0, dur):
        y = dsp.modal(dur, [(f0, 1.0, 0.9), (2 * f0, 0.3, 0.5), (2.76 * f0, 0.12, 0.35), (3 * f0, 0.1, 0.3)], r)
        k = secs(0.004)
        y[:k] *= np.linspace(0, 1, k)
        return y
    out = np.zeros(secs(2.2))
    place(out, tone(659.26, 1.6), 0.0)   # E5
    place(out, tone(523.25, 1.6), 0.6)   # C5
    return dsp.bp(out, 450, 3500)


def seal_thunk(r, softness=0.0):
    """Wooden-handled seal stamped on paper over a wooden table (dry, mono)."""
    y = np.zeros(secs(0.7))
    thump = dsp.modal(0.25, [(110, 1.0, 0.035), (180, 0.5, 0.025)], r)
    knock = dsp.modal(0.15, [(420, 0.5, 0.03), (690, 0.35, 0.02), (1250, 0.2, 0.012)], r)
    k = secs(0.018)
    paper = dsp.bp(r.standard_normal(k) * np.exp(-np.arange(k) / (SR * 0.004)), 1500, 6000) * 0.3
    place(y, thump + 0 * thump, 0.0)
    place(y, knock, 0.0)
    place(y, paper, 0.0)
    k2 = secs(0.05)
    squish = dsp.lp(r.standard_normal(k2) * np.hanning(k2), 900) * 0.08
    place(y, squish, 0.02)
    lift = dsp.bp(r.standard_normal(secs(0.04)) * np.hanning(secs(0.04)), 2000, 6000) * 0.07
    place(y, lift, 0.38)
    return y * dsp.undb(-3.0 * softness)


def ceramic_clink(r, f0=3100, amp=1.0):
    return amp * dsp.modal(0.4, [(f0, 1.0, 0.15), (f0 * 1.68, 0.5, 0.10), (f0 * 2.55, 0.3, 0.06)], r,
                           strike_noise=0.3, strike_ms=1.0)


# ------------------------------------------------------------------ cue builders
def A07(dur, seed):
    """Damp tiny room tone; faint muffled lane behind the wooden door; rare drips (damp)."""
    r = dsp.rng(seed)
    n = secs(dur)
    rt = dsp.lp(dsp.colored(n, r, -6), 350) * dsp.smooth_random(n, r, 0.1, 2)
    lane = dsp.bp(dsp.colored(n, r, -3), 150, 900) * 0.35 * dsp.smooth_random(n, r, 0.2, 4)
    bed = rt + lane
    t = 8.0 + r.uniform(0, 20)
    while t < dur - 8:                       # distant motorbike passing in the lane, through the door
        m = secs(7.0)
        tt = np.arange(m) / SR
        f0 = 38 + 6 * np.tanh((tt - 3.5) / 1.5)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        eng = sum(np.sin(k * ph) / k for k in range(1, 14))
        eng = dsp.lp(eng * np.exp(-((tt - 3.5) / 1.6) ** 2), 450) * 0.12
        place(bed, eng, t)
        t += r.uniform(40, 75)
    wet = np.zeros(n)
    t = r.uniform(3, 8)
    while t < dur - 1:                       # slow single drips (damp)
        m = secs(0.08)
        tt = np.arange(m) / SR
        f = 1000 + 1200 * tt / 0.012
        drip = np.sin(2 * np.pi * np.cumsum(np.minimum(f, 2200)) / SR) * np.exp(-tt / 0.02) * 0.12
        place(wet, drip, t)
        t += r.uniform(6, 14)
    out = dsp.stereo(bed, 0.6, r) + dsp.convolve(wet, room("habib", seed + 1), wet=0.5)[:n]
    return norm_lufs(dsp.fades(out, 1.5, 2.0))


def A08(dur, seed):
    """Warm night dining-room tone: soft air, faint fridge hum, crickets outside the window."""
    r = dsp.rng(seed)
    n = secs(dur)
    t = np.arange(n) / SR
    air = dsp.hp(dsp.lp(dsp.colored(n, r, -3), 2500), 60) * dsp.smooth_random(n, r, 0.1, 1.5)
    hum = 0.06 * (np.sin(2 * np.pi * 100 * t) + 0.35 * np.sin(2 * np.pi * 200 * t)
                  + 0.15 * np.sin(2 * np.pi * 300 * t)) * dsp.smooth_random(n, r, 0.05, 1)
    street = dsp.bp(dsp.colored(n, r, -3), 100, 600) * 0.2
    crick = np.zeros(n)
    for fc, period in ((4300, 0.71), (4720, 0.93)):
        tc = r.uniform(0, period)
        while tc < dur - 0.2:
            for p in range(3):
                m = secs(0.012)
                tt = np.arange(m) / SR
                place(crick, np.sin(2 * np.pi * fc * tt) * np.hanning(m) * 0.05, tc + p * 0.025)
            tc += period * r.uniform(0.92, 1.08)
    crick = dsp.lp(dsp.hp(crick, 3000), 6000) * dsp.smooth_random(n, r, 0.05, 3)
    dry = air + hum + street
    out = dsp.stereo(dry, 0.5, r) + dsp.convolve(dsp.stereo(crick, 0, None, pan=0.45),
                                                 room("dining", seed + 1), wet=0.3)[:n]
    return norm_lufs(dsp.fades(out, 1.5, 2.0))


def clock_bed(dur, seed, fan_presence):
    """Shafiqul's living room: wall clock (2-3 m, left of centre), ceiling fan overhead, faint suburb."""
    r = dsp.rng(seed)
    n = secs(dur)
    ticks = np.zeros(n)
    tr = dsp.rng(9001)                       # fixed seed: the clock is one physical object across cues
    for i in range(int(dur)):
        place(ticks, clock_tick(tr, tock=bool(i % 2)) * 0.5, i + 0.0005 * tr.standard_normal())
    clock = dsp.convolve(dsp.stereo(ticks, 0, None, pan=-0.3), room("living", 9002), wet=0.35)[:n]
    fan = dsp.stereo(ceiling_fan(n, dsp.rng(9003), fan_presence), 0.7, r) * 0.5 * fan_presence
    sub = dsp.stereo(dsp.bp(dsp.colored(n, r, -3), 100, 700) * 0.12, 0.6, r)
    return clock + fan + sub


def A09(dur, seed):
    """Tuesday living room: same wall clock as A01 (fixed seed), ceiling fan more present, faint suburb."""
    return norm_lufs(dsp.fades(clock_bed(dur, seed, fan_presence=1.4), 1.5, 2.0))


def X03(dur, seed):
    """Same gate bell as X02 (shared builder, fixed seed), heard from the ground floor via the stairwell."""
    b = gate_bell(dsp.rng(9101))
    b = dsp.lp(b, 2500)
    out = dsp.convolve(b, room("stairwell", 9102), wet=0.6, dry=0.5)
    return norm_peak(dsp.fades(out, 0.005, 0.3))


def F21(dur, seed):
    """Rubber seal stamped on paper — same motif as F14, ~3 dB softer; Habib's deadened room."""
    s = seal_thunk(dsp.rng(9201), softness=1.0)   # F14 will use the same builder/seed, softness 0
    out = dsp.convolve(s, room("habib", seed), wet=0.2)
    return norm_peak(out, -12.0 - 3.0)


def F22(dur, seed):
    """Plate set down, rice served with a steel spoon (two scoops), spoon taps the rim."""
    r = dsp.rng(seed)
    y = np.zeros(secs(3.0))
    plate = dsp.modal(0.8, [(150, 0.6, 0.03), (1180, 1.0, 0.25), (2710, 0.6, 0.18), (4930, 0.35, 0.12),
                            (7300, 0.2, 0.08)], r, strike_noise=0.4) * 0.7
    place(y, plate, 0.0)
    for t0, a in ((0.55, 1.0), (1.45, 0.8)):
        k = secs(0.18)
        scrape = dsp.bp(r.standard_normal(k), 2000, 6000) * np.hanning(k) * 0.12 * a
        place(y, scrape, t0)
        k = secs(0.09)
        plop = dsp.lp(r.standard_normal(k) * np.hanning(k), 600) * 0.45 * a
        place(y, plop, t0 + 0.25)
        place(y, ceramic_clink(r, 3100 * r.uniform(0.97, 1.03), 0.35 * a), t0 + 0.4)
    out = dsp.convolve(y, room("dining", seed + 1), wet=0.25)
    return norm_peak(dsp.fades(out, 0.002, 0.15))


def P02(dur, seed):
    """Single soft reverse swell (3.5 s) into a held low tone with slow beating; fades out."""
    r = dsp.rng(seed)
    n = secs(dur)
    t = np.arange(n) / SR
    sw = secs(3.5)
    swell = dsp.bp(dsp.colored(sw, r, -3), 150, 2500) * (np.arange(sw) / sw) ** 3
    swell[-secs(0.15):] *= np.linspace(1, 0, secs(0.15))
    swell = dsp.convolve(swell, room("hall", seed + 1), wet=0.5)[::-1][:sw]  # reversed reverb tail
    tone = np.zeros(n)
    tt = t[sw - secs(0.2):] - t[sw - secs(0.2)]
    v = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 110.3 * tt) + 0.2 * np.sin(2 * np.pi * 165 * tt)
         + 0.8 * np.sin(2 * np.pi * 55.35 * tt))
    tone[sw - secs(0.2):] = dsp.lp(v, 400) * 0.25
    tone = dsp.fades(tone, 0, 3.0)
    tone[:sw - secs(0.2) + secs(0.3)] *= np.concatenate([np.zeros(sw - secs(0.2)), np.linspace(0, 1, secs(0.3))])
    out = dsp.stereo(tone, 0.2, r)
    out[:sw] += np.stack([swell[:, 0], swell[:, 1]], 1) * 0.6
    return norm_lufs(dsp.fades(out, 0.05, 3.0))


def pad_note(f0, dur, r, detune_c=7, attack=1.5, release=1.0):
    n = secs(dur)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for c in (-detune_c, 0, detune_c):
        f = f0 * 2 ** (c / 1200) * (1 + 0.0015 * np.sin(2 * np.pi * 0.2 * t + r.uniform(0, 6.28)))
        ph = 2 * np.pi * np.cumsum(f) / SR
        for k in range(1, 40):
            if k * f0 > 4000:
                break
            y += np.sin(k * ph + r.uniform(0, 6.28)) / k * np.exp(-k * f0 / 1500)
    return y * dsp.env_adsr(n, attack, 0.5, 0.85, release) / 3


def lead_note(f0, dur, r):
    n = secs(dur)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f0 * t) + 0.3 * np.sin(4 * np.pi * f0 * t) + 0.1 * np.sin(6 * np.pi * f0 * t)
    breath = dsp.bp(r.standard_normal(n), f0, f0 * 4) * 0.02
    return (y + breath) * dsp.env_adsr(n, 0.25, 0.3, 0.8, 0.5)


def M03(dur, seed):
    """Warm IV->I in F (Bbmaj7 -> F/A) with a soft major-key motif fragment; cut mid-phrase at the end."""
    r = dsp.rng(seed)
    n = secs(dur)
    chord_at = min(5.0, dur * 0.55)
    L = np.zeros(n)
    Rr = np.zeros(n)
    voices = [(116.54, -0.5), (174.61, -0.2), (220.0, 0.2), (293.66, 0.5)]          # Bb2 F3 A3 D4
    voices2 = [(110.0, -0.5), (174.61, -0.2), (261.63, 0.2), (349.23, 0.5)]          # A2 F3 C4 F4
    for (f, p) in voices:
        x = pad_note(f, chord_at + 1.2, r)
        s = dsp.stereo(x, 0, None, pan=p)
        L[:len(x)] += s[:, 0]
        Rr[:len(x)] += s[:, 1]
    for (f, p) in voices2:
        x = pad_note(f, dur - chord_at + 2.0, r)
        s = dsp.stereo(x, 0, None, pan=p)
        k = secs(chord_at)
        m = min(len(x), n - k)
        L[k:k + m] += s[:m, 0]
        Rr[k:k + m] += s[:m, 1]
    lead = np.zeros(n)
    for f, t0, d in ((440.0, 1.0, 1.3), (523.25, 2.4, 1.5), (466.16, 4.0, 1.2), (440.0, chord_at + 0.4, 3.0)):
        place(lead, lead_note(f, d, r) * 0.25, t0)
    ls = dsp.stereo(lead, 0, None, pan=-0.3)                                         # motif centre-left
    mix = np.stack([L, Rr], 1) + ls
    wet = dsp.convolve(mix, room("hall", seed + 1), wet=0.35)[:n]
    out = dsp.fades(wet, 3.0, 0.04)                                                  # abrupt cut (40 ms)
    return norm_lufs(out)


BUILDERS = {"A07": A07, "A08": A08, "A09": A09, "X03": X03, "F21": F21, "F22": F22, "P02": P02, "M03": M03}


if __name__ == "__main__":
    cs = json.load(open(sys.argv[1], encoding="utf-8"))
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    cues = {c["id"]: c for c in cs["cues"]}
    man_p = out_dir / "manifest.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {}
    for cid in sys.argv[3:]:
        c = cues[cid]
        dur = c["end"] - c["start"]
        seed = int(hashlib.sha256(f"{cid}-v{VERSION}".encode()).hexdigest()[:8], 16)
        x = BUILDERS[cid](dur, seed)
        path = out_dir / f"{cid}_v{VERSION}.wav"
        if path.exists():
            raise SystemExit(f"{path} exists — never overwrite a generated asset; bump VERSION")
        dsp.write_wav(path, x)
        y = dsp.read_audio(path, mono=False)
        info = {"file": path.name, "cue": cid, "version": VERSION, "seed": seed, "method": "procedural (NumPy)",
                "duration_s": round(len(y) / SR, 3), "sample_rate": SR, "bit_depth": 24, "channels": 2,
                "lufs": round(dsp.lufs(y), 2), "peak_dbfs": round(float(dsp.db(np.max(np.abs(y)))), 2),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "source": BUILDERS[cid].__doc__.strip(),
                "licence": "original procedural synthesis for this project; no third-party material"}
        man[path.name] = info
        man_p.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(info, ensure_ascii=False))

"""Small NumPy DSP toolkit for procedural sound design (no SciPy).

All signals are float64 arrays at SR = 48000, shape (n,) mono or (n, 2) stereo.
Filtering is done in the frequency domain (zero-phase), which suits static beds and short one-shots.
"""
import subprocess

import numpy as np

SR = 48000


def rng(seed):
    return np.random.default_rng(seed)


def secs(n):
    return int(round(n * SR))


# ---------------------------------------------------------------- I/O
def read_audio(path, sr=SR, mono=True):
    """Decode any file with FFmpeg to float (resampled to sr; format conversion only)."""
    ch = 1 if mono else 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(ch), "-ar", str(sr),
                          "-f", "f64le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float64)
    return x if mono else x.reshape(-1, 2)


def write_wav(path, x, sr=SR, bits=24):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    if not np.all(np.isfinite(x)):
        raise ValueError(f"non-finite samples in {path}")
    codec = {16: "pcm_s16le", 24: "pcm_s24le", 32: "pcm_f32le"}[bits]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(sr), "-ac", "2", "-i", "-",
                    "-c:a", codec, str(path)], input=x.astype("<f8").tobytes(), check=True)


def write_mp3(wav_path, mp3_path, kbps=192):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav_path), "-c:a", "libmp3lame",
                    "-b:a", f"{kbps}k", str(mp3_path)], check=True)


# ---------------------------------------------------------------- generators
def white(n, r):
    return r.standard_normal(n)


def colored(n, r, slope_db_oct):
    """Noise with spectral slope in dB/octave (-3 pink, -6 brown-ish), unit RMS."""
    X = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    X *= (f / 1000.0) ** (slope_db_oct / 6.0206)
    y = np.fft.irfft(X, n)
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-12)


def fft_filter(x, resp):
    """Apply a magnitude response resp(f) (array-valued function of Hz) along axis 0."""
    n = x.shape[0]
    nfft = 1 << int(np.ceil(np.log2(n + 1)))
    f = np.fft.rfftfreq(nfft, 1 / SR)
    H = resp(f)
    X = np.fft.rfft(x, nfft, axis=0)
    if x.ndim == 2:
        H = H[:, None]
    return np.fft.irfft(X * H, nfft, axis=0)[:n]


def lp(x, fc, order=2):
    return fft_filter(x, lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * order)))


def hp(x, fc, order=2):
    return fft_filter(x, lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * order)))


def bp(x, lo, hi, order=2):
    return hp(lp(x, hi, order), lo, order)


def peak_eq(x, fc, gain_db, q=1.0):
    g = 10 ** (gain_db / 20) - 1
    return fft_filter(x, lambda f: 1 + g / (1 + (q * (f / fc - fc / np.maximum(f, 1e-3))) ** 2))


def modal(dur, modes, r=None, strike_noise=0.0, strike_ms=2.0):
    """Sum of exponentially decaying sinusoids. modes: [(freq_hz, amp, decay_s), ...]."""
    n = secs(dur)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for fr, a, d in modes:
        ph = r.uniform(0, 2 * np.pi) if r is not None else 0.0
        y += a * np.sin(2 * np.pi * fr * t + ph) * np.exp(-t / d)
    if strike_noise and r is not None:
        k = secs(strike_ms / 1000)
        y[:k] += strike_noise * r.standard_normal(k) * np.linspace(1, 0, k)
    return y


def env_adsr(n, a, d, s, rl):
    a, d, rl = secs(a), secs(d), secs(rl)
    e = np.full(n, s, dtype=float)
    e[:a] = np.linspace(0, 1, a, endpoint=False) if a else e[:a]
    e[a:a + d] = np.linspace(1, s, len(e[a:a + d]))
    if rl:
        e[-rl:] *= np.linspace(1, 0, min(rl, n))
    return e


def fades(x, fin, fout):
    x = np.array(x, dtype=float)
    a, b = min(secs(fin), len(x)), min(secs(fout), len(x))
    sh = (slice(None),) + ((None,) if x.ndim == 2 else ())
    if a:
        x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[sh]
    if b:
        x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[sh]
    return x


def smooth_random(n, r, rate_hz, depth_db):
    """Slow random gain wobble (in dB) — keeps static beds alive."""
    k = max(int(n / SR * rate_hz) + 3, 4)
    pts = r.uniform(-1, 1, k)
    g = np.interp(np.linspace(0, k - 1, n), np.arange(k), pts)
    g = np.convolve(g, np.ones(SR // 4) / (SR // 4), mode="same") if n > SR else g
    return 10 ** (depth_db * g / 20)


# ---------------------------------------------------------------- space
def stereo(x, width=0.0, r=None, pan=0.0):
    """Mono -> stereo. pan -1..1 (constant power); width>0 adds a decorrelated side (mono-safe)."""
    th = (pan + 1) * np.pi / 4
    L, R = np.cos(th) * x, np.sin(th) * x
    if width and r is not None:
        # decorrelate via random-phase all-pass (constant magnitude)
        n = len(x)
        nfft = 1 << int(np.ceil(np.log2(n + 1)))
        X = np.fft.rfft(x, nfft)
        side = np.fft.irfft(X * np.exp(1j * r.uniform(0, 2 * np.pi, X.shape)), nfft)[:n]
        L, R = L + width * side * 0.707, R - width * side * 0.707
    return np.stack([L, R], 1)


def reverb_ir(rt60, r, length=None, damp_hz=6000, predelay=0.008, er=None):
    """Synthetic stereo IR: decorrelated exponentially decaying noise, HF damped, optional early reflections."""
    length = length or min(rt60 * 1.3, 6.0)
    n = secs(length)
    t = np.arange(n) / SR
    decay = np.exp(-6.9078 * t / rt60)
    ir = np.stack([r.standard_normal(n), r.standard_normal(n)], 1) * decay[:, None]
    ir = lp(ir, damp_hz, 1)
    pd = secs(predelay)
    ir = np.vstack([np.zeros((pd, 2)), ir])
    if er:
        for dly, g, side in er:
            k = secs(dly)
            if k < len(ir):
                ir[k, 0] += g * (1 if side >= 0 else 0.6)
                ir[k, 1] += g * (1 if side <= 0 else 0.6)
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def convolve(x, ir, wet=0.3, dry=1.0):
    """x mono or stereo; returns stereo dry*x + wet*(x * ir), same length as x + tail."""
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    n = len(x) + len(ir) - 1
    nfft = 1 << int(np.ceil(np.log2(n)))
    Y = np.fft.rfft(x, nfft, axis=0) * np.fft.rfft(ir, nfft, axis=0)
    y = np.fft.irfft(Y, nfft, axis=0)[:n]
    out = wet * y
    out[:len(x)] += dry * x
    return out


# ---------------------------------------------------------------- loudness (ITU-R BS.1770-4)
def _k_weight(x):
    """Exact magnitude of the BS.1770-4 K-weighting biquads (48 kHz coefficients), applied zero-phase."""
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]

    def resp(f):
        z = np.exp(-2j * np.pi * f / SR)
        h = lambda b, a: (b[0] + b[1] * z + b[2] * z ** 2) / (a[0] + a[1] * z + a[2] * z ** 2)
        return np.abs(h(b1, a1) * h(b2, a2))
    return fft_filter(x, resp)


def loudness_blocks(x, block=0.4, overlap=0.75):
    if x.ndim == 1:
        x = x[:, None]
    y = _k_weight(x)
    hop = secs(block * (1 - overlap))
    w = secs(block)
    p = np.sum(y ** 2, axis=1)
    c = np.concatenate([[0], np.cumsum(p)])
    starts = np.arange(0, max(len(p) - w, 0) + 1, hop)
    ms = (c[starts + w] - c[starts]) / w
    return -0.691 + 10 * np.log10(ms + 1e-20), starts


def lufs(x):
    """Integrated loudness (gated) of a stereo (n,2) or mono (n,) signal."""
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    L, _ = loudness_blocks(x)
    L = L[L > -70]
    if not len(L):
        return -np.inf
    rel = 10 * np.log10(np.mean(10 ** (L / 10))) - 10
    L = L[L > rel]
    return 10 * np.log10(np.mean(10 ** (L / 10)))


def max_momentary(x):
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    L, _ = loudness_blocks(x)
    return float(np.max(L)) if len(L) else -np.inf


def true_peak_db(x, over=4):
    """True peak (dBTP) by 4x FFT oversampling."""
    if x.ndim == 1:
        x = x[:, None]
    n = x.shape[0]
    X = np.fft.rfft(x, axis=0)
    Y = np.zeros((n * over // 2 + 1, x.shape[1]), dtype=complex)
    Y[:X.shape[0]] = X
    y = np.fft.irfft(Y, n * over, axis=0) * over
    return 20 * np.log10(np.max(np.abs(y)) + 1e-20)


def db(x):
    return 20 * np.log10(x + 1e-20)


def undb(d):
    return 10 ** (d / 20)

"""Caption helpers shared by the style test and build_video: decode caption clips, decide the
bottom gradient from the composited frame's luminance, overlay strips."""
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STRIP_Y, STRIP_H = 777, 303
BOX = (230, 830, 1690, 1000)          # where caption glyphs sit (frame coords)
GRAD_MEAN, GRAD_P90 = 0.16, 0.42      # bright-background thresholds (relative luminance)


def rel_luminance(rgb8: np.ndarray) -> np.ndarray:
    c = rgb8.astype(np.float32) / 255
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def needs_gradient(frames8: list[np.ndarray]) -> tuple[bool, float, float]:
    """Sample the caption box of the composited (captionless) frames."""
    x0, y0, x1, y1 = BOX
    L = np.concatenate([rel_luminance(f[y0:y1, x0:x1]).ravel() for f in frames8])
    m, p90 = float(L.mean()), float(np.percentile(L, 90))
    return (m > GRAD_MEAN or p90 > GRAD_P90), m, p90


def contrast_ratio(fg_hex: str, bg_rgb8) -> float:
    fg = np.array([int(fg_hex[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)[None, None]
    lf = float(rel_luminance(fg)[0, 0])
    lb = float(rel_luminance(np.array(bg_rgb8, np.uint8)[None, None])[0, 0])
    hi, lo = max(lf, lb), min(lf, lb)
    return (hi + 0.05) / (lo + 0.05)


def clip_path(cap: dict, size=48, base=ROOT / "captions") -> Path:
    return base / "clips" / f"{cap['id']:03d}_{cap['hash']}_{size}.mov"


def decode_clip(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, STRIP_H, 1920, 4)


def load_captions(path=ROOT / "captions" / "captions.json") -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))

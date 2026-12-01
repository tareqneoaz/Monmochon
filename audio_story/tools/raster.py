"""Python side of the rasterizer: cached SVG -> PNG (alpha) via Chromium, returns float32 alpha/rgba."""
import hashlib, json, os, subprocess
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "assets" / "_raster"
ENV = dict(os.environ, NODE_PATH="/opt/node-tools/node_modules")


def _key(svg: Path, height: int) -> Path:
    h = hashlib.sha1(svg.read_bytes() + str(height).encode()).hexdigest()[:12]
    return CACHE / f"{svg.stem}_{height}_{h}.png"


def ensure(items):
    """items: list of (svg_path, height). Rasterizes the missing ones in a single browser run."""
    jobs = []
    for svg, height in items:
        out = _key(Path(svg), height)
        if not out.exists():
            jobs.append({"svg": str(svg), "png": str(out), "height": height})
    if jobs:
        CACHE.mkdir(parents=True, exist_ok=True)
        jf = CACHE / f"_jobs_{os.getpid()}.json"
        jf.write_text(json.dumps(jobs))
        subprocess.run(["node", str(ROOT / "tools" / "raster.cjs"), str(jf)], check=True, env=ENV,
                       capture_output=True)
        jf.unlink(missing_ok=True)


def load(svg, height: int) -> np.ndarray:
    """RGBA float32 in [0,1]."""
    out = _key(Path(svg), height)
    if not out.exists():
        ensure([(svg, height)])
    img = cv2.imread(str(out), cv2.IMREAD_UNCHANGED)
    rgba = cv2.cvtColor(img, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255.0
    return rgba

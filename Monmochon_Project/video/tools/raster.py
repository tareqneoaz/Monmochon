"""Python side of the Chromium rasterizer."""
import json, os, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def rasterize(jobs):
    """jobs: list of dict(svg=path or svg_text=str, out=path, width=int, height=int)"""
    if not jobs:
        return
    fd, p = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as f:
        json.dump(jobs, f)
    try:
        subprocess.run(["node", os.path.join(HERE, "rasterize.js"), p], check=True, capture_output=True)
    finally:
        os.unlink(p)

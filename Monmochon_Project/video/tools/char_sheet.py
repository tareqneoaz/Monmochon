"""Character sheet: every character x key poses on a light ground (checks outline & proportions)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figures import figure_shapes, CHARS
from raster import rasterize

def sheet(names, poses, out, cell=2.2, scale=40, fill="#070A10", bg="#B9C2CC", label=True):
    W = len(poses) * cell * 4.2
    Hh = len(names) * 9.0
    parts = []
    for r, n in enumerate(names):
        for c, p in enumerate(poses):
            try:
                body = "".join(figure_shapes(n, p))
            except Exception as e:
                continue
            x = c * cell * 4.2 + cell * 1.6
            y = (r + 1) * 9.0 - 0.5
            parts.append(f'<g transform="translate({x},{y}) scale(1,-1)">{body}</g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W*scale:.0f}" height="{Hh*scale:.0f}">'
           f'<rect width="{W}" height="{Hh}" fill="{bg}"/><g fill="{fill}">{"".join(parts)}</g></svg>')
    rasterize([dict(svg_text=svg, out=out, width=int(W*scale), height=int(Hh*scale))])

if __name__ == "__main__":
    names = sys.argv[1].split(",")
    poses = sys.argv[2].split(",")
    sheet(names, poses, sys.argv[3], scale=float(sys.argv[4]) if len(sys.argv) > 4 else 40)

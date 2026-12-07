"""Silhouette test: every character solid black, ~120 px tall, in 3 poses, labelled underneath."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figures import figure_shapes, CHARS
from raster import rasterize
names = ["shafiqul", "jahangir", "sajjad", "nusrat", "nusrat_bride", "habib", "mother", "groom"]
poses = ["standing_profile", "standing_back", "walking_profile"]
PX = 120 / 7.8          # tallest (Jahangir) = 120 px; everyone shares one scale so heights compare honestly
cw, rh = 95, 175
W, H = cw * len(names) * len(poses) // 1 + 40, rh + 40
parts = []
x = 30
for n in names:
    for p in poses:
        body = "".join(figure_shapes(n, p))
        parts.append(f'<g transform="translate({x + 35},{rh - 25}) scale({PX},{-PX})">{body}</g>')
        x += cw
    parts.append(f'<text x="{x - cw*1.5 + 30}" y="{rh + 8}" font-family="monospace" font-size="15" fill="#333" text-anchor="middle">{n}</text>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{x+20}" height="{H}" viewBox="0 0 {x+20} {H}">'
       f'<rect width="100%" height="100%" fill="#FFFFFF"/><line x1="0" y1="{rh-25}" x2="{x+20}" y2="{rh-25}" stroke="#ccc"/>'
       f'<g fill="#000">{"".join(parts)}</g></svg>')
rasterize([dict(svg_text=svg, out=sys.argv[1], width=int(x + 20), height=H)])

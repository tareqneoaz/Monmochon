"""Tiny SVG helpers shared by the asset builders (no dependencies beyond the stdlib)."""
import math
from pathlib import Path


def smooth(points, closed=True, tension=0.5) -> str:
    """Catmull-Rom spline through points -> SVG cubic Bezier path data."""
    pts = list(points)
    n = len(pts)
    if n < 3:
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if closed else "")
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        k = tension / 3 * 2
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 2, p1[1] + (p2[1] - p0[1]) * k / 2)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 2, p2[1] - (p3[1] - p1[1]) * k / 2)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + (" Z" if closed else "")


def poly(points) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"


def capsule(p1, r1, p2, r2, steps=14) -> str:
    """Tapered limb: two circles joined by tangents."""
    (x1, y1), (x2, y2) = p1, p2
    a = math.atan2(y2 - y1, x2 - x1)
    pts = []
    for i in range(steps + 1):  # half circle around p2
        t = a - math.pi / 2 + math.pi * i / steps
        pts.append((x2 + r2 * math.cos(t), y2 + r2 * math.sin(t)))
    for i in range(steps + 1):  # half circle around p1
        t = a + math.pi / 2 + math.pi * i / steps
        pts.append((x1 + r1 * math.cos(t), y1 + r1 * math.sin(t)))
    return poly(pts)


def ellipse(cx, cy, rx, ry, rot=0.0) -> str:
    return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate({rot:.1f} {cx:.1f} {cy:.1f})"/>')


def rotate(p, origin, deg):
    a = math.radians(deg)
    x, y = p[0] - origin[0], p[1] - origin[1]
    return (origin[0] + x * math.cos(a) - y * math.sin(a), origin[1] + x * math.sin(a) + y * math.cos(a))


def write_svg(path: Path, w: float, h: float, body: str, fill="#07090D", extra_defs="") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" '
        f'width="{w:.0f}" height="{h:.0f}">{extra_defs}<g fill="{fill}">{body}</g></svg>\n',
        encoding="utf-8")


def path_el(d: str, **attrs) -> str:
    a = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<path d="{d}"{a}/>'

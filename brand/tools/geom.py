"""Droplet geometry + boolean ops -> clean single compound SVG paths."""
import math
import pathops

K = 0.5522847498


def _rot(pts, ang, cx, cy):
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def droplet(cx, cy, r, L, ang=0.0, a=0.39, tip_soft=0.0):
    """Droplet: circle (cx,cy,r) with a cusp tip L above the centre, rotated
    `ang` degrees (positive leans the tip right). `a` sets side fullness;
    `tip_soft` (0..1) pulls the tip handles in for a slightly softer point."""
    T = (0, -L)
    t2 = (tip_soft * r * 0.35, -L + tip_soft * L * 0.12)
    t2l = (-t2[0], t2[1])
    segs = [
        ("M", [T]),
        ("C", [t2, (r, -a * L), (r, 0)]),
        ("C", [(r, K * r), (K * r, r), (0, r)]),
        ("C", [(-K * r, r), (-r, K * r), (-r, 0)]),
        ("C", [(-r, -a * L), t2l, T]),
    ]
    p = pathops.Path()
    for verb, pts in segs:
        pts = _rot(pts, ang, cx, cy)
        if verb == "M":
            p.moveTo(*pts[0])
        else:
            p.cubicTo(*pts[0], *pts[1], *pts[2])
    p.close()
    return p


def union(*ps):
    out = ps[0]
    for q in ps[1:]:
        out = pathops.op(out, q, pathops.PathOp.UNION)
    return out


def diff(a, b):
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE)


def bbox(p):
    return p.bounds  # (xmin, ymin, xmax, ymax)


def translate(p, dx, dy):
    q = pathops.Path()
    for verb, pts in p.segments:
        pts = [(x + dx, y + dy) for x, y in pts]
        if verb == "moveTo":
            q.moveTo(*pts[0])
        elif verb == "lineTo":
            q.lineTo(*pts[0])
        elif verb == "curveTo":
            q.cubicTo(*pts[0], *pts[1], *pts[2])
        elif verb == "qCurveTo":
            q.quadTo(*pts[0], *pts[1])
        elif verb == "closePath":
            q.close()
    return q


def to_d(p, nd=2):
    def f(v):
        s = f"{round(v, nd):.{nd}f}".rstrip("0").rstrip(".")
        return "0" if s in ("-0", "") else s
    out = []
    for verb, pts in p.segments:
        xy = " ".join(f"{f(x)} {f(y)}" for x, y in pts)
        out.append({"moveTo": "M", "lineTo": "L", "curveTo": "C", "qCurveTo": "Q", "closePath": "Z"}[verb] + xy)
    return "".join(out)


def center_in(p, box=64, cy_bias=0.0):
    x0, y0, x1, y1 = bbox(p)
    return translate(p, (box - (x0 + x1)) / 2, (box - (y0 + y1)) / 2 + cy_bias)

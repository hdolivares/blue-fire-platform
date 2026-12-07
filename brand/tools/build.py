"""BlueFire logo builder: final mark geometry, outlined wordmarks, lockups."""
import pathops
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.basePen import decomposeQuadraticSegment
from geom import droplet, diff, union, to_d, bbox, center_in
from bshape import V, from_d

FONT = "C:/Projects/blue-fire-platform/frontend/src/fonts/archivo-latin-wdth-normal.woff2"
CYAN, AQUA, BLUE, DEEP = "#56d9ff", "#19a8e6", "#1467d2", "#0b3f9e"
EMBER, AMBER = "#ff7847", "#ffb35c"
VOID, INK, ICE, PAPER = "#04070e", "#0b1b36", "#eaf5ff", "#f4f9ff"


# ------------------------------------------------------------------ helpers
def xform(p, s=1.0, dx=0.0, dy=0.0):
    q = pathops.Path()
    pen = q.getPen()
    tp = TransformPen(pen, (s, 0, 0, s, dx, dy))
    p.draw(tp)
    return q


def cubicize(p):
    """Return a copy with every quadratic converted to cubic (clean d output)."""
    q = pathops.Path()
    cur = start = None
    for verb, pts in p.segments:
        if verb == "moveTo":
            q.moveTo(*pts[0]); cur = start = pts[0]
        elif verb == "lineTo":
            q.lineTo(*pts[0]); cur = pts[0]
        elif verb == "curveTo":
            q.cubicTo(*pts[0], *pts[1], *pts[2]); cur = pts[2]
        elif verb == "qCurveTo":
            for c, e in decomposeQuadraticSegment(pts):
                c1 = (cur[0] + 2 / 3 * (c[0] - cur[0]), cur[1] + 2 / 3 * (c[1] - cur[1]))
                c2 = (e[0] + 2 / 3 * (c[0] - e[0]), e[1] + 2 / 3 * (c[1] - e[1]))
                q.cubicTo(*c1, *c2, *e); cur = e
        elif verb in ("closePath", "endPath"):
            q.close(); cur = start
    return q


# ------------------------------------------------------------------ marks
# B — Blue Flame: flame silhouette with a droplet core (recommended)
B_OUTER = from_d(V["b1"])
B_CORE = droplet(32, 46, 8.1, 15.2)
MARK_B = center_in(diff(B_OUTER, B_CORE))

# A — Ember Core: refined droplet carrying the same flame drawing, scaled
A_DROP = droplet(32, 40.5, 19.5, 37)
fx0, fy0, fx1, fy1 = bbox(B_OUTER)
fs = 0.47
A_FLAME = xform(B_OUTER, fs, 32 - (fx0 + fx1) / 2 * fs + 0.4, 52.5 - fy1 * fs)
_a_all = center_in(union(A_DROP, A_FLAME))
_dx = bbox(_a_all)[0] - bbox(union(A_DROP, A_FLAME))[0]
_dy = bbox(_a_all)[1] - bbox(union(A_DROP, A_FLAME))[1]
MARK_A_KNOCK = xform(diff(A_DROP, A_FLAME), 1, _dx, _dy)
MARK_A_FLAME = xform(A_FLAME, 1, _dx, _dy)

# C — Three Streams: the droplet metered into water / cool air / hot water
C_DROP = xform(A_DROP, 1, _dx, _dy)


def _band(y_top, y_bot, amp=1.6):
    """Band between two gently waving 'air-stream' edges."""
    p = pathops.Path()
    p.moveTo(0, y_top + amp)
    p.cubicTo(16, y_top - amp, 48, y_top + amp * 2, 64, y_top - amp)
    p.lineTo(64, y_bot - amp)
    p.cubicTo(48, y_bot + amp * 2, 16, y_bot - amp, 0, y_bot + amp)
    p.close()
    return pathops.op(p, C_DROP, pathops.PathOp.INTERSECTION)


C_BANDS = [_band(-10, 25.6), _band(28.4, 40.6), _band(43.4, 80)]

# ------------------------------------------------------------------ wordmark
_font_cache = {}


def outline(runs, tracking=0.075, cap_target=None):
    """runs: [(text, wdth, wght)]. Returns (list of run paths, width, cap) in
    font units scaled so the cap height == cap_target (if given)."""
    x, out, cap = 0.0, [], None
    for text, wdth, wght in runs:
        key = (wdth, wght)
        if key not in _font_cache:
            _font_cache[key] = instantiateVariableFont(TTFont(FONT), {"wdth": wdth, "wght": wght})
        f = _font_cache[key]
        upm, cap = f["head"].unitsPerEm, f["OS/2"].sCapHeight
        gs, cmap = f.getGlyphSet(), f.getBestCmap()
        rp = pathops.Path()
        for ch in text:
            if ch == " ":
                x += gs[cmap[32]].width + tracking * upm
                continue
            g = gs[cmap[ord(ch)]]
            gp = pathops.Path()
            g.draw(TransformPen(gp.getPen(), (1, 0, 0, -1, x, 0)))
            rp = union(rp, gp) if len(list(rp.segments)) else gp
            x += g.width + tracking * upm
        out.append(rp)
    x -= tracking * 1000
    s = (cap_target / cap) if cap_target else 1.0
    paths = [cubicize(xform(pathops.simplify(r) if hasattr(pathops, "simplify") else r, s)) for r in out]
    return paths, x * s, cap * s


WORDMARKS = {
    "solid": [("BLUE", 116, 720), ("FIRE", 116, 720)],
    "split": [("BLUE", 116, 380), ("FIRE", 116, 760)],
}

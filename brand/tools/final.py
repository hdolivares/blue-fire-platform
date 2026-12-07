"""BlueFire final logo system (Blue Flame). Builds every master as an SVG string.

Geometry lives on the 64-unit mark grid. X = 40% of the flame's visible height
(= the wordmark cap height in the horizontal lockup) is the system's unit for
clear space and spacing.
"""
import build as b
import typeset as T
from geom import bbox, to_d

MX0, MY0, MX1, MY1 = bbox(b.MARK_B)
MH = MY1 - MY0                      # visible flame height on the 64 grid
MW = MX1 - MX0
X = 0.40 * MH                       # clear-space / spacing unit
D_MARK = to_d(b.MARK_B)

RAMP_DARK = (b.CYAN, b.AQUA, b.BLUE)
RAMP_LIGHT = (b.AQUA, b.BLUE, b.DEEP)
WHITE, BLACK = "#ffffff", "#000000"

# colourway -> (mark fill spec, wordmark colour)
WAYS = {
    "color-on-dark": (RAMP_DARK, b.ICE),
    "color-on-light": (RAMP_LIGHT, b.INK),
    "mono-ink": (b.INK, b.INK),
    "mono-blue": (b.BLUE, b.BLUE),
    "mono-white": (WHITE, WHITE),
    "mono-black": (BLACK, BLACK),
}
WAY_GROUND = {"color-on-dark": b.VOID, "color-on-light": b.PAPER, "mono-ink": "#ffffff",
              "mono-blue": "#ffffff", "mono-white": b.INK, "mono-black": "#ffffff"}

WORD = dict(name="archivo", tracking=0.075, wdth=116, wght=720)
TAG = dict(name="serif-italic")
TAGLINE = "Pure water, out of thin air."


def grad(gid, ramp):
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .55, 1), ramp))
    return (f'<linearGradient id="{gid}" x1="34" y1="4.5" x2="30" y2="59.5" '
            f'gradientUnits="userSpaceOnUse">{stops}</linearGradient>')


def mark_markup(way, gid="bf"):
    fill, _ = WAYS[way]
    if isinstance(fill, tuple):
        return f'<defs>{grad(gid, fill)}</defs><path fill="url(#{gid})" d="{D_MARK}"/>'
    return f'<path fill="{fill}" d="{D_MARK}"/>'


_wm = {}


def wordmark_path(cap):
    if cap not in _wm:
        size = cap / T.cap_ratio("archivo")
        p, w = T.text("BLUEFIRE", WORD["name"], size, WORD["tracking"], wdth=WORD["wdth"], wght=WORD["wght"])
        x0, y0, x1, y1 = p.bounds
        _wm[cap] = (T.d(p), x0, x1, y0, y1)
    return _wm[cap]


def tagline_path(size):
    p, w = T.text(TAGLINE, TAG["name"], size)
    return (T.d(p),) + tuple(p.bounds)


def svg(inner, vb, title, h_px=None):
    vx, vy, vw, vh = vb
    attrs = ""
    if h_px:
        attrs = f' width="{vw / vh * h_px:.1f}" height="{h_px}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.2f} {vy:.2f} {vw:.2f} {vh:.2f}"{attrs} '
            f'role="img" aria-label="{title}"><title>{title}</title>{inner}</svg>\n')


# ---------------------------------------------------------------- lockups
def mark(way):
    return mark_markup(way), (MX0, MY0, MW, MH)


def horizontal(way):
    cap = X
    dw, x0, x1, y0, y1 = wordmark_path(cap)
    gap = 0.75 * X                           # 0.30 of flame height
    wx = MX1 + gap - x0
    base = (MY0 + MY1) / 2 + cap / 2
    _, wc = WAYS[way]
    inner = mark_markup(way) + f'<path fill="{wc}" transform="translate({wx:.2f} {base:.2f})" d="{dw}"/>'
    return inner, (MX0, MY0, wx + x1 - MX0, MH)


def stacked(way):
    cap = 0.75 * X                           # 0.30 of flame height
    dw, x0, x1, y0, y1 = wordmark_path(cap)
    gap = 0.65 * X
    base = MY1 + gap + cap
    ww = x1 - x0
    wx = (MX0 + MX1) / 2 - ww / 2 - x0
    _, wc = WAYS[way]
    inner = mark_markup(way) + f'<path fill="{wc}" transform="translate({wx:.2f} {base:.2f})" d="{dw}"/>'
    left = min(MX0, wx + x0)
    return inner, (left, MY0, max(MX1, wx + x1) - left, base - MY0)


def wordmark(way):
    cap = X
    dw, x0, x1, y0, y1 = wordmark_path(cap)
    _, wc = WAYS[way]
    return f'<path fill="{wc}" d="{dw}"/>', (x0, -cap, x1 - x0, cap)


def tagline_lockup(way):
    """Horizontal lockup with the tagline set under the wordmark, both left-aligned."""
    cap = 0.34 * MH
    dw, x0, x1, y0, y1 = wordmark_path(cap)
    ww = x1 - x0
    # tagline sized to the wordmark's measure
    probe = tagline_path(10)
    tsize = 10 * ww / (probe[3] - probe[1])
    td, tx0, ty0, tx1, ty1 = tagline_path(tsize)
    gap = 0.75 * X
    wx = MX1 + gap - x0
    tag_gap = 0.20 * MH
    block_top_to_tag_base = cap + tag_gap + (-ty0)        # cap top -> tagline baseline uses ascender
    # centre (word cap top .. tagline descender) on the flame
    block_h = cap + tag_gap + (ty1 - ty0)
    top = (MY0 + MY1) / 2 - block_h / 2
    base = top + cap
    tbase = base + tag_gap + (-ty0)
    _, wc = WAYS[way]
    tc = wc
    inner = (mark_markup(way) +
             f'<path fill="{wc}" transform="translate({wx:.2f} {base:.2f})" d="{dw}"/>'
             f'<path fill="{tc}" transform="translate({wx + x0 - tx0:.2f} {tbase:.2f})" d="{td}"/>')
    return inner, (MX0, MY0, wx + x1 - MX0, MH)


LOCKUPS = {"mark": mark, "horizontal": horizontal, "stacked": stacked,
           "wordmark": wordmark, "horizontal-tagline": tagline_lockup}


def build_all():
    out = {}
    for lk, fn in LOCKUPS.items():
        for way in WAYS:
            if lk == "wordmark" and way.startswith("color"):
                continue                     # the wordmark alone is always flat
            inner, vb = fn(way)
            out[(lk, way)] = (inner, vb)
    for way in ("color-on-dark", "color-on-light"):    # flat wordmark colours
        pass
    return out


if __name__ == "__main__":
    import resvg_py
    allx = build_all()
    print(len(allx), "masters; X =", round(X, 3), "MH =", round(MH, 3), "MW =", round(MW, 3))
    # contact sheet
    rows, y, parts = [], 0, []
    for lk in LOCKUPS:
        x = 0
        hh = 150 if lk != "stacked" else 230
        for way in WAYS:
            if (lk, way) not in allx:
                continue
            inner, (vx, vy, vw, vh) = allx[(lk, way)]
            tw = 330
            parts.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{hh}" fill="{WAY_GROUND[way]}"/>')
            s = min((tw - 40) / vw, (hh - 40) / vh)
            parts.append(f'<svg x="{x + (tw - vw * s) / 2:.1f}" y="{y + (hh - vh * s) / 2:.1f}" width="{vw * s:.1f}" height="{vh * s:.1f}" viewBox="{vx} {vy} {vw} {vh}">{inner.replace("id=\"bf\"", f"id=\"g{lk}{way}\"").replace("url(#bf)", f"url(#g{lk}{way})")}</svg>')
            x += tw + 4
        y += hh + 4
    W = 6 * 334
    sheet = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}"><rect width="{W}" height="{y}" fill="#888"/>{"".join(parts)}</svg>'
    open("final_sheet.png", "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=sheet)))
    print("sheet ok")

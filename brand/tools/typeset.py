"""HarfBuzz-shaped, overlap-free outlined text for logo + template artwork."""
import io
import pathops
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.basePen import BasePen
from geom import to_d

FE = "C:/Projects/blue-fire-platform/frontend"
FONTS = {
    "archivo": f"{FE}/src/fonts/archivo-latin-wdth-normal.woff2",
    "serif": f"{FE}/src/fonts/instrument-serif-latin-400-normal.woff2",
    "serif-italic": f"{FE}/src/fonts/instrument-serif-latin-400-italic.woff2",
    "mono": f"{FE}/node_modules/geist/dist/fonts/geist-mono/GeistMono-Variable.woff2",
}
_blob, _upm, _cap = {}, {}, {}


class CubicPen(BasePen):
    """Forward outlines as cubics only (BasePen resolves implied TrueType on-curve points)."""
    def __init__(self, out):
        super().__init__(None)
        self.out = out

    def _moveTo(self, p): self.out.moveTo(p)
    def _lineTo(self, p): self.out.lineTo(p)
    def _curveToOne(self, a, b, c): self.out.curveTo(a, b, c)
    def _closePath(self): self.out.closePath()
    def _endPath(self): self.out.endPath()


def _face(name):
    if name not in _blob:
        f = TTFont(FONTS[name])
        f.flavor = None
        buf = io.BytesIO()
        f.save(buf)
        _blob[name] = buf.getvalue()
        _upm[name] = f["head"].unitsPerEm
        _cap[name] = getattr(f["OS/2"], "sCapHeight", 0) or 0.7 * _upm[name]
    return hb.Face(_blob[name])


def cap_ratio(name):
    _face(name)
    return _cap[name] / _upm[name]


def text(s, name, size, tracking=0.0, kern=True, **axes):
    """Return (pathops.Path, advance_width) for `s` at font-size `size` (px),
    baseline at y=0, x starting at 0. `tracking` in em. axes e.g. wdth=116, wght=720."""
    face = _face(name)
    font = hb.Font(face)
    if axes:
        font.set_variations({k: float(v) for k, v in axes.items()})
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": kern, "liga": False})
    upm = _upm[name]
    k = size / upm
    out = pathops.Path()
    x = 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gp = pathops.Path()
        pen = TransformPen(gp.getPen(), (k, 0, 0, -k, x + pos.x_offset * k, -pos.y_offset * k))
        font.draw_glyph_with_pen(info.codepoint, CubicPen(pen))
        if len(list(gp.segments)):
            gp = pathops.op(gp, pathops.Path(), pathops.PathOp.UNION)  # remove overlaps
            out = pathops.op(out, gp, pathops.PathOp.UNION) if len(list(out.segments)) else gp
        x += pos.x_advance * k + tracking * size
    if s:
        x -= tracking * size
    return out, x


def d(path, nd=2):
    from build import cubicize
    return to_d(cubicize(path), nd)

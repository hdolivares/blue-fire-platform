"""Vector PDF from the SVG subset our generators emit (path/rect/g, transforms,
userSpace linear + radial gradients). Keeps gradients, which MuPDF drops."""
import re
import xml.etree.ElementTree as ET
from reportlab.pdfgen import canvas as rl
from reportlab.lib.colors import HexColor, Color

NS = "{http://www.w3.org/2000/svg}"
NUM = r"-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?"


def _mat(t):
    m = [1, 0, 0, 1, 0, 0]
    for fn, args in re.findall(r"(\w+)\s*\(([^)]*)\)", t or ""):
        a = [float(v) for v in re.findall(NUM, args)]
        if fn == "translate":
            n = [1, 0, 0, 1, a[0], a[1] if len(a) > 1 else 0]
        elif fn == "scale":
            n = [a[0], 0, 0, a[1] if len(a) > 1 else a[0], 0, 0]
        elif fn == "matrix":
            n = a
        else:
            raise ValueError(fn)
        m = _mul(m, n)
    return m


def _mul(m, n):
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return [a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D, a * E + c * F + e, b * E + d * F + f]


def _path(cv, d):
    p = cv.beginPath()
    toks = re.findall(r"[MLCZHVQmlczhvq]|" + NUM, d)
    i, cmd, cur, start = 0, None, (0, 0), (0, 0)
    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]; i += 1
            if cmd in "Zz":
                p.close(); cur = start
                continue
        vals = lambda n: [float(v) for v in toks[i:i + n]]
        if cmd == "M":
            x, y = vals(2); i += 2; p.moveTo(x, y); cur = start = (x, y); cmd = "L"
        elif cmd == "L":
            x, y = vals(2); i += 2; p.lineTo(x, y); cur = (x, y)
        elif cmd == "H":
            x, = vals(1); i += 1; p.lineTo(x, cur[1]); cur = (x, cur[1])
        elif cmd == "V":
            y, = vals(1); i += 1; p.lineTo(cur[0], y); cur = (cur[0], y)
        elif cmd == "C":
            a = vals(6); i += 6; p.curveTo(*a); cur = (a[4], a[5])
        elif cmd == "Q":
            cx, cy, x, y = vals(4); i += 4
            p.curveTo(cur[0] + 2 / 3 * (cx - cur[0]), cur[1] + 2 / 3 * (cy - cur[1]),
                      x + 2 / 3 * (cx - x), y + 2 / 3 * (cy - y), x, y); cur = (x, y)
        else:
            raise ValueError(f"unsupported path command {cmd}")
    return p


def _rect(cv, x, y, w, h, rx=0):
    p = cv.beginPath()
    if rx:
        p.roundRect(x, y, w, h, rx)
    else:
        p.rect(x, y, w, h)
    return p


def _color(v, op=1.0):
    c = HexColor(v)
    return Color(c.red, c.green, c.blue, alpha=op)


def convert(svg_text, out_path, page_w_pt=None):
    root = ET.fromstring(svg_text)
    vx, vy, vw, vh = [float(v) for v in root.get("viewBox").split()]
    W = page_w_pt or float(root.get("width", vw))
    s = W / vw
    H = vh * s
    cv = rl.Canvas(out_path, pagesize=(W, H))
    t = root.find(f"{NS}title")
    cv.setTitle(t.text if t is not None else "BlueFire")
    cv.setAuthor("BlueFire")
    grads = {}
    for g in root.iter():
        tag = g.tag.replace(NS, "")
        if tag in ("linearGradient", "radialGradient"):
            stops = [(float(st.get("offset")), st.get("stop-color"), float(st.get("stop-opacity", 1)))
                     for st in g.findall(f"{NS}stop")]
            grads[g.get("id")] = (tag, {k: float(g.get(k)) for k in ("x1", "y1", "x2", "y2", "cx", "cy", "r") if g.get(k)}, stops)
    cv.transform(s, 0, 0, -s, -vx * s, H + vy * s)

    def fill(el, mk_path):
        f = el.get("fill", "#000")
        op = float(el.get("fill-opacity", el.get("opacity", 1)))
        if f == "none":
            return
        cv.saveState()
        if f.startswith("url("):
            kind, a, stops = grads[f[5:-1]]
            cv.clipPath(mk_path(), stroke=0, fill=0, fillMode=0)
            cols = [_color(c, o * op) for _, c, o in stops]
            pos = [o for o, _, _ in stops]
            if kind == "linearGradient":
                cv.linearGradient(a["x1"], a["y1"], a["x2"], a["y2"], cols, pos, extend=True)
            else:
                cv.radialGradient(a["cx"], a["cy"], a["r"], cols, pos, extend=True)
        else:
            cv.setFillColor(_color(f, op))
            cv.drawPath(mk_path(), stroke=0, fill=1, fillMode=0 if el.get("fill-rule") != "evenodd" else 1)
        cv.restoreState()

    def walk(el):
        tag = el.tag.replace(NS, "")
        if tag in ("defs", "title", "style", "linearGradient", "radialGradient"):
            return
        tr = el.get("transform")
        if tr:
            cv.saveState(); cv.transform(*_mat(tr))
        if tag == "path":
            fill(el, lambda: _path(cv, el.get("d")))
        elif tag == "rect":
            g = lambda k, d=0: float(el.get(k, d))
            fill(el, lambda: _rect(cv, g("x"), g("y"), g("width"), g("height"), g("rx")))
        elif tag == "circle":
            g = lambda k, d=0: float(el.get(k, d))
            fill(el, lambda: (lambda p: (p.circle(g("cx"), g("cy"), g("r")), p)[1])(cv.beginPath()))
        elif tag in ("g", "svg"):
            for ch in el:
                walk(ch)
        elif tag == "text":
            raise ValueError("outline text before PDF export")
        if tr:
            cv.restoreState()

    for ch in root:
        walk(ch)
    cv.showPage()
    cv.save()

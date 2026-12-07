import sys
import pathops


def from_d(d):
    """Tiny absolute-command parser (M, C, A as circle quarter only not needed)."""
    import re
    toks = re.findall(r"[MCZ]|-?\d*\.?\d+", d)
    p, i, cmd = pathops.Path(), 0, None
    nums = lambda n: [float(t) for t in toks[i:i + n]]
    while i < len(toks):
        t = toks[i]
        if t in "MCZ":
            cmd = t; i += 1
            if t == "Z":
                p.close()
            continue
        if cmd == "M":
            p.moveTo(*nums(2)); i += 2; cmd = "C"
        elif cmd == "C":
            p.cubicTo(*nums(6)); i += 6
    return p


K = 0.5522847498
def body(cx, cy, r):  # right point -> bottom -> left point, as absolute C commands
    return (f"C{cx+r} {cy+K*r} {cx+K*r} {cy+r} {cx} {cy+r}"
            f"C{cx-K*r} {cy+r} {cx-r} {cy+K*r} {cx-r} {cy}")


V = {
    # tip, right side ctrls, body, left side up to tongue tip, tongue tip -> notch, notch -> tip
    "b1": "M35.5 4C38 11.5 50 24 50 41" + body(32, 41, 18) +
          "C14 33.5 16.3 26.8 20.3 20.6C20.9 24.4 23 27.2 26.6 28.6C26 19.8 29.2 11.6 35.5 4Z",
    "b2": "M34 3.5C36.5 10 50 23.5 50 41" + body(32, 41, 18) +
          "C14 32 17.5 24.8 23 19C22.6 23.4 24 26.4 26.8 28.3C26 19.5 28.8 11.2 34 3.5Z",
    "b3": "M33 3.5C35 9 50 22 50 41" + body(32, 41, 18) +
          "C14 30.5 18.5 22.5 25 17C23.8 21 24.2 24.8 26.4 27.4C26.5 18.8 28.5 10.5 33 3.5Z",
}

"""Export the BlueFire brand kit: logos, icons, colour and type."""
import io
import json
import os
import shutil
import struct

import svg2pdf
import resvg_py
from PIL import Image, ImageCms
from fontTools.ttLib import TTFont

import build as b
import final as F

KIT = "C:/Projects/blue-fire-platform/brand/bluefire-brand-kit"
FE = "C:/Projects/blue-fire-platform/frontend"


def mk(*p):
    path = os.path.join(KIT, *p)
    os.makedirs(path, exist_ok=True)
    return path


def png(svg_text, path, width=None, height=None):
    data = resvg_py.svg_to_bytes(svg_string=svg_text, width=width, height=height)
    open(path, "wb").write(bytes(data))


def pdf(svg_text, path, page_w_pt=None):
    svg2pdf.convert(svg_text, path, page_w_pt)


# ------------------------------------------------------------------ logo
def export_logos():
    svg_dir, png_dir, pdf_dir = mk("logo", "svg"), mk("logo", "png"), mk("logo", "pdf")
    sizes = {"mark": ("h", (256, 512, 1024)), "stacked": ("h", (400, 800, 1600))}
    n = 0
    for (lk, way), (inner, vb) in F.build_all().items():
        name = f"bluefire-{lk}-{way}"
        title = "BlueFire" if lk != "horizontal-tagline" else "BlueFire. Pure water, out of thin air."
        gid = f"bf-{lk}-{way}"
        inner = inner.replace('id="bf"', f'id="{gid}"').replace("url(#bf)", f"url(#{gid})")
        vx, vy, vw, vh = vb
        # normalise to a 0,0 origin and a sensible intrinsic size
        body = f'<g transform="translate({-vx:.2f} {-vy:.2f})">{inner}</g>'
        s = F.svg(body, (0, 0, vw, vh), title, h_px=128 if lk != "stacked" else 200)
        open(os.path.join(svg_dir, name + ".svg"), "w", encoding="utf-8").write(s)
        pdf(s, os.path.join(pdf_dir, name + ".pdf"))
        axis, vals = sizes.get(lk, ("w", (800, 1600, 3200)))
        for v in vals:
            if axis == "h":
                png(s, os.path.join(png_dir, f"{name}-{v}h.png"), height=v)
            else:
                png(s, os.path.join(png_dir, f"{name}-{v}w.png"), width=v)
        n += 1
    return n


# ------------------------------------------------------------------ icons
ICON_RAMP = (b.AQUA, b.BLUE, b.BLUE)       # mid ramp: holds on light and dark browser chrome


def icon_square(ground=True, scale=0.62, radius=0.0, size=512, ramp=F.RAMP_DARK, gid="ic"):
    """Square icon: optional Void tile with a soft ink glow, mark centred at `scale` of the side."""
    side = 64.0
    h = side * scale
    k = h / F.MH
    w = F.MW * k
    tx = (side - w) / 2 - F.MX0 * k
    ty = (side - h) / 2 - F.MY0 * k + side * 0.005
    tile = ""
    if ground:
        r = side * radius
        tile = (f'<defs><radialGradient id="{gid}g" cx="32" cy="34" r="34" gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="{b.INK}"/><stop offset="1" stop-color="{b.VOID}"/></radialGradient></defs>'
                f'<rect width="64" height="64" rx="{r:.2f}" fill="url(#{gid}g)"/>')
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .55, 1), ramp))
    mark = (f'<defs><linearGradient id="{gid}m" x1="34" y1="4.5" x2="30" y2="59.5" gradientUnits="userSpaceOnUse">{stops}</linearGradient></defs>'
            f'<path fill="url(#{gid}m)" transform="translate({tx:.3f} {ty:.3f}) scale({k:.5f})" d="{F.D_MARK}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="{size}" height="{size}">'
            f'<title>BlueFire</title>{tile}{mark}</svg>\n')


FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<title>BlueFire</title>
<style>
  .s0{{stop-color:{aqua}}} .s1{{stop-color:{blue}}} .s2{{stop-color:{deep}}}
  @media (prefers-color-scheme: dark) {{ .s0{{stop-color:{cyan}}} .s1{{stop-color:{aqua}}} .s2{{stop-color:{blue}}} }}
</style>
<defs><linearGradient id="g" x1="34" y1="4.5" x2="30" y2="59.5" gradientUnits="userSpaceOnUse">
<stop offset="0" class="s0"/><stop offset=".55" class="s1"/><stop offset="1" class="s2"/></linearGradient></defs>
<path fill="url(#g)" transform="translate({tx:.3f} {ty:.3f}) scale({k:.5f})" d="{d}"/>
</svg>
"""


def export_icons():
    d = mk("icons")
    # favicon.svg: tight square, adapts to the browser's light/dark chrome
    k = 60 / F.MH
    tx = (64 - F.MW * k) / 2 - F.MX0 * k
    ty = 2 - F.MY0 * k
    open(os.path.join(d, "favicon.svg"), "w", encoding="utf-8").write(FAVICON_SVG.format(
        aqua=b.AQUA, blue=b.BLUE, deep=b.DEEP, cyan=b.CYAN, tx=tx, ty=ty, k=k, d=F.D_MARK))
    # favicon.ico: render each size natively, transparent
    imgs = []
    for s in (16, 32, 48):
        sv = icon_square(ground=False, scale=0.94, size=s, ramp=ICON_RAMP, gid=f"f{s}")
        imgs.append(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=sv)))).convert("RGBA"))
    imgs[-1].save(os.path.join(d, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)], append_images=imgs[:-1])
    for s in (16, 32, 48):
        png(icon_square(ground=False, scale=0.94, size=s, ramp=ICON_RAMP, gid="f"), os.path.join(d, f"favicon-{s}.png"))
    # tiles
    full = icon_square(scale=0.62, size=512, gid="t")
    open(os.path.join(d, "app-icon-square.svg"), "w", encoding="utf-8").write(full)
    png(full, os.path.join(d, "apple-touch-icon.png"), width=180)
    png(full, os.path.join(d, "icon-192.png"), width=192)
    png(full, os.path.join(d, "icon-512.png"), width=512)
    rounded = icon_square(scale=0.62, radius=0.225, size=512, gid="r")
    open(os.path.join(d, "app-icon-rounded.svg"), "w", encoding="utf-8").write(rounded)
    png(rounded, os.path.join(d, "app-icon-rounded-1024.png"), width=1024)
    maskable = icon_square(scale=0.56, size=512, gid="m")
    png(maskable, os.path.join(d, "icon-maskable-512.png"), width=512)
    avatar = icon_square(scale=0.54, size=800, gid="a")   # survives circular crops
    open(os.path.join(d, "social-avatar.svg"), "w", encoding="utf-8").write(avatar)
    png(avatar, os.path.join(d, "social-avatar-800.png"), width=800)
    manifest = {"name": "BlueFire", "short_name": "BlueFire", "theme_color": b.VOID, "background_color": b.VOID,
                "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"},
                          {"src": "/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
    json.dump(manifest, open(os.path.join(d, "site.webmanifest"), "w"), indent=2)


# ------------------------------------------------------------------ colour
PALETTE = [
    # key, name, hex, role, pantone (nearest, to be proofed)
    ("void", "Void", b.VOID, "Primary dark ground", "Black 6 C"),
    ("ink", "Ink", b.INK, "Panels on dark; text on light", "289 C"),
    ("ice", "Ice", b.ICE, "Text and wordmark on dark", "656 C"),
    ("paper", "Paper", b.PAPER, "Light ground", None),
    ("cyan", "Cyan", b.CYAN, "Highlight, top of the flame (dark grounds only)", "2985 C"),
    ("aqua", "Aqua", b.AQUA, "Mid flame; links and data on dark", "299 C"),
    ("blue", "Blue", b.BLUE, "Brand blue; one-colour logo; accent on light", "285 C"),
    ("deep-blue", "Deep Blue", b.DEEP, "Base of the flame on light grounds", "2728 C"),
    ("ember", "Ember", b.EMBER, "Heat accent, used sparingly", "1575 C"),
    ("amber", "Amber", b.AMBER, "Warm highlight paired with Ember", "1365 C"),
]
CMYK_PROFILES = {
    "fogra39": "C:/Windows/System32/spool/drivers/color/CoatedFOGRA39.icc",
    "gracol": "C:/Windows/System32/spool/drivers/color/CoatedGRACoL2006.icc",
}


def to_cmyk(hexv, prof):
    srgb = ImageCms.createProfile("sRGB")
    xf = ImageCms.buildTransform(srgb, ImageCms.getOpenProfile(prof), "RGB", "CMYK",
                                 renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)
    rgb = tuple(int(hexv[i:i + 2], 16) for i in (1, 3, 5))
    px = ImageCms.applyTransform(Image.new("RGB", (1, 1), rgb), xf).getpixel((0, 0))
    return [round(v / 255 * 100) for v in px]


def rel_lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, bb):
    la, lb = sorted((rel_lum(a), rel_lum(bb)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def write_ase(path, swatches):
    def blk_color(name, rgb):
        nm = (name + "\0").encode("utf-16-be")
        body = struct.pack(">H", len(nm) // 2) + nm + b"RGB " + struct.pack(">fff", *rgb) + struct.pack(">H", 2)
        return struct.pack(">HI", 0x0001, len(body)) + body
    blocks = b"".join(blk_color(n, [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for n, h in swatches)
    open(path, "wb").write(b"ASEF" + struct.pack(">HHI", 1, 0, len(swatches)) + blocks)


def export_color():
    d = mk("color")
    rows = []
    for key, name, hx, role, pms in PALETTE:
        rgb = [int(hx[i:i + 2], 16) for i in (1, 3, 5)]
        rows.append(dict(key=key, name=name, hex=hx.upper(), rgb=rgb, role=role,
                         cmyk_fogra39=to_cmyk(hx, CMYK_PROFILES["fogra39"]),
                         cmyk_gracol=to_cmyk(hx, CMYK_PROFILES["gracol"]),
                         pantone_nearest=pms,
                         contrast_on_void=round(contrast(hx, b.VOID), 2),
                         contrast_on_paper=round(contrast(hx, b.PAPER), 2)))
    tokens = {"bluefire": {"color": {r["key"]: {"$type": "color", "$value": r["hex"].lower(),
                                                "$description": r["role"]} for r in rows},
                           "gradient": {
                               "flame-on-dark": {"$type": "gradient", "$value": [
                                   {"color": b.CYAN, "position": 0}, {"color": b.AQUA, "position": .55}, {"color": b.BLUE, "position": 1}]},
                               "flame-on-light": {"$type": "gradient", "$value": [
                                   {"color": b.AQUA, "position": 0}, {"color": b.BLUE, "position": .55}, {"color": b.DEEP, "position": 1}]},
                               "heat": {"$type": "gradient", "$value": [
                                   {"color": b.AMBER, "position": 0}, {"color": b.EMBER, "position": 1}]}},
                           "font": {
                               "display": {"$type": "fontFamily", "$value": ["Archivo", "Arial Narrow", "sans-serif"]},
                               "serif": {"$type": "fontFamily", "$value": ["Instrument Serif", "Georgia", "serif"]},
                               "mono": {"$type": "fontFamily", "$value": ["Geist Mono", "Consolas", "monospace"]}}}}
    json.dump(tokens, open(os.path.join(d, "bluefire-tokens.json"), "w"), indent=2)
    json.dump(rows, open(os.path.join(d, "bluefire-palette.json"), "w"), indent=2)
    css = [":root {"]
    css += [f"  --bf-{r['key']}: {r['hex'].lower()};" for r in rows]
    css += [f"  --bf-flame-dark: linear-gradient(180deg, {b.CYAN} 0%, {b.AQUA} 55%, {b.BLUE} 100%);",
            f"  --bf-flame-light: linear-gradient(180deg, {b.AQUA} 0%, {b.BLUE} 55%, {b.DEEP} 100%);",
            f"  --bf-heat: linear-gradient(180deg, {b.AMBER} 0%, {b.EMBER} 100%);",
            '  --bf-font-display: "Archivo", "Arial Narrow", sans-serif;',
            '  --bf-font-serif: "Instrument Serif", Georgia, serif;',
            '  --bf-font-mono: "Geist Mono", Consolas, monospace;', "}"]
    open(os.path.join(d, "bluefire-colors.css"), "w").write("\n".join(css) + "\n")
    write_ase(os.path.join(d, "bluefire-palette.ase"), [(f"BlueFire {r['name']}", r["hex"]) for r in rows])
    # palette swatch sheet
    sw, parts = 220, []
    for i, r in enumerate(rows):
        x = (i % 5) * sw
        y = (i // 5) * 260
        txt = b.INK if rel_lum(r["hex"]) > 0.25 else b.ICE
        parts.append(f'<rect x="{x}" y="{y}" width="{sw}" height="260" fill="{r["hex"]}"/>')
    sheet = f'<svg xmlns="http://www.w3.org/2000/svg" width="{5 * sw}" height="520">{"".join(parts)}</svg>'
    png(sheet, os.path.join(d, "bluefire-palette-swatches.png"))
    return rows


# ------------------------------------------------------------------ type
OFL_HEADERS = {
    "Archivo": "Copyright 2020 The Archivo Project Authors (https://github.com/Omnibus-Type/Archivo)",
    "Instrument Serif": "Copyright 2022 The Instrument Serif Project Authors (https://github.com/Instrument/instrument-serif)",
}


def export_type():
    d = mk("type")
    jobs = [("archivo-latin-wdth-normal.woff2", "Archivo[wdth,wght]-latin"),
            ("instrument-serif-latin-400-normal.woff2", "InstrumentSerif-Regular-latin"),
            ("instrument-serif-latin-400-italic.woff2", "InstrumentSerif-Italic-latin")]
    for src, dst in jobs:
        f = TTFont(f"{FE}/src/fonts/{src}")
        f.flavor = None
        f.save(os.path.join(d, dst + ".ttf"))
        shutil.copy(f"{FE}/src/fonts/{src}", os.path.join(d, dst + ".woff2"))
    gm = f"{FE}/node_modules/geist/dist/fonts/geist-mono"
    for fn in ("GeistMono-Variable.ttf", "GeistMono-Variable.woff2", "GeistMono-Regular.ttf", "GeistMono-Medium.ttf"):
        shutil.copy(os.path.join(gm, fn), os.path.join(d, fn))
    geist_lic = open(f"{FE}/node_modules/geist/LICENSE.txt", encoding="utf-8").read()
    shutil.copy(f"{FE}/node_modules/geist/LICENSE.txt", os.path.join(d, "OFL-GeistMono.txt"))
    # the OFL body is identical across families; only the copyright line differs
    marker = "This Font Software is licensed under the SIL Open Font License"
    body = geist_lic[geist_lic.index(marker):]
    for fam, hdr in OFL_HEADERS.items():
        open(os.path.join(d, f"OFL-{fam.replace(' ', '')}.txt"), "w", encoding="utf-8").write(hdr + "\n\n" + body)


if __name__ == "__main__":
    import sys
    what = sys.argv[1:] or ["logos", "icons", "color", "type"]
    if "logos" in what:
        print("logos:", export_logos())
    if "icons" in what:
        export_icons(); print("icons ok")
    if "color" in what:
        for r in export_color():
            print(r["name"], r["hex"], r["cmyk_fogra39"], r["cmyk_gracol"], r["contrast_on_void"], r["contrast_on_paper"])
    if "type" in what:
        export_type(); print("type ok")

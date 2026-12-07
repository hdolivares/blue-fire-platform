"""BlueFire brand guidelines: one self-contained HTML document (16:9 pages) + PDF.

    python manual.py          -> ../bluefire-brand-guidelines.html and .pdf
"""
import base64
import io
import json
import os
import subprocess
import sys

from PIL import Image

import build as b
import final as F
import kit

HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.dirname(HERE)
KIT = os.path.join(BRAND, "bluefire-brand-kit")
PICS = os.path.join(os.path.dirname(BRAND), "pictures")
FE = os.path.join(os.path.dirname(BRAND), "frontend")
OUT_HTML = os.path.join(BRAND, "bluefire-brand-guidelines.html")
OUT_PDF = os.path.join(BRAND, "bluefire-brand-guidelines.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
VERSION = "1.0 · December 2026"

VOID, INK, ICE, PAPER = b.VOID, b.INK, b.ICE, b.PAPER
CYAN, AQUA, BLUE, DEEP, EMBER, AMBER = b.CYAN, b.AQUA, b.BLUE, b.DEEP, b.EMBER, b.AMBER


# ------------------------------------------------------------------ data URIs
def _b64(data, mime):
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def svg_file(rel):
    return _b64(open(os.path.join(KIT, rel), "rb").read(), "image/svg+xml")


def logo(lockup, way):
    return svg_file(f"logo/svg/bluefire-{lockup}-{way}.svg")


def png(rel):
    return _b64(open(os.path.join(KIT, rel), "rb").read(), "image/png")


def photo(name, width=1400, q=80):
    im = Image.open(os.path.join(PICS, name)).convert("RGB")
    im.thumbnail((width, width))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
    return _b64(buf.getvalue(), "image/jpeg")


def font(rel):
    return _b64(open(os.path.join(FE, rel), "rb").read(), "font/woff2")


PALETTE = {r["key"]: r for r in json.load(open(os.path.join(KIT, "color", "bluefire-palette.json")))}

# ------------------------------------------------------------------ styles
CSS = """
@font-face{font-family:"Archivo";src:url(%(archivo)s) format("woff2");font-weight:100 900;font-stretch:62% 125%;font-display:block}
@font-face{font-family:"Instrument Serif";src:url(%(serif)s) format("woff2");font-weight:400;font-style:normal;font-display:block}
@font-face{font-family:"Instrument Serif";src:url(%(serifi)s) format("woff2");font-weight:400;font-style:italic;font-display:block}
@font-face{font-family:"Geist Mono";src:url(%(mono)s) format("woff2");font-weight:100 900;font-display:block}

:root{
  --void:#04070e;--deep:#071023;--ink:#0b1b36;--ice:#eaf5ff;--paper:#f4f9ff;--mist:rgba(199,224,248,.74);--dim:rgba(158,195,232,.62);
  --line:rgba(140,190,255,.14);--line-strong:rgba(150,198,255,.3);--cyan:#56d9ff;--aqua:#19a8e6;--blue:#1467d2;--deepblue:#0b3f9e;
  --ember:#ff7847;--amber:#ffb35c;--ink-2:rgba(11,27,54,.74);--ink-3:rgba(11,27,54,.62);--rule:rgba(11,27,54,.12);
  --f-display:"Archivo","Arial Narrow",sans-serif;--f-serif:"Instrument Serif",Georgia,serif;--f-mono:"Geist Mono",Consolas,monospace;
  --z:1;
}
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box}
html{background:#0d1320;-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;padding:24px 16px 48px;display:flex;flex-direction:column;align-items:center;gap:24px;font-family:var(--f-display);font-weight:430}
.page{zoom:var(--z);width:1280px;height:720px;position:relative;overflow:hidden;flex:none;box-shadow:0 12px 40px rgba(0,0,0,.45);
  break-after:page;page-break-after:always;font-size:15px;line-height:1.6}
.page:last-child{break-after:auto;page-break-after:auto}
@media print{html{background:none}body{padding:0;gap:0;display:block}.page{zoom:1;box-shadow:none}}
.dark{background:var(--void);color:var(--ice)}
.paper{background:var(--paper);color:var(--ink)}
.white{background:#fff;color:var(--ink)}
.in{position:absolute;inset:64px 72px 72px}
h1,h2,h3,p,figure,ul,ol,dl,dd{margin:0}
.display{font-family:var(--f-display);font-stretch:116%;font-weight:740;text-transform:uppercase;line-height:.94;letter-spacing:-.015em;text-wrap:balance}
.serif{font-family:var(--f-serif);font-style:italic;font-weight:400;font-stretch:100%;text-transform:none;letter-spacing:-.01em}
.dark .serif.acc{color:var(--cyan)} .paper .serif.acc,.white .serif.acc{color:var(--blue)}
.mono{font-family:var(--f-mono);font-size:11px;letter-spacing:.16em;text-transform:uppercase;line-height:1.5}
.dark .mono.dim{color:var(--dim)} .paper .mono.dim,.white .mono.dim{color:var(--ink-3)}
.kicker{display:flex;align-items:center;gap:12px;font-family:var(--f-mono);font-size:11px;letter-spacing:.2em;text-transform:uppercase}
.kicker::before{content:"";width:36px;height:1px;background:currentColor;opacity:.45}
.dark .kicker{color:var(--dim)} .dark .kicker b{color:var(--cyan);font-weight:400}
.paper .kicker,.white .kicker{color:var(--ink-3)} .paper .kicker b,.white .kicker b{color:var(--blue);font-weight:400}
.h{font-size:52px;margin-top:18px}
.lede{font-size:17px;line-height:1.6;max-width:34em}
.dark .lede{color:var(--mist)} .paper .lede,.white .lede{color:var(--ink-2)}
.small{font-size:13px;line-height:1.55}
.dark .small{color:var(--mist)} .paper .small,.white .small{color:var(--ink-2)}
.foot{position:absolute;left:72px;right:72px;bottom:26px;display:flex;justify-content:space-between;font-family:var(--f-mono);font-size:9.5px;letter-spacing:.18em;text-transform:uppercase}
.dark .foot{color:var(--dim)} .paper .foot,.white .foot{color:var(--ink-3)}
.foot b{font-weight:400}
.dark .foot b{color:var(--ice)} .paper .foot b,.white .foot b{color:var(--ink)}
.rule{height:1px;border:0;margin:0}
.dark .rule{background:var(--line)} .paper .rule,.white .rule{background:var(--rule)}
.grid{display:grid;gap:20px}
.card{border-radius:8px;padding:20px;position:relative}
.dark .card{border:1px solid var(--line)} .paper .card{border:1px solid var(--rule);background:#fff} .white .card{border:1px solid var(--rule)}
.tile{border-radius:8px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden}
.cap{position:absolute;left:16px;bottom:12px;font-family:var(--f-mono);font-size:10px;letter-spacing:.16em;text-transform:uppercase}
ul.list{padding:0;list-style:none;display:flex;flex-direction:column;gap:10px}
ul.list li{padding-left:18px;position:relative}
ul.list li::before{content:"";position:absolute;left:0;top:.72em;width:8px;height:1px;background:currentColor;opacity:.5}
.num{font-variant-numeric:tabular-nums}
.watermark{position:absolute;pointer-events:none}
"""


def page(theme, body, section="", n=0, total=0, foot=True):
    f = ""
    if foot:
        f = (f'<div class="foot"><span><b>BlueFire</b> &nbsp;Brand guidelines</span>'
             f'<span>{section}</span><span class="num"><b>{n:02d}</b> / {total:02d}</span></div>')
    return f'<section class="page {theme}">{body}{f}</section>'


def head(kicker_key, kicker_rest, title_caps, title_serif=None, size=52):
    s = f'<span class="serif acc"> {title_serif}</span>' if title_serif else ""
    return (f'<p class="kicker"><b>{kicker_key}</b> {kicker_rest}</p>'
            f'<h2 class="display h" style="font-size:{size}px">{title_caps}{s}</h2>')


def watermark(x, y, h, op=.11):
    return (f'<img class="watermark" src="{logo("mark", "color-on-dark")}" alt="" '
            f'style="left:{x}px;top:{y}px;height:{h}px;opacity:{op}">')


# ------------------------------------------------------------------ pages
SECTIONS = []          # (title, section label) in order; filled by builders


def p_cover():
    return page("dark", f"""
{watermark(640, -60, 900, .16)}
<div style="position:absolute;inset:0;background:radial-gradient(900px 600px at 85% 75%, rgba(11,27,54,.9), transparent 70%)"></div>
<div class="in">
  <img src="{logo('horizontal', 'color-on-dark')}" alt="BlueFire" style="height:44px">
  <div style="position:absolute;left:0;bottom:84px">
    <p class="kicker"><b>Identity</b> Brand guidelines</p>
    <h1 class="display" style="font-size:118px;margin-top:22px">Brand<br><span class="serif acc" style="font-size:132px">guidelines.</span></h1>
  </div>
  <p class="mono dim" style="position:absolute;left:0;bottom:0">Version {VERSION}</p>
  <p class="mono dim" style="position:absolute;right:0;bottom:0">bluefire.ink</p>
</div>""", foot=False)


def p_contents(entries):
    rows = []
    for i, (num, sec, items) in enumerate(entries):
        its = "".join(f'<li><span>{t}</span><span class="num">{p:02d}</span></li>' for t, p in items)
        rows.append(f'<div class="toc-sec"><p class="mono" style="color:var(--blue)">{num}</p>'
                    f'<h3 class="display" style="font-size:22px;margin:6px 0 12px">{sec}</h3><ul class="toc">{its}</ul></div>')
    return page("paper", f"""
<style>.toc{{list-style:none;padding:0;display:flex;flex-direction:column;gap:6px;font-size:14px}}
.toc li{{display:flex;justify-content:space-between;border-bottom:1px solid var(--rule);padding-bottom:6px;color:var(--ink-2)}}
.toc li span:last-child{{font-family:var(--f-mono);font-size:12px}}</style>
<div class="in">
  {head("Contents", "In this document", "What's", "inside.")}
  <div class="grid" style="grid-template-columns:repeat(5,1fr);gap:30px 32px;margin-top:40px">{"".join(rows)}</div>
</div>""", "Contents", 2, TOTAL)


def p_about(n):
    streams = [("01", "Drinking water", "Bottle-grade still and sparkling water, condensed from humid air and mineralised on site.", CYAN),
               ("02", "Hot water · 60 °C", "Condenser heat becomes service hot water for laundry, kitchens and showers.", EMBER),
               ("03", "Cool, dry air", "Pre-chilled, dehumidified air feeds the building's air handlers.", AQUA)]
    cols = "".join(f'''<div class="card" style="padding:22px 22px 24px">
        <div style="height:3px;width:40px;background:{c};border-radius:2px"></div>
        <p class="mono dim" style="margin-top:16px">{k}</p>
        <h3 class="display" style="font-size:24px;margin:6px 0 10px">{t}</h3><p class="small">{d}</p></div>''' for k, t, d, c in streams)
    aud = [("Hotels", "Host the unit and buy its outputs. No capital line, no maintenance risk."),
           ("Investors", "Fund a unit and hold an ERC-721 position in that specific machine."),
           ("Operators", "Run the water business on a hosted machine, with revenue rails built in.")]
    auds = "".join(f'<div><p class="mono" style="color:var(--cyan)">{t}</p><p class="small" style="margin-top:6px">{d}</p></div>' for t, d in aud)
    return page("dark", f"""
{watermark(1010, 300, 520, .07)}
<div class="in">
  {head("01 · Brand", "Who we are", "One power input,", "three billable streams.", 50)}
  <p class="lede" style="margin-top:22px">BlueFire places atmospheric water generators in hotels. Each unit pulls drinking water out of humid air and
  recovers its own heat as hot water and cool, dry air. Every machine is funded as its own on-chain project, so revenue flows
  from water sold to yield claimed in the open.</p>
  <div class="grid" style="grid-template-columns:repeat(3,1fr);margin-top:30px">{cols}</div>
  <hr class="rule" style="margin:26px 0 18px">
  <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:36px">{auds}</div>
</div>""", "Brand", n, TOTAL)


def p_mark(n):
    return page("dark", f"""
<div style="position:absolute;left:0;top:0;bottom:0;width:560px;background:radial-gradient(420px 420px at 50% 52%, #0b1b36, #04070e 75%)"></div>
<img src="{logo('mark', 'color-on-dark')}" alt="The BlueFire mark" style="position:absolute;left:170px;top:150px;height:400px">
<div class="in" style="left:640px">
  {head("02 · Logo", "The mark", "Cold and heat,", "one silhouette.", 48)}
  <p class="lede" style="margin-top:22px">A blue flame drawn in a single stroke, with a drop of water at its core. Blue is the
  water and the cold of the condenser; the flame is the heat the machine recovers. The mark spells the name before you read it.</p>
  <ul class="list small" style="margin-top:26px">
    <li>The flame leans slightly right and throws one lick to the left, the way a real flame moves.</li>
    <li>The droplet is cut out, never filled. The ground shows through it on every surface.</li>
    <li>It is one closed shape, so it survives one-colour print, engraving and a 16 px browser tab.</li>
  </ul>
</div>""", "Logo", n, TOTAL)


def p_construction(n):
    # grid + mark + measurements, drawn from the master geometry
    d = F.D_MARK
    split = d.index("Z") + 1
    outer, core = d[:split], d[split:]
    lines = "".join(f'<line x1="{i}" y1="0" x2="{i}" y2="64"/><line x1="0" y1="{i}" x2="64" y2="{i}"/>' for i in range(0, 65, 4))
    X = F.X
    svg = f"""<svg viewBox="-4 -4 72 72" style="width:520px;height:520px;display:block">
  <g stroke="rgba(11,27,54,.10)" stroke-width=".12">{lines}</g>
  <rect x="{F.MX0}" y="{F.MY0}" width="{F.MW}" height="{F.MH}" fill="none" stroke="#1467d2" stroke-width=".22" stroke-dasharray=".8 .6"/>
  <defs><linearGradient id="cg" x1="34" y1="4.5" x2="30" y2="59.5" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="{AQUA}"/><stop offset=".55" stop-color="{BLUE}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient></defs>
  <path d="{d}" fill="url(#cg)" fill-opacity=".92"/>
  <path d="{core}" fill="none" stroke="{EMBER}" stroke-width=".3"/>
  <g font-family="Geist Mono" font-size="1.9" fill="#1467d2" letter-spacing=".1">
    <text x="{F.MX0 + F.MW / 2}" y="{F.MY0 - 1.2}" text-anchor="middle">36 units</text>
    <text x="{F.MX1 + 1.2}" y="{F.MY0 + F.MH / 2}" dominant-baseline="middle">55</text>
  </g>
  <rect x="{F.MX1 + 3.5}" y="{F.MY1 - X}" width="1.2" height="{X}" fill="{EMBER}"/>
  <text x="{F.MX1 + 5.6}" y="{F.MY1 - X / 2}" dominant-baseline="middle" font-family="Geist Mono" font-size="1.9" fill="{EMBER}">X = 22</text>
</svg>"""
    specs = [("Grid", "64 × 64 units"), ("Flame", "36 × 55 units"), ("Core droplet", "16 units wide"),
             ("X (spacing unit)", "40% of flame height = 22 units"), ("Wordmark", "Archivo · width 116 · weight 720 · +75 tracking")]
    rows = "".join(f'<div style="display:flex;justify-content:space-between;gap:20px;padding:10px 0;border-bottom:1px solid var(--rule)">'
                   f'<span class="mono dim">{k}</span><span class="small" style="color:var(--ink);text-align:right">{v}</span></div>' for k, v in specs)
    return page("paper", f"""
<div style="position:absolute;left:72px;top:72px">{svg}</div>
<div class="in" style="left:680px">
  {head("02 · Logo", "Construction", "Drawn on", "a 64-unit grid.", 46)}
  <p class="lede" style="margin-top:20px">Every lockup, icon and spacing rule is measured in X, 40% of the flame's height.
  The core droplet (outlined in ember) is a true water drop, not a hole.</p>
  <div style="margin-top:22px">{rows}</div>
</div>""", "Logo", n, TOTAL)


def p_lockups(n):
    return page("paper", f"""
<div class="in">
  {head("02 · Logo", "Lockups", "Five lockups,", "one system.", 46)}
  <div class="grid" style="grid-template-columns:1.55fr 1fr;grid-template-rows:168px 168px;margin-top:26px">
    <div class="tile" style="background:#fff;border:1px solid var(--rule)"><img src="{logo('horizontal', 'color-on-light')}" style="height:66px" alt="">
      <span class="cap" style="color:var(--blue)">Horizontal · primary</span></div>
    <div class="tile" style="background:#fff;border:1px solid var(--rule);grid-row:span 2"><img src="{logo('stacked', 'color-on-light')}" style="height:180px" alt="">
      <span class="cap" style="color:var(--ink-3)">Stacked · square and tall spaces</span></div>
    <div class="grid" style="grid-template-columns:.7fr 1.3fr;gap:20px">
      <div class="tile" style="background:#fff;border:1px solid var(--rule)"><img src="{logo('mark', 'color-on-light')}" style="height:96px" alt="">
        <span class="cap" style="color:var(--ink-3)">Mark</span></div>
      <div class="tile" style="background:#fff;border:1px solid var(--rule)"><img src="{logo('wordmark', 'mono-ink')}" style="height:28px" alt="">
        <span class="cap" style="color:var(--ink-3)">Wordmark · wide, short spaces</span></div>
    </div>
  </div>
  <div class="tile" style="background:var(--void);height:104px;margin-top:20px;justify-content:flex-start;padding-left:36px">
    <img src="{logo('horizontal-tagline', 'color-on-dark')}" style="height:58px" alt="">
    <span class="cap" style="left:auto;right:18px;color:var(--dim)">With tagline · covers and campaigns, min 240 px wide</span></div>
</div>""", "Logo", n, TOTAL)


def p_colourways(n):
    ways = [("color-on-dark", VOID, "var(--dim)", "Full colour · dark grounds · default"),
            ("color-on-light", "#ffffff", "var(--ink-3)", "Full colour · light grounds"),
            ("mono-white", INK, "var(--dim)", "One colour · dark grounds, photography"),
            ("mono-ink", "#ffffff", "var(--ink-3)", "One colour · Ink"),
            ("mono-blue", "#ffffff", "var(--ink-3)", "One colour · Blue spot"),
            ("mono-black", "#ffffff", "var(--ink-3)", "One colour · black, engraving")]
    tiles = "".join(f'<div class="tile" style="background:{bg};height:150px;{"border:1px solid var(--rule)" if bg == "#ffffff" else ""}">'
                    f'<img src="{logo("horizontal", w)}" style="height:44px" alt=""><span class="cap" style="color:{c}">{lab}</span></div>'
                    for w, bg, c, lab in ways)
    return page("paper", f"""
<div class="in">
  {head("02 · Logo", "Colourways", "Six colourways,", "one per ground.", 46)}
  <p class="lede" style="margin-top:16px">On light grounds the flame drops its pale cyan tip, which fades to 1.6:1 on paper.
  Pick the file for the ground. Never recolour the logo.</p>
  <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:16px;margin-top:26px">{tiles}</div>
</div>""", "Logo", n, TOTAL)


def p_clearspace(n):
    inner, (vx, vy, vw, vh) = F.LOCKUPS["horizontal"]("color-on-light")
    inner = inner.replace('id="bf"', 'id="csg"').replace("url(#bf)", "url(#csg)")
    X = F.X
    pad = X * 1.5
    units = ""
    for (mx, my) in ((vx - X, vy + vh / 2 - X / 2), (vx + vw, vy + vh / 2 - X / 2), (vx + vw / 2 - X / 2, vy - X), (vx + vw / 2 - X / 2, vy + vh)):
        units += (f'<rect x="{mx:.2f}" y="{my:.2f}" width="{X:.2f}" height="{X:.2f}" fill="rgba(20,103,210,.12)" stroke="#1467d2" stroke-width=".35"/>'
                  f'<text x="{mx + X / 2:.2f}" y="{my + X / 2:.2f}" text-anchor="middle" dominant-baseline="central" font-family="Geist Mono" font-size="7" fill="#1467d2">X</text>')
    svg = (f'<svg viewBox="{vx - pad:.2f} {vy - pad:.2f} {vw + 2 * pad:.2f} {vh + 2 * pad:.2f}" style="width:100%;display:block">'
           f'<rect x="{vx - X:.2f}" y="{vy - X:.2f}" width="{vw + 2 * X:.2f}" height="{vh + 2 * X:.2f}" fill="rgba(20,103,210,.05)" stroke="#1467d2" stroke-width=".35" stroke-dasharray="1.6 1.2"/>'
           f'{units}{inner}</svg>')
    mins = [("mark", "color-on-light", "height:16px", "Mark", "16 px · 5 mm"),
            ("horizontal", "color-on-light", "width:96px", "Horizontal", "96 px · 25 mm wide"),
            ("stacked", "color-on-light", "height:56px", "Stacked", "56 px · 15 mm tall")]
    m = "".join(f'<div style="display:flex;flex-direction:column;gap:12px"><div style="height:60px;display:flex;align-items:flex-end">'
                f'<img src="{logo(lk, w)}" style="{st}" alt=""></div><p class="mono" style="color:var(--blue)">{t}</p><p class="small" style="margin-top:-8px">{d}</p></div>'
                for lk, w, st, t, d in mins)
    return page("paper", f"""
<div class="in">
  <div class="grid" style="grid-template-columns:1.25fr 1fr;gap:56px;height:100%">
    <div style="display:flex;flex-direction:column;justify-content:center"><div class="card" style="padding:28px">{svg}</div></div>
    <div style="display:flex;flex-direction:column;justify-content:center">
      {head("02 · Logo", "Clear space and size", "Give it", "room to breathe.", 46)}
      <p class="lede" style="margin-top:18px">Keep at least X clear on every side, measured from the artwork. X is 40% of the
      flame's height, the same as the wordmark's cap height. Below the minimum sizes, switch to the mark.</p>
      <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:20px;margin-top:34px;align-items:end">{m}</div>
    </div>
  </div>
</div>""", "Logo", n, TOTAL)


def p_misuse(n):
    hz = logo("horizontal", "color-on-light")
    items = [("Don't stretch it", f'<img src="{hz}" style="height:34px;width:250px" alt="">', "#fff"),
             ("Don't recolour it", f'<img src="{hz}" style="height:34px;filter:hue-rotate(150deg) saturate(1.4)" alt="">', "#fff"),
             ("Don't rotate it", f'<img src="{hz}" style="height:34px;transform:rotate(-12deg)" alt="">', "#fff"),
             ("Don't add effects", f'<img src="{hz}" style="height:34px;filter:drop-shadow(4px 5px 3px rgba(0,0,0,.5))" alt="">', "#fff"),
             ("Don't retype it", '<span style="font-family:Georgia,serif;font-size:34px;color:#0b1b36">Bluefire</span>', "#fff"),
             ("Don't use weak contrast", f'<img src="{hz}" style="height:34px" alt="">', BLUE),
             ("Don't fill the core", f'<span style="position:relative;display:inline-block"><img src="{logo("mark", "color-on-light")}" style="height:84px;display:block" alt="">'
              f'<span style="position:absolute;left:30%;top:48%;width:40%;height:44%;background:{EMBER};border-radius:50% 50% 50% 50%/60% 60% 40% 40%"></span></span>', "#fff"),
             ("Don't use busy photos", f'<img src="{logo("horizontal", "color-on-dark")}" style="height:30px;position:relative" alt="">', "photo")]
    ph = photo("cancun hotel zone.jpg", 600, 72)
    tiles = []
    for lab, art, bg in items:
        style = f"background:{bg}" if bg != "photo" else f"background:url({ph}) center/cover"
        tiles.append(f'<div class="tile" style="{style};height:178px;border:1px solid var(--rule)">{art}'
                     f'<span class="cap" style="color:#a31226;background:#fde3e6;padding:3px 8px;border-radius:99px;left:12px;bottom:10px">× {lab}</span></div>')
    return page("paper", f"""
<div class="in">
  {head("02 · Logo", "Misuse", "Never", "do these.", 46)}
  <div class="grid" style="grid-template-columns:repeat(4,1fr);gap:16px;margin-top:30px">{"".join(tiles)}</div>
</div>""", "Logo", n, TOTAL)


def p_icons(n):
    fav = svg_file("icons/favicon.svg")
    sizes = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px"><img src="{fav}" style="height:{s}px" alt="">'
                    f'<span class="mono dim">{s}</span></div>' for s in (16, 24, 32, 48))
    return page("dark", f"""
<div class="in">
  {head("02 · Logo", "Icons", "The flame,", "at every size.", 46)}
  <div class="grid" style="grid-template-columns:1.1fr 1fr 1fr;gap:22px;margin-top:34px;align-items:stretch">
    <div class="card" style="display:flex;flex-direction:column;justify-content:space-between">
      <img src="{svg_file('icons/app-icon-rounded.svg')}" style="width:200px;align-self:center;margin-top:8px" alt="">
      <div><p class="mono" style="color:var(--cyan)">App icon</p><p class="small" style="margin-top:6px">Colour mark at 62% of a Void tile with an Ink glow.
      Full-bleed square for iOS and Android; 22.5% corners for decks.</p></div>
    </div>
    <div class="card" style="display:flex;flex-direction:column;justify-content:space-between">
      <div style="display:flex;gap:26px;justify-content:center;align-items:flex-end;padding:28px 12px;border-radius:6px;background:#fff">{sizes.replace('mono dim', 'mono" style="color:#4a5d7a')}</div>
      <div><p class="mono" style="color:var(--cyan)">Favicon</p><p class="small" style="margin-top:6px">Tight-cropped mark. The SVG favicon switches to the
      dark-ground gradient in dark mode; the ICO carries 16, 32 and 48 px.</p></div>
    </div>
    <div class="card" style="display:flex;flex-direction:column;justify-content:space-between">
      <div style="display:flex;justify-content:center;padding-top:8px"><img src="{svg_file('icons/social-avatar.svg')}" style="width:200px;border-radius:50%" alt=""></div>
      <div><p class="mono" style="color:var(--cyan)">Social avatar</p><p class="small" style="margin-top:6px">Mark at 54% so it survives circular crops on
      LinkedIn, X and WhatsApp.</p></div>
    </div>
  </div>
</div>""", "Logo", n, TOTAL)


def swatch(key, h, text_dark, big=False):
    r = PALETTE[key]
    c = INK if text_dark else ICE
    sub = "rgba(11,27,54,.7)" if text_dark else "rgba(234,245,255,.72)"
    cmyk = " ".join(str(v) for v in r["cmyk_fogra39"])
    border = "border:1px solid var(--rule);" if key in ("paper", "ice") else ""
    return (f'<div style="background:{r["hex"]};{border}border-radius:8px;height:{h}px;padding:16px 18px;display:flex;flex-direction:column;justify-content:space-between;color:{c}">'
            f'<p class="display" style="font-size:{22 if big else 18}px">{r["name"]}</p>'
            f'<div class="mono" style="font-size:9.5px;letter-spacing:.12em;color:{sub};line-height:1.6">'
            f'{r["hex"]}<br>RGB {" ".join(map(str, r["rgb"]))}<br>CMYK {cmyk}<br>{("PMS " + r["pantone_nearest"]) if r["pantone_nearest"] else "Paper white"}</div></div>')


def p_palette(n):
    return page("paper", f"""
<div class="in">
  {head("03 · Colour", "Palette", "Night sky,", "ice and one ember.", 46)}
  <div class="grid" style="grid-template-columns:1.3fr 1fr 1fr 1fr;gap:14px;margin-top:28px">
    {swatch("void", 196, False, True)}{swatch("ink", 196, False, True)}{swatch("ice", 196, True, True)}{swatch("paper", 196, True, True)}
  </div>
  <div class="grid" style="grid-template-columns:repeat(6,1fr);gap:14px;margin-top:14px">
    {swatch("cyan", 172, True)}{swatch("aqua", 172, True)}{swatch("blue", 172, False)}{swatch("deep-blue", 172, False)}{swatch("ember", 172, True)}{swatch("amber", 172, True)}
  </div>
  <p class="mono dim" style="margin-top:14px;font-size:9.5px">CMYK: Coated FOGRA39, relative colorimetric. PMS values are nearest matches: proof against a printed Pantone guide.</p>
</div>""", "Colour", n, TOTAL)


def p_colour_use(n):
    bar = [(VOID, 56, "Void"), (INK, 16, "Ink"), (ICE, 12, "Ice"), (BLUE, 6, "Blue"), (AQUA, 4, "Aqua"), (CYAN, 4, "Cyan"), (EMBER, 2, "Ember")]
    segs = "".join(f'<div style="flex:{p};background:{c};position:relative"><span class="mono" style="position:absolute;left:10px;bottom:8px;font-size:9.5px;'
                   f'color:{INK if c in (ICE, CYAN, AQUA, EMBER) else ICE}">{lab if p >= 4 else ""}</span></div>' for c, p, lab in bar)
    ramps = [(f"linear-gradient(90deg,{CYAN},{AQUA} 55%,{BLUE})", "Flame on dark", "Cyan → Aqua → Blue"),
             (f"linear-gradient(90deg,{AQUA},{BLUE} 55%,{DEEP})", "Flame on light", "Aqua → Blue → Deep Blue"),
             (f"linear-gradient(90deg,{AMBER},{EMBER})", "Heat", "Amber → Ember")]
    rr = "".join(f'<div><div style="height:44px;border-radius:6px;background:{g}"></div><p class="mono" style="margin-top:10px;color:var(--cyan)">{t}</p>'
                 f'<p class="mono" style="margin-top:2px;font-size:10px;letter-spacing:.08em;color:var(--mist)">{d}</p></div>' for g, t, d in ramps)
    pairs = [(ICE, VOID, "Ice on Void"), (CYAN, VOID, "Cyan on Void"), (EMBER, VOID, "Ember on Void"),
             (INK, PAPER, "Ink on Paper"), (BLUE, PAPER, "Blue on Paper"), ("#c94a10", "#ffffff", "Ember AA (#C94A10) on White")]
    cr = "".join(f'<div style="display:flex;align-items:center;gap:12px"><span style="width:44px;height:30px;border-radius:5px;background:{bg};color:{fg};'
                 f'display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;border:1px solid var(--line)">Aa</span>'
                 f'<span class="small" style="flex:1">{lab}</span><span class="mono num" style="color:var(--ice)">{kit.contrast(fg, bg):.1f}:1</span></div>' for fg, bg, lab in pairs)
    return page("dark", f"""
<div class="in">
  {head("03 · Colour", "Colour in use", "Mostly dark,", "lit by blue.", 46)}
  <div style="display:flex;height:84px;border-radius:8px;overflow:hidden;margin-top:28px;border:1px solid var(--line)">{segs}</div>
  <p class="small" style="margin-top:10px">Approximate share of a typical layout. Ember is heat: one element per view, never a background.</p>
  <div class="grid" style="grid-template-columns:1.25fr 1fr;gap:48px;margin-top:30px">
    <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:18px;align-content:start">{rr}
      <p class="small" style="grid-column:1/-1">Gradients belong to the logo and thin rules. Never fill a background or a button with them.</p></div>
    <div style="display:flex;flex-direction:column;gap:10px">{cr}</div>
  </div>
</div>""", "Colour", n, TOTAL)


def p_typefaces(n):
    fams = [("Archivo", "Display and text", "var(--f-display)", "font-stretch:116%;font-weight:740;text-transform:uppercase", "AaBbCc 0123",
             "Expanded capitals (width 116, weight 740) carry the voice of the logo. Text runs at normal width, weight 430."),
            ("Instrument Serif", "Editorial italic", "var(--f-serif)", "font-style:italic", "Aa Bb Cc 0123",
             "Finishes a headline in sentence case, at the same size as the capitals before it."),
            ("Geist Mono", "Specs and labels", "var(--f-mono)", "font-weight:400", "AaBb 0123",
             "Uppercase and tracked for kickers, buttons, units and figures: 60 °C · L/day · ERC-721.")]
    cols = "".join(f'''<div class="card" style="display:flex;flex-direction:column;gap:14px;background:#fff">
      <p class="mono" style="color:var(--blue)">{role}</p>
      <p style="font-family:{ff};{st};font-size:64px;line-height:1;letter-spacing:{'-.01em' if 'Serif' in name else '0'}">{spec}</p>
      <h3 class="display" style="font-size:24px">{name}</h3>
      <p class="small">{d}</p>
      <p style="font-family:{ff};{st.replace('text-transform:uppercase', '')};font-size:17px;line-height:1.45;margin-top:auto;padding-top:14px;border-top:1px solid var(--rule);word-break:break-all">ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789 °C · ¿¡ áéíóú ñ</p></div>''' for name, role, ff, st, spec, d in fams)
    return page("paper", f"""
<div class="in">
  {head("04 · Typography", "Typefaces", "Three voices,", "one sentence.", 46)}
  <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:18px;margin-top:30px;height:420px">{cols}</div>
  <p class="mono dim" style="margin-top:16px;font-size:9.5px">All three are free under the SIL Open Font License. Files in the brand kit's type/ folder; full families on Google Fonts.</p>
</div>""", "Typography", n, TOTAL)


def p_type_use(n):
    scale = [("Display XL", "144 / 0.94", "Archivo 740 · wdth 116 · caps"), ("Display L", "86 / 0.94", "Archivo 740 · wdth 116 · caps"),
             ("Display M", "37 / 0.94", "Archivo 740 · wdth 116 · caps"), ("Lede", "19 / 1.65", "Archivo 430"),
             ("Body", "16 / 1.6", "Archivo 430"), ("Kicker", "11 / +200", "Geist Mono · caps"), ("Button", "11.5 / +180", "Geist Mono · caps")]
    rows = "".join(f'<div style="display:grid;grid-template-columns:1fr .8fr 1.6fr;gap:14px;padding:9px 0;border-bottom:1px solid var(--line)">'
                   f'<span class="small" style="color:var(--ice)">{a}</span><span class="mono num" style="color:var(--cyan)">{s}</span><span class="small">{d}</span></div>' for a, s, d in scale)
    return page("dark", f"""
<div class="in">
  <div class="grid" style="grid-template-columns:1.3fr 1fr;gap:48px;height:100%">
    <div style="display:flex;flex-direction:column;justify-content:center">
      <p class="kicker"><b>SEAS AWG</b> Atmospheric water generation</p>
      <h2 class="display" style="font-size:68px;margin-top:22px;white-space:nowrap">Pure water,<br><span class="serif acc" style="font-size:80px">out of thin air.</span></h2>
      <p class="lede" style="margin-top:24px;max-width:28em">Warm, humid air is pulled through the intake array: the same air your building already pays to move.</p>
      <p class="mono dim" style="margin-top:22px">Kicker → caps claim → serif finish → lede</p>
    </div>
    <div style="display:flex;flex-direction:column;justify-content:center">
      <p class="kicker"><b>04 · Typography</b> Type in use</p>
      <p class="small" style="margin:14px 0 16px">Pair a short claim in capitals with a serif finish. One display size per block; never set paragraphs in capitals or mono.</p>
      <div>{rows}</div>
    </div>
  </div>
</div>""", "Typography", n, TOTAL)


def p_voice(n):
    principles = [("Precise", "Every claim has a number and a unit. Say 60 °C, not \u201cvery hot\u201d."),
                  ("Thermodynamic", "Explain the physics plainly: dew point, condenser heat, metered output."),
                  ("Confident", "Short sentences, no hype, no exclamation marks, no emoji."),
                  ("Open", "Describe how revenue flows on-chain. Never promise returns.")]
    pr = "".join(f'<div><p class="mono" style="color:var(--blue)">{t}</p><p class="small" style="margin-top:6px">{d}</p></div>' for t, d in principles)
    dos = ["Refrigerant coils drop it below its dew point. The vapor lets go of its water, one distilled drop at a time.",
           "Every liter and kilowatt is metered: impact you can print in the annual report.",
           "Fund a unit and hold an ERC-721 position in that specific machine."]
    donts = ["Revolutionary water tech that will change the world!",
             "Invest now and earn guaranteed returns.",
             "Bluefire's amazing Blue Fire machines."]
    li = lambda xs: "".join(f'<li style="font-family:var(--f-serif);font-style:italic;font-size:21px;line-height:1.3">\u201c{x}\u201d</li>' for x in xs)
    return page("paper", f"""
<div class="in">
  {head("05 · Voice", "How we write", "Speak like an engineer", "who can sell.", 44)}
  <div class="grid" style="grid-template-columns:repeat(4,1fr);gap:28px;margin-top:26px">{pr}</div>
  <div class="grid" style="grid-template-columns:1fr 1fr;gap:20px;margin-top:28px">
    <div class="card" style="border-top:3px solid #0b8163"><p class="mono" style="color:#06614a">Write this</p><ul class="list" style="margin-top:12px;gap:12px">{li(dos)}</ul></div>
    <div class="card" style="border-top:3px solid #d7263d"><p class="mono" style="color:#a31226">Not this</p><ul class="list" style="margin-top:12px;gap:12px;color:var(--ink-3)">{li(donts)}</ul></div>
  </div>
  <div class="grid" style="grid-template-columns:1fr 1fr;gap:20px;margin-top:18px">
    <p class="small"><span class="mono" style="color:#06614a">Words we use</span><br>metered · verified · on-chain · unit · dew point · condenser heat · yield · per liter</p>
    <p class="small"><span class="mono" style="color:#a31226">Words we avoid</span><br>revolutionary · game-changing · guaranteed · miracle · free water · passive income</p>
  </div>
  <p class="small" style="margin-top:16px">Always <b>BlueFire</b>: one word, capital B and F. The product is a unit or machine; the hardware partner, SEAS, is named in copy, never in a logo lockup.</p>
</div>""", "Voice", n, TOTAL)


def p_interface(n):
    btn = ("display:inline-flex;align-items:center;gap:10px;padding:15px 28px;border-radius:999px;font-family:var(--f-mono);"
           "font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;white-space:nowrap")
    arrow = '<svg width="11" height="11" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2 8h12M9 3l5 5-5 5"/></svg>'
    return page("dark", f"""
<style>.split .foot span:nth-child(2){{display:none}}.split .foot span:nth-child(3){{color:var(--ink-3)}}.split .foot span:nth-child(3) b{{color:var(--ink)}}</style><div style="position:absolute;right:0;top:0;bottom:0;width:640px;background:var(--paper)"></div>
<div class="in">
  {head("06 · Interface", "Components", "Same parts,", "two themes.", 40)}
  <div class="grid" style="grid-template-columns:1fr 1fr;gap:72px;margin-top:34px">
    <div style="display:flex;flex-direction:column;gap:22px">
      <p class="mono dim">Cinematic · site, decks, social</p>
      <div style="display:flex;gap:14px"><span style="{btn};background:var(--cyan);color:#041220;border:1px solid var(--cyan)">Run the numbers {arrow}</span>
        <span style="{btn};color:var(--ice);border:1px solid var(--line-strong)">Fund a unit</span></div>
      <div class="card" style="background:rgba(11,25,49,.42)"><p class="kicker"><b>Unit 07</b> Mérida</p>
        <p class="display" style="font-size:30px;margin-top:12px">1,000 <span class="serif acc">liters a day.</span></p>
        <p class="mono dim" style="margin-top:10px">60 °C · 24 kWh · ERC-721 #7</p></div>
    </div>
    <div style="display:flex;flex-direction:column;gap:22px;color:var(--ink)">
      <p class="mono" style="color:var(--ink-3)">Ice paper · app, documents</p>
      <div style="display:flex;gap:14px"><span style="{btn};background:var(--blue);color:#fff;border:1px solid var(--blue)">Claim yield {arrow}</span>
        <span style="{btn};color:var(--ink);border:1px solid rgba(11,27,54,.28)">View unit</span></div>
      <div style="border-radius:8px;padding:20px;background:#fff;border:1px solid rgba(11,27,54,.12)">
        <p class="kicker" style="color:var(--ink-3)"><b style="color:var(--blue)">Unit 07</b> Mérida</p>
        <p class="display" style="font-size:30px;margin-top:12px">1,000 <span class="serif" style="color:var(--blue)">liters a day.</span></p>
        <p class="mono" style="margin-top:10px;color:var(--ink-3)">60 °C · 24 kWh · ERC-721 #7</p></div>
    </div>
  </div>
  <p class="small" style="margin-top:26px;max-width:500px">Buttons are pills with mono labels; one solid button per view. Cards use 8 px corners and hairline borders;
  on dark, hairlines replace shadows. Focus ring: 2 px brand colour, 3 px offset. Motion uses one ease, cubic-bezier(0.22, 1, 0.36, 1).</p>
</div>""", "Interface", n, TOTAL).replace('class="page dark"', 'class="page dark split"', 1)


def p_imagery(n):
    a = photo("merida boutique hotel.jpg")
    c = photo("tabasco villahermosa hotel.jpg")
    d = photo("cancun hotel zone.jpg")
    return page("dark", f"""
<div class="in" style="right:auto;width:400px">
  {head("07 · Imagery", "Photography", "Real hotels,", "humid light.", 44)}
  <ul class="list small" style="margin-top:24px">
    <li>Photograph the properties we serve: Cancún, Mérida, Villahermosa. Warm, humid light; water in frame.</li>
    <li>Over photos, use the white logo, or a Void scrim under the colour logo.</li>
    <li>No stock lab scenes, no glowing water drops, no people drinking from bottles.</li>
    <li>Confirm usage rights for every photo before it is published.</li>
  </ul>
</div>
<div style="position:absolute;left:520px;right:72px;top:64px;bottom:72px;display:grid;grid-template-columns:1.25fr 1fr;grid-template-rows:1fr 1fr;gap:12px">
  <div style="grid-row:span 2;border-radius:8px;background:url({a}) center/cover;position:relative">
    <div style="position:absolute;inset:auto 0 0 0;height:45%;border-radius:0 0 8px 8px;background:linear-gradient(transparent,rgba(4,7,14,.85))"></div>
    <img src="{logo('horizontal', 'mono-white')}" style="position:absolute;left:22px;bottom:22px;height:26px" alt="">
  </div>
  <div style="border-radius:8px;background:url({d}) center/cover"></div>
  <div style="border-radius:8px;background:url({c}) center/cover"></div>
</div>""", "Imagery", n, TOTAL)


def p_digital(n):
    return page("paper", f"""
<div class="in">
  {head("08 · Applications", "Digital", "Share,", "post, link.", 44)}
  <div class="grid" style="grid-template-columns:1.05fr 1fr;gap:20px;margin-top:28px;align-items:start">
    <figure><img src="{png('templates/bluefire-og-image-1200x630.png')}" style="width:100%;border-radius:8px;display:block" alt="">
      <figcaption class="mono dim" style="margin-top:8px">Share image · 1200 × 630</figcaption></figure>
    <div style="display:flex;flex-direction:column;gap:16px">
      <figure><img src="{png('templates/bluefire-linkedin-cover-1584x396.png')}" style="width:100%;border-radius:8px;display:block" alt="">
        <figcaption class="mono dim" style="margin-top:8px">LinkedIn cover · 1584 × 396</figcaption></figure>
      <figure><img src="{png('templates/bluefire-x-header-1500x500.png')}" style="width:100%;border-radius:8px;display:block" alt="">
        <figcaption class="mono dim" style="margin-top:8px">X header · 1500 × 500</figcaption></figure>
    </div>
  </div>
</div>""", "Applications", n, TOTAL)


def p_print(n):
    return page("white", f"""
<div style="position:absolute;right:72px;top:56px;bottom:56px;width:380px;display:flex;align-items:center">
  <img src="{png('templates/bluefire-letterhead-letter.png')}" style="width:100%;box-shadow:0 10px 30px rgba(11,27,54,.16)" alt=""></div>
<div class="in" style="right:480px">
  {head("08 · Applications", "Print", "Business card", "and letterhead.", 44)}
  <div style="display:flex;gap:20px;margin-top:30px">
    <img src="{png('templates/bluefire-business-card-front-90x50mm.png')}" style="width:340px;border-radius:6px;box-shadow:0 8px 24px rgba(11,27,54,.18)" alt="">
    <img src="{png('templates/bluefire-business-card-back-90x50mm.png')}" style="width:340px;border-radius:6px;box-shadow:0 8px 24px rgba(11,27,54,.18)" alt="">
  </div>
  <div style="margin-top:30px">
    <div style="display:grid;grid-template-columns:170px 1fr;padding:10px 0;border-bottom:1px solid var(--rule)"><span class="mono dim">Business card</span><span class="small">90 × 50 mm trim · 3 mm bleed · 5 mm safe zone · front on Void, back on Paper</span></div>
    <div style="display:grid;grid-template-columns:170px 1fr;padding:10px 0;border-bottom:1px solid var(--rule)"><span class="mono dim">Card type</span><span class="small">Name in Archivo caps · tagline in Instrument Serif Italic · contact in Geist Mono</span></div>
    <div style="display:grid;grid-template-columns:170px 1fr;padding:10px 0;border-bottom:1px solid var(--rule)"><span class="mono dim">Letterhead</span><span class="small">US Letter (Carta) · horizontal logo 26 pt tall · flame-gradient rule above the footer</span></div>
    <div style="display:grid;grid-template-columns:170px 1fr;padding:10px 0;border-bottom:1px solid var(--rule)"><span class="mono dim">Colour</span><span class="small">RGB PDFs; printer converts with the CMYK (FOGRA39) values in color/</span></div>
  </div>
</div>""", "Applications", n, TOTAL)


def p_slides(n):
    return page("dark", f"""
<div class="in">
  {head("08 · Applications", "Presentations", "Open dark,", "explain in light.", 44)}
  <div class="grid" style="grid-template-columns:1fr 1fr;gap:20px;margin-top:28px">
    <figure><img src="{png('templates/bluefire-slide-title-1920x1080.png')}" style="width:100%;border-radius:8px;display:block;border:1px solid var(--line)" alt="">
      <figcaption class="mono dim" style="margin-top:8px">Title slide · Cinematic</figcaption></figure>
    <figure><img src="{png('templates/bluefire-slide-section-1920x1080.png')}" style="width:100%;border-radius:8px;display:block" alt="">
      <figcaption class="mono dim" style="margin-top:8px">Section slide · Ice paper</figcaption></figure>
  </div>
  <p class="small" style="margin-top:18px;max-width:52em">Title and closing slides use Cinematic; content slides use Ice paper for legibility in bright rooms.
  Headline pattern: caps claim plus serif finish. Figures in mono with their units.</p>
</div>""", "Applications", n, TOTAL)


def p_files(n):
    tree = [("logo/", "SVG · PDF · PNG for every lockup and colourway"), ("icons/", "favicon.svg / .ico, app icons, maskable, avatar, manifest"),
            ("color/", "tokens.json, colors.css, palette.ase, CMYK + Pantone table"), ("type/", "Archivo, Instrument Serif, Geist Mono + OFL licences"),
            ("templates/", "share image, social covers, card, letterhead, slides, email")]
    t = "".join(f'<div style="display:grid;grid-template-columns:170px 1fr;padding:11px 0;border-bottom:1px solid var(--line)">'
                f'<span class="mono" style="color:var(--cyan)">{a}</span><span class="small">{d}</span></div>' for a, d in tree)
    return page("dark", f"""
{watermark(900, 120, 560, .10)}
<div class="in">
  {head("09 · Files", "Brand kit", "Everything", "in one folder.", 46)}
  <div style="max-width:700px;margin-top:30px">{t}</div>
  <p class="small" style="margin-top:22px;max-width:46em">File names read <span class="mono" style="color:var(--ice)">bluefire-&lt;lockup&gt;-&lt;colourway&gt;</span>.
  Use SVG on screen, PDF for print and Office, PNG only where vectors aren't accepted.</p>
  <img src="{logo('horizontal', 'color-on-dark')}" style="position:absolute;left:0;bottom:0;height:34px" alt="">
  <p class="mono dim" style="position:absolute;right:0;bottom:6px">bluefire.ink</p>
</div>""", "Files", n, TOTAL, foot=False)


BUILDERS = [("Brand", "About BlueFire", p_about), ("Logo", "The mark", p_mark), ("Logo", "Construction", p_construction),
            ("Logo", "Lockups", p_lockups), ("Logo", "Colourways", p_colourways), ("Logo", "Clear space and size", p_clearspace),
            ("Logo", "Misuse", p_misuse), ("Logo", "Icons", p_icons), ("Colour", "Palette", p_palette),
            ("Colour", "Colour in use", p_colour_use), ("Typography", "Typefaces", p_typefaces), ("Typography", "Type in use", p_type_use),
            ("Voice", "How we write", p_voice), ("Interface", "Components", p_interface), ("Imagery", "Photography", p_imagery),
            ("Applications", "Digital", p_digital), ("Applications", "Print", p_print), ("Applications", "Presentations", p_slides),
            ("Files", "Brand kit", p_files)]
TOTAL = len(BUILDERS) + 2

JS = """<script>
(function(){function fit(){var w=Math.min(1,(document.documentElement.clientWidth-32)/1280);
document.documentElement.style.setProperty('--z',w>0?w:1)}fit();addEventListener('resize',fit);
addEventListener('beforeprint',function(){document.documentElement.style.setProperty('--z',1)});addEventListener('afterprint',fit)})();
</script>"""


def build():
    css = CSS
    for k, rel in (("archivo", "src/fonts/archivo-latin-wdth-normal.woff2"),
                   ("serifi", "src/fonts/instrument-serif-latin-400-italic.woff2"),
                   ("serif", "src/fonts/instrument-serif-latin-400-normal.woff2"),
                   ("mono", "node_modules/geist/dist/fonts/geist-mono/GeistMono-Variable.woff2")):
        css = css.replace(f"%({k})s", font(rel))
    # contents
    order, entries = {}, []
    for i, (sec, title, _) in enumerate(BUILDERS):
        order.setdefault(sec, []).append((title, i + 3))
    for k, (sec, items) in enumerate(order.items()):
        entries.append((f"{k + 1:02d}", sec, items))
    pages = [p_cover(), p_contents(entries)] + [fn(i + 3) for i, (_, _, fn) in enumerate(BUILDERS)]
    html = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>BlueFire Brand Guidelines</title><style>{css}</style></head><body>{"".join(pages)}{JS}</body></html>')
    open(OUT_HTML, "w", encoding="utf-8").write(html)
    print("html", round(len(html) / 1e6, 2), "MB,", len(pages), "pages")


def to_pdf():
    url = "file:///" + OUT_HTML.replace("\\", "/")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={OUT_PDF}", url], check=True, capture_output=True)
    print("pdf", round(os.path.getsize(OUT_PDF) / 1e6, 2), "MB")


if __name__ == "__main__":
    build()
    if "--no-pdf" not in sys.argv:
        to_pdf()

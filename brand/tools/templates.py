"""BlueFire templates: social, print and presentation. Text is outlined so the
PNG/PDF output matches on any machine; editable copies keep live text where noted."""
import os
import build as b
import final as F
import typeset as T
import kit

OUT = kit.mk("templates")
MM = 72 / 25.4
DIM = "#7f9cbd"          # bf-dim on void, flattened
MIST = "#c7e0f8"


def txt(s, font, size, x, y, fill, anchor="start", tracking=0.0, op=1.0, **axes):
    p, w = T.text(s, font, size, tracking, **axes)
    if anchor == "end":
        x -= w
    elif anchor == "middle":
        x -= w / 2
    o = f' fill-opacity="{op}"' if op != 1 else ""
    return f'<path fill="{fill}"{o} transform="translate({x:.2f} {y:.2f})" d="{T.d(p)}"/>', w


def caps(s, size, x, y, fill, anchor="start", wght=740, tracking=0.02):
    return txt(s, "archivo", size, x, y, fill, anchor, tracking, wdth=118, wght=wght)[0]


def mono(s, size, x, y, fill, anchor="start", tracking=0.12, wght=500, upper=True):
    return txt(s.upper() if upper else s, "mono", size, x, y, fill, anchor, tracking, wght=wght)[0]


def italic(s, size, x, y, fill, anchor="start"):
    return txt(s, "serif-italic", size, x, y, fill, anchor)[0]


def place(lockup, way, x, y, h, gid):
    """Drop a logo lockup with its visible top-left at (x, y) and height h."""
    inner, (vx, vy, vw, vh) = F.LOCKUPS[lockup](way)
    inner = inner.replace('id="bf"', f'id="{gid}"').replace("url(#bf)", f"url(#{gid})")
    k = h / vh
    return f'<g transform="translate({x - vx * k:.2f} {y - vy * k:.2f}) scale({k:.5f})">{inner}</g>', vw * k


def watermark(cx, cy, h, gid, op=0.10, ramp=F.RAMP_DARK):
    k = h / F.MH
    x = cx - (F.MX0 + F.MW / 2) * k
    y = cy - (F.MY0 + F.MH / 2) * k
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .55, 1), ramp))
    return (f'<defs><linearGradient id="{gid}" x1="34" y1="4.5" x2="30" y2="59.5" gradientUnits="userSpaceOnUse">{stops}</linearGradient></defs>'
            f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f})"><path fill="url(#{gid})" fill-opacity="{op}" d="{F.D_MARK}"/></g>')


def dark_ground(w, h, gid, cx=None, cy=None, r=None):
    cx = w * 0.78 if cx is None else cx
    cy = h * 0.62 if cy is None else cy
    r = max(w, h) * 0.75 if r is None else r
    return (f'<defs><radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{b.INK}"/><stop offset="1" stop-color="{b.VOID}"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#{gid})"/>')


def doc(w, h, body, title, unit_w=None):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{unit_w or w}" '
            f'height="{(unit_w or w) / w * h:.2f}"><title>{title}</title>{body}</svg>\n')


def save(name, svg, png_w=None, pdf_w_pt=None):
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(svg)
    if png_w:
        kit.png(svg, os.path.join(OUT, name + ".png"), width=png_w)
    if pdf_w_pt:
        kit.pdf(svg, os.path.join(OUT, name + ".pdf"), pdf_w_pt)


# ------------------------------------------------------------------ social
def og_image():
    W, H = 1200, 630
    m = 72
    parts = [dark_ground(W, H, "og"), watermark(1010, 360, 640, "ogw", 0.12)]
    logo, _ = place("horizontal", "color-on-dark", m, m, 46, "oglg")
    parts.append(logo)
    parts.append(caps("PURE WATER,", 92, m, 352, b.ICE))
    parts.append(italic("out of thin air.", 104, m, 458, b.CYAN))
    parts.append(mono("Drinking water · hot water · cool air", 17, m, H - m + 4, DIM))
    parts.append(mono("bluefire.ink", 17, W - m, H - m + 4, MIST, "end"))
    save("bluefire-og-image-1200x630", doc(W, H, "".join(parts), "BlueFire"), png_w=W)


def banner(name, W, H, avatar_safe):
    """Headline aligned right of the avatar overlap zone."""
    m = H * 0.16
    parts = [dark_ground(W, H, name, W * 0.7, H * 0.5, W * 0.6), watermark(W - H * 0.62, H * 0.55, H * 1.25, name + "w", 0.10)]
    x = avatar_safe
    parts.append(caps("PURE WATER,", H * 0.17, x, H * 0.47, b.ICE))
    parts.append(italic("out of thin air.", H * 0.19, x, H * 0.69, b.CYAN))
    parts.append(mono("Atmospheric water for hotels · bluefire.ink", H * 0.04, x, H * 0.84, DIM))
    save(name, doc(W, H, "".join(parts), "BlueFire"), png_w=W)


# ------------------------------------------------------------------ print
def business_card():
    # 90 x 50 mm trim (Mexican standard) + 3 mm bleed each side, units = mm
    BL, TW, TH = 3, 90, 50
    W, H = TW + 2 * BL, TH + 2 * BL
    safe = BL + 5
    front = [dark_ground(W, H, "bcf", W * 0.5, H * 0.55, W * 0.7)]
    lg, lw = place("horizontal", "color-on-dark", 0, 0, 11, "bcfl")
    front.append(f'<g transform="translate({(W - lw) / 2:.2f} {(H - 11) / 2:.2f})">{lg}</g>')
    save("bluefire-business-card-front-90x50mm", doc(W, H, "".join(front), "BlueFire business card, front", W * MM),
         png_w=1134, pdf_w_pt=W * MM)

    back = [f'<rect width="{W}" height="{H}" fill="{b.PAPER}"/>']
    mk_, _ = place("mark", "color-on-light", W - safe - 5.2, safe, 8, "bcbm")
    back.append(mk_)
    back.append(caps("JOSE TORIELLO", 3.6, safe, safe + 6.2, b.INK, wght=720, tracking=0.06))
    back.append(italic("Pure water, out of thin air.", 3.0, safe, safe + 11.2, b.BLUE))
    y = H - safe - 5.2
    for line in ("jt@bluefire.ink", "bluefire.ink"):
        back.append(mono(line, 2.15, safe, y, b.INK, tracking=0.02, upper=False))
        y += 4.4
    back.append(f'<rect x="0" y="{H - BL - 1.2:.2f}" width="{W}" height="{BL + 1.2:.2f}" fill="url(#bcbr)"/>'
                f'<defs><linearGradient id="bcbr" x1="0" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="{b.AQUA}"/><stop offset=".55" stop-color="{b.BLUE}"/><stop offset="1" stop-color="{b.DEEP}"/></linearGradient></defs>')
    save("bluefire-business-card-back-90x50mm", doc(W, H, "".join(back), "BlueFire business card, back", W * MM),
         png_w=1134, pdf_w_pt=W * MM)


def letterhead():
    W, H = 612, 792            # US Letter / Carta, in pt
    m = 54
    parts = [f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    lg, _ = place("horizontal", "color-on-light", m, m, 26, "lhl")
    parts.append(lg)
    parts.append(mono("bluefire.ink", 7.5, W - m, m + 16.5, b.INK, "end"))
    parts.append(f'<defs><linearGradient id="lhr" x1="{m}" y1="0" x2="{W - m}" y2="0" gradientUnits="userSpaceOnUse">'
                 f'<stop offset="0" stop-color="{b.AQUA}"/><stop offset=".55" stop-color="{b.BLUE}"/><stop offset="1" stop-color="{b.DEEP}"/></linearGradient></defs>'
                 f'<rect x="{m}" y="{H - m - 30}" width="{W - 2 * m}" height="1.2" fill="url(#lhr)"/>')
    parts.append(mono("BlueFire · Street address · City, State, Postal code · Mexico", 6.8, m, H - m - 12, b.INK, tracking=0.08))
    parts.append(mono("hello@bluefire.ink · +52 000 000 0000", 6.8, m, H - m, "#4a5d7a", tracking=0.04, upper=False))
    save("bluefire-letterhead-letter", doc(W, H, "".join(parts), "BlueFire letterhead"), png_w=1275, pdf_w_pt=W)


# ------------------------------------------------------------------ slides
def slides():
    W, H = 1920, 1080
    m = 120
    t = [dark_ground(W, H, "st", W * 0.75, H * 0.6, W * 0.7), watermark(1500, 560, 980, "stw", 0.10)]
    lg, _ = place("horizontal", "color-on-dark", m, m, 64, "stl")
    t.append(lg)
    t.append(caps("PRESENTATION", 128, m, 590, b.ICE))
    t.append(caps("TITLE", 128, m, 730, b.ICE))
    t.append(italic("A subtitle in the editorial voice.", 72, m, 850, b.CYAN))
    t.append(mono("Investor briefing · December 2026", 24, m, H - m + 10, DIM))
    t.append(mono("bluefire.ink", 24, W - m, H - m + 10, MIST, "end"))
    save("bluefire-slide-title-1920x1080", doc(W, H, "".join(t), "BlueFire title slide"), png_w=W, pdf_w_pt=W * 0.5)

    s = [f'<rect width="{W}" height="{H}" fill="{b.PAPER}"/>']
    mk_, _ = place("mark", "color-on-light", m, m, 64, "ssm")
    s.append(mk_)
    s.append(mono("02 / Section", 26, m, 520, b.BLUE))
    s.append(caps("HOW A UNIT", 120, m, 660, b.INK))
    s.append(caps("EARNS", 120, m, 790, b.INK))
    s.append(italic("one power input, three billable streams.", 64, m, 900, b.BLUE))
    s.append(mono("bluefire.ink", 24, W - m, H - m + 10, "#4a5d7a", "end"))
    save("bluefire-slide-section-1920x1080", doc(W, H, "".join(s), "BlueFire section slide"), png_w=W, pdf_w_pt=W * 0.5)


# ------------------------------------------------------------------ email
EMAIL = """<!-- BlueFire email signature. Host bluefire-email-logo.png (in this folder) on bluefire.ink
     and replace the src below with its public https:// URL before pasting into a mail client. -->
<table cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif;color:#0b1b36;">
  <tr>
    <td style="padding:0 0 10px 0;">
      <img src="https://bluefire.ink/email/bluefire-email-logo.png" width="168" height="38" alt="BlueFire" style="display:block;border:0;">
    </td>
  </tr>
  <tr>
    <td style="font-size:14px;line-height:20px;font-weight:bold;letter-spacing:0.04em;text-transform:uppercase;">Full Name</td>
  </tr>
  <tr>
    <td style="font-size:13px;line-height:19px;font-style:italic;font-family:Georgia,'Times New Roman',serif;color:#1467d2;">Role or title</td>
  </tr>
  <tr>
    <td style="padding-top:8px;font-size:12px;line-height:18px;color:#4a5d7a;">
      name@bluefire.ink &nbsp;·&nbsp; +52 000 000 0000<br>
      <a href="https://bluefire.ink" style="color:#1467d2;text-decoration:none;">bluefire.ink</a>
    </td>
  </tr>
</table>
"""


def email():
    d = kit.mk("templates", "email-signature")
    open(os.path.join(d, "bluefire-email-signature.html"), "w", encoding="utf-8").write(EMAIL)
    inner, (vx, vy, vw, vh) = F.LOCKUPS["horizontal"]("color-on-light")
    pad = 0
    s = F.svg(f'<g transform="translate({-vx:.2f} {-vy:.2f})">{inner}</g>', (0, 0, vw, vh), "BlueFire")
    kit.png(s, os.path.join(d, "bluefire-email-logo.png"), height=76)   # 2x of 38 px display


if __name__ == "__main__":
    og_image()
    banner("bluefire-linkedin-cover-1584x396", 1584, 396, 560)
    banner("bluefire-x-header-1500x500", 1500, 500, 520)
    business_card()
    letterhead()
    slides()
    email()
    print("templates ok")

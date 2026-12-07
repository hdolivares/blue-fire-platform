# BlueFire brand kit

Version 1.0, December 2026. The brand manual explains the rules. This folder holds the files.

BlueFire installs atmospheric water generators in hotels. Each unit draws drinking water from humid air and recovers the heat as hot water and cool, dry air. The mark is a **blue flame with a drop of water at its core**: cold and heat in one shape, which is also what the name says.

## Naming

- In text, the company is always written **BlueFire**: one word, capital B, capital F. Never "Bluefire", "Blue Fire" or "BLUE FIRE".
- The logo spells the name in capitals. Only the logo files do this. Don't retype it.

## Folders

| Folder | What's in it |
| --- | --- |
| `logo/svg` | Master artwork. Use these for web, apps and any design tool. |
| `logo/pdf` | Vector PDFs for print vendors, Office, Keynote and signage. |
| `logo/png` | Transparent PNGs at three sizes, for when vector files aren't accepted. |
| `icons` | Favicon (SVG + ICO), Apple touch icon, Android/PWA icons (including maskable), app icons, social avatar, `site.webmanifest`. |
| `color` | Tokens (`bluefire-tokens.json`, W3C format), `bluefire-colors.css`, full palette data with CMYK, an Adobe swatch file (`.ase`) and a swatch preview. |
| `type` | Archivo, Instrument Serif and Geist Mono, as TTF to install and WOFF2 for the web, with their licences (SIL OFL 1.1, free to use and embed). |
| `templates` | OG/share image, LinkedIn cover, X header, business card front and back, letterhead, title and section slides, email signature. |

## Logo files

The files are named `bluefire-<lockup>-<colourway>`.

**Lockups**

- `horizontal`: the primary logo. Use it whenever there's room.
- `stacked`: for square or tall spaces.
- `mark`: the flame alone. Use it for icons and avatars, or where BlueFire is already named nearby.
- `wordmark`: the name alone, for very wide, short spaces.
- `horizontal-tagline`: the logo with "Pure water, out of thin air." For covers and campaigns only, never at small sizes.

**Colourways**

- `color-on-dark`: the default. Gradient flame with an Ice wordmark, on Void or Ink.
- `color-on-light`: a deeper gradient for paper and white. The pale cyan tip is dropped because it fades on light grounds.
- `mono-ink`, `mono-blue`, `mono-black`: one colour on light grounds. Use them for one-colour print, embossing, engraving and fax.
- `mono-white`: one colour on dark grounds and photography.

## Rules in brief

**Clear space.** X is the height of the capital letters in the horizontal logo (40% of the flame's height). Keep at least 1X clear on every side.

**Minimum sizes**

| Lockup | Screen | Print |
| --- | --- | --- |
| Horizontal | 96 px wide | 25 mm wide |
| Stacked | 56 px tall | 15 mm tall |
| Mark | 16 px | 5 mm |

**Never:**
- Recolour the flame outside the six colourways.
- Fill the core droplet with a colour; it is always the ground.
- Stretch, rotate, outline or add effects to the logo.
- Place the colour logo on busy photography. Use `mono-white` there.
- Retype the wordmark in a font.

## Colour

CMYK values are converted from sRGB with the Coated FOGRA39 profile, relative colorimetric. GRACoL 2006 values are in `color/bluefire-palette.json`. The Pantone references are the nearest matches only. Proof them against a physical Pantone Formula Guide before any spot-colour run.

| Colour | HEX | RGB | CMYK (FOGRA39) | Pantone (nearest) | Use |
| --- | --- | --- | --- | --- | --- |
| Void | #04070E | 4, 7, 14 | 91 / 79 / 62 / 98 | Black 6 C | Primary dark ground |
| Ink | #0B1B36 | 11, 27, 54 | 98 / 82 / 50 / 83 | 289 C | Panels on dark; text on light |
| Ice | #EAF5FF | 234, 245, 255 | 9 / 2 / 0 / 0 | 656 C | Text and wordmark on dark |
| Paper | #F4F9FF | 244, 249, 255 | 5 / 2 / 0 / 0 | (paper white) | Light ground |
| Cyan | #56D9FF | 86, 217, 255 | 56 / 0 / 3 / 0 | 2985 C | Highlight, top of the flame (dark grounds only) |
| Aqua | #19A8E6 | 25, 168, 230 | 73 / 16 / 0 / 0 | 299 C | Mid flame; links and data on dark |
| Blue | #1467D2 | 20, 103, 210 | 87 / 60 / 0 / 0 | 285 C | Brand blue; one-colour logo; accent on light |
| Deep Blue | #0B3F9E | 11, 63, 158 | 100 / 82 / 6 / 1 | 2728 C | Base of the flame on light grounds |
| Ember | #FF7847 | 255, 120, 71 | 0 / 65 / 74 / 0 | 1575 C | Heat accent, used sparingly |
| Amber | #FFB35C | 255, 179, 92 | 0 / 38 / 71 / 0 | 1365 C | Warm highlight paired with Ember |

**Gradients** (top to bottom)

- Flame on dark: Cyan → Aqua (55%) → Blue.
- Flame on light: Aqua → Blue (55%) → Deep Blue.
- Heat: Amber → Ember.

## Type

- **Archivo**, expanded (width 116–120, weight 700–760), in capitals: headlines and labels. This is the voice of the logo.
- **Instrument Serif Italic**: the editorial line that follows a headline ("out of thin air.").
- **Geist Mono**: specs, data, captions and small uppercase labels with wide tracking.

The bundled Archivo and Instrument Serif files are the Latin subsets the website uses. They cover English and Spanish. The complete families are free on Google Fonts.

## Print notes

- Business cards are 90 × 50 mm trim with 3 mm bleed on every side (the PDF page is 96 × 56 mm). Keep text 5 mm inside the trim.
- The letterhead is US Letter (Carta).
- The PDFs are RGB vector files. The printer converts them with their own profile; give them the CMYK table above.
- The business card is set for Jose Toriello (jt@bluefire.ink). Replace the letterhead's placeholder address before printing.

## Email signature

1. Host `templates/email-signature/bluefire-email-logo.png` at a public URL, for example `https://bluefire.ink/email/bluefire-email-logo.png`.
2. Update the `src` in `bluefire-email-signature.html` to that URL.
3. Open the HTML file in a browser, copy the result and paste it into the mail client's signature settings.

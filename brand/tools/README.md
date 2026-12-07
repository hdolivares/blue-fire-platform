# Brand kit generators

These Python scripts rebuild `../bluefire-brand-kit/` from the logo geometry and the site's fonts in `frontend/`.

- `final.py`: the Blue Flame logo system (lockups and colourways).
- `kit.py`: logos (SVG/PDF/PNG), icons, colour files and fonts.
- `templates.py`: social, print and slide templates.

Run them from this folder:

```
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python kit.py
.venv/Scripts/python templates.py
```

`svg2pdf.py` writes the PDFs with ReportLab, because MuPDF drops SVG gradients.

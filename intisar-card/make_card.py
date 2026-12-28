#!/usr/bin/env python3
"""
Intisar Realtor business card.

Draws the front and back as vector art, straight into a print PDF:
  - trim size 90 x 50 mm, 3 mm bleed on every side (page 96 x 56 mm)
  - CMYK colours, all lettering converted to outlines (no font problems at the printer)
  - TrimBox and BleedBox set

Usage:
  python3 make_card.py                 # proof: QR marked as a placeholder
  python3 make_card.py --url https://… # final: QR opens that address

The same drawing is also written in screen colours (RGB) for preview pictures.
"""
import argparse
import math
import random
from pathlib import Path

import segno
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, FloatObject, NameObject
from reportlab.lib.colors import CMYKColor, Color
from reportlab.pdfgen import canvas
from reportlab.pdfgen.canvas import FILL_NON_ZERO

HERE = Path(__file__).parent
MM = 72 / 25.4

TRIM_W, TRIM_H, BLEED = 90.0, 50.0, 3.0
PAGE_W, PAGE_H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED
SAFE = 5.0  # keep lettering this far inside the cut line

NAME = 'Intisar'
ROLE = 'REALTOR'
PHONE = '0922 914 218'
TIKTOK = '@intisar_realtor'
TAGLINE = 'Talk to me before you buy.'
TAGLINE_AM = 'ከመግዛትዎ በፊት ያናግሩኝ።'

# ---------------------------------------------------------------- colours

PALETTES = {
    # C, M, Y, K (0-1). Lettering and line art use black only, so they stay sharp in print.
    'cmyk': {
        'white': CMYKColor(0, 0, 0, 0),
        'orange': CMYKColor(0, 0.70, 0.95, 0),
        'fade1': CMYKColor(0, 0.04, 0.05, 0),
        'fade2': CMYKColor(0, 0.25, 0.38, 0),
        'fade3': CMYKColor(0, 0.52, 0.74, 0),
        'ink': CMYKColor(0, 0, 0, 1),
    },
    # Screen twins, sampled from her profile picture.
    'rgb': {
        'white': Color(1, 1, 1),
        'orange': Color(0xF7 / 255, 0x69 / 255, 0x21 / 255),
        'fade1': Color(0xFE / 255, 0xF3 / 255, 0xEF / 255),
        'fade2': Color(0xFF / 255, 0xBE / 255, 0x9E / 255),
        'fade3': Color(0xF7 / 255, 0x87 / 255, 0x48 / 255),
        'ink': Color(0x17 / 255, 0x11 / 255, 0x0D / 255),
    },
}

# ---------------------------------------------------------------- lettering as outlines


class Face:
    def __init__(self, file):
        path = str(HERE / 'fonts' / file)
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt['head'].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {'kern': True, 'liga': True})
        return [(self.order[i.codepoint], p.x_advance, p.x_offset, p.y_offset)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


class PathPen(BasePen):
    """Copies a glyph outline into a ReportLab path, scaled and moved into place."""

    def __init__(self, glyphs, path, scale, ox, oy):
        super().__init__(glyphs)
        self.path, self.s, self.ox, self.oy = path, scale, ox, oy

    def _pt(self, p):
        return self.ox + p[0] * self.s, self.oy + p[1] * self.s

    def _moveTo(self, p):
        self.path.moveTo(*self._pt(p))

    def _lineTo(self, p):
        self.path.lineTo(*self._pt(p))

    def _curveToOne(self, a, b, c):
        self.path.curveTo(*self._pt(a), *self._pt(b), *self._pt(c))

    def _closePath(self):
        self.path.close()


def text_width(face, text, size_pt, tracking=0.0):
    """Width in mm."""
    glyphs = face.shape(text)
    units = sum(g[1] for g in glyphs) + tracking * face.upm * max(len(glyphs) - 1, 0)
    return units * size_pt / face.upm / MM


def draw_text(c, face, text, x, y, size_pt, fill, tracking=0.0, anchor='start'):
    """Draw text as filled outlines. x, y in mm (y = baseline). Returns the width in mm."""
    width = text_width(face, text, size_pt, tracking)
    if anchor == 'end':
        x -= width
    elif anchor == 'middle':
        x -= width / 2
    scale = size_pt / face.upm
    path = c.beginPath()
    pen_x = x * MM
    for name, adv, xo, yo in face.shape(text):
        face.glyphs[name].draw(PathPen(face.glyphs, path, scale, pen_x + xo * scale, y * MM + yo * scale))
        pen_x += (adv + tracking * face.upm) * scale
    c.setFillColor(fill)
    c.drawPath(path, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
    return width


def fit_size(face, text, width_mm, tracking=0.0):
    """Font size in pt that makes the text exactly this wide."""
    return 100 * width_mm / text_width(face, text, 100, tracking)


# ---------------------------------------------------------------- the building drawing


class Sketch:
    """Ink line drawing in an architect's hand: corners overshoot, one side is hatched."""

    def __init__(self, c, ink, seed=7):
        self.c, self.ink, self.rnd = c, ink, random.Random(seed)

    def line(self, x1, y1, x2, y2, w=0.22, over=0.0):
        if over:
            d = math.hypot(x2 - x1, y2 - y1) or 1
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            a, b = over * self.rnd.uniform(0.5, 1.3), over * self.rnd.uniform(0.5, 1.3)
            x1, y1, x2, y2 = x1 - ux * a, y1 - uy * a, x2 + ux * b, y2 + uy * b
        self.c.setStrokeColor(self.ink)
        self.c.setLineWidth(w * MM)
        self.c.setLineCap(1)
        self.c.line(x1 * MM, y1 * MM, x2 * MM, y2 * MM)

    def box(self, x0, y0, x1, y1, w=0.22, over=0.45, bottom=True):
        self.line(x0, y0, x0, y1, w, over)
        self.line(x1, y0, x1, y1, w, over)
        self.line(x0, y1, x1, y1, w, over)
        if bottom:
            self.line(x0, y0, x1, y0, w, over)

    def fill(self, x0, y0, x1, y1):
        self.c.setFillColor(self.ink)
        self.c.rect(x0 * MM, y0 * MM, (x1 - x0) * MM, (y1 - y0) * MM, stroke=0, fill=1)

    def hatch(self, x0, y0, x1, y1, gap=0.6, w=0.12):
        """45-degree shading lines, kept inside the rectangle."""
        k = x0 - y1
        while k < x1 - y0:
            ya, yb = max(y0, x0 - k), min(y1, x1 - k)
            if yb - ya > 0.25:
                self.line(ya + k, ya, yb + k, yb, w)
            k += gap * self.rnd.uniform(0.85, 1.15)

    def windows(self, x0, y0, x1, y1, cols, rows, lit=0.22, w=0.13):
        cw, rh = (x1 - x0) / cols, (y1 - y0) / rows
        for r in range(rows):
            for col in range(cols):
                a, b = x0 + col * cw + cw * 0.2, y0 + r * rh + rh * 0.22
                d, e = a + cw * 0.6, b + rh * 0.56
                if self.rnd.random() < lit:
                    self.fill(a, b, d, e)
                else:
                    self.box(a, b, d, e, w, over=0)


def draw_skyline(c, ink):
    s = Sketch(c, ink)
    ground = -1.0  # below the cut, so the buildings run off the bottom edge

    # 1. Low block with shop fronts
    x0, x1, top = 47.0, 53.2, 14.0
    s.box(x0, ground, x1, top, bottom=False)
    s.line(x0, 8.4, x1, 8.4, 0.18, 0.3)
    s.line(x0 - 0.5, 7.4, x1 + 0.5, 7.4, 0.3)          # awning
    for x in (x0 + 2.05, x0 + 4.15):
        s.line(x, ground, x, 7.4, 0.15)
    s.windows(x0 + 0.5, 9.2, x1 - 0.5, 13.3, 3, 1, lit=0.34)
    s.hatch(x1 - 1.6, 8.4, x1, top)

    # 2. Mid tower, window grid
    x0, x1, top = 54.0, 61.8, 28.0
    s.box(x0, ground, x1, top, bottom=False)
    s.windows(x0 + 0.7, 3.6, x1 - 2.4, 26.6, 3, 9)
    s.hatch(x1 - 2.0, ground, x1, top)
    s.box(x0 + 1.2, top, x0 + 3.6, top + 1.5, 0.18, 0.25, bottom=False)  # roof plant

    # 3. Tall tower with fins and a stepped crown
    x0, x1, top = 62.6, 71.6, 40.5
    s.box(x0, ground, x1, top, bottom=False)
    for i in range(1, 6):
        fx = x0 + i * (x1 - x0 - 2.3) / 6
        s.line(fx, ground, fx, top - 0.9, 0.14)
    for fy in range(5, 40, 3):
        s.line(x0, fy + 0.4, x1 - 2.3, fy + 0.4, 0.12)
    s.hatch(x1 - 2.3, ground, x1, top)
    s.box(x0 + 1.4, top, x1 - 1.4, top + 2.0, 0.2, 0.3, bottom=False)
    s.box(x0 + 3.0, top + 2.0, x1 - 3.0, top + 3.4, 0.18, 0.25, bottom=False)
    s.line((x0 + x1) / 2, top + 3.4, (x0 + x1) / 2, top + 7.0, 0.16)

    # 4. Tower still going up: finished floors below, open frame above, crane beside it
    x0, x1, top, done = 72.4, 79.8, 33.0, 19.5
    s.box(x0, ground, x1, done, bottom=False)
    s.windows(x0 + 0.6, 3.4, x1 - 0.6, done - 0.6, 3, 6, lit=0.18)
    for x in (x0, x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3, x1):
        s.line(x, done, x, top, 0.2, 0.4)                # columns
    fy = done
    while fy < top - 0.5:
        fy += 3.375
        s.line(x0, fy, x1, fy, 0.2, 0.4)                 # floor slabs
    s.line(x0, done, x0 + (x1 - x0) / 3, done + 3.375, 0.12)
    s.line(x0 + (x1 - x0) / 3, done, x0, done + 3.375, 0.12)

    mast, jib = 81.2, 43.2
    s.line(mast - 0.45, ground, mast - 0.45, jib, 0.16)
    s.line(mast + 0.45, ground, mast + 0.45, jib, 0.16)
    y, flip = 4.0, False
    while y < jib - 1:
        a, b = (mast - 0.45, mast + 0.45) if flip else (mast + 0.45, mast - 0.45)
        s.line(a, y, b, y + 1.3, 0.12)
        y, flip = y + 1.3, not flip
    s.line(mast - 4.6, jib, mast + 9.6, jib, 0.24, 0.2)   # jib
    s.line(mast, jib, mast, jib + 2.6, 0.18)
    s.line(mast, jib + 2.6, mast + 9.6, jib, 0.12)
    s.line(mast, jib + 2.6, mast - 4.6, jib, 0.12)
    s.fill(mast - 4.9, jib - 1.5, mast - 3.2, jib)        # counterweight
    s.line(mast + 6.7, jib, mast + 6.7, jib - 5.6, 0.12)  # hook line
    s.box(mast + 6.2, jib - 6.6, mast + 7.2, jib - 5.6, 0.14, 0)

    # 5. Balcony tower
    x0, x1, top = 82.8, 89.9, 26.0
    s.box(x0, ground, x1, top, bottom=False)
    for fy in (4.0, 7.1, 10.2, 13.3, 16.4, 19.5, 22.6):
        s.line(x0 - 0.5, fy, x1 - 2.0, fy, 0.2)
        s.line(x0 - 0.5, fy + 0.95, x1 - 2.0, fy + 0.95, 0.12)
        for i in range(6):
            tx = x0 - 0.3 + i * 0.95
            s.line(tx, fy, tx, fy + 0.95, 0.12)
    s.hatch(x1 - 2.0, ground, x1, top)

    # 6. Wide slab that runs off the right edge, water tank on the roof
    x0, x1, top = 90.7, 98.0, 18.0
    s.box(x0, ground, x1, top, bottom=False)
    for fy in (4.2, 7.4, 10.6, 13.8):
        s.box(x0 + 0.7, fy, x1 + 0.5, fy + 1.7, 0.13, 0)
    s.box(x0 + 1.3, top + 1.2, x0 + 3.5, top + 2.9, 0.18, 0.2)
    s.line(x0 + 1.7, top, x0 + 1.7, top + 1.2, 0.13)
    s.line(x0 + 3.1, top, x0 + 3.1, top + 1.2, 0.13)


# ---------------------------------------------------------------- QR code


def draw_qr(c, data, x, y, size, ink):
    """Black squares only, drawn as rows so no hairlines appear between modules."""
    matrix = [list(row) for row in segno.make(data, error='m', micro=False).matrix]
    n = len(matrix)
    m = size / n
    # One single shape for the whole code, so no hairlines can appear between squares.
    path = c.beginPath()
    for r, row in enumerate(matrix):
        col = 0
        while col < n:
            if row[col]:
                start = col
                while col < n and row[col]:
                    col += 1
                path.rect((x + start * m) * MM, (y + size - (r + 1) * m) * MM, (col - start) * m * MM, m * MM)
            else:
                col += 1
    c.setFillColor(ink)
    c.drawPath(path, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
    return n


# ---------------------------------------------------------------- the two sides


def front(c, pal, f):
    ink, top_y = pal['ink'], PAGE_H
    # The fade from her profile picture: white at the top, warm orange below.
    c.saveState()
    clip = c.beginPath()
    clip.rect(0, 0, PAGE_W * MM, PAGE_H * MM)
    c.clipPath(clip, stroke=0, fill=0)
    c.linearGradient(0, top_y * MM, 0, 0,
                     [pal['white'], pal['white'], pal['fade1'], pal['fade2'], pal['fade3'], pal['orange'], pal['orange']],
                     [0, 0.12, 0.2, 0.4, 0.58, 0.76, 1])
    c.restoreState()

    draw_skyline(c, ink)

    left = BLEED + SAFE
    name_w = 35.0
    size = fit_size(f['display'], NAME, name_w, -0.035)
    cap = size * 0.70 / MM                       # rough cap height in mm
    base = PAGE_H - BLEED - SAFE - cap
    draw_text(c, f['display'], NAME, left, base, size, ink, -0.035)

    # Orange diamond + REALTOR
    ry = base - 5.6
    c.saveState()
    c.translate((left + 1.15) * MM, (ry + 1.02) * MM)
    c.rotate(45)
    c.setFillColor(pal['orange'])
    c.rect(-0.8 * MM, -0.8 * MM, 1.6 * MM, 1.6 * MM, stroke=0, fill=1)
    c.restoreState()
    draw_text(c, f['sans'], ROLE, left + 3.5, ry, 8.6, ink, 0.2)

    draw_text(c, f['sans'], TAGLINE, left, ry - 6.6, 8.2, ink, 0.0)

    draw_text(c, f['display'], PHONE, left, BLEED + SAFE + 0.6, 15.5, ink, -0.02)


def back(c, pal, f, url, placeholder):
    ink = pal['ink']
    c.setFillColor(pal['orange'])
    c.rect(0, 0, PAGE_W * MM, PAGE_H * MM, stroke=0, fill=1)

    # White panel with the code, right side
    panel = 29.0
    px = PAGE_W - BLEED - SAFE - panel
    py = (PAGE_H - panel) / 2
    c.setFillColor(pal['white'])
    c.roundRect(px * MM, py * MM, panel * MM, panel * MM, 2.6 * MM, stroke=0, fill=1)
    quiet = 3.0
    draw_qr(c, url, px + quiet, py + quiet, panel - 2 * quiet, ink)

    if placeholder:
        c.saveState()
        c.translate((px + panel / 2) * MM, (py + panel / 2) * MM)
        c.rotate(-24)
        c.setFillColor(ink)
        c.rect(-19 * MM, -3.3 * MM, 38 * MM, 6.6 * MM, stroke=0, fill=1)
        draw_text(c, f['sans'], 'PLACEHOLDER', 0, -1.35, 10.5, pal['white'], 0.12, anchor='middle')
        c.restoreState()

    left = BLEED + SAFE
    top = PAGE_H - BLEED - SAFE
    size = 21.0
    cap = size * 0.70 / MM
    draw_text(c, f['display'], 'Scan to see', left, top - cap, size, ink, -0.035)
    draw_text(c, f['display'], 'the projects.', left, top - cap - 7.4, size, ink, -0.035)

    # Amharic line, set word by word (the Ethiopic font file has no Latin glyphs)
    x, y, am_size = left, top - cap - 15.2, 10.2
    for word in TAGLINE_AM.split(' '):
        x += draw_text(c, f['ethiopic'], word, x, y, am_size, ink) + am_size * 0.30 / MM

    draw_text(c, f['sans'], 'TikTok  ' + TIKTOK, left, BLEED + SAFE + 5.6, 8.4, ink)
    draw_text(c, f['display'], PHONE, left, BLEED + SAFE + 0.4, 11.5, ink, -0.01)


def build(path, mode, url, placeholder):
    pal = PALETTES[mode]
    faces = {'display': Face('display-800.ttf'), 'sans': Face('sans-700.ttf'), 'ethiopic': Face('ethiopic-800.ttf')}
    c = canvas.Canvas(str(path), pagesize=(PAGE_W * MM, PAGE_H * MM))
    c.setTitle('Intisar Realtor business card' + (' (PROOF, QR placeholder)' if placeholder else ''))
    front(c, pal, faces)
    c.showPage()
    back(c, pal, faces, url, placeholder)
    c.showPage()
    c.save()

    # Tell the printer where to cut and where the bleed ends.
    reader, writer = PdfReader(str(path)), PdfWriter()
    for page in reader.pages:
        box = lambda inset: ArrayObject([FloatObject(round(v, 3)) for v in
                                         (inset * MM, inset * MM, (PAGE_W - inset) * MM, (PAGE_H - inset) * MM)])
        page[NameObject('/TrimBox')] = box(BLEED)
        page[NameObject('/BleedBox')] = box(0)
        writer.add_page(page)
    if reader.metadata:
        writer.add_metadata(dict(reader.metadata))
    with open(path, 'wb') as fh:
        writer.write(fh)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', help='Website address for the QR code. Leave out for a placeholder proof.')
    ap.add_argument('--out', default=str(HERE / 'out'))
    ap.add_argument('--name', help='File name stem (default depends on proof/final).')
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    placeholder = not args.url
    url = args.url or 'PLACEHOLDER: the website address is not set yet'
    stem = args.name or ('intisar-card-PROOF' if placeholder else 'intisar-card')
    build(out / f'{stem}-print-cmyk.pdf', 'cmyk', url, placeholder)
    build(out / f'{stem}-screen-rgb.pdf', 'rgb', url, placeholder)
    print('wrote', out / f'{stem}-print-cmyk.pdf', 'and', out / f'{stem}-screen-rgb.pdf')

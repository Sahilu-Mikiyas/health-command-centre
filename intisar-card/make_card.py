#!/usr/bin/env python3
"""
Intisar Realtor business card: four design options.

Every option is drawn as vector art straight into a print PDF:
  - trim size 90 x 50 mm (option D is upright: 50 x 90 mm), 3 mm bleed on every side
  - CMYK colours, all lettering converted to outlines (no font problems at the printer)
  - TrimBox and BleedBox set, no line thinner than 0.12 mm, lettering 5 mm inside the cut

Usage:
  python3 make_card.py --all                      # proofs of all four, QR marked as a placeholder
  python3 make_card.py --design ivory             # one proof
  python3 make_card.py --design ivory --url https://…   # final file: QR opens that address
  python3 make_card.py --sheet                    # one picture comparing the options

Preview pictures are rendered from a screen-colour (RGB) twin of the same drawing.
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
BLEED = 3.0
SAFE = 5.0  # lettering stays this far inside the cut line

NAME = 'Intisar'
ROLE = 'REALTOR'
PHONE = '0922 914 218'
TIKTOK = '@intisar_realtor'
TAG = ('Talk to me ', 'before', ' you buy.')        # the middle word is set in italic
TAGLINE_AM = 'ከመግዛትዎ በፊት ያናግሩኝ።'
SCAN = ('Scan to see', 'the projects.')
PHOTO = HERE.parent / 'intisar-site' / 'public' / 'intisar-1080.jpg'   # used whole, never retouched

# ---------------------------------------------------------------- colours


def rgb(hex_):
    return Color(int(hex_[1:3], 16) / 255, int(hex_[3:5], 16) / 255, int(hex_[5:7], 16) / 255)


PALETTES = {
    # C, M, Y, K (0-1). Small lettering and QR codes use few inks so they stay sharp in print.
    'cmyk': {
        'white': CMYKColor(0, 0, 0, 0),
        'ivory': CMYKColor(0, 0.02, 0.05, 0),
        'sand': CMYKColor(0, 0.03, 0.09, 0.05),
        'ink': CMYKColor(0, 0, 0, 1),
        'forest': CMYKColor(0.82, 0.38, 0.72, 0.48),
        'deep': CMYKColor(0.85, 0.45, 0.75, 0.65),
        'sage': CMYKColor(0.14, 0.03, 0.16, 0),
        'peach': CMYKColor(0, 0.12, 0.18, 0),
        'apricot': CMYKColor(0, 0.40, 0.52, 0),
        'clay': CMYKColor(0.18, 0.76, 0.95, 0.06),
        'orange': CMYKColor(0, 0.70, 0.95, 0),
        'fade1': CMYKColor(0, 0.04, 0.05, 0),
        'fade2': CMYKColor(0, 0.25, 0.38, 0),
        'fade3': CMYKColor(0, 0.52, 0.74, 0),
        # Minimal set: one ink only. "black" is a rich black for large solid areas.
        'k': CMYKColor(0, 0, 0, 1),
        'black': CMYKColor(0.60, 0.40, 0.40, 1),
        'cotton': CMYKColor(0, 0.01, 0.03, 0),
        # LED billboard: warm light around the screen, and a faint warm edge on the screen itself
        'glow': CMYKColor(0, 0.36, 0.52, 0),
        'glowmid': CMYKColor(0, 0.12, 0.19, 0),
        'screenedge': CMYKColor(0, 0.07, 0.10, 0),
        'grey': CMYKColor(0, 0, 0, 0.34),
        'nightline': CMYKColor(0, 0.01, 0.03, 0),
        'nightglow': CMYKColor(0, 0.50, 0.80, 0),
        'nightmid': CMYKColor(0.30, 0.62, 0.85, 0.52),
    },
    # Screen twins. The orange and its fade are sampled from her profile picture.
    'rgb': {
        'white': rgb('#FFFFFF'), 'ivory': rgb('#FBF7F0'), 'sand': rgb('#F2EADD'), 'ink': rgb('#1D2B25'),
        'forest': rgb('#1E4A3B'), 'deep': rgb('#153529'), 'sage': rgb('#DCE6DA'), 'peach': rgb('#FAE1CF'),
        'apricot': rgb('#F3A77C'), 'clay': rgb('#BF5327'), 'orange': rgb('#F76921'),
        'fade1': rgb('#FEF3EF'), 'fade2': rgb('#FFBE9E'), 'fade3': rgb('#F78748'),
        'k': rgb('#141414'), 'black': rgb('#111111'), 'cotton': rgb('#FBF9F4'),
        'glow': rgb('#FBB587'), 'glowmid': rgb('#FCE2CF'), 'screenedge': rgb('#FDEEE3'),
        'nightglow': rgb('#F7964A'), 'nightmid': rgb('#5E3A1E'),
        'grey': rgb('#B4B1AB'), 'nightline': rgb('#FBF9F4'),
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
        self.cap = self.tt['OS/2'].sCapHeight / self.upm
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


def draw_run(c, parts, x, y, anchor='start'):
    """Several pieces on one line. parts = [(face, text, size_pt, colour), …]."""
    total = sum(text_width(f, t, s) for f, t, s, _ in parts)
    if anchor == 'middle':
        x -= total / 2
    elif anchor == 'end':
        x -= total
    for face, text, size, colour in parts:
        x += draw_text(c, face, text, x, y, size, colour)
    return total


def draw_words(c, face, text, x, y, size_pt, fill, anchor='start'):
    """Amharic line, set word by word (the Ethiopic font file has no space glyph)."""
    gap = size_pt * 0.30 / MM
    words = text.split(' ')
    total = sum(text_width(face, w, size_pt) for w in words) + gap * (len(words) - 1)
    if anchor == 'middle':
        x -= total / 2
    for word in words:
        x += draw_text(c, face, word, x, y, size_pt, fill) + gap
    return total


def fit_size(face, text, width_mm, tracking=0.0):
    """Font size in pt that makes the text exactly this wide."""
    return 100 * width_mm / text_width(face, text, 100, tracking)


def cap_mm(face, size_pt):
    return face.cap * size_pt / MM


def diamond(c, x, y, half, colour):
    c.saveState()
    c.translate(x * MM, y * MM)
    c.rotate(45)
    c.setFillColor(colour)
    c.rect(-half * MM, -half * MM, 2 * half * MM, 2 * half * MM, stroke=0, fill=1)
    c.restoreState()


def rule(c, x0, x1, y, colour, w=0.25):
    c.setStrokeColor(colour)
    c.setLineWidth(w * MM)
    c.setLineCap(1)
    c.line(x0 * MM, y * MM, x1 * MM, y * MM)


def role_line(c, f, x, y, text_colour, dot_colour, anchor='start', size=8.4):
    """Small diamond + REALTOR in spaced capitals."""
    w = text_width(f['sans'], ROLE, size, 0.2)
    total = 3.3 + w
    if anchor == 'middle':
        x -= total / 2
    diamond(c, x + 1.1, y + size * 0.36 / MM, 0.78, dot_colour)
    draw_text(c, f['sans'], ROLE, x + 3.3, y, size, text_colour, 0.2)


# ---------------------------------------------------------------- the building drawings


class Sketch:
    """Line drawing in an architect's hand: corners overshoot, one side is hatched."""

    def __init__(self, c, colour, seed=7, wk=1.0):
        self.c, self.colour, self.rnd, self.wk = c, colour, random.Random(seed), wk

    def line(self, x1, y1, x2, y2, w=0.22, over=0.0):
        if over:
            d = math.hypot(x2 - x1, y2 - y1) or 1
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            a, b = over * self.rnd.uniform(0.5, 1.3), over * self.rnd.uniform(0.5, 1.3)
            x1, y1, x2, y2 = x1 - ux * a, y1 - uy * a, x2 + ux * b, y2 + uy * b
        self.c.setStrokeColor(self.colour)
        self.c.setLineWidth(max(w, 0.12) * self.wk * MM)     # never thinner than 0.12 mm on paper
        self.c.setLineCap(1)
        self.c.line(x1 * MM, y1 * MM, x2 * MM, y2 * MM)

    def box(self, x0, y0, x1, y1, w=0.22, over=0.45, bottom=True):
        self.line(x0, y0, x0, y1, w, over)
        self.line(x1, y0, x1, y1, w, over)
        self.line(x0, y1, x1, y1, w, over)
        if bottom:
            self.line(x0, y0, x1, y0, w, over)

    def fill(self, x0, y0, x1, y1):
        self.c.setFillColor(self.colour)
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

    def crane(self, mast, jib, ground, reach=9.6, back=4.6):
        s = self
        s.line(mast - 0.45, ground, mast - 0.45, jib, 0.16)
        s.line(mast + 0.45, ground, mast + 0.45, jib, 0.16)
        y, flip = ground + 5.0, False
        while y < jib - 1:
            a, b = (mast - 0.45, mast + 0.45) if flip else (mast + 0.45, mast - 0.45)
            s.line(a, y, b, y + 1.3, 0.12)
            y, flip = y + 1.3, not flip
        s.line(mast - back, jib, mast + reach, jib, 0.24, 0.2)
        s.line(mast, jib, mast, jib + 2.6, 0.18)
        s.line(mast, jib + 2.6, mast + reach, jib, 0.12)
        s.line(mast, jib + 2.6, mast - back, jib, 0.12)
        s.fill(mast - back - 0.3, jib - 1.5, mast - back + 1.4, jib)
        s.line(mast + reach * 0.7, jib, mast + reach * 0.7, jib - 5.6, 0.12)
        s.box(mast + reach * 0.7 - 0.5, jib - 6.6, mast + reach * 0.7 + 0.5, jib - 5.6, 0.14, 0)


def draw_skyline(c, colour, dx=0.0, dy=0.0, scale=1.0, seed=7):
    """The detailed cluster of six buildings with a crane. Native size: x 47-98 mm, 47 mm tall."""
    c.saveState()
    c.translate(dx * MM, dy * MM)
    c.scale(scale, scale)
    s = Sketch(c, colour, seed, wk=1 / scale)
    ground = -1.0  # below the cut, so the buildings run off the bottom edge

    # 1. Low block with shop fronts
    x0, x1, top = 47.0, 53.2, 14.0
    s.box(x0, ground, x1, top, bottom=False)
    s.line(x0, 8.4, x1, 8.4, 0.18, 0.3)
    s.line(x0 - 0.5, 7.4, x1 + 0.5, 7.4, 0.3)
    for x in (x0 + 2.05, x0 + 4.15):
        s.line(x, ground, x, 7.4, 0.15)
    s.windows(x0 + 0.5, 9.2, x1 - 0.5, 13.3, 3, 1, lit=0.34)
    s.hatch(x1 - 1.6, 8.4, x1, top)

    # 2. Mid tower, window grid
    x0, x1, top = 54.0, 61.8, 28.0
    s.box(x0, ground, x1, top, bottom=False)
    s.windows(x0 + 0.7, 3.6, x1 - 2.4, 26.6, 3, 9)
    s.hatch(x1 - 2.0, ground, x1, top)
    s.box(x0 + 1.2, top, x0 + 3.6, top + 1.5, 0.18, 0.25, bottom=False)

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
        s.line(x, done, x, top, 0.2, 0.4)
    fy = done
    while fy < top - 0.5:
        fy += 3.375
        s.line(x0, fy, x1, fy, 0.2, 0.4)
    s.line(x0, done, x0 + (x1 - x0) / 3, done + 3.375, 0.12)
    s.line(x0 + (x1 - x0) / 3, done, x0, done + 3.375, 0.12)
    s.crane(81.2, 43.2, ground)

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
    c.restoreState()


def draw_panorama(c, colour, x0, x1, ground, low, high, seed=11, crane_at=None):
    """A quiet, wide row of simple outline buildings for the bottom edge of a card."""
    s = Sketch(c, colour, seed)
    rnd = random.Random(seed)
    x, i = x0, 0
    while x < x1:
        w = rnd.uniform(3.4, 6.4)
        h = rnd.uniform(low, high)
        top = ground + h
        s.box(x, ground, x + w, top, 0.22, 0.35, bottom=False)
        kind = rnd.choice(['floors', 'grid', 'fins', 'plain', 'floors'])
        if kind == 'floors':
            fy = ground + 4.6
            while fy < top - 0.8:
                s.line(x + 0.6, fy, x + w - 0.6, fy, 0.13)
                fy += 1.5
        elif kind == 'grid':
            cols = 2 if w < 4.6 else 3
            rows = max(1, int((h - 5.2) / 1.9))
            s.windows(x + 0.5, ground + 4.4, x + w - 0.5, ground + 4.4 + rows * 1.9, cols, rows, lit=0.25, w=0.13)
        elif kind == 'fins':
            for k in range(1, 4):
                s.line(x + k * w / 4, ground, x + k * w / 4, top - 0.6, 0.13)
        if rnd.random() < 0.35 and h > low + 1.5:
            s.box(x + w * 0.25, top, x + w * 0.75, top + 1.1, 0.18, 0.2, bottom=False)
            if rnd.random() < 0.5:
                s.line(x + w / 2, top + 1.1, x + w / 2, top + 3.2, 0.15)
        if crane_at is not None and i == crane_at:
            s.crane(x + w + 1.3, top + 5.2, ground, reach=6.4, back=3.2)
            x += 2.4
        x += w + rnd.uniform(0.35, 0.9)
        i += 1


# ---------------------------------------------------------------- QR code


def draw_qr(c, data, x, y, size, colour):
    """Dark squares only, as one single shape, so no hairlines appear between them."""
    matrix = [list(row) for row in segno.make(data, error='m', micro=False).matrix]
    n = len(matrix)
    m = size / n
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
    c.setFillColor(colour)
    c.drawPath(path, stroke=0, fill=1, fillMode=FILL_NON_ZERO)


def qr_panel(c, pal, f, x, y, panel, url, placeholder, code='ink', border=None):
    """White rounded panel with the code. x, y = lower-left corner in mm."""
    c.setFillColor(pal['white'])
    c.roundRect(x * MM, y * MM, panel * MM, panel * MM, 2.6 * MM, stroke=0, fill=1)
    if border:
        c.setStrokeColor(pal[border])
        c.setLineWidth(0.3 * MM)
        c.roundRect(x * MM, y * MM, panel * MM, panel * MM, 2.6 * MM, stroke=1, fill=0)
    quiet = 3.0
    draw_qr(c, url, x + quiet, y + quiet, panel - 2 * quiet, pal[code])
    if placeholder:
        c.saveState()
        c.translate((x + panel / 2) * MM, (y + panel / 2) * MM)
        c.rotate(-24)
        c.setFillColor(pal['ink'])
        c.rect(-19 * MM, -3.3 * MM, 38 * MM, 6.6 * MM, stroke=0, fill=1)
        draw_text(c, f['sans'], 'PLACEHOLDER', 0, -1.35, 10.5, pal['white'], 0.12, anchor='middle')
        c.restoreState()


def flood(c, colour, pw, ph):
    c.setFillColor(colour)
    c.rect(0, 0, pw * MM, ph * MM, stroke=0, fill=1)


def tagline(c, f, x, y, size, colour, accent, anchor='start'):
    return draw_run(c, [(f['serif'], TAG[0], size, colour), (f['italic'], TAG[1], size, accent),
                        (f['serif'], TAG[2], size, colour)], x, y, anchor)


# ---------------------------------------------------------------- Option A: orange fade (her idea, new lettering)


def fade_front(c, pal, f, pw, ph):
    ink = pal['ink']
    c.saveState()
    clip = c.beginPath()
    clip.rect(0, 0, pw * MM, ph * MM)
    c.clipPath(clip, stroke=0, fill=0)
    c.linearGradient(0, ph * MM, 0, 0,
                     [pal['white'], pal['white'], pal['fade1'], pal['fade2'], pal['fade3'], pal['orange'], pal['orange']],
                     [0, 0.12, 0.2, 0.4, 0.58, 0.76, 1])
    c.restoreState()
    draw_skyline(c, ink)

    left, top = BLEED + SAFE, ph - BLEED - SAFE
    size = fit_size(f['serif'], NAME, 33.0, -0.01)
    base = top - cap_mm(f['serif'], size)
    draw_text(c, f['serif'], NAME, left, base, size, ink, -0.01)
    role_line(c, f, left, base - 5.6, ink, pal['orange'])
    tagline(c, f, left, base - 12.4, 9.6, ink, ink)
    draw_text(c, f['serif'], PHONE, left, BLEED + SAFE + 0.6, 15.0, ink, 0.01)


def fade_back(c, pal, f, pw, ph, url, placeholder):
    ink = pal['ink']
    flood(c, pal['orange'], pw, ph)
    panel = 29.0
    qr_panel(c, pal, f, pw - BLEED - SAFE - panel, (ph - panel) / 2, panel, url, placeholder)
    left, top = BLEED + SAFE, ph - BLEED - SAFE
    size = 19.5
    y = top - cap_mm(f['serif'], size)
    draw_text(c, f['serif'], SCAN[0], left, y, size, ink, -0.01)
    draw_text(c, f['serif'], SCAN[1], left, y - 7.6, size, ink, -0.01)
    draw_words(c, f['eth'], TAGLINE_AM, left, y - 15.6, 10.0, ink)
    draw_text(c, f['sans'], 'TikTok  ' + TIKTOK, left, BLEED + SAFE + 5.8, 8.4, ink)
    draw_text(c, f['serif'], PHONE, left, BLEED + SAFE + 0.4, 11.5, ink, 0.01)


# ---------------------------------------------------------------- Option B: ivory sketch


def ivory_front(c, pal, f, pw, ph):
    forest, ink = pal['forest'], pal['ink']
    flood(c, pal['ivory'], pw, ph)
    draw_skyline(c, forest)

    left, top = BLEED + SAFE, ph - BLEED - SAFE
    size = fit_size(f['serif'], NAME, 33.0, -0.01)
    base = top - cap_mm(f['serif'], size)
    draw_text(c, f['serif'], NAME, left, base, size, forest, -0.01)
    role_line(c, f, left, base - 5.6, ink, pal['orange'])
    tagline(c, f, left, base - 12.4, 9.6, ink, pal['clay'])
    rule(c, left, left + 12, BLEED + SAFE + 6.4, forest, 0.3)
    draw_text(c, f['serif'], PHONE, left, BLEED + SAFE + 0.6, 15.0, forest, 0.01)


def ivory_back(c, pal, f, pw, ph, url, placeholder):
    ivory = pal['ivory']
    flood(c, pal['deep'], pw, ph)
    panel = 29.0
    qr_panel(c, pal, f, pw - BLEED - SAFE - panel, (ph - panel) / 2, panel, url, placeholder, code='deep')
    left, top = BLEED + SAFE, ph - BLEED - SAFE
    size = 19.5
    y = top - cap_mm(f['serif'], size)
    draw_text(c, f['serif'], SCAN[0], left, y, size, ivory, -0.01)
    draw_text(c, f['serif'], SCAN[1], left, y - 7.6, size, ivory, -0.01)
    draw_words(c, f['eth'], TAGLINE_AM, left, y - 15.6, 10.0, pal['apricot'])
    draw_text(c, f['sans'], 'TikTok  ' + TIKTOK, left, BLEED + SAFE + 5.8, 8.4, ivory)
    draw_text(c, f['serif'], PHONE, left, BLEED + SAFE + 0.4, 11.5, ivory, 0.01)


# ---------------------------------------------------------------- Option C: deep forest, centred


def forest_front(c, pal, f, pw, ph):
    ivory, apricot = pal['ivory'], pal['apricot']
    flood(c, pal['deep'], pw, ph)
    draw_panorama(c, ivory, -1.0, pw + 1.0, -1.0, 7.0, 15.5, seed=5, crane_at=9)

    mid = pw / 2
    size = fit_size(f['serif'], NAME, 39.0, -0.01)
    base = ph - BLEED - SAFE - 1.2 - cap_mm(f['serif'], size)
    draw_text(c, f['serif'], NAME, mid, base, size, ivory, -0.01, anchor='middle')
    role_line(c, f, mid, base - 5.9, ivory, apricot, anchor='middle')
    draw_text(c, f['serif'], PHONE, mid, base - 13.2, 13.0, apricot, 0.01, anchor='middle')


def forest_back(c, pal, f, pw, ph, url, placeholder):
    forest, ink = pal['forest'], pal['ink']
    flood(c, pal['ivory'], pw, ph)
    panel = 29.0
    qr_panel(c, pal, f, pw - BLEED - SAFE - panel, (ph - panel) / 2, panel, url, placeholder, code='deep', border='forest')
    left, top = BLEED + SAFE, ph - BLEED - SAFE
    size = 19.5
    y = top - cap_mm(f['serif'], size)
    draw_text(c, f['serif'], SCAN[0], left, y, size, forest, -0.01)
    draw_text(c, f['serif'], SCAN[1], left, y - 7.6, size, forest, -0.01)
    tagline(c, f, left, y - 15.2, 9.6, ink, pal['clay'])
    draw_words(c, f['eth'], TAGLINE_AM, left, y - 20.6, 9.4, ink)
    draw_text(c, f['sans'], 'TikTok  ' + TIKTOK, left, BLEED + SAFE + 0.6, 8.4, ink)


# ---------------------------------------------------------------- Option D: upright card with her photo


def arch_path(c, x, y, w, h):
    """Rectangle with a round top. x, y = lower-left corner in mm."""
    r = w / 2
    p = c.beginPath()
    p.moveTo(x * MM, y * MM)
    p.lineTo(x * MM, (y + h - r) * MM)
    p.arcTo(x * MM, (y + h - 2 * r) * MM, (x + w) * MM, (y + h) * MM, 180, -180)
    p.lineTo((x + w) * MM, y * MM)
    p.close()
    return p


def portrait_front(c, pal, f, pw, ph):
    forest, ink = pal['forest'], pal['ink']
    flood(c, pal['ivory'], pw, ph)
    mid = pw / 2

    # Her whole photo in an arch. The arch only rounds off empty backdrop; she is never cut.
    side = 40.0
    px, py = mid - side / 2, ph - BLEED - SAFE - side
    c.setStrokeColor(forest)
    c.setLineWidth(0.3 * MM)
    c.drawPath(arch_path(c, px - 1.3, py - 1.3, side + 2.6, side + 2.6), stroke=1, fill=0)
    c.saveState()
    c.clipPath(arch_path(c, px, py, side, side), stroke=0, fill=0)
    c.drawImage(str(PHOTO), px * MM, py * MM, side * MM, side * MM)
    c.restoreState()

    size = fit_size(f['serif'], NAME, 27.0, -0.01)
    base = py - 4.6 - cap_mm(f['serif'], size)
    draw_text(c, f['serif'], NAME, mid, base, size, forest, -0.01, anchor='middle')
    role_line(c, f, mid, base - 5.2, ink, pal['orange'], anchor='middle', size=8.0)
    tagline(c, f, mid, base - 11.4, 8.8, ink, pal['clay'], anchor='middle')
    rule(c, mid - 6, mid + 6, base - 15.2, forest, 0.3)
    draw_text(c, f['serif'], PHONE, mid, BLEED + SAFE + 1.6, 13.5, forest, 0.01, anchor='middle')


def portrait_back(c, pal, f, pw, ph, url, placeholder):
    ivory = pal['ivory']
    flood(c, pal['deep'], pw, ph)
    draw_panorama(c, ivory, -1.0, pw + 1.0, -1.0, 7.0, 15.0, seed=23, crane_at=5)
    mid = pw / 2
    size = 15.5
    y = ph - BLEED - SAFE - cap_mm(f['serif'], size)
    draw_text(c, f['serif'], SCAN[0], mid, y, size, ivory, -0.01, anchor='middle')
    draw_text(c, f['serif'], SCAN[1], mid, y - 6.2, size, ivory, -0.01, anchor='middle')
    panel = 30.0
    py = y - 6.2 - 5.0 - panel
    qr_panel(c, pal, f, mid - panel / 2, py, panel, url, placeholder, code='deep')
    am = TAGLINE_AM.split(' ')
    draw_words(c, f['eth'], ' '.join(am[:2]), mid, py - 6.6, 9.6, pal['apricot'], anchor='middle')
    draw_words(c, f['eth'], ' '.join(am[2:]), mid, py - 11.4, 9.6, pal['apricot'], anchor='middle')
    draw_text(c, f['sans'], 'TikTok  ' + TIKTOK, mid, py - 17.2, 8.0, ivory, anchor='middle')



# ---------------------------------------------------------------- Minimal set (E to H)
# One lettering colour per side. No coloured words, no pictures, lots of empty space.
# What makes these feel expensive is the paper and finish, so see the notes in the sheet.


def qr_plain(c, pal, f, x, y, size, url, placeholder, colour, band='k', band_text='cotton'):
    """The code straight on the card, no panel. x, y = lower-left corner in mm."""
    draw_qr(c, url, x, y, size, pal[colour])
    if placeholder:
        c.saveState()
        c.translate((x + size / 2) * MM, (y + size / 2) * MM)
        c.rotate(-24)
        c.setFillColor(pal[band])
        c.rect(-15.5 * MM, -2.7 * MM, 31 * MM, 5.4 * MM, stroke=0, fill=1)
        draw_text(c, f['sans'], 'PLACEHOLDER', 0, -1.1, 8.6, pal[band_text], 0.12, anchor='middle')
        c.restoreState()


def centred_name(c, f, pw, ph, colour, name_w=37.0, on_dark=False):
    """INTISAR in spaced capitals, a short hairline, REALTOR beneath. Nothing else."""
    cx, cy = pw / 2, ph / 2
    track = 0.30
    face = f['sturdy'] if on_dark else f['fine']
    small = f['sans'] if on_dark else f['caps']
    size = fit_size(face, NAME.upper(), name_w, track)
    # optical centring: spaced capitals carry trailing space, so nudge right by half a gap
    nudge = track * size / MM / 2
    draw_text(c, face, NAME.upper(), cx + nudge, cy + 1.4, size, colour, track, anchor='middle')
    rule(c, cx - 4.0, cx + 4.0, cy - 2.4, colour, 0.28 if on_dark else 0.2)
    rsize, rtrack = (8.2, 0.36) if on_dark else (7.6, 0.38)
    draw_text(c, small, ROLE, cx + rtrack * rsize / MM / 2, cy - 6.7, rsize, colour, rtrack, anchor='middle')


def details_block(c, f, pw, ph, colour, on_dark=False):
    """Back, left side: a small label at the top, phone and TikTok at the bottom."""
    left = BLEED + SAFE
    small, size = (f['sans'], 8.0) if on_dark else (f['caps'], 7.5)
    draw_text(c, small, 'SCAN FOR PROJECTS AND PRICES', left, ph - BLEED - SAFE - 2.7, size, colour, 0.2 if not on_dark else 0.16)
    draw_text(c, f['sturdy'], PHONE, left, BLEED + SAFE + 5.4, 12.6, colour, 0.02)
    draw_text(c, small, 'TIKTOK  ' + TIKTOK.upper(), left, BLEED + SAFE + 0.3, size, colour, 0.14 if not on_dark else 0.1)


def cotton_front(c, pal, f, pw, ph):
    flood(c, pal['cotton'], pw, ph)
    centred_name(c, f, pw, ph, pal['k'])


def cotton_back(c, pal, f, pw, ph, url, placeholder):
    flood(c, pal['cotton'], pw, ph)
    details_block(c, f, pw, ph, pal['k'])
    size = 19.0
    qr_plain(c, pal, f, pw - BLEED - SAFE - size, BLEED + SAFE, size, url, placeholder, 'k')


def noir_front(c, pal, f, pw, ph):
    flood(c, pal['black'], pw, ph)
    centred_name(c, f, pw, ph, pal['cotton'], name_w=39.0, on_dark=True)


def noir_back(c, pal, f, pw, ph, url, placeholder):
    flood(c, pal['black'], pw, ph)
    details_block(c, f, pw, ph, pal['cotton'], on_dark=True)
    panel, quiet = 23.0, 2.2
    x, y = pw - BLEED - SAFE - panel, BLEED + SAFE
    c.setFillColor(pal['cotton'])
    c.rect(x * MM, y * MM, panel * MM, panel * MM, stroke=0, fill=1)
    qr_plain(c, pal, f, x + quiet, y + quiet, panel - 2 * quiet, url, placeholder, 'k')


def one_line_city(c, colour, pw, base, seed=5, w=0.22, k=1.0):
    """A city in a single unbroken line: up, across, down, along. No windows, no shading.
    k makes the buildings smaller (for the arched window)."""
    rnd = random.Random(seed)
    pts = [(-1.5, base)]
    x = -1.5
    while x < pw + 1.5:
        gap = rnd.uniform(0.9, 2.2) * k
        width = rnd.uniform(3.0, 6.2) * k
        h = rnd.uniform(3.2, 11.5) * k
        x += gap
        pts += [(x, base), (x, base + h)]
        if rnd.random() < 0.4 and width > 4 * k:        # a stepped top
            step = rnd.uniform(1.0, 2.0) * k
            inset = width * rnd.uniform(0.22, 0.34)
            pts += [(x + inset, base + h), (x + inset, base + h + step),
                    (x + width - inset, base + h + step), (x + width - inset, base + h)]
        x += width
        pts += [(x, base + h), (x, base)]
    pts.append((pw + 1.5, base))
    path = c.beginPath()
    path.moveTo(pts[0][0] * MM, pts[0][1] * MM)
    for px, py in pts[1:]:
        path.lineTo(px * MM, py * MM)
    c.setStrokeColor(colour)
    c.setLineWidth(w * MM)
    c.setLineJoin(0)
    c.setLineCap(0)
    c.drawPath(path, stroke=1, fill=0)


def line_front(c, pal, f, pw, ph):
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)
    one_line_city(c, k, pw, BLEED + 6.5)
    left = BLEED + SAFE
    size = 25.0
    base = ph - BLEED - SAFE - cap_mm(f['fine'], size)
    draw_text(c, f['fine'], NAME, left, base, size, k, -0.005)
    draw_text(c, f['caps'], ROLE, left + 0.3, base - 5.4, 7.6, k, 0.38)


def line_back(c, pal, f, pw, ph, url, placeholder):
    cotton_back(c, pal, f, pw, ph, url, placeholder)


def field_front(c, pal, f, pw, ph):
    # Her orange as one flat field (no fade), lettering in black only.
    flood(c, pal['orange'], pw, ph)
    centred_name(c, f, pw, ph, pal['k'])


def field_back(c, pal, f, pw, ph, url, placeholder):
    cotton_back(c, pal, f, pw, ph, url, placeholder)



# ---------------------------------------------------------------- Luxury take on the first idea (I to K)
# Mikiyas's original idea (the warm orange fade from her profile picture, building drawings,
# her name, her phone, a QR code) set with the restraint of the minimal set:
# one lettering colour (black), spaced capitals, plenty of empty space.


def fade_fill(c, pal, y0, y1, clip):
    """Her white-to-orange fade between y1 (top, white) and y0 (bottom, orange), inside a clip path."""
    c.saveState()
    c.clipPath(clip, stroke=0, fill=0)
    c.linearGradient(0, y1 * MM, 0, y0 * MM,
                     [pal['white'], pal['white'], pal['fade1'], pal['fade2'], pal['fade3'], pal['orange'], pal['orange']],
                     [0, 0.12, 0.2, 0.4, 0.58, 0.76, 1])
    c.restoreState()


def page_rect(c, pw, ph):
    p = c.beginPath()
    p.rect(0, 0, pw * MM, ph * MM)
    return p


def name_block(c, f, x, y, colour, name_w, align='middle'):
    """INTISAR in spaced capitals with a short hairline and REALTOR beneath. y = name baseline."""
    track = 0.30
    size = fit_size(f['fine'], NAME.upper(), name_w, track)
    rsize, rtrack = 7.6, 0.38
    if align == 'middle':
        draw_text(c, f['fine'], NAME.upper(), x + track * size / MM / 2, y, size, colour, track, anchor='middle')
        rule(c, x - 4.0, x + 4.0, y - 3.8, colour, 0.2)
        draw_text(c, f['caps'], ROLE, x + rtrack * rsize / MM / 2, y - 8.0, rsize, colour, rtrack, anchor='middle')
    else:
        draw_text(c, f['fine'], NAME.upper(), x, y, size, colour, track)
        rule(c, x + 0.2, x + 8.2, y - 3.8, colour, 0.2)
        draw_text(c, f['caps'], ROLE, x + 0.2, y - 8.0, rsize, colour, rtrack)
    return size


def centred_back(c, pal, f, pw, ph, url, placeholder):
    """Back with the code in the middle and one quiet line beneath it."""
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)
    size = 20.0
    qr_plain(c, pal, f, (pw - size) / 2, ph / 2 - size / 2 + 3.6, size, url, placeholder, 'k')
    label, lsize, ltrack = 'SCAN FOR PROJECTS AND PRICES', 7.5, 0.2
    draw_text(c, f['caps'], label, pw / 2 + ltrack * lsize / MM / 2, ph / 2 - size / 2 - 1.6, lsize, k, ltrack, anchor='middle')
    handle, hsize, htrack = 'TIKTOK  ' + TIKTOK.upper(), 7.5, 0.14
    draw_text(c, f['caps'], handle, pw / 2 + htrack * hsize / MM / 2, BLEED + SAFE + 0.3, hsize, k, htrack, anchor='middle')


def fadelux_front(c, pal, f, pw, ph):
    # The fade across the whole card, her name in the light part, a city in one line along the foot.
    k = pal['k']
    fade_fill(c, pal, 0, ph, page_rect(c, pw, ph))
    one_line_city(c, k, pw, BLEED + 5.0)
    name_block(c, f, pw / 2, ph / 2 + 6.6, k, 37.0)


def fadelux_back(c, pal, f, pw, ph, url, placeholder):
    cotton_back(c, pal, f, pw, ph, url, placeholder)


def fadesketch_front(c, pal, f, pw, ph, phone=True):
    # The fade with the hand-drawn buildings from the first proof, smaller and quieter, all in black.
    k = pal['k']
    fade_fill(c, pal, 0, ph, page_rect(c, pw, ph))
    scale = 0.80
    draw_skyline(c, k, dx=(pw + 2.0) - 98.0 * scale, dy=0.0, scale=scale)
    left = BLEED + SAFE
    size = fit_size(f['fine'], NAME.upper(), 30.0, 0.30)
    name_block(c, f, left, ph - BLEED - SAFE - cap_mm(f['fine'], size), k, 30.0, align='start')
    if phone:
        draw_text(c, f['sturdy'], PHONE, left, BLEED + SAFE + 0.4, 12.2, k, 0.02)


def fadesketch_front_clean(c, pal, f, pw, ph):
    """The same front without the phone number: name and drawing only. The number is on the back."""
    fadesketch_front(c, pal, f, pw, ph, phone=False)


def fadesketch_back(c, pal, f, pw, ph, url, placeholder):
    centred_back(c, pal, f, pw, ph, url, placeholder)


def window_front(c, pal, f, pw, ph):
    # A warm-white card with one arched window: the fade and a one-line city inside it.
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)
    aw, ah = 21.0, ph - 2 * (BLEED + SAFE)
    ax, ay = BLEED + SAFE, BLEED + SAFE
    fade_fill(c, pal, ay, ay + ah, arch_path(c, ax, ay, aw, ah))
    c.saveState()
    c.clipPath(arch_path(c, ax, ay, aw, ah), stroke=0, fill=0)
    one_line_city(c, k, pw, ay + 2.4, seed=9, w=0.2, k=0.5)
    c.restoreState()
    c.setStrokeColor(k)
    c.setLineWidth(0.2 * MM)
    c.drawPath(arch_path(c, ax, ay, aw, ah), stroke=1, fill=0)

    x = ax + aw + 8.0
    size = fit_size(f['fine'], NAME.upper(), 33.0, 0.30)
    name_block(c, f, x, ph - BLEED - SAFE - cap_mm(f['fine'], size) - 2.0, k, 33.0, align='start')
    draw_text(c, f['sturdy'], PHONE, x, BLEED + SAFE + 0.4, 12.2, k, 0.02)


def window_back(c, pal, f, pw, ph, url, placeholder):
    centred_back(c, pal, f, pw, ph, url, placeholder)



# ---------------------------------------------------------------- Option J, new backs: the crane lifts the code
# Mikiyas liked J's front but found its back bare. Here the back carries on the drawing:
# a tower crane is lifting the QR code into place as the next floor of a building.


def crane_back(c, pal, f, pw, ph, url, placeholder, fade=False):
    k = pal['k']
    if fade:
        fade_fill(c, pal, 0, ph, page_rect(c, pw, ph))
    else:
        flood(c, pal['cotton'], pw, ph)

    s = Sketch(c, k, seed=17)
    ground = -1.0
    bx0, bx1, by0, by1 = 59.6, 83.6, 10.6, 34.6          # the block being lifted (the code), 24 mm
    cx = (bx0 + bx1) / 2

    # The building it is being lowered onto: open frame, two floors up.
    third = (bx1 - bx0) / 3
    for i in range(4):
        s.line(bx0 + i * third, ground, bx0 + i * third, 8.0, 0.22, 0.45)
    s.line(bx0, 8.0, bx1, 8.0, 0.24, 0.5)
    s.line(bx0, 3.6, bx1, 3.6, 0.2, 0.4)
    s.line(bx0, 3.6, bx0 + third, 8.0, 0.12)
    s.line(bx0 + third, 3.6, bx0, 8.0, 0.12)

    # A finished neighbour, running off the right edge.
    nx0, top = 86.4, 25.0
    s.box(nx0, ground, pw + 2, top, 0.22, 0.45, bottom=False)
    s.windows(nx0 + 0.8, 4.0, pw + 1.4, top - 1.2, 3, 7, lit=0.2)
    s.box(nx0 + 1.4, top, nx0 + 4.2, top + 1.5, 0.18, 0.25, bottom=False)

    # The crane: mast on the left, jib over the block, cable and slings down to it.
    mast, jib = 54.0, 46.0
    s.line(mast - 0.55, ground, mast - 0.55, jib, 0.18)
    s.line(mast + 0.55, ground, mast + 0.55, jib, 0.18)
    y, flip = 2.0, False
    while y < jib - 1.4:
        a, b = (mast - 0.55, mast + 0.55) if flip else (mast + 0.55, mast - 0.55)
        s.line(a, y, b, y + 1.5, 0.12)
        y, flip = y + 1.5, not flip
    s.line(mast - 6.4, jib, bx1 + 3.4, jib, 0.26, 0.25)                 # jib
    s.line(mast, jib, mast, jib + 3.0, 0.2)
    s.line(mast, jib + 3.0, bx1 + 3.4, jib, 0.12)
    s.line(mast, jib + 3.0, mast - 6.4, jib, 0.12)
    s.fill(mast - 6.8, jib - 1.9, mast - 4.6, jib)                      # counterweight
    s.box(cx - 0.9, jib - 1.0, cx + 0.9, jib, 0.16, 0)                  # trolley
    s.line(cx, jib - 1.0, cx, by1 + 4.6, 0.14)                          # cable
    s.box(cx - 0.6, by1 + 3.5, cx + 0.6, by1 + 4.6, 0.16, 0)            # hook block
    s.line(cx, by1 + 3.5, bx0 + 0.8, by1 + 0.15, 0.14)                  # slings
    s.line(cx, by1 + 3.5, bx1 - 0.8, by1 + 0.15, 0.14)

    # The block itself: a white panel with the code, drawn like the rest.
    c.setFillColor(pal['white'])
    c.rect(bx0 * MM, by0 * MM, (bx1 - bx0) * MM, (by1 - by0) * MM, stroke=0, fill=1)
    s.box(bx0, by0, bx1, by1, 0.24, 0.5)
    quiet = 2.6
    qr_plain(c, pal, f, bx0 + quiet, by0 + quiet, (bx1 - bx0) - 2 * quiet, url, placeholder, 'k')

    # Lettering, left side, black only.
    left = BLEED + SAFE
    draw_text(c, f['caps'], 'SCAN FOR PROJECTS', left, ph - BLEED - SAFE - 2.7, 7.5, k, 0.2)
    draw_text(c, f['caps'], 'AND PRICES', left, ph - BLEED - SAFE - 6.3, 7.5, k, 0.2)
    draw_text(c, f['sturdy'], PHONE, left, BLEED + SAFE + 5.4, 12.6, k, 0.02)
    draw_text(c, f['caps'], 'TIKTOK  ' + TIKTOK.upper(), left, BLEED + SAFE + 0.3, 7.5, k, 0.07)


def crane_cotton_back(c, pal, f, pw, ph, url, placeholder):
    crane_back(c, pal, f, pw, ph, url, placeholder, fade=False)


def crane_fade_back(c, pal, f, pw, ph, url, placeholder):
    crane_back(c, pal, f, pw, ph, url, placeholder, fade=True)



# ---------------------------------------------------------------- Option J1 with Emarosh (ideas)
# Back on warm white, crane lifting the code, plus: a small TikTok mark instead of the word,
# calmer wording, and two ways of tying the Emarosh logo to her.
# The logo file here is a STAND-IN taken from Mikiyas's other site (it reads "Emarosh Engineering").
# The final card needs the official file from Emarosh, and their OK to use it.

EMAROSH_LOGO = HERE / 'assets' / 'emarosh-logo-standin.png'
EMAROSH_ASPECT = 489 / 511

# The TikTok note, one colour (24 x 24 grid).
TIKTOK_MARK = ('M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03'
               'c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94'
               '-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49'
               '.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37'
               '-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61'
               '.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z')


class SvgPen(BasePen):
    """Draws an SVG path (y pointing down) into a ReportLab path, scaled and placed in mm."""

    def __init__(self, path, x, y, scale, box=24.0):
        super().__init__(None)
        self.path, self.x, self.y, self.s, self.box = path, x, y, scale, box

    def _pt(self, p):
        return (self.x + p[0] * self.s) * MM, (self.y + (self.box - p[1]) * self.s) * MM

    def _moveTo(self, p):
        self.path.moveTo(*self._pt(p))

    def _lineTo(self, p):
        self.path.lineTo(*self._pt(p))

    def _curveToOne(self, a, b, c):
        self.path.curveTo(*self._pt(a), *self._pt(b), *self._pt(c))

    def _closePath(self):
        self.path.close()


def tiktok_mark(c, x, y, size, colour):
    """x, y = lower-left corner in mm; size = height in mm."""
    from fontTools.svgLib.path import parse_path
    path = c.beginPath()
    parse_path(TIKTOK_MARK, SvgPen(path, x, y, size / 24.0))
    c.setFillColor(colour)
    c.drawPath(path, stroke=0, fill=1, fillMode=FILL_NON_ZERO)


def emarosh_logo(c, x, y, height):
    """Stand-in logo, unaltered. x, y = lower-left corner in mm."""
    c.drawImage(str(EMAROSH_LOGO), x * MM, y * MM, width=height * EMAROSH_ASPECT * MM, height=height * MM, mask='auto')


def crane_scene(c, pal, f, pw, ph, url, placeholder, mirror=False):
    """The drawing only (no lettering): crane, the lifted code, the building below, a neighbour.
    mirror=True flips the drawing left to right. The code itself is never mirrored."""
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)
    c.saveState()
    if mirror:
        c.translate(pw * MM, 0)
        c.scale(-1, 1)
    s = Sketch(c, k, seed=17)
    ground = -1.0
    bx0, bx1, by0, by1 = 59.6, 83.6, 10.6, 34.6
    cx = (bx0 + bx1) / 2
    third = (bx1 - bx0) / 3
    for i in range(4):
        s.line(bx0 + i * third, ground, bx0 + i * third, 8.0, 0.22, 0.45)
    s.line(bx0, 8.0, bx1, 8.0, 0.24, 0.5)
    s.line(bx0, 3.6, bx1, 3.6, 0.2, 0.4)
    s.line(bx0, 3.6, bx0 + third, 8.0, 0.12)
    s.line(bx0 + third, 3.6, bx0, 8.0, 0.12)
    nx0, top = 86.4, 25.0
    s.box(nx0, ground, pw + 2, top, 0.22, 0.45, bottom=False)
    s.windows(nx0 + 0.8, 4.0, pw + 1.4, top - 1.2, 3, 7, lit=0.2)
    s.box(nx0 + 1.4, top, nx0 + 4.2, top + 1.5, 0.18, 0.25, bottom=False)
    mast, jib = 54.0, 46.0
    s.line(mast - 0.55, ground, mast - 0.55, jib, 0.18)
    s.line(mast + 0.55, ground, mast + 0.55, jib, 0.18)
    y, flip = 2.0, False
    while y < jib - 1.4:
        a, b = (mast - 0.55, mast + 0.55) if flip else (mast + 0.55, mast - 0.55)
        s.line(a, y, b, y + 1.5, 0.12)
        y, flip = y + 1.5, not flip
    s.line(mast - 6.4, jib, bx1 + 3.4, jib, 0.26, 0.25)
    s.line(mast, jib, mast, jib + 3.0, 0.2)
    s.line(mast, jib + 3.0, bx1 + 3.4, jib, 0.12)
    s.line(mast, jib + 3.0, mast - 6.4, jib, 0.12)
    s.fill(mast - 6.8, jib - 1.9, mast - 4.6, jib)
    s.box(cx - 0.9, jib - 1.0, cx + 0.9, jib, 0.16, 0)
    s.line(cx, jib - 1.0, cx, by1 + 4.6, 0.14)
    s.box(cx - 0.6, by1 + 3.5, cx + 0.6, by1 + 4.6, 0.16, 0)
    s.line(cx, by1 + 3.5, bx0 + 0.8, by1 + 0.15, 0.14)
    s.line(cx, by1 + 3.5, bx1 - 0.8, by1 + 0.15, 0.14)
    c.setFillColor(pal['white'])
    c.rect(bx0 * MM, by0 * MM, (bx1 - bx0) * MM, (by1 - by0) * MM, stroke=0, fill=1)
    s.box(bx0, by0, bx1, by1, 0.24, 0.5)
    c.restoreState()
    quiet = 2.6
    qx0 = (pw - bx1) if mirror else bx0
    qr_plain(c, pal, f, qx0 + quiet, by0 + quiet, (bx1 - bx0) - 2 * quiet, url, placeholder, 'k')
    return Sketch(c, k, seed=31)


def back_words(c, f, k, left, top):
    """Calmer wording: one quiet sentence in her voice, then a small instruction."""
    draw_text(c, f['sturdy'], 'See the homes', left, top - 3.6, 12.6, k, 0.0)
    draw_text(c, f['sturdy'], 'and the prices.', left, top - 8.6, 12.6, k, 0.0)
    draw_text(c, f['caps'], 'SCAN THE CODE', left, top - 13.8, 7.5, k, 0.2)


def tiktok_row(c, f, k, left, y):
    tiktok_mark(c, left, y - 0.5, 3.5, k)
    draw_text(c, f['caps'], TIKTOK, left + 4.6, y, 8.4, k, 0.02)


def crane_with_back(c, pal, f, pw, ph, url, placeholder):
    # Idea 1: a signature line. "Realtor with" + the logo, between the sentence and her number.
    k = pal['k']
    crane_scene(c, pal, f, pw, ph, url, placeholder)
    left, top = BLEED + SAFE, ph - BLEED - SAFE
    back_words(c, f, k, left, top)
    label = 'REALTOR WITH'
    w = draw_text(c, f['caps'], label, left, 25.4, 7.5, k, 0.2)
    emarosh_logo(c, left + w + 3.0, 25.4 + 0.95 - 4.9, 9.8)
    draw_text(c, f['sturdy'], PHONE, left, BLEED + SAFE + 5.6, 12.6, k, 0.02)
    tiktok_row(c, f, k, left, BLEED + SAFE + 0.5)


def crane_sign_back(c, pal, f, pw, ph, url, placeholder):
    # Idea 2: a site board. Her code is being lifted on an Emarosh site, so the logo stands
    # on a builder's board at street level, drawn like the rest.
    k = pal['k']
    s = crane_scene(c, pal, f, pw, ph, url, placeholder)
    left, top = BLEED + SAFE, ph - BLEED - SAFE
    back_words(c, f, k, left, top)
    draw_text(c, f['sturdy'], PHONE, left, 26.4, 12.6, k, 0.02)
    tiktok_row(c, f, k, left, 20.6)
    bx0, bx1, by0, by1 = left, left + 15.0, 4.6, 16.6
    for px in (bx0 + 2.6, bx1 - 2.6):
        s.line(px, -1.0, px, by0, 0.2)
    c.setFillColor(pal['white'])
    c.rect(bx0 * MM, by0 * MM, (bx1 - bx0) * MM, (by1 - by0) * MM, stroke=0, fill=1)
    s.box(bx0, by0, bx1, by1, 0.22, 0.45)
    h = 10.2
    emarosh_logo(c, bx0 + ((bx1 - bx0) - h * EMAROSH_ASPECT) / 2, by0 + ((by1 - by0) - h) / 2, h)



# ---------------------------------------------------------------- Option J1, creative lettering on the back
# Mikiyas found the back lettering dull ("like a book"). Two ways to make the words part of the design.


def word_tower(c, pal, f, k, x0=8.0, x1=45.0, base=5.2, sign='logo'):
    """The words ARE a building. Each line of lettering is one storey, drawn like the other
    towers. On the roof: the Emarosh sign ('logo'), or a wide billboard reading
    "INTISAR at [Emarosh]" ('billboard'), the way builders put their name on a roof."""
    s = Sketch(c, k, seed=23)
    pad = 2.3
    side = 2.4                                            # shaded strip on the right, like the other towers
    room = (x1 - side) - x0 - 2 * pad
    storeys = [                                           # bottom to top: height, what goes in it
        (7.6, 'tiktok'),
        (8.8, 'phone'),
        (6.5, 'HOMES & PRICES'),
        (6.5, 'SCAN TO SEE THE'),
    ]
    caps_size = min(fit_size(f['caps'], t, room, 0.2) for _, t in storeys[2:])
    y = base
    s.line(x0, -1.0, x0, base, 0.22)
    s.line(x1, -1.0, x1, base, 0.22)
    for h, what in storeys:
        s.line(x0, y, x1, y, 0.2, 0.4)
        mid = y + h / 2
        if what == 'tiktok':
            tiktok_mark(c, x0 + pad, mid - 1.75, 3.5, k)
            draw_text(c, f['caps'], TIKTOK, x0 + pad + 4.6, mid - 1.05, 8.6, k, 0.02)
        elif what == 'phone':
            size = min(fit_size(f['sturdy'], PHONE, room, 0.02), 13.4)
            draw_text(c, f['sturdy'], PHONE, x0 + pad, mid - cap_mm(f['sturdy'], size) / 2, size, k, 0.02)
        else:
            draw_text(c, f['caps'], what, x0 + pad, mid - cap_mm(f['caps'], caps_size) / 2, caps_size, k, 0.2)
        y += h
    top = y
    s.box(x0, base, x1, top, 0.24, 0.5, bottom=False)
    s.hatch(x1 - side, base, x1, top)
    s.line(x1 - side, base, x1 - side, top, 0.14)

    if sign == 'billboard':
        # A wide rooftop billboard: INTISAR at [Emarosh logo].
        bx0, bx1, by0, by1 = x0 + 0.8, x1 - 0.8, top + 1.9, top + 13.2
        for px in (bx0 + 4.0, (bx0 + bx1) / 2, bx1 - 4.0):
            s.line(px, top, px, by0, 0.2)
        c.setFillColor(pal['white'])
        c.rect(bx0 * MM, by0 * MM, (bx1 - bx0) * MM, (by1 - by0) * MM, stroke=0, fill=1)
        s.box(bx0, by0, bx1, by1, 0.24, 0.45)
        lh = (by1 - by0) - 1.5                                   # logo height
        lw = lh * EMAROSH_ASPECT
        name_size = 9.2
        name_w = text_width(f['sturdy'], NAME.upper(), name_size, 0.24)
        at_w = text_width(f['italic'], 'at', 10.5)
        gap = 1.9
        total = name_w + gap + at_w + gap + lw
        x = (bx0 + bx1) / 2 - total / 2
        mid = (by0 + by1) / 2
        draw_text(c, f['sturdy'], NAME.upper(), x, mid - cap_mm(f['sturdy'], name_size) / 2, name_size, k, 0.24)
        draw_text(c, f['italic'], 'at', x + name_w + gap, mid - cap_mm(f['sturdy'], name_size) / 2, 10.5, k)
        emarosh_logo(c, x + name_w + gap + at_w + gap, by0 + 0.75, lh)
    else:
        bx0, bx1, by0, by1 = x0 + 1.2, x0 + 13.4, top + 1.8, top + 13.0
        for px in (bx0 + 2.4, bx1 - 2.4):
            s.line(px, top, px, by0, 0.2)
        c.setFillColor(pal['white'])
        c.rect(bx0 * MM, by0 * MM, (bx1 - bx0) * MM, (by1 - by0) * MM, stroke=0, fill=1)
        s.box(bx0, by0, bx1, by1, 0.22, 0.4)
        h = (by1 - by0) - 1.6
        emarosh_logo(c, bx0 + ((bx1 - bx0) - h * EMAROSH_ASPECT) / 2, by0 + 0.8, h)
        s.box(x1 - 12.5, top, x1 - 7.5, top + 1.7, 0.18, 0.25, bottom=False)
        s.line(x1 - 4.6, top, x1 - 4.6, top + 5.4, 0.16)


def crane_words_back(c, pal, f, pw, ph, url, placeholder):
    crane_scene(c, pal, f, pw, ph, url, placeholder)
    word_tower(c, pal, f, pal['k'])


def crane_billboard_back(c, pal, f, pw, ph, url, placeholder):
    """Mikiyas's idea: a rooftop billboard on the right-hand building, "INTISAR at Emarosh".
    The crane and the code move to the left; her building of words stands on the right."""
    crane_scene(c, pal, f, pw, ph, url, placeholder, mirror=True)
    word_tower(c, pal, f, pal['k'], x0=50.4, x1=88.0, sign='billboard')


def crane_poster_back(c, pal, f, pw, ph, url, placeholder):
    """Idea B: one big italic word carries the side, the way a magazine cover would.
    Small lines hang off it; a hand-drawn arrow walks the eye to the code."""
    k = pal['k']
    s = crane_scene(c, pal, f, pw, ph, url, placeholder)
    left = BLEED + SAFE
    big = fit_size(f['italic'], 'homes', 38.0, -0.02)
    draw_text(c, f['italic'], 'homes', left - 0.6, 32.6, big, k, -0.02)
    draw_text(c, f['sturdy'], 'See the', left + 10.4, 43.6, 11.5, k, 0.0)
    draw_text(c, f['sturdy'], 'and the prices.', left + 0.4, 27.4, 11.5, k, 0.0)

    # "scan the code" with a drawn arrow towards the code
    w = draw_text(c, f['caps'], 'SCAN THE CODE', left + 0.4, 21.6, 7.5, k, 0.2)
    ax0, ax1, ay = left + w + 2.6, 51.4, 22.5
    s.line(ax0, ay, ax1, ay, 0.2)
    s.line(ax1, ay, ax1 - 1.7, ay + 1.1, 0.2)
    s.line(ax1, ay, ax1 - 1.7, ay - 1.1, 0.2)

    draw_text(c, f['sturdy'], PHONE, left + 0.4, BLEED + SAFE + 5.4, 12.6, k, 0.02)
    tiktok_row(c, f, k, left + 0.4, BLEED + SAFE + 0.5)
    emarosh_logo(c, 41.4, BLEED + SAFE - 0.2, 9.6)



# ---------------------------------------------------------------- The chosen card: J front + J1 back + billboard
# Mikiyas picked the fade-and-sketch front and the first crane back (warm white).
# The ONLY addition: a billboard on the right-hand building reading "INTISAR at" + the Emarosh logo.
# Lettering stays as sparse as on J1; TikTok is a small mark instead of the word.


def soft_glow(c, pal, x0, y0, x1, y1, r, cols=None):
    """Warm light spilling out of a rectangle and fading into the paper (a fade, asked for here)."""
    cols = cols or (pal['glow'], pal['glowmid'], pal['cotton'])
    stops = (0, 0.42, 1)
    edges = [
        (x0, y1, x1, y1 + r, (0, y1), (0, y1 + r)),          # above
        (x0, y0 - r, x1, y0, (0, y0), (0, y0 - r)),          # below
        (x0 - r, y0, x0, y1, (x0, 0), (x0 - r, 0)),          # left
        (x1, y0, x1 + r, y1, (x1, 0), (x1 + r, 0)),          # right
    ]
    for rx0, ry0, rx1, ry1, a, b in edges:
        c.saveState()
        clip = c.beginPath()
        clip.rect(rx0 * MM, ry0 * MM, (rx1 - rx0) * MM, (ry1 - ry0) * MM)
        c.clipPath(clip, stroke=0, fill=0)
        c.linearGradient(a[0] * MM, a[1] * MM, b[0] * MM, b[1] * MM, cols, stops, extend=True)
        c.restoreState()
    for cx, cy, rx0, ry0 in [(x0, y1, x0 - r, y1), (x1, y1, x1, y1), (x0, y0, x0 - r, y0 - r), (x1, y0, x1, y0 - r)]:
        c.saveState()
        clip = c.beginPath()
        clip.rect(rx0 * MM, ry0 * MM, r * MM, r * MM)
        c.clipPath(clip, stroke=0, fill=0)
        c.radialGradient(cx * MM, cy * MM, r * MM, cols, stops, extend=True)
        c.restoreState()


def led_screen(c, pal, x0, y0, x1, y1, glow=3.4):
    """An LED billboard: light around it, a lit white screen, a thin dark bezel."""
    k = pal['k']
    soft_glow(c, pal, x0, y0, x1, y1, glow)
    c.setFillColor(pal['white'])
    c.rect(x0 * MM, y0 * MM, (x1 - x0) * MM, (y1 - y0) * MM, stroke=0, fill=1)
    # the screen is brightest in the middle: a faint warm edge inside
    e = 1.5
    inner = [
        (x0, y1 - e, x1, y1, (0, y1), (0, y1 - e)),
        (x0, y0, x1, y0 + e, (0, y0), (0, y0 + e)),
    ]
    for rx0, ry0, rx1, ry1, a, b in inner:
        c.saveState()
        clip = c.beginPath()
        clip.rect(rx0 * MM, ry0 * MM, (rx1 - rx0) * MM, (ry1 - ry0) * MM)
        c.clipPath(clip, stroke=0, fill=0)
        c.linearGradient(a[0] * MM, a[1] * MM, b[0] * MM, b[1] * MM, (pal['screenedge'], pal['white']), extend=True)
        c.restoreState()
    c.setStrokeColor(k)
    c.setLineWidth(0.5 * MM)
    c.setLineJoin(1)
    c.roundRect(x0 * MM, y0 * MM, (x1 - x0) * MM, (y1 - y0) * MM, 0.5 * MM, stroke=1, fill=0)


def chosen_back(c, pal, f, pw, ph, url, placeholder):
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)
    s = Sketch(c, k, seed=17)
    ground = -1.0

    # ---- the building on the right, with a wide LED billboard on its roof
    nx0, top = 65.6, 20.4
    gx0, gx1, gy0, gy1 = 64.4, 89.2, 22.9, 33.5          # the screen: about 25 x 10.6 mm, wider than tall
    soft = 3.4
    led_screen(c, pal, gx0, gy0, gx1, gy1, soft)
    s.box(nx0, ground, pw + 2, top, 0.22, 0.45, bottom=False)
    s.windows(nx0 + 1.0, 4.0, pw + 1.6, top - 1.0, 6, 5, lit=0.2)
    for px in (gx0 + 4.0, gx1 - 4.0):
        s.line(px, top, px, gy0 - 0.25, 0.22)

    # on the screen: INTISAR / at   +   the Emarosh logo
    lh = (gy1 - gy0) - 1.7
    lw = lh * EMAROSH_ASPECT
    inner_w = (gx1 - gx0) - 2.6
    name_size = max(7.5, min(8.4, fit_size(f['sturdy'], NAME.upper(), inner_w - lw - 1.8, 0.14)))
    name_w = text_width(f['sturdy'], NAME.upper(), name_size, 0.14)
    x = gx0 + ((gx1 - gx0) - (name_w + 1.8 + lw)) / 2
    mid = (gy0 + gy1) / 2
    draw_text(c, f['sturdy'], NAME.upper(), x, mid + 0.5, name_size, k, 0.14)
    draw_text(c, f['italic'], 'at', x + 0.1, mid - 3.3, 8.6, k)
    emarosh_logo(c, x + name_w + 1.8, gy0 + 0.85, lh)

    # ---- the code being lifted, and the open frame it is lowered onto
    bx0, bx1, by0, by1 = 39.0, 62.6, 10.6, 34.2          # 23.6 mm block (smaller ones failed the rough-photo test)
    cx = (bx0 + bx1) / 2
    third = (bx1 - bx0) / 3
    for i in range(4):
        s.line(bx0 + i * third, ground, bx0 + i * third, 8.0, 0.22, 0.45)
    s.line(bx0, 8.0, bx1, 8.0, 0.24, 0.5)
    s.line(bx0, 3.6, bx1, 3.6, 0.2, 0.4)
    s.line(bx0, 3.6, bx0 + third, 8.0, 0.12)
    s.line(bx0 + third, 3.6, bx0, 8.0, 0.12)

    # ---- the crane
    mast, jib = 34.6, 46.0
    s.line(mast - 0.55, ground, mast - 0.55, jib, 0.18)
    s.line(mast + 0.55, ground, mast + 0.55, jib, 0.18)
    y, flip = 2.0, False
    while y < jib - 1.4:
        a, b = (mast - 0.55, mast + 0.55) if flip else (mast + 0.55, mast - 0.55)
        s.line(a, y, b, y + 1.5, 0.12)
        y, flip = y + 1.5, not flip
    s.line(mast - 6.0, jib, bx1 + 3.4, jib, 0.26, 0.25)
    s.line(mast, jib, mast, jib + 3.0, 0.2)
    s.line(mast, jib + 3.0, bx1 + 3.4, jib, 0.12)
    s.line(mast, jib + 3.0, mast - 6.0, jib, 0.12)
    s.fill(mast - 6.4, jib - 1.9, mast - 4.3, jib)
    s.box(cx - 0.9, jib - 1.0, cx + 0.9, jib, 0.16, 0)
    s.line(cx, jib - 1.0, cx, by1 + 4.6, 0.14)
    s.box(cx - 0.6, by1 + 3.5, cx + 0.6, by1 + 4.6, 0.16, 0)
    s.line(cx, by1 + 3.5, bx0 + 0.8, by1 + 0.15, 0.14)
    s.line(cx, by1 + 3.5, bx1 - 0.8, by1 + 0.15, 0.14)
    c.setFillColor(pal['white'])
    c.rect(bx0 * MM, by0 * MM, (bx1 - bx0) * MM, (by1 - by0) * MM, stroke=0, fill=1)
    s.box(bx0, by0, bx1, by1, 0.24, 0.5)
    quiet = 2.3
    qr_plain(c, pal, f, bx0 + quiet, by0 + quiet, (bx1 - bx0) - 2 * quiet, url, placeholder, 'k')

    # ---- lettering: one column, three equal rows. Each row is a small label over its value,
    # all on one left edge, rows divided by hairlines. (Same order every time: what, then the answer.)
    left, right = BLEED + SAFE, 30.6
    width = right - left
    pitch, first = 11.9, 42.6
    rows = [('SCAN TO VIEW', 'Homes & prices', 'serif'),
            ('CALL', PHONE, 'serif'),
            ('tiktok', TIKTOK, 'sans')]
    for i, (label, value, kind) in enumerate(rows):
        topy = first - i * pitch
        if label == 'tiktok':
            tiktok_mark(c, left, topy - 3.3, 3.1, k)
        else:
            draw_text(c, f['caps'], label, left, topy - 2.5, 7.5, k, 0.16)
        if kind == 'serif':
            size = min(11.0, fit_size(f['sturdy'], value, width, 0.01))
            draw_text(c, f['sturdy'], value, left, topy - 7.9, size, k, 0.01)
        else:
            size = min(8.6, fit_size(f['caps'], value, width, 0.0))
            draw_text(c, f['caps'], value, left, topy - 7.6, size, k, 0.0)
        if i < len(rows) - 1:
            rule(c, left, right, topy - 10.2, k, 0.2)



# ---------------------------------------------------------------- Improved backs (after a critique)
# The chosen back asks the eye to look at five things at once. These keep the same jobs
# (scan the code, "Intisar at Emarosh", phone, TikTok, a building drawing) but each has ONE hero.


def screen_glow(c, pal, x0, y0, x1, y1, glow, night):
    cols = (pal['nightglow'], pal['nightmid'], pal['black']) if night else None
    soft_glow(c, pal, x0, y0, x1, y1, glow, cols)


def lit_screen(c, pal, x0, y0, x1, y1, night):
    k = pal['k']
    c.setFillColor(pal['white'])
    c.rect(x0 * MM, y0 * MM, (x1 - x0) * MM, (y1 - y0) * MM, stroke=0, fill=1)
    e = 2.2
    for rx0, ry0, rx1, ry1, a, b in [(x0, y1 - e, x1, y1, (0, y1), (0, y1 - e)), (x0, y0, x1, y0 + e, (0, y0), (0, y0 + e))]:
        c.saveState()
        clip = c.beginPath()
        clip.rect(rx0 * MM, ry0 * MM, (rx1 - rx0) * MM, (ry1 - ry0) * MM)
        c.clipPath(clip, stroke=0, fill=0)
        c.linearGradient(a[0] * MM, a[1] * MM, b[0] * MM, b[1] * MM, (pal['screenedge'], pal['white']), extend=True)
        c.restoreState()
    if not night:
        c.setStrokeColor(k)
        c.setLineWidth(0.55 * MM)
        c.setLineJoin(1)
        c.roundRect(x0 * MM, y0 * MM, (x1 - x0) * MM, (y1 - y0) * MM, 0.6 * MM, stroke=1, fill=0)


def billboard_hero(c, pal, f, pw, ph, url, placeholder, night=False):
    """One big LED billboard is the whole idea: it shows the code and says INTISAR at Emarosh.
    One quiet line of contact details underneath. Nothing else."""
    k = pal['k']
    fg = pal['cotton'] if night else k
    flood(c, pal['black'] if night else pal['cotton'], pw, ph)
    sx0, sx1, sy0, sy1 = 12.0, 84.0, 16.4, 45.0

    # light first, so the legs and the roof line stay visible on top of it
    screen_glow(c, pal, sx0, sy0, sx1, sy1, 4.6, night)

    # legs and the roof line it stands on
    c.setStrokeColor(fg)
    c.setLineCap(1)
    ground = 12.6
    for px in (sx0 + 10.0, sx1 - 10.0):
        c.setLineWidth(0.3 * MM)
        c.line(px * MM, ground * MM, px * MM, sy0 * MM)
    c.setLineWidth(0.2 * MM)
    c.line((sx0 + 10.0) * MM, ground * MM, (sx0 + 16.0) * MM, sy0 * MM)
    c.line((sx1 - 10.0) * MM, ground * MM, (sx1 - 16.0) * MM, sy0 * MM)
    c.setLineWidth(0.3 * MM)
    c.line(-1 * MM, ground * MM, (pw + 1) * MM, ground * MM)

    lit_screen(c, pal, sx0, sy0, sx1, sy1, night)

    # on the screen, left: the code
    size = 22.6
    qx, qy = sx0 + 3.6, (sy0 + sy1) / 2 - size / 2
    qr_plain(c, pal, f, qx, qy, size, url, placeholder, 'k')

    # on the screen, right: what to do, then whose screen this is
    tx = qx + size + 5.0
    room = (sx1 - 3.4) - tx
    draw_text(c, f['caps'], 'SCAN TO VIEW', tx, sy1 - 5.6, 7.6, k, 0.2)
    size_h = min(13.4, fit_size(f['sturdy'], 'Homes & prices', room, 0.0))
    draw_text(c, f['sturdy'], 'Homes & prices', tx, sy1 - 11.6, size_h, k, 0.0)
    rule(c, tx, sx1 - 3.4, sy1 - 14.6, k, 0.2)
    lh = 9.6
    name_size = 9.4
    base = sy0 + 2.2 + lh / 2 - cap_mm(f['sturdy'], name_size) / 2
    w = draw_text(c, f['sturdy'], NAME.upper(), tx, base, name_size, k, 0.2)
    w2 = draw_text(c, f['italic'], 'at', tx + w + 2.0, base, 10.6, k)
    emarosh_logo(c, tx + w + 2.0 + w2 + 2.2, sy0 + 2.2, lh)

    # one line of contact details under the roof line
    base = BLEED + SAFE + 0.4
    small = f['sans'] if night else f['caps']
    draw_text(c, f['sturdy'], PHONE, sx0, base, 10.6, fg, 0.02)
    hw = text_width(small, TIKTOK, 8.6)
    draw_text(c, small, TIKTOK, sx1 - hw, base, 8.6, fg)
    tiktok_mark(c, sx1 - hw - 4.4, base - 0.5, 3.3, fg)


def hero_light_back(c, pal, f, pw, ph, url, placeholder):
    billboard_hero(c, pal, f, pw, ph, url, placeholder, night=False)


def hero_night_back(c, pal, f, pw, ph, url, placeholder):
    billboard_hero(c, pal, f, pw, ph, url, placeholder, night=True)


def crane_only_back(c, pal, f, pw, ph, url, placeholder):
    """The crane idea, stripped down: one crane, one big code. No second building, no billboard.
    "INTISAR at Emarosh" becomes a calm signature on the left; contact details sit under it."""
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)
    s = Sketch(c, k, seed=17)
    ground = -1.0
    bx0, bx1, by0, by1 = 45.6, 69.6, 15.4, 39.4           # 24 mm block: the code is the hero
    cx = (bx0 + bx1) / 2
    mast, jib = 82.6, 45.6
    s.line(mast - 0.6, ground, mast - 0.6, jib, 0.2)
    s.line(mast + 0.6, ground, mast + 0.6, jib, 0.2)
    y, flip = 2.0, False
    while y < jib - 1.5:
        a, b = (mast - 0.6, mast + 0.6) if flip else (mast + 0.6, mast - 0.6)
        s.line(a, y, b, y + 1.6, 0.12)
        y, flip = y + 1.6, not flip
    tip, tail = 30.0, mast + 5.6
    s.line(tip, jib, tail, jib, 0.28, 0.25)
    s.line(mast, jib, mast, jib + 3.0, 0.2)
    s.line(mast, jib + 3.0, tip, jib, 0.12)
    s.line(mast, jib + 3.0, tail, jib, 0.12)
    s.fill(tail - 2.0, jib - 1.9, tail + 0.3, jib)
    s.box(cx - 0.9, jib - 1.0, cx + 0.9, jib, 0.16, 0)
    s.line(cx, jib - 1.0, cx, by1 + 3.6, 0.14)
    s.box(cx - 0.6, by1 + 2.5, cx + 0.6, by1 + 3.6, 0.16, 0)
    s.line(cx, by1 + 2.5, bx0 + 0.8, by1 + 0.15, 0.14)
    s.line(cx, by1 + 2.5, bx1 - 0.8, by1 + 0.15, 0.14)
    c.setFillColor(pal['white'])
    c.rect(bx0 * MM, by0 * MM, (bx1 - bx0) * MM, (by1 - by0) * MM, stroke=0, fill=1)
    s.box(bx0, by0, bx1, by1, 0.24, 0.5)
    quiet = 2.1
    qr_plain(c, pal, f, bx0 + quiet, by0 + quiet, (bx1 - bx0) - 2 * quiet, url, placeholder, 'k')
    csize, ctrack = 7.5, 0.16
    for n, cap in enumerate(('SCAN TO VIEW', 'HOMES & PRICES')):
        draw_text(c, f['caps'], cap, cx + ctrack * csize / MM / 2, by0 - 3.9 - n * 3.4, csize, k, ctrack, anchor='middle')

    # left: the signature, then contact details
    left = BLEED + SAFE
    size = fit_size(f['fine'], NAME.upper(), 26.0, 0.30)
    draw_text(c, f['fine'], NAME.upper(), left, 36.6, size, k, 0.30)
    rule(c, left + 0.2, left + 8.2, 33.0, k, 0.2)
    w = draw_text(c, f['italic'], 'at', left + 0.2, 25.2, 11.5, k)
    emarosh_logo(c, left + w + 2.6, 21.6, 9.8)
    draw_text(c, f['sturdy'], PHONE, left, BLEED + SAFE + 5.4, 11.0, k, 0.02)
    tiktok_mark(c, left, BLEED + SAFE, 3.3, k)
    draw_text(c, f['caps'], TIKTOK, left + 4.4, BLEED + SAFE + 0.5, 8.2, k, 0.0)



# ---------------------------------------------------------------- Crane sampling: three finished takes (S1 to S3)
# Mikiyas chose "crane only". These are three designed variations of that one idea:
#   S1 Day     the cleanest: long cable, the label set upright beside the code, one tiny orange light
#   S2 Sunset  the front's fade becomes a sun behind the code; the label runs round its edge
#   S3 Night   black card, the code glows like an LED panel, a small lit sign for Emarosh


def pro_crane(c, colour, mast, jib, tip, tail, cx, hook_y, wmin=0.12, ground=-1.0, seed=41):
    """A properly built tower crane: lattice mast, cab, truss jib, tower top with pendants,
    counterweights, trolley, double rope and hook block. Returns the hook's lower point (x, y)."""
    s = Sketch(c, colour, seed)
    w = lambda v: max(v, wmin)
    hw = 0.68                                              # half width of the mast
    s.line(mast - hw, ground, mast - hw, jib - 0.2, w(0.24))
    s.line(mast + hw, ground, mast + hw, jib - 0.2, w(0.24))
    y, flip = 1.2, False
    while y < jib - 2.2:                                   # zig-zag lattice
        a, b = (mast - hw, mast + hw) if flip else (mast + hw, mast - hw)
        s.line(a, y, b, y + 1.7, w(0.12))
        s.line(mast - hw, y + 1.7, mast + hw, y + 1.7, w(0.12))
        y, flip = y + 1.7, not flip
    # slewing ring and cab
    s.line(mast - 1.2, jib - 0.2, mast + 1.2, jib - 0.2, w(0.3))
    s.box(mast - 3.0, jib - 2.5, mast - 1.2, jib - 0.5, w(0.18), 0)
    s.line(mast - 3.0, jib - 1.5, mast - 1.2, jib - 1.5, w(0.12))
    # jib: a shallow truss that tapers to the tip
    depth = 1.15
    s.line(tip, jib, mast, jib, w(0.26), 0.2)
    s.line(tip + 1.2, jib + 0.25, mast, jib + depth, w(0.2))
    x, up = tip + 1.6, True
    while x < mast - 1.9:
        f0 = (x - tip) / (mast - tip)
        f1 = (x + 1.9 - tip) / (mast - tip)
        y0 = jib + (0.25 + (depth - 0.25) * f0 if up else 0)
        y1 = jib + (0 if up else 0.25 + (depth - 0.25) * f1)
        s.line(x, y0, x + 1.9, y1, w(0.12))
        x, up = x + 1.9, not up
    # counter-jib and its weights
    s.line(mast, jib, tail, jib, w(0.26), 0.2)
    s.line(mast, jib + depth, tail - 0.4, jib + 0.3, w(0.18))
    for k in range(2):
        s.fill(tail - 2.6 + k * 1.45, jib - 2.1, tail - 1.45 + k * 1.45, jib - 0.15)
    # tower top and pendants
    apex = jib + 4.4
    s.line(mast - hw, jib + depth, mast, apex, w(0.2))
    s.line(mast + hw, jib + depth, mast, apex, w(0.2))
    s.line(mast, apex, tip + (mast - tip) * 0.36, jib + 0.6, w(0.12))
    s.line(mast, apex, tail - 0.6, jib + 0.3, w(0.12))
    # trolley, double rope, hook block
    s.box(cx - 1.1, jib - 0.95, cx + 1.1, jib - 0.1, w(0.16), 0)
    s.line(cx - 0.32, jib - 0.95, cx - 0.32, hook_y + 1.15, w(0.12))
    s.line(cx + 0.32, jib - 0.95, cx + 0.32, hook_y + 1.15, w(0.12))
    s.box(cx - 0.7, hook_y, cx + 0.7, hook_y + 1.15, w(0.16), 0)
    return s


def hang_block(c, pal, f, s, bx0, by0, size, cx, hook_y, url, placeholder, line, quiet=2.3, wmin=0.12):
    """The white block with the code, on two slings from the hook."""
    w = lambda v: max(v, wmin)
    bx1, by1 = bx0 + size, by0 + size
    s.line(cx, hook_y, bx0 + 0.9, by1 + 0.1, w(0.14))
    s.line(cx, hook_y, bx1 - 0.9, by1 + 0.1, w(0.14))
    c.setFillColor(pal['white'])
    c.rect(bx0 * MM, by0 * MM, size * MM, size * MM, stroke=0, fill=1)
    if line:
        s.box(bx0, by0, bx1, by1, 0.24, 0.5)
    qr_plain(c, pal, f, bx0 + quiet, by0 + quiet, size - 2 * quiet, url, placeholder, 'k')


def upright_text(c, face, text, x, y, size, colour, tracking):
    """Text set upright (reading from the bottom up), centred on y."""
    c.saveState()
    c.translate(x * MM, y * MM)
    c.rotate(90)
    draw_text(c, face, text, tracking * size / MM / 2, 0, size, colour, tracking, anchor='middle')
    c.restoreState()


def text_on_arc(c, face, text, cx, cy, radius, mid_deg, size, colour, tracking):
    """Text running clockwise round a circle, tops pointing outwards, centred on mid_deg."""
    scale = size / face.upm
    glyphs = face.shape(text)
    advs = [(adv + tracking * face.upm) * scale / MM for _, adv, _, _ in glyphs]
    total = sum(advs) - tracking * size / MM
    theta = math.radians(mid_deg) + (total / 2) / radius
    for (name, adv, xo, yo), a in zip(glyphs, advs):
        glyph_w = adv * scale / MM
        t = theta - (glyph_w / 2) / radius
        px, py = cx + radius * math.cos(t), cy + radius * math.sin(t)
        c.saveState()
        c.translate(px * MM, py * MM)
        c.rotate(math.degrees(t) - 90)
        path = c.beginPath()
        face.glyphs[name].draw(PathPen(face.glyphs, path, scale, -glyph_w / 2 * MM, 0))
        c.setFillColor(colour)
        c.drawPath(path, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
        c.restoreState()
        theta -= a / radius


def text_in_arc(c, face, text, cx, cy, radius, mid_deg, size, colour, tracking):
    """Text running anticlockwise along the inside of a circle (a smile at the bottom):
    reads left to right, tops pointing to the centre, centred on mid_deg."""
    scale = size / face.upm
    glyphs = face.shape(text)
    advs = [(adv + tracking * face.upm) * scale / MM for _, adv, _, _ in glyphs]
    total = sum(advs) - tracking * size / MM
    theta = math.radians(mid_deg) - (total / 2) / radius
    for (name, adv, xo, yo), a in zip(glyphs, advs):
        glyph_w = adv * scale / MM
        t = theta + (glyph_w / 2) / radius
        c.saveState()
        c.translate((cx + radius * math.cos(t)) * MM, (cy + radius * math.sin(t)) * MM)
        c.rotate(math.degrees(t) + 90)
        path = c.beginPath()
        face.glyphs[name].draw(PathPen(face.glyphs, path, scale, -glyph_w / 2 * MM, 0))
        c.setFillColor(colour)
        c.drawPath(path, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
        c.restoreState()
        theta += a / radius


def signature(c, pal, f, colour, on_dark=False):
    """Left side: INTISAR, a hairline, "at" + Emarosh; then the number and TikTok at the foot."""
    left = BLEED + SAFE
    name_face = f['sturdy'] if on_dark else f['fine']
    size = fit_size(name_face, NAME.upper(), 25.4, 0.30)
    draw_text(c, name_face, NAME.upper(), left, 38.2, size, colour, 0.30)
    rule(c, left + 0.2, left + 8.2, 34.4, colour, 0.28 if on_dark else 0.2)
    at_w = text_width(f['italic'], 'at', 11.5)
    if on_dark:                                            # the logo has black parts: give it a small lit sign
        lh, pad, glow = 9.0, 0.8, 1.9
        lx, ly = left + at_w + 5.4, 20.9
        x0, y0, x1, y1 = lx - pad, ly - pad, lx + lh * EMAROSH_ASPECT + pad, ly + lh + pad
        soft_glow(c, pal, x0, y0, x1, y1, glow, (pal['nightglow'], pal['nightmid'], pal['black']))
        c.setFillColor(pal['white'])
        c.rect(x0 * MM, y0 * MM, (x1 - x0) * MM, (y1 - y0) * MM, stroke=0, fill=1)
    else:
        lh = 10.0
        lx, ly = left + at_w + 3.0, 21.6
    emarosh_logo(c, lx, ly, lh)
    draw_text(c, f['italic'], 'at', left + 0.2, 25.6, 11.5, colour)
    draw_text(c, f['sturdy'], PHONE, left, BLEED + SAFE + 5.4, 11.2, colour, 0.02)
    tiktok_mark(c, left, BLEED + SAFE, 3.3, colour)
    draw_text(c, f['sans'] if on_dark else f['caps'], TIKTOK, left + 4.4, BLEED + SAFE + 0.5, 8.3, colour, 0.0)


def tip_light(c, pal, x, y, glow=None):
    """A crane's warning light: the one spot of her orange."""
    if glow:
        soft_glow(c, pal, x - 0.2, y - 0.2, x + 0.2, y + 0.2, 2.2, glow)
    c.setFillColor(pal['orange'])
    c.circle(x * MM, y * MM, 0.62 * MM, stroke=0, fill=1)


def sample_day_back(c, pal, f, pw, ph, url, placeholder):
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)
    mast, jib, tip, tail = 82.2, 44.8, 25.4, 90.2
    size, bx0, by0 = 24.4, 46.4, 9.4
    cx = bx0 + size / 2
    # in the distance, in grey: the frame the block is going onto
    g = Sketch(c, pal['grey'], seed=5)
    third = size / 3
    for i in range(4):
        g.line(bx0 + i * third, -1.0, bx0 + i * third, 6.4, 0.2, 0.4)
    g.line(bx0, 6.4, bx0 + size, 6.4, 0.2, 0.5)
    hook_y = by0 + size + 3.6
    s = pro_crane(c, k, mast, jib, tip, tail, cx, hook_y)
    hang_block(c, pal, f, s, bx0, by0, size, cx, hook_y, url, placeholder, line=True)
    tip_light(c, pal, tip - 0.2, jib + 1.2)
    # the label stands upright beside the code
    mid = by0 + size / 2
    upright_text(c, f['caps'], 'SCAN TO VIEW', bx0 - 5.4, mid, 7.5, k, 0.14)
    upright_text(c, f['caps'], 'HOMES & PRICES', bx0 - 2.2, mid, 7.5, k, 0.14)
    signature(c, pal, f, k)


def sample_sunset_back(c, pal, f, pw, ph, url, placeholder):
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)
    mast, jib, tip, tail = 83.6, 44.8, 25.4, 90.8
    size = 23.2
    cx, cy = 59.0, 25.9
    bx0, by0 = cx - size / 2, cy - size / 2
    # the sun: the fade from the front, held inside a circle behind the code
    r = 20.0
    sun = c.beginPath()
    sun.circle(cx * MM, cy * MM, r * MM)
    fade_fill(c, pal, cy - r, cy + r, sun)
    hook_y = by0 + size + 3.0
    s = pro_crane(c, k, mast, jib, tip, tail, cx, hook_y)
    hang_block(c, pal, f, s, bx0, by0, size, cx, hook_y, url, placeholder, line=True, quiet=2.0)
    # the label smiles along the inside of the sun, just clear of the code's corners
    text_in_arc(c, f['caps'], 'SCAN TO VIEW HOMES & PRICES', cx, cy, r - 1.6, 270, 7.5, k, 0.07)
    signature(c, pal, f, k)


def sample_night_back(c, pal, f, pw, ph, url, placeholder):
    line = pal['nightline']
    flood(c, pal['black'], pw, ph)
    mast, jib, tip, tail = 82.6, 44.8, 25.4, 90.4
    size, bx0, by0 = 24.4, 48.4, 9.6
    cx = bx0 + size / 2
    night = (pal['nightglow'], pal['nightmid'], pal['black'])
    soft_glow(c, pal, bx0, by0, bx0 + size, by0 + size, 4.0, night)
    tip_light(c, pal, tip - 0.2, jib + 1.2, night)
    hook_y = by0 + size + 3.6
    s = pro_crane(c, line, mast, jib, tip, tail, cx, hook_y, wmin=0.2)
    hang_block(c, pal, f, s, bx0, by0, size, cx, hook_y, url, placeholder, line=False, quiet=1.9, wmin=0.2)
    tip_light(c, pal, tip - 0.2, jib + 1.2)
    mid = by0 + size / 2
    upright_text(c, f['sans'], 'SCAN TO VIEW', bx0 - 8.6, mid, 7.6, line, 0.12)
    upright_text(c, f['sans'], 'HOMES & PRICES', bx0 - 5.4, mid, 7.6, line, 0.12)
    signature(c, pal, f, line, on_dark=True)



# ---------------------------------------------------------------- The simple back Mikiyas asked for
# "Intisar section in the middle, empty left side, a small crane with the QR code on the right,
# nothing extra." One centred stack of lettering, two sizes only, generous space.


def simple_back(c, pal, f, pw, ph, url, placeholder):
    k = pal['k']
    flood(c, pal['cotton'], pw, ph)

    # ---- right: the crane carrying the code (the one Mikiyas liked). No other drawing.
    size = 23.4
    bx0, by0 = 61.6, 10.8
    cx = bx0 + size / 2
    mast, jib = 87.2, 45.2
    hook_y = by0 + size + 3.4
    s = pro_crane(c, k, mast, jib, tip=bx0 - 1.0, tail=pw + 2.0, cx=cx, hook_y=hook_y)
    hang_block(c, pal, f, s, bx0, by0, size, cx, hook_y, url, placeholder, line=True, quiet=2.0)

    # ---- middle: her block, centred on one axis. Light lettering throughout.
    ax = 43.0
    name_size = fit_size(f['fine'], NAME.upper(), 24.0, 0.30)
    small, track = 7.5, 0.34
    y = 39.4
    draw_text(c, f['fine'], NAME.upper(), ax + 0.30 * name_size / MM / 2, y, name_size, k, 0.30, anchor='middle')
    rule(c, ax - 4.0, ax + 4.0, y - 3.5, k, 0.18)
    line = ROLE + ' AT'
    draw_text(c, f['light'], line, ax + track * small / MM / 2, y - 7.6, small, k, track, anchor='middle')
    lh = 9.2
    emarosh_logo(c, ax - lh * EMAROSH_ASPECT / 2, y - 19.0, lh)
    # number in a light serif; the TikTok handle in a light italic serif
    num = 10.0
    draw_text(c, f['text'], PHONE, ax + 0.05 * num / MM / 2, y - 24.8, num, k, 0.05, anchor='middle')
    hsize = 9.8
    hw_ = text_width(f['textitalic'], TIKTOK, hsize, 0.015)
    mark = 2.5
    row = mark + 1.3 + hw_
    tiktok_mark(c, ax - row / 2, y - 29.3, mark, k)
    draw_text(c, f['textitalic'], TIKTOK, ax - row / 2 + mark + 1.3, y - 29.2, hsize, k, 0.015)


# ---------------------------------------------------------------- build

DESIGNS = {
    'fade': dict(letter='A', title='Orange fade', trim=(90.0, 50.0), front=fade_front, back=fade_back),
    'ivory': dict(letter='B', title='Ivory sketch', trim=(90.0, 50.0), front=ivory_front, back=ivory_back),
    'forest': dict(letter='C', title='Deep forest', trim=(90.0, 50.0), front=forest_front, back=forest_back),
    'portrait': dict(letter='D', title='Portrait', trim=(50.0, 90.0), front=portrait_front, back=portrait_back),
    'cotton': dict(letter='E', title='Cotton', trim=(90.0, 50.0), front=cotton_front, back=cotton_back, group='minimal'),
    'noir': dict(letter='F', title='Noir', trim=(90.0, 50.0), front=noir_front, back=noir_back, group='minimal'),
    'line': dict(letter='G', title='One line', trim=(90.0, 50.0), front=line_front, back=line_back, group='minimal'),
    'field': dict(letter='H', title='Orange field', trim=(90.0, 50.0), front=field_front, back=field_back, group='minimal'),
    'fadelux': dict(letter='I', title='Fade, centred', trim=(90.0, 50.0), front=fadelux_front, back=fadelux_back, group='fade'),
    'fadesketch': dict(letter='J', title='Fade and sketch', trim=(90.0, 50.0), front=fadesketch_front, back=fadesketch_back, group='fade'),
    'window': dict(letter='K', title='Fade window', trim=(90.0, 50.0), front=window_front, back=window_back, group='fade'),
    'cranecotton': dict(letter='J1', title='Crane lifts the code', trim=(90.0, 50.0), front=fadesketch_front, back=crane_cotton_back, group='crane'),
    'cranefade': dict(letter='J2', title='Crane lifts the code', trim=(90.0, 50.0), front=fadesketch_front, back=crane_fade_back, group='crane'),
    'cranewith': dict(letter='J1a', title='Signature line', trim=(90.0, 50.0), front=fadesketch_front, back=crane_with_back, group='emarosh'),
    'cranesign': dict(letter='J1b', title='Site board', trim=(90.0, 50.0), front=fadesketch_front, back=crane_sign_back, group='emarosh'),
    'cranebillboard': dict(letter='J1c', title='Rooftop billboard', trim=(90.0, 50.0), front=fadesketch_front, back=crane_billboard_back, group='lettering'),
    'cranewords': dict(letter='J1d', title='Words as a building', trim=(90.0, 50.0), front=fadesketch_front, back=crane_words_back, group='lettering'),
    'craneposter': dict(letter='J1e', title='One big word', trim=(90.0, 50.0), front=fadesketch_front, back=crane_poster_back, group='lettering'),
    'chosen': dict(letter='CHOSEN', title='Chosen card', trim=(90.0, 50.0), front=fadesketch_front, back=chosen_back, group='chosen'),
    'herolight': dict(letter='N1', title='Billboard is the hero', trim=(90.0, 50.0), front=fadesketch_front, back=hero_light_back, group='improved'),
    'heronight': dict(letter='N2', title='Night billboard', trim=(90.0, 50.0), front=fadesketch_front, back=hero_night_back, group='improved'),
    'craneonly': dict(letter='N3', title='Crane only', trim=(90.0, 50.0), front=fadesketch_front, back=crane_only_back, group='improved'),
    'simple': dict(letter='SIMPLE', title='Simple back', trim=(90.0, 50.0), front=fadesketch_front_clean, back=simple_back, group='simple'),
    'sampleday': dict(letter='S1', title='Day', trim=(90.0, 50.0), front=fadesketch_front, back=sample_day_back, group='sampling'),
    'samplesunset': dict(letter='S2', title='Sunset', trim=(90.0, 50.0), front=fadesketch_front, back=sample_sunset_back, group='sampling'),
    'samplenight': dict(letter='S3', title='Night', trim=(90.0, 50.0), front=fadesketch_front, back=sample_night_back, group='sampling'),
}


def faces():
    return {'serif': Face('serif-600.ttf'), 'italic': Face('serif-600-italic.ttf'),
            'sans': Face('sans-700.ttf'), 'eth': Face('ethiopic-serif-700.ttf'),
            'fine': Face('serif-470.ttf'), 'caps': Face('sans-600.ttf'),
            # Sturdier cut for white lettering on black, so thin strokes do not fill in.
            'sturdy': Face('serif-sturdy.ttf'),
            # Lighter cuts for the simple back: regular serif, a light italic, a regular sans
            'text': Face('serif-text.ttf'), 'textitalic': Face('serif-text-italic.ttf'), 'light': Face('sans-450.ttf')}


def build(path, key, mode, url, placeholder):
    d, pal, f = DESIGNS[key], PALETTES[mode], faces()
    pw, ph = d['trim'][0] + 2 * BLEED, d['trim'][1] + 2 * BLEED
    c = canvas.Canvas(str(path), pagesize=(pw * MM, ph * MM))
    c.setTitle(f"Intisar Realtor business card, option {d['letter']}" + (' (PROOF, QR placeholder)' if placeholder else ''))
    d['front'](c, pal, f, pw, ph)
    c.showPage()
    d['back'](c, pal, f, pw, ph, url, placeholder)
    c.showPage()
    c.save()

    # Tell the printer where to cut and where the bleed ends.
    reader, writer = PdfReader(str(path)), PdfWriter()
    for page in reader.pages:
        box = lambda inset: ArrayObject([FloatObject(round(v, 3)) for v in
                                         (inset * MM, inset * MM, (pw - inset) * MM, (ph - inset) * MM)])
        page[NameObject('/TrimBox')] = box(BLEED)
        page[NameObject('/BleedBox')] = box(0)
        writer.add_page(page)
    if reader.metadata:
        writer.add_metadata(dict(reader.metadata))
    with open(path, 'wb') as fh:
        writer.write(fh)


def previews(rgb_pdf, stem, out, dpi=600):
    """Front and back pictures, cut to the trim size, from the screen-colour twin."""
    import pymupdf
    from PIL import Image
    doc = pymupdf.open(rgb_pdf)
    b = round(BLEED * dpi / 25.4)
    for i, side in enumerate(('front', 'back')):
        pix = doc[i].get_pixmap(dpi=dpi, alpha=False)
        full = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        full.crop((b, b, full.width - b, full.height - b)).save(out / f'{stem}-{side}.png', optimize=True)


def stem_for(key, placeholder):
    d = DESIGNS[key]
    return f"intisar-card-{d['letter']}-{key}" + ('-PROOF' if placeholder else '')


def make(key, url, out):
    placeholder = not url
    data = url or 'PLACEHOLDER: the website address is not set yet'
    stem = stem_for(key, placeholder)
    build(out / f'{stem}-print-cmyk.pdf', key, 'cmyk', data, placeholder)
    twin = out / f'{stem}-screen-rgb.pdf'
    build(twin, key, 'rgb', data, placeholder)
    previews(twin, stem, out)
    twin.unlink()
    print('wrote', out / f'{stem}-print-cmyk.pdf', '+ front and back pictures')


def sheet(out, group=None, name='intisar-card-options.png'):
    """One tall picture for a phone: every option in the group, front above back, with a big label."""
    from PIL import Image, ImageDraw, ImageFont
    card_w, pad, gap = 1180, 70, 34
    bg, ink = (233, 227, 216), (29, 43, 37)
    big = ImageFont.truetype(str(HERE / 'fonts' / 'serif-600.ttf'), 78)
    small = ImageFont.truetype(str(HERE / 'fonts' / 'sans-700.ttf'), 40)
    notes = {
        'fade': 'Your idea, with the new lettering',
        'ivory': 'Quiet ivory front, forest back',
        'forest': 'Dark front, name in the centre',
        'portrait': 'Upright card, her photo on the front',
        'cotton': 'Black on warm white. Only her name on the front',
        'noir': 'Matte black both sides, white lettering',
        'line': 'Her name and a city in one unbroken line',
        'field': 'Her orange as a flat field, black lettering',
        'fadelux': 'Your fade, her name, a city in one line',
        'fadesketch': 'Your fade with the hand-drawn buildings',
        'window': 'The fade and city inside one arched window',
        'cranecotton': 'Same front. Back on warm white',
        'cranefade': 'Same front. Back carries the fade too',
        'cranewith': '"Realtor with" and the Emarosh logo, like a signature',
        'cranesign': 'The Emarosh logo on a builder board in the drawing',
        'cranewords': 'Each line is a storey. Emarosh sign on the roof',
        'craneposter': 'A large italic word leads; an arrow points to the code',
        'chosen': 'Your front, your back, plus the billboard',
        'herolight': 'One big LED billboard carries the code and the names',
        'heronight': 'Same, at night: the screen really glows',
        'craneonly': 'One crane, one big code, a calm signature',
        'simple': 'Her block in the middle, small crane and code on the right',
        'sampleday': 'Clean daylight version, label upright beside the code',
        'samplesunset': 'The front fade becomes a sun behind the code',
        'samplenight': 'Black card, the code glows like an LED panel',
        'cranebillboard': 'Your idea: "INTISAR at Emarosh" on the roof, right side',
    }
    rows = []
    for key, d in DESIGNS.items():
        if d.get('group') != group:
            continue
        stem = stem_for(key, True)
        front, back = (Image.open(out / f'{stem}-{s}.png').convert('RGB') for s in ('front', 'back'))
        if d['trim'][0] > d['trim'][1]:           # wide card: front above back
            h = round(card_w * front.height / front.width)
            imgs = [(front.resize((card_w, h), Image.LANCZOS), 0, 0), (back.resize((card_w, h), Image.LANCZOS), 0, h + gap)]
            block_h = 2 * h + gap
        else:                                      # upright card: front and back side by side
            w = (card_w - gap) // 2
            h = round(w * front.height / front.width)
            imgs = [(front.resize((w, h), Image.LANCZOS), 0, 0), (back.resize((w, h), Image.LANCZOS), w + gap, 0)]
            block_h = h
        rows.append((d, notes[key], imgs, block_h))
    label_h = 190
    total_h = pad + sum(label_h + r[3] + pad for r in rows)
    img = Image.new('RGB', (card_w + 2 * pad, total_h), bg)
    draw = ImageDraw.Draw(img)
    y = pad
    for d, note, imgs, block_h in rows:
        draw.text((pad, y), f"Option {d['letter']}", font=big, fill=ink)
        draw.text((pad, y + 100), f"{d['title']}. {note}", font=small, fill=ink)
        y += label_h
        for im, dx, dy in imgs:
            shadow = Image.new('RGB', im.size, (196, 188, 176))
            img.paste(shadow, (pad + dx + 8, y + dy + 10))
            img.paste(im, (pad + dx, y + dy))
        y += block_h + pad
    img.save(out / name, optimize=True)
    print('wrote', out / name, img.size)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--design', choices=list(DESIGNS), default='fade')
    ap.add_argument('--all', action='store_true', help='Build every option.')
    ap.add_argument('--url', help='Website address for the QR code. Leave out for a placeholder proof.')
    ap.add_argument('--out', default=str(HERE / 'out'))
    ap.add_argument('--sheet', action='store_true', help='Also make the comparison picture (needs all proofs).')
    ap.add_argument('--minimal', action='store_true', help='Build the minimal set (E to H) and its comparison picture.')
    ap.add_argument('--group', choices=['minimal', 'fade', 'crane', 'emarosh', 'lettering', 'improved', 'sampling'], help='Build one set of options and its comparison picture.')
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    group = args.group or ('minimal' if args.minimal else None)
    if group:
        for key, d in DESIGNS.items():
            if d.get('group') == group:
                make(key, args.url, out)
        if not args.url:
            sheet(out, group, f'intisar-card-{group}-options.png')
    else:
        for key in (DESIGNS if args.all else [args.design]):
            make(key, args.url, out)
        if args.sheet:
            sheet(out)

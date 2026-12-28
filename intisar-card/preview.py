#!/usr/bin/env python3
"""Turns the screen-colour PDF into preview pictures (cut to the trim size), plus one sheet showing both sides."""
import sys
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw

pdf = Path(sys.argv[1]); stem = sys.argv[2] if len(sys.argv) > 2 else pdf.stem.replace('-screen-rgb', '')
out = pdf.parent
DPI = 600
MMPX = DPI / 25.4
doc = pymupdf.open(pdf)
sides = []
for i, name in enumerate(['front', 'back']):
    pix = doc[i].get_pixmap(dpi=DPI, alpha=False)
    full = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    b = round(3 * MMPX)
    trimmed = full.crop((b, b, full.width - b, full.height - b))
    trimmed.save(out / f'{stem}-{name}.png', optimize=True)
    sides.append((full, trimmed))
# Sheet: both sides as they will look once cut, on a neutral background.
pad = 110
w = sides[0][1].width + 2 * pad
h = sum(t.height for _, t in sides) + 3 * pad
sheet = Image.new('RGB', (w, h), (214, 208, 200))
y = pad
for _, t in sides:
    shadow = Image.new('RGB', (t.width, t.height), (170, 164, 156))
    sheet.paste(shadow, (pad + 10, y + 12))
    sheet.paste(t, (pad, y))
    y += t.height + pad
sheet.save(out / f'{stem}-both-sides.png', optimize=True)
print('pictures', [(n, t.size) for n, (_, t) in zip(['front', 'back'], sides)], 'sheet', sheet.size)

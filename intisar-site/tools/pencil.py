"""Turns a photograph into the pencil drawings used on the project cards: clean paper in
the lights, crisp drawn lines, and shadows built from layers of hatching.

Use: python3 pencil.py photo.jpg drawing.png [width]
Needs numpy and opencv-python. Cut the subject out of its background first if the
background should stay white."""
import sys
import numpy as np
import cv2

PAPER = (241, 239, 234)
INK = (30, 29, 28)

def hatch(h, w, angle, gap, seed, thick=0.34):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(angle)
    t = xx * np.cos(a) + yy * np.sin(a)
    wob = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 26) * 16
    line = 0.5 + 0.5 * np.cos((t + wob) * 2 * np.pi / gap)
    line = np.clip((line - (1 - thick)) / thick, 0, 1)
    press = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 9)
    return line * np.clip(0.8 + press * 2.0, 0.35, 1)

def xdog(g, sigma=1.1, k=1.6, tau=0.985, eps=0.012, phi=60):
    g1 = cv2.GaussianBlur(g, (0, 0), sigma)
    g2 = cv2.GaussianBlur(g, (0, 0), sigma * k)
    d = g1 - tau * g2
    return np.where(d >= eps, 1.0, 1.0 + np.tanh(phi * (d - eps))).astype(np.float32)

def draw(img, seed=3, line_sigma=1.2):
    h, w = img.shape[:2]
    den = cv2.fastNlMeansDenoisingColored(img, None, 7, 7, 7, 21)
    den = cv2.bilateralFilter(den, 9, 40, 9)
    gray = cv2.cvtColor(den, cv2.COLOR_BGR2GRAY)
    gray = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(6, 6)).apply(gray)
    g = gray.astype(np.float32) / 255.0
    # the drawn lines
    lines = xdog(g, sigma=line_sigma)
    lines = cv2.GaussianBlur(lines, (0, 0), 0.7)
    lines = np.clip((lines - 0.25) / 0.6, 0, 1)
    # tone, simplified so shadows fall in broad, calm areas
    tone = cv2.bilateralFilter(cv2.GaussianBlur(g, (0, 0), 2.2), 15, 0.16, 11)
    dark = np.clip(1.0 - tone, 0, 1)
    def ramp(a, b):
        return np.clip((dark - a) / (b - a), 0, 1)
    gap = max(6.0, w / 190)
    layers = (
        (hatch(h, w, 45, gap, seed), ramp(0.30, 0.46), 0.62),
        (hatch(h, w, -42, gap * 1.08, seed + 1), ramp(0.48, 0.62), 0.6),
        (hatch(h, w, 45, gap * 0.56, seed + 2, 0.42), ramp(0.64, 0.8), 0.7),
        (hatch(h, w, 8, gap * 0.6, seed + 3, 0.42), ramp(0.8, 0.94), 0.7),
    )
    out = np.ones((h, w), np.float32)
    for tex, mask, strength in layers:
        out *= 1.0 - strength * tex * mask
    out *= 1.0 - 0.20 * ramp(0.5, 1.0)            # a little soft graphite under the darkest hatching
    out *= 0.08 + 0.92 * lines
    rng = np.random.default_rng(seed + 9)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1)
    out = np.clip(out + grain * 0.012 * (1 - out) * 3, 0, 1)
    return out

def to_rgb(out, alpha=None):
    ink = np.array(INK[::-1], np.float32)
    pap = np.array(PAPER[::-1], np.float32)
    rgb = pap[None, None, :] * out[..., None] + ink[None, None, :] * (1 - out[..., None])
    if alpha is not None:
        rgb = rgb * alpha[..., None] + pap[None, None, :] * (1 - alpha[..., None])
    return rgb.astype(np.uint8)

def fade(h, w, margin=0.12, seed=5, bottom=0.18):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = np.minimum(xx, w - 1 - xx) / (w * margin)
    dy = np.minimum(yy / (h * margin), (h - 1 - yy) / (h * bottom))
    m = np.clip(np.minimum(dx, dy), 0, 1)
    rng = np.random.default_rng(seed)
    n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), w / 24) * 3.0
    m = np.clip(m * 1.3 + n * 0.55 * (1 - m), 0, 1)
    return cv2.GaussianBlur(m, (0, 0), w / 80)

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    img = cv2.imread(src)
    width = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
    s = width / img.shape[1]
    img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    out = draw(img)
    cv2.imwrite(dst, to_rgb(out, fade(*out.shape)))
    print('wrote', dst, out.shape)

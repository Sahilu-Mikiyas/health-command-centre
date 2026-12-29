"""Removes the studio backdrop behind Intisar for the home page, where she stands in
front of the sunset skyline. She herself is not changed: every solid pixel of her is
copied straight from the photo; only the backdrop becomes transparent.

Use: python3 cutout.py public/intisar-1080.jpg public/intisar-cut-1080.webp
Needs rembg, numpy and pillow."""
import sys
import numpy as np
from PIL import Image
from rembg import remove, new_session

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
cut = remove(im, session=new_session('u2net'), alpha_matting=True,
             alpha_matting_foreground_threshold=240, alpha_matting_background_threshold=15,
             alpha_matting_erode_size=8)
arr = np.asarray(cut).copy()
a = np.clip((arr[..., 3].astype(np.float32) / 255 - 0.12) / 0.8, 0, 1)   # a slightly tighter outline
arr[..., 3] = (a * 255).astype(np.uint8)
solid = a > 0.97
arr[..., :3][solid] = np.asarray(im)[solid]
Image.fromarray(arr, 'RGBA').save(dst, quality=90, method=6)

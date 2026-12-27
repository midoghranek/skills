"""Finish a render: bloom on the lights, a grade, a soft vignette, JPEG under 400 KB.
usage: python post.py day|night in.png out.jpg"""
import sys, io
import numpy as np
from PIL import Image, ImageFilter
mode, src, dst = sys.argv[1:4]
im = Image.open(src).convert("RGB"); w, h = im.size
a = np.asarray(im).astype(np.float32) / 255.0
lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
thr = 0.93 if mode == "day" else 0.82
hi = a * np.clip((lum - thr) / (1 - thr), 0, 1)[..., None]
hi_im = Image.fromarray((hi * 255).astype(np.uint8))
bloom = np.zeros_like(a)
for r, k in ((w / 130, 0.5), (w / 40, 0.45), (w / 12, 0.35)):
    bloom += np.asarray(hi_im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255.0 * k
a = 1 - (1 - a) * (1 - np.clip(bloom * (0.55 if mode == "day" else 1.6), 0, 1))
# grade
def curve(x, c): return x + c * (x - x * x) * (2 * x - 1) * 2.0
if mode == "day":
    # graduated filter over the sky, as a photographer would fit at this hour
    t = np.arange(h, dtype=np.float32) / h
    g = np.clip((0.36 - t) / 0.17, 0, 1); g = (g * g * (3 - 2 * g))[:, None, None]
    top = np.clip((0.2 - t) / 0.2, 0, 1)[:, None, None]                      # a little deeper again toward the zenith
    a = a * (1 - g * (1 - np.array([0.50, 0.55, 0.74], np.float32))) * (1 - 0.12 * top)
    a = curve(a, 0.55)
    a *= np.array([1.0, 1.0, 1.02], np.float32)
    sat = 1.12
else:
    a = np.clip(a - 0.012, 0, 1) ** 1.12
    a = curve(a, 0.35)
    a *= np.array([0.94, 1.0, 1.08], np.float32)
    sat = 1.15
l2 = (a @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
a = l2 + (a - l2) * sat
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
v = ((xx / w - 0.5) ** 2 * 1.3 + (yy / h - 0.5) ** 2 * 0.8)
a *= (1 - 0.42 * v)[..., None]
rng = np.random.default_rng(1)
a += rng.normal(0, 0.006, a.shape[:2])[..., None]
out = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
for q in (90, 86, 82, 78, 74, 70):
    b = io.BytesIO(); out.save(b, "JPEG", quality=q, optimize=True, progressive=True)
    if b.tell() < 395_000: break
open(dst, "wb").write(b.getvalue()); print(dst, w, h, q, b.tell())

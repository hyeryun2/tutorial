#!/usr/bin/env python3
"""Reel cover thumbnail (1080x1920, text kept inside the 4:5 grid crop). Usage: thumb.py PHOTO FONTDIR OUT.png"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

PHOTO, FD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1080, 1920

# --- photo: fill 9:16, keep both products in frame ---
im = Image.open(PHOTO).convert("RGB")
s = H / im.height
im = im.resize((round(im.width * s), H), Image.LANCZOS)
x0 = (im.width - W) // 2
im = im.crop((x0, 0, x0 + W, H))
im = ImageEnhance.Brightness(im).enhance(1.04)
im = ImageEnhance.Color(im).enhance(1.06)
im = ImageEnhance.Contrast(im).enhance(1.04)

# soft dark gradient at the top for legible white type
grad = np.zeros((H, W, 1), np.float32)
ys = np.arange(H, dtype=np.float32)[:, None, None]
grad[:] = np.clip(1 - ys / 900, 0, 1) ** 1.6 * 0.55
arr = np.asarray(im).astype(np.float32) / 255
arr = arr * (1 - grad) + np.array([0.10, 0.07, 0.08]) * grad

# --- sparkle glints on the products ---
def star(size):
    c = size // 2
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) - c
    r = np.sqrt(x * x + y * y) + 1e-6
    k = size / 300
    v = (np.exp(-(r / (7 * k)) ** 2) + 0.35 * np.exp(-(r / (22 * k)) ** 2)
         + np.exp(-(y / (1.8 * k)) ** 2) * np.exp(-np.abs(x) / (50 * k))
         + np.exp(-(x / (1.8 * k)) ** 2) * np.exp(-np.abs(y) / (50 * k)))
    return np.clip(v, 0, 1)

def add_star(a, cx, cy, size, gain=1.0):
    st = star(size)[..., None] * gain
    h = size // 2
    y0, x0_ = max(0, cy - h), max(0, cx - h)
    y1, x1 = min(H, cy - h + size), min(W, cx - h + size)
    sub = st[y0 - (cy - h):y1 - (cy - h), x0_ - (cx - h):x1 - (cx - h)]
    a[y0:y1, x0_:x1] = 1 - (1 - a[y0:y1, x0_:x1]) * (1 - sub)

for cx, cy, sz, g in [(752, 1015, 230, 0.95),   # ampoule shoulder highlight
                      (180, 1125, 170, 0.8),    # cream tube edge
                      (905, 1310, 120, 0.7)]:   # ampoule glass
    add_star(arr, cx, cy, sz, g)
im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))

# --- typography ---
def font(name, size, wght=None):
    f = ImageFont.truetype(f"{FD}/{name}", size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

anton = font("Anton-Regular.ttf", 200)
play = font("PlayfairDisplay-Italic[wght].ttf", 84, 600)
mont = font("Montserrat[wght].ttf", 32, 600)

layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)
PINK = (255, 200, 196, 255)

def line(text, f, top, fill, spacing=0):
    """draw centered so the glyphs' top edge sits at `top`; returns bottom edge"""
    if spacing:
        ws = [d.textlength(ch, font=f) for ch in text]
        total = sum(ws) + spacing * (len(text) - 1)
        bb = d.textbbox((0, 0), text, font=f)
        x, y = (W - total) / 2, top - bb[1]
        for ch, w in zip(text, ws):
            d.text((x, y), ch, font=f, fill=fill); x += w + spacing
        return top + (bb[3] - bb[1])
    bb = d.textbbox((0, 0), text, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], top - bb[1]), text, font=f, fill=fill)
    return top + (bb[3] - bb[1])

# stack inside y 295..630 (4:5 grid crop starts at 285; cream cap starts ~650)
y = line("PDRN  AMPOULE  +  CREAM", mont, 300, (255, 255, 255, 225), spacing=6)
y = line("GLASS SKIN", anton, y + 22, (255, 255, 255, 255))
y = line("in just 2 steps", play, y + 18, PINK)
print("text bottom", y)
SCRIPT_Y = y

# drop shadow for the type
sh = layer.split()[3].filter(ImageFilter.GaussianBlur(14))
shadow = Image.new("RGBA", (W, H), (20, 10, 12, 0)); shadow.putalpha(sh.point(lambda v: int(v * 0.7)))
im = Image.alpha_composite(im.convert("RGBA"), shadow)
im = Image.alpha_composite(im, layer)

# small sparkle next to the script line
a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
add_star(a, 842, SCRIPT_Y - 40, 130, 1.0)
add_star(a, 225, SCRIPT_Y - 70, 80, 0.85)
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

im.convert("RGB").save(OUT, quality=95)
print("saved", OUT)

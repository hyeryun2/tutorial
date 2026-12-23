#!/usr/bin/env python3
"""Reel cover in the user's TRAVEL_RIAN-style layout (left-aligned editorial: red bar,
spaced series label, cream bold headline, light subline). Usage: thumb_rian.py PHOTO OUT.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

PHOTO, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
FONTS = "/usr/share/fonts/opentype/inter"
CREAM, WHITE, RED = (253, 244, 229), (255, 255, 255), (187, 49, 49)
X = 80                                    # left margin, as in the reference

im = Image.open(PHOTO).convert("RGB")
s = H / im.height
im = im.resize((round(im.width * s), H), Image.LANCZOS)
x0 = (im.width - W) // 2
im = im.crop((x0, 0, x0 + W, H))
im = ImageEnhance.Color(im).enhance(1.05)

# darker, moody top (like the stormy sky in the reference) so the type reads cleanly
a = np.asarray(im).astype(np.float32) / 255
y = np.arange(H, dtype=np.float32)[:, None, None]
g = np.clip(1 - y / 820, 0, 1) ** 1.3 * 0.62
a = a * (1 - g) + np.array([0.11, 0.10, 0.11]) * g
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

d = ImageDraw.Draw(im)
f_label = ImageFont.truetype(f"{FONTS}/Inter-Medium.otf", 25)
f_head = ImageFont.truetype(f"{FONTS}/Inter-Bold.otf", 84)
f_sub = ImageFont.truetype(f"{FONTS}/Inter-Regular.otf", 32) if False else ImageFont.truetype(f"{FONTS}/Inter-Medium.otf", 32)

def text_at(xy, txt, f, fill, spacing=0):
    x, top = xy
    bb = d.textbbox((0, 0), "H", font=f)        # cap-height reference
    yy = top - bb[1]
    if spacing:
        for ch in txt:
            d.text((x, yy), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + spacing
    else:
        d.text((x, yy), txt, font=f, fill=fill)
    return top + (bb[3] - bb[1])

# block sits in the dark top, inside the 4:5 grid crop (y >= 285), above the cream cap (~650)
top = 300
d.rectangle((X, top, X + 64, top + 7), fill=RED)
yb = text_at((X, top + 38), "BEAUTY_RIAN", f_label, (255, 255, 255, 235), spacing=7)
yb = text_at((X, yb + 50), "Glass skin", f_head, CREAM)
yb = text_at((X, yb + 34), "in 2 steps", f_head, CREAM)
yb = text_at((X, yb + 42), "PDRN ampoule + cream routine", f_sub, WHITE)
print("block bottom", yb)
im.save(OUT, quality=95)

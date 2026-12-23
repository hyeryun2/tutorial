#!/usr/bin/env python3
"""Reel covers in the RIAN MAENG editorial layout (red bar, spaced name, cream bold headline,
light subline), in English / Korean+English / Chinese. Usage: thumb_rian.py PHOTO FONTDIR OUTDIR"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

PHOTO, FD, OUTD = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1080, 1920
INTER = "/usr/share/fonts/opentype/inter"
CREAM, WHITE, RED = (253, 244, 229), (255, 255, 255), (187, 49, 49)
X = 80

def vfont(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

VERSIONS = {
    "en": dict(head=["Glass skin", "in 2 steps"], sub="PDRN ampoule + cream routine",
               fh=(f"{INTER}/Inter-Bold.otf", 84, None), fs=(f"{INTER}/Inter-Medium.otf", 32, None)),
    "ko_en": dict(head=["2단계로 끝내는", "물광 피부"], sub="Glass skin in 2 steps",
                  fh=(f"{FD}/Pretendard-Bold.otf", 82, None), fs=(f"{INTER}/Inter-Medium.otf", 32, None)),
    "zh": dict(head=["两步打造", "水光肌"], sub="PDRN安瓶 + 面霜 护肤步骤",
               fh=(f"{FD}/NotoSansSC.ttf", 84, 700), fs=(f"{FD}/NotoSansSC.ttf", 32, 500)),
}

def base():
    im = Image.open(PHOTO).convert("RGB")
    s = H / im.height
    im = im.resize((round(im.width * s), H), Image.LANCZOS)
    x0 = (im.width - W) // 2
    im = ImageEnhance.Color(im.crop((x0, 0, x0 + W, H))).enhance(1.05)
    a = np.asarray(im).astype(np.float32) / 255
    y = np.arange(H, dtype=np.float32)[:, None, None]
    g = np.clip(1 - y / 820, 0, 1) ** 1.3 * 0.62
    a = a * (1 - g) + np.array([0.11, 0.10, 0.11]) * g
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

f_label = ImageFont.truetype(f"{INTER}/Inter-Medium.otf", 25)
for name, v in VERSIONS.items():
    im = base(); d = ImageDraw.Draw(im)
    fh, fs = vfont(*v["fh"]), vfont(*v["fs"])

    def text_at(top, txt, f, fill, spacing=0, ref=None):
        bb = d.textbbox((0, 0), ref or txt, font=f)
        x, yy = X, top - bb[1]
        if spacing:
            for ch in txt:
                d.text((x, yy), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + spacing
        else:
            d.text((x, yy), txt, font=f, fill=fill)
        return top + (bb[3] - bb[1])

    top = 290                                            # inside the 4:5 grid crop
    d.rectangle((X, top, X + 64, top + 7), fill=RED)
    yb = text_at(top + 38, "RIAN MAENG", f_label, (255, 255, 255, 235), spacing=7, ref="H")
    ref = v["head"][0]
    yb = text_at(yb + 44, v["head"][0], fh, CREAM, ref=ref)
    for ln in v["head"][1:]:
        yb = text_at(yb + 24, ln, fh, CREAM, ref=ref)
    yb = text_at(yb + 32, v["sub"], fs, WHITE)
    out = os.path.join(OUTD, f"thumbnail_{name}.png")
    im.save(out)
    print(name, "block bottom", yb, "->", out)

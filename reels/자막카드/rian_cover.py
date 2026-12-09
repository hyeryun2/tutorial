"""TRAVEL_RIAN brand guide v1.0 - reel thumbnail 9:16, text inside centre 4:5 safe area."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
PF, PHOTO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
SAFE_T, SAFE_B = 285, 1635          # centre 4:5 (1080x1350)
IVORY = (247, 243, 234, 255); FOREST = (35, 61, 51, 255); NAVY = (36, 60, 88, 255)
ROSE = (217, 163, 154, 255); DROSE = (181, 112, 106, 255)

def play(weight, italic, size):
    return ImageFont.truetype(f"{PF}/playfair-display-latin-{weight}-{'italic' if italic else 'normal'}.woff", size)
def serif_kr(size):
    for i in range(8):
        try: f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc", size, index=i)
        except OSError: break
        if " KR" in f.getname()[0]: return f
    raise SystemExit("Noto Serif CJK KR SemiBold not found")

def spaced(d, x, y, t, f, col, tr):
    for ch in t:
        d.text((x, y), ch, font=f, fill=col); x += d.textlength(ch, font=f) + tr
    return x
def spaced_w(d, t, f, tr): return sum(d.textlength(c, font=f) + tr for c in t) - tr

def photo_fill(path, box_w, box_h, focus_y=0.5):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    w, h = im.size
    if w / h > box_w / box_h:
        nw = int(h * box_w / box_h); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w * box_h / box_w); y0 = int(max(0, min(h - nh, focus_y * h - nh / 2))); im = im.crop((0, y0, w, y0 + nh))
    return im.resize((box_w, box_h), Image.LANCZOS).convert("RGBA")

def shade(y0, y1, a1):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(y0, H):
        t = min(1, (y - y0) / (y1 - y0)); d.line([(0, y), (W, y)], fill=(10, 12, 12, int(a1 * t ** 1.5)))
    return g

def soft(layer, op=0.4, r=8):
    a = layer.split()[3]; s = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    s.putalpha(a.point(lambda v: int(v * op))); return s.filter(ImageFilter.GaussianBlur(r))

LABEL, EN, KR = "TRAVEL DIARY  ·  CHEONAN", "My Little Joys", "세상에 하나뿐인 키링"
KR_EN = "A one-of-a-kind keyring"

# A) photo full-bleed (사진형 표지): Ivory text, Rose italic on photo
def cover_photo(name, focus_y=0.42):
    im = photo_fill(PHOTO, W, H, focus_y)
    im = Image.alpha_composite(im, shade(1080, 1700, 175))
    t = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(t)
    spaced(d, 80, SAFE_T + 40, "TRAVEL_RIAN", play(500, False, 30), IVORY, 7)
    y = 1270
    spaced(d, 82, y, LABEL, play(500, False, 26), (247, 243, 234, 230), 6)
    d.text((76, y + 40), EN, font=play(400, True, 92), fill=ROSE)
    d.text((80, y + 170), KR, font=serif_kr(62), fill=IVORY)
    d.text((82, y + 268), KR_EN, font=play(400, False, 34), fill=(247, 243, 234, 225))
    im = Image.alpha_composite(Image.alpha_composite(im, soft(t)), t)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

# B) ivory background with framed photo (에세이형 표지): Forest label/logo, Deep Rose italic, Navy title
def cover_ivory(name, focus_y=0.42):
    im = Image.new("RGBA", (W, H), IVORY); d = ImageDraw.Draw(im)
    f = play(500, False, 28); s = "TRAVEL_RIAN"; spaced(d, (W - spaced_w(d, s, f, 7)) / 2, SAFE_T + 34, s, f, FOREST, 7)
    px, py, pw, ph = 90, SAFE_T + 110, W - 180, 880
    im.alpha_composite(photo_fill(PHOTO, pw, ph, focus_y), (px, py)); d = ImageDraw.Draw(im)
    y = py + ph + 46
    f = play(500, False, 24); spaced(d, (W - spaced_w(d, LABEL, f, 6)) / 2, y, LABEL, f, FOREST, 6)
    f = play(400, True, 84); d.text(((W - d.textlength(EN, font=f)) / 2, y + 34), EN, font=f, fill=DROSE)
    f = serif_kr(54); d.text(((W - d.textlength(KR, font=f)) / 2, y + 150), KR, font=f, fill=NAVY)
    f = play(400, False, 32); d.text(((W - d.textlength(KR_EN, font=f)) / 2, y + 236), KR_EN, font=f, fill=FOREST)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)
    return y + 236 + 44

cover_photo("RIAN_릴스썸네일_A_사진형")
print("ivory bottom", cover_ivory("RIAN_릴스썸네일_B_아이보리"))

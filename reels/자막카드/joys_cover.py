"""travel_rian 'KOREAN LIFE' editorial reel cover (My Little Joys)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
PRET, PLAY, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920

def kr_serif(size):
    for i in range(6):
        f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", size, index=i)
        if "KR" in f.getname()[0]: return f
    raise SystemExit("no KR serif")

def fit(photo, focus_y=0.5, dim=0.0):
    im = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
    w, h = im.size
    if w / h > W / H:
        nw = int(h * W / H); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w * H / W); y0 = int(max(0, min(h - nh, focus_y * h - nh / 2))); im = im.crop((0, y0, w, y0 + nh))
    im = im.resize((W, H), Image.LANCZOS).convert("RGBA")
    if dim: im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * dim))))
    return im

def vgrad(y0, y1, a0, a1):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0); a = a0 + (a1 - a0) * (t ** 1.4)
        d.line([(0, y), (W, y)], fill=(8, 6, 6, int(a)))
    return g

def soft_shadow(layer, op=0.35, r=10):
    a = layer.split()[3]
    s = Image.new("RGBA", layer.size, (0, 0, 0, 0)); s.putalpha(a.point(lambda v: int(v * op)))
    return s.filter(ImageFilter.GaussianBlur(r))

def make(photo, name, label="KOREAN LIFE", t1="My Little", t2="Joys", sub="세상에 하나뿐인 키링",
         focus_y=0.5, dim=0.0, ty=1280):
    im = fit(photo, focus_y, dim)
    im = Image.alpha_composite(im, vgrad(0, 520, 110, 0))          # gentle top shade for label
    im = Image.alpha_composite(im, vgrad(1050, H, 0, 215))         # bottom shade for title
    # pink circles (bottom-left), like the template
    c = Image.new("RGBA", (W, H)); cd = ImageDraw.Draw(c)
    cd.ellipse([-120, 1700, 260, 2080], fill=(236, 190, 188, 120))
    cd.ellipse([95, 1800, 395, 2100], fill=(236, 190, 188, 120))
    im = Image.alpha_composite(im, c)
    txt = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(txt)
    # label: letter-spaced caps + short rule
    lf = ImageFont.truetype(f"{PRET}/Pretendard-Regular.otf", 30); x = 80
    for ch in label:
        d.text((x, 292), ch, font=lf, fill=(255, 255, 255, 235)); x += d.textlength(ch, font=lf) + 11
    d.line([(80, 352), (232, 352)], fill=(255, 255, 255, 220), width=2)
    # italic serif title
    tf = ImageFont.truetype(PLAY, 132)
    d.text((72, ty), t1, font=tf, fill=(255, 255, 255, 255))
    d.text((72, ty + 138), t2, font=tf, fill=(255, 255, 255, 255))
    # Korean serif subtitle
    d.text((80, ty + 318), sub, font=kr_serif(46), fill=(255, 255, 255, 240))
    im = Image.alpha_composite(im, soft_shadow(txt))
    im = Image.alpha_composite(im, txt)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

if __name__ == "__main__":
    P = sys.argv[4]
    make(f"{P}/user_xmas_smooth.jpg", "MyLittleJoys_A_크리스마스", dim=0.18)
    make(f"{P}/20261203_202122.jpg", "MyLittleJoys_B_차키", dim=0.12)

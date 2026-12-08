import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, BGD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
def F(w, s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf", s)
CORAL = (250, 111, 82, 255); WHITE = (255, 255, 255, 255); NAVY = (11, 38, 77, 255)
SKY = (120, 170, 235, 255)

def tw(d, t, f, tr=0): return sum(d.textlength(c, font=f) + tr for c in t) - tr

def text(base, items, sh=0.6, blur=10):
    """items: (x or None=center, y, runs[(t,col)], font, track)"""
    txt = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(txt)
    for x, y, runs, f, tr in items:
        if x is None: x = (W - tw(d, "".join(r[0] for r in runs), f, tr)) / 2
        for t, c in runs:
            for ch in t:
                d.text((x, y), ch, font=f, fill=c); x += d.textlength(ch, font=f) + tr
    a = txt.split()[3]
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.putalpha(a.point(lambda v: v * sh)); s = s.filter(ImageFilter.GaussianBlur(blur))
    s2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s2.putalpha(a.point(lambda v: v * 0.5)); s2 = s2.filter(ImageFilter.GaussianBlur(2))
    o = Image.alpha_composite(base, s); o.alpha_composite(s2, (0, 2))
    return Image.alpha_composite(o, txt)

def grad(y0, y1, amax):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(y0, y1):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(amax * ((y - y0) / (y1 - y0)) ** 1.4)))
    return g

def chip(im, x, y, label, f, bg, fg, padx=22, h=None):
    d = ImageDraw.Draw(im); w = d.textlength(label, font=f); a, de = f.getmetrics(); h = h or a + de + 14
    d.rounded_rectangle([x, y, x + w + padx * 2, y + h], 10, fill=bg)
    d.text((x + padx, y + (h - a - de) / 2 + 1), label, font=f, fill=fg)
    return x + w + padx * 2


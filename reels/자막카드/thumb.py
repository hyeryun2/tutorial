import sys, os
sys.path.insert(0, "")
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, BGD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
def F(w, s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf", s)
WHITE = (255, 255, 255, 255); SOFT = (255, 255, 255, 220); WARM = (255, 236, 196, 255)

def tw(d, t, f, tr): return sum(d.textlength(c, font=f) + tr for c in t) - tr

def layer(items):
    txt = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(txt)
    for y, runs, f, tr in items:
        x = (W - tw(d, "".join(r[0] for r in runs), f, tr)) / 2
        for t, c in runs:
            for ch in t:
                d.text((x, y), ch, font=f, fill=c); x += d.textlength(ch, font=f) + tr
    a = txt.split()[3]
    s1 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s1.putalpha(a.point(lambda v: v * 0.75)); s1 = s1.filter(ImageFilter.GaussianBlur(18))
    s2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s2.putalpha(a.point(lambda v: v * 0.55)); s2 = s2.filter(ImageFilter.GaussianBlur(3))
    o = Image.alpha_composite(Image.new("RGBA", (W, H)), s1); o.alpha_composite(s2, (0, 2))
    return Image.alpha_composite(o, txt)

def grad(y0, y1, amax, up=False):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(y0, y1):
        r = (y - y0) / (y1 - y0); r = 1 - r if up else r
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(amax * r ** 1.5)))
    return g

def make(bg, name, y, eng=False, top=False):
    im = Image.open(f"{BGD}/{bg}").convert("RGBA")
    im = Image.alpha_composite(im, grad(0, 900, 130, up=True) if top else grad(y - 300, H, 165))
    items = [(y, [("CHEONAN DATE IDEA", SOFT)], F("Medium", 32), 10),
             (y + 60, [("천안 ", WHITE), ("이색데이트", WARM)], F("ExtraBold", 132), -4),
             (y + 238, [("밥·카페 말고, 이런 데이트 어때?", WHITE)], F("SemiBold", 54), -1)]
    if eng:
        items.append((y + 330, [("Make your own gemstone keyring together", SOFT)], F("Medium", 38), 0))
    im = Image.alpha_composite(im, layer(items))
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

make("bg_193359_3.0.jpg", "썸네일_A_크리스마스", 1190)
make("bg_193359_3.0.jpg", "썸네일_A_크리스마스_영문", 1150, eng=True)
make("bg_193424_1.0.jpg", "썸네일_B_손바닥", 1190)
make("bg_201412_2.0.jpg", "썸네일_C_파우치", 300, top=True)

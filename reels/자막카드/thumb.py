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

# 1) Reel-style covers: frame + centered plain white text (like 다낭 용다리쇼 / 호이안 covers)
def reel_cover(bg, name, l1, l2, y=1250):
    im = Image.open(f"{BGD}/{bg}").convert("RGBA")
    f = F("SemiBold", 66)
    im = text(im, [(None, y, [(l1, WHITE)], f, -1), (None, y + 88, [(l2, WHITE)], f, -1)], sh=0.75, blur=12)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

# 2) Card-news-style cover (like 서울랜드 / 대만 예스진지 covers)
def card_cover(bg, name):
    im = Image.open(f"{BGD}/{bg}").convert("RGBA")
    im = Image.alpha_composite(im, grad(820, H, 235))
    chip(im, 64, 280, "TRAVEL_RIAN", F("Bold", 26), (120, 170, 235, 235), WHITE, padx=16)
    y = 1000
    chip(im, 64, y, "천안 실내데이트 · 솔직 후기", F("Bold", 32), CORAL, WHITE, padx=18)
    T = F("Black", 104)
    im = text(im, [(60, y + 80, [("밥·카페 말고", WHITE)], T, -4),
                   (60, y + 204, [("원석 키링", WHITE)], T, -4),
                   (60, y + 328, [("만들기 데이트!", CORAL)], T, -4),
                   (66, y + 474, [("세상에 하나뿐인 키링, 1시간이면 완성", WHITE)], F("SemiBold", 40), -1)], sh=0.5, blur=8)
    chip(im, 64, y + 548, "천안 맹수 · 1인 5만원 · 무료 주차", F("Bold", 34), (120, 170, 235, 235), WHITE, padx=18)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

reel_cover("20261203_202122.jpg", "썸네일_1_릴스_차키", "자동차 키에 달면 이런 느낌", "천안에서 직접 만든 원석 키링", y=1300)
reel_cover("1796308158557.jpg", "썸네일_2_릴스_크리스마스", "밥·카페 데이트 지겨울 때", "천안에서 이거 해보세요", y=1300)
card_cover("1796308158466.jpg", "썸네일_3_카드뉴스형")

# 3b) card-news cover with keyring kept clear of text: photo on top, text on dark lower area
def card_cover_clear(photo, name, off=-80):
    from PIL import ImageOps
    ph = ImageOps.exif_transpose(Image.open(photo)).convert("RGBA")
    ph = ph.resize((W, int(ph.height * W / ph.width)), Image.LANCZOS)
    im = Image.new("RGBA", (W, H), (12, 14, 16, 255)); im.alpha_composite(ph, (0, off))
    bot = off + ph.height
    g = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(g)
    for y in range(bot - 420, bot):
        gd.line([(0, y), (W, y)], fill=(12, 14, 16, int(255 * ((y - (bot - 420)) / 420) ** 1.3)))
    im = Image.alpha_composite(im, g)
    chip(im, 64, 280, "TRAVEL_RIAN", F("Bold", 26), (120, 170, 235, 235), WHITE, padx=16)
    y = 1060
    chip(im, 64, y, "천안 실내데이트 · 솔직 후기", F("Bold", 32), CORAL, WHITE, padx=18)
    T = F("Black", 96)
    im = text(im, [(60, y + 76, [("밥·카페 말고", WHITE)], T, -4),
                   (60, y + 190, [("원석 키링", WHITE)], T, -4),
                   (60, y + 304, [("만들기 데이트!", CORAL)], T, -4),
                   (66, y + 440, [("세상에 하나뿐인 키링, 1시간이면 완성", WHITE)], F("SemiBold", 38), -1)], sh=0.5, blur=8)
    chip(im, 64, y + 508, "천안 맹수 · 1인 5만원 · 무료 주차", F("Bold", 32), (120, 170, 235, 235), WHITE, padx=18)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

import sys as _s
PH = _s.argv[4] if len(_s.argv) > 4 else None
if PH:
    card_cover_clear(f"{PH}/1796308158466.jpg", "썸네일_3_카드뉴스형_v2", off=-90)
    card_cover_clear(f"{PH}/1796308158557.jpg", "썸네일_3_카드뉴스형_v2b", off=-120)

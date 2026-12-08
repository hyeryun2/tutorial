import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, BGD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
def F(w, s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf", s)
CORAL = (250, 111, 82, 255); NAVY = (11, 38, 77, 255); CREAM = (252, 248, 239, 255)
WHITE = (255, 255, 255, 255); PEACH = (248, 176, 145, 255)
SAFE_T, SAFE_B = 240, 1680   # 3:4 profile-grid area

def shadow_text(base, items):
    txt = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(txt)
    for x, y, t, f, c, tr in items:
        for ch in t:
            d.text((x, y), ch, font=f, fill=c); x += d.textlength(ch, font=f) + tr
    a = txt.split()[3]
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.putalpha(a.point(lambda v: v * 0.45)); s = s.filter(ImageFilter.GaussianBlur(10))
    return Image.alpha_composite(Image.alpha_composite(base, s), txt)

def grad(y0, y1, amax, up=False):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(y0, y1):
        r = (y - y0) / (y1 - y0); r = 1 - r if up else r
        d.line([(0, y), (W, y)], fill=(4, 14, 30, int(amax * r ** 1.3)))
    return g

def header(im, dark=False):
    d = ImageDraw.Draw(im); c = NAVY if dark else WHITE
    f = F("Bold", 34); d.text((72, SAFE_T + 40), "TRAVEL_RIAN", font=f, fill=c)
    w = d.textlength("TRAVEL_RIAN", font=f); d.line([(72, SAFE_T + 92), (72 + w, SAFE_T + 92)], fill=c, width=3)
    r = "DATE GUIDE"; d.text((W - 72 - d.textlength(r, font=f), SAFE_T + 40), r, font=f, fill=c)

# ---- A: photo cover (Vienna style) ----
def photo_cover(bg, name, eng=False, flip=True, off=0, top=1250, amax=215):
    ph = Image.open(f"{BGD}/{bg}").convert("RGBA")
    if flip: ph = ph.transpose(Image.FLIP_LEFT_RIGHT)
    im = Image.new("RGBA", (W, H), (4, 14, 30, 255)); im.alpha_composite(ph, (0, off))
    if off:
        g = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(g)
        for y in range(off, off + 380):
            gd.line([(0, y), (W, y)], fill=(4, 14, 30, int(255 * (1 - (y - off) / 380) ** 1.4)))
        im = Image.alpha_composite(im, g)
    im = Image.alpha_composite(im, grad(0, top, amax, up=True))
    im = Image.alpha_composite(im, grad(1500, H, 150))
    header(im)
    T = F("Black", 124); y = SAFE_T + 190
    items = [(72, y, "천안", T, WHITE, -4),
             (72, y + 148, "이색 실내데이트", T, CORAL, -5),
             (72, y + 296, "원석 키링 만들기", T, WHITE, -5)]
    sub = F("SemiBold", 50)
    items += [(76, y + 470, "밥·카페 데이트 지겨울 때", sub, WHITE, -1),
              (76, y + 536, "여기 어때요?", sub, WHITE, -1)]
    if eng:
        items.append((76, y + 616, "Make your own gemstone keyring together", F("SemiBold", 34), WHITE, 0))
    im = shadow_text(im, items)
    d = ImageDraw.Draw(im); d.text((72, SAFE_B - 70), "CHEONAN, KOREA", font=F("Bold", 34), fill=WHITE)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

# ---- B: cream editorial cover (Hong Kong style) ----
def cream_cover(bg, name, crop_y=520):
    im = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(im)
    header(im, dark=True)
    d.line([(72, SAFE_T + 112), (W - 72, SAFE_T + 112)], fill=NAVY, width=2)
    y = SAFE_T + 160
    chip = "천안 실내데이트"; cf = F("Bold", 42); cw = d.textlength(chip, font=cf)
    d.rectangle([72, y, 72 + cw + 44, y + 72], fill=CORAL); d.text((94, y + 10), chip, font=cf, fill=WHITE)
    T = F("Black", 112)
    d.text((70, y + 100), "세상에 하나뿐인", font=T, fill=NAVY)
    d.text((70, y + 236), "원석 키링 만들기", font=T, fill=CORAL)
    d.text((74, y + 384), "가격 · 소요시간 · 예약 방법 총정리", font=F("Bold", 48), fill=NAVY)
    ph = Image.open(f"{BGD}/{bg}").convert("RGBA")
    pw, phh = W - 144, 560
    ph = ph.resize((pw, int(ph.height * pw / ph.width)), Image.LANCZOS).crop((0, crop_y, pw, crop_y + phh))
    py = y + 470; im.alpha_composite(ph, (72, py))
    d = ImageDraw.Draw(im); ny = py + phh + 36
    d.rectangle([72, ny, 82, ny + 100], fill=CORAL)
    nf = F("Bold", 40)
    d.text((108, ny - 2), "밥·카페 말고 색다른 연말 데이트!", font=nf, fill=NAVY)
    d.text((108, ny + 52), "1인 5만원 · 약 1시간 · 무료 주차", font=nf, fill=NAVY)
    d.line([(72, SAFE_B - 20), (W - 72, SAFE_B - 20)], fill=NAVY, width=2)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

photo_cover("bg_193359.jpg", "썸네일_A_포토", off=560, top=900, amax=120)
photo_cover("bg_193359.jpg", "썸네일_A_포토_영문", eng=True, off=620, top=900, amax=120)
photo_cover("bg_201412.jpg", "썸네일_D_포토_파우치", flip=False, off=380, top=900, amax=120)
cream_cover("bg_193652.jpg", "썸네일_B_크림", crop_y=560)
cream_cover("bg_193424.jpg", "썸네일_C_크림_손", crop_y=300)

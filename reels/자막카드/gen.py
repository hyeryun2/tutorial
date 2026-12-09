import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
def F(w, s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf", s)
WHITE = (255, 255, 255, 255)
SOFT = (255, 255, 255, 215)
WARM = (217, 163, 154, 255)   # TRAVEL_RIAN Rose #D9A39A

def tw(d, t, f, tr): return sum(d.textlength(c, font=f) + tr for c in t) - tr if t else 0

def text_layer(items):
    """items: (x_center|None, y, runs, font, track). runs=[(text,color)]. returns RGBA with soft shadow"""
    txt = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(txt)
    for cx, y, runs, f, tr in items:
        full = "".join(r[0] for r in runs)
        x = (W - tw(d, full, f, tr)) / 2 if cx is None else cx
        for t, col in runs:
            for c in t:
                d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + tr
    a = txt.split()[3]
    sh_wide = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh_wide.putalpha(a.point(lambda v: v * 0.7))
    sh_wide = sh_wide.filter(ImageFilter.GaussianBlur(14))
    sh_tight = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh_tight.putalpha(a.point(lambda v: v * 0.55))
    sh_tight = sh_tight.filter(ImageFilter.GaussianBlur(3))
    out = Image.new("RGBA", (W, H))
    out = Image.alpha_composite(out, sh_wide)
    out.alpha_composite(sh_tight, (0, 2))
    return Image.alpha_composite(out, txt)

def grad(y0, y1, amax):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(y0, y1):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(amax * ((y - y0) / (y1 - y0)) ** 1.6)))
    return g

events = []
def save(name, img, st, en): img.save(f"{OUT}/{name}.png"); events.append({"name": name, "st": st, "en": en})

SM, BG = F("SemiBold", 48), F("Bold", 72)
def sub(top, main_runs, y=1210):
    return text_layer([(None, y, [(top, SOFT)], SM, 0), (None, y + 66, main_runs, BG, -1)])

# hook
save("s01", text_layer([
    (None, 1110, [("CHEONAN, KOREA", SOFT)], F("Medium", 30), 9),
    (None, 1170, [("맨날 밥 먹고 카페 가는", WHITE)], F("SemiBold", 62), -1),
    (None, 1252, [("데이트가 ", WHITE), ("지겹다면?", WARM)], F("ExtraBold", 84), -2)]), 0.0, 3.0)
# interior
save("s02", text_layer([
    (None, 1200, [("천안에서 발견한", SOFT)], SM, 0),
    (None, 1266, [("이색 실내데이트", WHITE)], F("ExtraBold", 84), -2)]), 3.0, 5.0)
S = [("s03", 5, 8, "취향대로", [("원석", WARM), ("을 고르고", WHITE)]),
     ("s04", 8, 11, "원하는 장식으로", [("나만의 조합", WARM), (" 완성", WHITE)]),
     ("s05", 11, 14, "세상에 단 하나뿐인", [("원석 키링", WARM), (" 만들기", WHITE)]),
     ("s06", 14, 17, "똥손인 저도", [("쉽게", WARM), (" 만들었어요", WHITE)]),
     ("s07", 17, 20, "오랜만에 느끼는", [("사부작사부작", WARM), ("의 재미", WHITE)]),
     ("s08", 20, 23, "남자친구에게 줄", [("연말 선물", WARM), (" 완성", WHITE)]),
     ("s09", 23, 26, "커플끼리", [("서로 만들어줘도", WARM), (" 좋아요", WHITE)])]
for n, st, en, top, runs in S:
    save(n, sub(top, runs), st, en)

# ending: title upper, info lower over soft bottom gradient (no boxes)
save("s10", text_layer([
    (None, 250, [("이번 연말엔", SOFT)], F("Medium", 48), 0),
    (None, 320, [("색다른 데이트", WARM), (" 어때요?", WHITE)], F("ExtraBold", 80), -2)]), 26.0, 30.35)
info = grad(900, 1920, 190)
lf, vf = F("SemiBold", 36), F("Medium", 46)
items = [(None, 1240, [("MAENGSOO", SOFT)], F("SemiBold", 28), 10),
         (None, 1282, [("천안 맹수", WHITE)], F("ExtraBold", 68), -2)]
y = 1400
for lab, val in [("가격", "1인 50,000원"), ("소요", "약 1시간"), ("주차", "무료 주차"),
                 ("예약", "네이버 사전 예약"), ("", "당일 예약은 전화 문의")]:
    if lab: items.append((300, y + 5, [(lab, WARM)], lf, 2))
    items.append((420, y, [(val, WHITE)], vf, 0))
    y += 64
lay = text_layer(items)
d = ImageDraw.Draw(lay); d.line([(470, 1380), (610, 1380)], fill=(255, 255, 255, 150), width=2)
save("s11", Image.alpha_composite(info, lay), 27.2, 30.35)
json.dump(events, open(f"{OUT}/events.json", "w")); print("ok", y)

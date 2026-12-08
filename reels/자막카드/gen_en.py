import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
def F(w, s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf", s)
WHITE = (255, 255, 255, 255)
SOFT = (255, 255, 255, 215)
WARM = (255, 236, 196, 255)   # soft warm cream accent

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

SM, BG, EN = F("SemiBold", 48), F("Bold", 72), F("Medium", 38)
ENC = (255, 255, 255, 200)
def sub(top, main_runs, en, y=1160):
    return text_layer([(None, y, [(top, SOFT)], SM, 0), (None, y + 66, main_runs, BG, -1),
                       (None, y + 172, [(en, ENC)], EN, 0)])

save("s01", text_layer([
    (None, 1060, [("CHEONAN, KOREA", SOFT)], F("Medium", 30), 9),
    (None, 1120, [("맨날 밥 먹고 카페 가는", WHITE)], F("SemiBold", 62), -1),
    (None, 1202, [("데이트가 ", WHITE), ("지겹다면?", WARM)], F("ExtraBold", 84), -2),
    (None, 1330, [("Tired of the same old dinner-and-café dates?", ENC)], EN, 0)]), 0.0, 3.0)
save("s02", text_layer([
    (None, 1150, [("천안에서 발견한", SOFT)], SM, 0),
    (None, 1216, [("이색 실내데이트", WHITE)], F("ExtraBold", 84), -2),
    (None, 1340, [("A unique indoor date spot in Cheonan", ENC)], EN, 0)]), 3.0, 5.0)
S = [("s03", 5, 8, "취향대로", [("원석", WARM), ("을 고르고", WHITE)], "Pick your own gemstones"),
     ("s04", 8, 11, "원하는 장식으로", [("나만의 조합", WARM), (" 완성", WHITE)], "Mix and match the charms you love"),
     ("s05", 11, 14, "세상에 단 하나뿐인", [("원석 키링", WARM), (" 만들기", WHITE)], "Make a one-of-a-kind gemstone keyring"),
     ("s06", 14, 17, "똥손인 저도", [("쉽게", WARM), (" 만들었어요", WHITE)], "Easy enough even for clumsy hands"),
     ("s07", 17, 20, "오랜만에 느끼는", [("사부작사부작", WARM), ("의 재미", WHITE)], "The quiet joy of making something by hand"),
     ("s08", 20, 23, "남자친구에게 줄", [("연말 선물", WARM), (" 완성", WHITE)], "A year-end gift for my boyfriend, done"),
     ("s09", 23, 26, "커플끼리", [("서로 만들어줘도", WARM), (" 좋아요", WHITE)], "Perfect for couples to make for each other")]
for n, st, en, top, runs, eng in S:
    save(n, sub(top, runs, eng), st, en)

save("s10", text_layer([
    (None, 230, [("이번 연말엔", SOFT)], F("Medium", 48), 0),
    (None, 300, [("색다른 데이트", WARM), (" 어때요?", WHITE)], F("ExtraBold", 80), -2),
    (None, 420, [("Try a different kind of date this holiday season", ENC)], F("Medium", 36), 0)]), 26.0, 30.35)
info = grad(860, 1920, 200)
lf, vf, ef = F("SemiBold", 34), F("Medium", 44), F("Regular", 32)
items = [(None, 1180, [("MAENGSOO  ·  CHEONAN, KOREA", SOFT)], F("SemiBold", 26), 7),
         (None, 1222, [("천안 맹수", WHITE)], F("ExtraBold", 68), -2)]
y = 1345
for lab, val, eng in [("가격", "1인 50,000원", "₩50,000 per person"), ("소요", "약 1시간", "About 1 hour"),
                      ("주차", "무료 주차", "Free parking"), ("예약", "네이버 사전 예약", "Book on Naver"),
                      ("", "당일 예약은 전화 문의", "Same-day: call us")]:
    if lab: items.append((150, y + 5, [(lab, WARM)], lf, 2))
    items.append((260, y, [(val, WHITE)], vf, 0))
    items.append((660, y + 8, [(eng, ENC)], ef, 0))
    y += 64
lay = text_layer(items)
ImageDraw.Draw(lay).line([(470, 1322), (610, 1322)], fill=(255, 255, 255, 150), width=2)
save("s11", Image.alpha_composite(info, lay), 27.2, 30.35)
json.dump(events, open(f"{OUT}/events.json", "w")); print("ok", y)

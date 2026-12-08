import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = sys.argv[1]   # font dir
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
def F(w, s): return ImageFont.truetype(f"{FD}/Pretendard-{w}.otf", s)

INK = (24, 27, 43, 255)        # deep navy-charcoal
SUB = (96, 100, 118, 255)      # muted gray
ACC = (44, 66, 190, 255)       # lapis blue
WHITE = (255, 255, 255)

def runs_width(d, runs, font, track):
    w = 0
    for txt, _ in runs:
        for ch in txt:
            w += d.textlength(ch, font=font) + track
    return w - track

def draw_runs(d, x, y, runs, font, track):
    for txt, col in runs:
        for ch in txt:
            d.text((x, y), ch, font=font, fill=col)
            x += d.textlength(ch, font=font) + track

def card(lines, cy=1330, name="x", eyebrow=None, pad=(64, 46), gap=14):
    """lines: list of (runs, font, track). runs: [(text,color)]"""
    tmp = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(tmp)
    widths, heights = [], []
    for runs, font, tr in lines:
        widths.append(runs_width(d, runs, font, tr))
        a, de = font.getmetrics(); heights.append(a + de)
    eb_h = 0
    if eyebrow:
        ef = F("SemiBold", 26); eb_w = runs_width(d, [(eyebrow, ACC)], ef, 6); eb_h = 26 + 22
        widths.append(eb_w)
    cw = max(widths) + pad[0] * 2
    ch = sum(heights) + gap * (len(lines) - 1) + pad[1] * 2 + eb_h
    x0 = (W - cw) / 2; y0 = cy - ch / 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # soft shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0, y0 + 10, x0 + cw, y0 + ch + 10], 36, fill=(0, 0, 0, 70))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], 36, fill=WHITE + (240,))
    y = y0 + pad[1]
    if eyebrow:
        draw_runs(d, (W - eb_w) / 2, y - 4, [(eyebrow, ACC)], ef, 6); y += eb_h
    for (runs, font, tr), w, h in zip(lines, widths, heights):
        draw_runs(d, (W - w) / 2, y, runs, font, tr); y += h + gap
    img.save(f"{OUT}/{name}.png")
    return [int(x0), int(y0), int(cw), int(ch)]

L1 = lambda t: ([(t, SUB)], F("Medium", 50), -1)
def L2(*parts):
    return ([(p, ACC if i % 2 else INK) for i, p in enumerate(parts)], F("Bold", 76), -2)

events = []
def ev(name, st, en, **kw):
    events.append({"name": name, "st": st, "en": en, **kw})

# 0-3 hook
card([L1("맨날 밥 먹고 카페 가는"), L2("데이트가 ", "지겹다면?")], cy=1300, name="s01", eyebrow="CHEONAN DATE IDEA")
ev("s01", 0.0, 3.0)
# 3-5 people scene: big frosted glass card (drawn separately, covers people)
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
bx0, by0, bx1, by1 = 0, 300, W, 1700
d.rectangle([bx0, by0, bx1, by1], fill=(255, 255, 255, 150))
ef = F("SemiBold", 30); t = "CHEONAN  ·  ONE-DAY CLASS"; tw = runs_width(d, [(t, ACC)], ef, 7)
draw_runs(d, (W - tw) / 2, 820, [(t, ACC)], ef, 7)
d.line([(W/2 - 40, 885), (W/2 + 40, 885)], fill=ACC, width=3)
f1 = F("Medium", 60); t1 = "천안에서 발견한"; w1 = runs_width(d, [(t1, INK)], f1, -1)
draw_runs(d, (W - w1) / 2, 925, [(t1, SUB)], f1, -1)
f2 = F("ExtraBold", 104); t2 = "이색 실내데이트"; w2 = runs_width(d, [(t2, INK)], f2, -3)
draw_runs(d, (W - w2) / 2, 1005, [(t2, INK)], f2, -3)
img.save(f"{OUT}/s02.png"); ev("s02", 3.0, 5.0, frost=[bx0, by0, bx1 - bx0, by1 - by0], noslide=True)

S = [("s03", 5, 8, [L1("취향대로"), L2("", "원석", "을 고르고")]),
     ("s04", 8, 11, [L1("원하는 장식으로"), L2("", "나만의 조합", " 완성")]),
     ("s05", 11, 14, [L1("세상에 단 하나뿐인"), L2("", "원석 키링", " 만들기")]),
     ("s06", 14, 17, [L1("똥손인 저도"), L2("", "쉽게", " 만들었어요")]),
     ("s07", 17, 20, [L1("오랜만에 느끼는"), L2("", "사부작사부작", "의 재미")]),
     ("s08", 20, 23, [L1("남자친구에게 줄"), L2("", "연말 선물", " 완성")]),
     ("s09", 23, 26, [L1("커플끼리"), L2("", "서로 만들어줘도", " 좋아요")])]
for n, st, en, lines in S:
    card(lines, name=n); ev(n, st, en)

# 26-30.3 ending title (top) + info card (bottom)
card([L1("이번 연말엔"), L2("", "색다른 데이트", " 어때요?")], cy=330, name="s10")
ev("s10", 26.0, 30.35)
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
cx0, cy0, cx1, cy1 = 110, 1060, 970, 1700
sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).rounded_rectangle([cx0, cy0 + 12, cx1, cy1 + 12], 40, fill=(0, 0, 0, 80))
img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(24)))
d = ImageDraw.Draw(img)
d.rounded_rectangle([cx0, cy0, cx1, cy1], 40, fill=WHITE + (244,))
y = cy0 + 50
ef = F("SemiBold", 28); t = "M A E N G S O O"; tw = d.textlength(t, font=ef); d.text(((W - tw) / 2, y), t, font=ef, fill=ACC)
y += 48
tf = F("ExtraBold", 64); t = "천안 맹수"; tw = runs_width(d, [(t, INK)], tf, -2); draw_runs(d, (W - tw) / 2, y, [(t, INK)], tf, -2)
y += 104
d.line([(cx0 + 60, y), (cx1 - 60, y)], fill=(226, 228, 234, 255), width=2)
y += 34
rows = [("가격", "1인 50,000원"), ("소요", "약 1시간"), ("주차", "무료 주차"),
        ("예약", "네이버 사전 예약"), ("", "당일 예약은 전화 문의")]
lf, vf = F("SemiBold", 36), F("Medium", 44)
for lab, val in rows:
    if lab: d.text((cx0 + 90, y + 6), lab, font=lf, fill=ACC)
    d.text((cx0 + 230, y), val, font=vf, fill=INK if lab or True else SUB)
    y += 66
img.save(f"{OUT}/s11.png"); ev("s11", 27.2, 30.35)

json.dump(events, open(f"{OUT}/events.json", "w"))
print(len(events), "cards; info card bottom y", y)

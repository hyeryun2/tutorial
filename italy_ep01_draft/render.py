"""travel_rian · ITALY EP.01 미켈란젤로의 500년짜리 복수 — 9:16 draft renderer (v2).

- Timing is computed from narration length (Korean syllables / speaking rate),
  so each subtitle stays on screen only as long as it takes to say it.
- Bilingual KR/EN subtitles in the travel_rian brand palette.
Usage: python3 render2.py OUT.mp4   (PREVIEW=1.0,5.0 python3 render2.py  -> PNG frames)
       RATE=6.0 to change speaking speed (syllables per second).
"""
import os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, 'img')
FONTS = os.path.join(BASE, 'fonts')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'draft.mp4')
PREVIEW = os.environ.get('PREVIEW')
RATE = float(os.environ.get('RATE', '6.0'))      # syllables per second
W, H, FPS = 1080, 1920, 30

# ---- brand palette ----
IVORY = (247, 243, 234)   # #F7F3EA
GREEN = (35, 61, 51)      # #233D33
NAVY = (36, 60, 88)       # #243C58
RED = (170, 52, 56)       # #AA3438
HLC = (222, 60, 64)       # keyword text: brighter tint of brand red for legibility on dark art

def kr(size, weight=700):
    f = ImageFont.truetype(os.path.join(FONTS, 'NotoSansKR.ttf'), size)
    f.set_variation_by_axes([weight]); return f

def en(size, weight=500, italic=True):
    f = ImageFont.truetype(os.path.join(FONTS, 'PlayfairItalic.ttf' if italic else 'Playfair.ttf'), size)
    f.set_variation_by_axes([weight]); return f

# ====================== SCRIPT (KR, EN, highlight words) ======================
SUBS = [
    ('아니, 복수를 이렇게 한다고요?', "Wait — that's how you take revenge?", ()),
    ('자신을 비판한 사람을', 'The man who criticized him —', ()),
    ('아예 지옥에 그려 넣었다는', 'he painted him right into Hell.', ('지옥',)),
    ('예술가가 있습니다.', 'There really was such an artist.', ()),
    ('바로 미켈란젤로인데요.', 'His name was Michelangelo.', ('미켈란젤로',)),
    ('바티칸 시스티나 성당의 제단 뒤에는', "Behind the altar of the Vatican's Sistine Chapel", ()),
    ("'최후의 심판'이라는", "is 'The Last Judgment',", ('최후의 심판',)),
    ('거대한 벽화가 있습니다.', 'a fresco that covers the entire wall.', ()),
    ('그런데 사람들은 왜', 'But why are the people', ()),
    ('옷을 입고 있지 않을까요?', 'not wearing any clothes?', ('옷',)),
    ('부활한 인간은 신이 창조한', 'It was believed the resurrected', ()),
    ('본래 모습으로 천국에 간다는', 'enter Heaven in the form God created,', ()),
    ('해석이 있었거든요.', 'just as they were made.', ()),
    ('미켈란젤로는 육체를 통해', 'Through the human body, Michelangelo showed', ()),
    ('부활과 구원의 기쁨,', 'the joy of resurrection and salvation,', ()),
    ('심판의 공포를 표현한 거죠.', 'and the terror of judgment.', ()),
    ('하지만 아무리 르네상스라 해도', 'But even in the Renaissance,', ()),
    ('제단 뒤에 이렇게 많은 나체는', 'this many nudes behind an altar', ()),
    ('상당히 파격적이었죠.', 'was truly shocking.', ('파격적',)),
    ('한 교황청 관리는', 'One papal official said', ()),
    ('목욕탕이나 술집에 어울리는', 'it belonged in a bathhouse or a tavern,', ('목욕탕이나 술집',)),
    ('그림이라고 비판했대요.', 'not in a chapel.', ()),
    ('그림의 오른쪽 아래를 보세요.', 'Now, look at the bottom right.', ('오른쪽 아래',)),
    ('미켈란젤로는 이 사람을', 'Michelangelo painted that very man', ()),
    ('지옥의 심판관으로 그려 넣고', 'as the Judge of Hell', ('지옥의 심판관',)),
    ('당나귀 귀까지 달아줬다고 합니다.', 'and even gave him donkey ears.', ('당나귀 귀',)),
    ('심지어 500년 가까이 지난 지금도', 'And nearly 500 years later,', ('500년',)),
    ('전 세계 사람들이 보고 있잖아요. ㅎㅎ', 'the whole world is still looking at him.', ()),
    ('저는 이 이야기가 좀 웃기고 인상 깊어서', 'I found this story so funny and unforgettable', ()),
    ('피렌체에 있는 미켈란젤로의', "that I went all the way to Florence,", ()),
    ('무덤까지 찾아갔어요.', "to Michelangelo's tomb.", ('무덤',)),
    ('바로 산타크로체 성당인데요.', 'The Basilica of Santa Croce.', ('산타크로체 성당',)),
    ('그런데 여러분,', 'But tell me,', ()),
    ('이 성당에 또 누가 잠들어 있는지 아세요?', 'do you know who else rests here?', ()),
]

def spoken_len(text):
    t = text.replace('ㅎㅎ', '')
    t = t.replace('500', '오백')
    syl = len(re.findall(r'[가-힣]', t))
    d = syl / RATE
    if 'ㅎㅎ' in text: d += 0.45                   # little laugh
    if re.search(r'[.?!]\s*$', text.replace('ㅎㅎ', '').strip()): d += 0.30   # sentence end
    elif text.strip().endswith(','): d += 0.15
    else: d += 0.06
    d += 0.15 * text.count(',') * (0 if text.strip().endswith(',') else 1)
    return max(0.9, d)

NARR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio')
if os.path.exists(os.path.join(NARR, 'words.json')):
    # align each subtitle line to the recorded narration (char-level match against ASR words)
    import json, difflib
    _wj = json.load(open(os.path.join(NARR, 'words.json')))
    keep = lambda x: re.findall(r'[가-힣0-9]', x)
    ac, at_ = [], []
    for w0, w1, w in _wj['words']:
        cs = keep(w)
        for j, c in enumerate(cs):
            ac.append(c); at_.append(w0 + (w1 - w0) * j / max(1, len(cs)))
    lines = [k for k, e, r in SUBS] + ['다음 편에 계속됩니다']
    sc, owner = [], []
    for i, k in enumerate(lines):
        for c in keep(k): sc.append(c); owner.append(i)
    first = {}
    for a0, b0, n in difflib.SequenceMatcher(None, sc, ac, autojunk=False).get_matching_blocks():
        for q in range(n): first.setdefault(owner[a0 + q], at_[b0 + q])
    T = [0.0]
    for i in range(1, len(lines)):
        T.append(max(T[-1] + 0.4, first.get(i, T[-1] + 1.0) - 0.08))
    END_CARD = _wj['dur'] + 0.9 - T[-1]
    DUR = T[-1] + END_CARD
    AUDIO = os.path.join(NARR, 'narr_edit.wav')
else:
    T = [0.0]
    for k, e, r in SUBS:
        T.append(T[-1] + spoken_len(k))
    END_CARD = 2.2
    DUR = T[-1] + END_CARD
    AUDIO = None

def at(i, frac=0.0):
    """time inside subtitle i (frac 0..1)."""
    return T[i] + (T[i + 1] - T[i]) * frac

# ====================== IMAGES ======================
_src = {}
def src(name):
    if name not in _src:
        _src[name] = Image.open(os.path.join(IMG, name)).convert('RGB')
    return _src[name]

def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def crop_frame(im, cx, cy, w, sharpen=False):
    h = w * 16 / 9; iw, ih = im.size
    if h > ih: h = ih; w = h * 9 / 16
    if w > iw: w = iw; h = w * 16 / 9
    x0 = min(max(cx - w / 2, 0), iw - w); y0 = min(max(cy - h / 2, 0), ih - h)
    fr = im.transform((W, H), Image.Transform.EXTENT, (x0, y0, x0 + w, y0 + h), Image.Resampling.BICUBIC)
    if sharpen and w < W * 0.8:
        fr = fr.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    return fr, x0, y0, w

LJ = 'lj_3840.jpg'
MINOS_BODY = (3612, 3930, 430)
MINOS_FACE = (3615, 3805, 300)
MINOS_EARS = (3613, 3790, 230)
REPL = 'REPLACE · 직접 촬영 소스'

shots = [
    # cold open: reaction over the donkey-ears punch-in
    dict(t0=T[0], t1=T[1], src=LJ, a=(3615, 3805, 360), b=MINOS_EARS, sharp=True, punch=True,
         circle=(at(0, .35), at(0, .75), 3615, 3765, 55)),
    dict(t0=T[1], t1=T[4], src=LJ, a=MINOS_BODY, b=MINOS_FACE, sharp=True, dark=0.85),
    dict(t0=T[4], t1=T[5], src='portrait.jpg', a=(640, 700, 1000), b=(640, 650, 840), sharp=True),
    dict(t0=T[5], t1=T[6], src='own_vatican_sq.jpg', a=(900, 1450, 1100), b=(900, 1300, 1350)),
    dict(t0=T[6], t1=T[8], src=LJ, a=(1920, 2300, 3000), b=(1920, 2400, 2300)),
    # why naked?
    dict(t0=T[8], t1=T[10], src=LJ, a=(1900, 1500, 1500), b=(1900, 1450, 1150)),
    dict(t0=T[10], t1=T[13], src=LJ, a=(520, 3900, 900), b=(900, 3400, 1100), sharp=True),
    dict(t0=T[13], t1=T[15], src=LJ, a=(700, 1900, 1300), b=(900, 1700, 1100)),
    dict(t0=T[15], t1=T[16], src=LJ, a=(3100, 3000, 1150), b=(3250, 3150, 950), dark=0.85),
    # shocking nudes behind the altar
    dict(t0=T[16], t1=T[19], src='chapel.jpg', fit=(1.0, 1.08)),
    dict(t0=T[19], t1=T[22], src='ceiling.jpg', a=(1100, 1500, 1500), b=(1100, 1300, 1250), dark=0.6),
    # revenge
    dict(t0=T[22], t1=T[23], src=LJ, a=(1920, 2300, 3700), b=(3420, 3650, 1350),
         circle=(at(22, .35), at(22, .8), 3615, 3900, 230)),
    dict(t0=T[23], t1=T[25], src=LJ, a=MINOS_BODY, b=MINOS_FACE, sharp=True),
    dict(t0=T[25], t1=T[26], src=LJ, a=MINOS_FACE, b=MINOS_EARS, sharp=True,
         circle=(at(25, .35), at(25, .6), 3615, 3765, 55)),
    dict(t0=T[26], t1=T[28], src='own_vatican_crowd_blur.jpg', a=(900, 1250, 1150), b=(900, 1300, 1350), dark=0.85),
    # trip to Florence
    dict(t0=T[28], t1=T[29], src='own_smn.jpg', fit=(1.18, 1.0)),
    dict(t0=T[29], t1=T[30], src='own_flo_duomo.jpg', fit=(1.18, 1.0)),
    dict(t0=T[30], t1=T[31], src='own_flo_duomo2.jpg', fit=(1.18, 1.0)),
    dict(t0=T[31], t1=T[32], src='sc_piazza.jpg', a=(1250, 1300, 1650), b=(1250, 1300, 1450)),
    dict(t0=T[32], t1=T[33], src='sc_facade.jpg', fit=(1.0, 1.06), dark=0.7),
    dict(t0=T[33], t1=at(33, .2), src='tomb_other.jpg', a=(900, 825, 700), b=(950, 825, 640), dark=0.55, blur=True),
    dict(t0=at(33, .2), t1=at(33, .4), src='statue_other.jpg', a=(1100, 1500, 1400), b=(1100, 1450, 1250), dark=0.55, blur=True),
    dict(t0=at(33, .4), t1=at(33, .6), src='tomb_other.jpg', a=(1500, 825, 700), b=(1450, 825, 640), dark=0.55, blur=True),
    dict(t0=at(33, .6), t1=T[34], src='sc_facade.jpg', fit=(1.06, 1.1), dark=0.6),
    dict(t0=T[34], t1=DUR, src='sc_facade.jpg', a=(1250, 731, 690), b=(1250, 731, 660), dark=0.55, blur=True, endcard=True),
]

# emphasis captions: (t0, t1, KR segments, EN line)
EMPH = [
    (T[0], T[1], [[('아니, 복수를', 0)], [('이렇게', 1), (' 한다고요?', 0)]], 'Revenge… like this?'),
    (T[1], T[4], [[('자신을 비판한 사람을', 0)], [('지옥', 1), ('에 그려 넣었다', 0)]], 'He painted his critic into Hell'),
    (T[26] + 0.15, T[28], [[('500년째', 1), (' 계속되는 복수', 0)]], 'A revenge that has lasted 500 years'),
    (T[30], T[31], [[('결국 ', 0), ('무덤까지', 1), (' 찾아감', 0)]], 'So I went all the way to his tomb'),
]
# info chips: (t0, t1, KR, EN, kind)
INFO = [
    (T[4] + 0.2, T[5], 'Michelangelo Buonarroti', '1475 – 1564', 'info'),
    (T[6] + 0.2, T[8], '최후의 심판', 'The Last Judgment · 1536–1541', 'info'),
    (T[19] + 0.3, T[22], '비아조 다 체세나', 'Biagio da Cesena · Papal Master of Ceremonies', 'info'),
    (T[23] + 0.3, T[26], '지옥의 심판관 미노스', 'Minos, Judge of the Underworld', 'info'),
    (T[31] + 0.2, T[32], '산타크로체 성당', 'Basilica di Santa Croce, Firenze', 'pin'),
]

# ====================== TEXT RENDERING ======================
_cache = {}

def soft_shadow(layer, radius=10, opacity=0.6, offset=(0, 4)):
    a = layer.getchannel('A').point(lambda v: int(v * opacity))
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    out = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, offset)
    out.alpha_composite(layer)
    return out

def draw_line(d, y, segs, f, hl_pad=(12, 6), color=IVORY):
    """segs: list of (text, is_highlight). Highlight = brand red pill behind ivory text."""
    tw = sum(d.textlength(t, font=f) for t, _ in segs)
    x = (W - tw) / 2
    asc, desc = f.getmetrics()
    for t, hl in segs:
        w = d.textlength(t, font=f)
        if hl:
            d.text((x, y), t, font=f, fill=HLC + (255,), stroke_width=2, stroke_fill=(40, 8, 10, 200))
        else:
            d.text((x, y), t, font=f, fill=color + (255,))
        x += w

def split_hl(text, words):
    out = [(text, 0)]
    for wd in words:
        nxt = []
        for t, h in out:
            if h or wd not in t: nxt.append((t, h)); continue
            parts = t.split(wd)
            for i, p in enumerate(parts):
                if p: nxt.append((p, 0))
                if i < len(parts) - 1: nxt.append((wd, 1))
        out = nxt
    return out

def subtitle_layer(i):
    if ('sub', i) in _cache: return _cache[('sub', i)]
    k, e, hl = SUBS[i]
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    fk = kr(56, 700); fe = en(34, 500)
    draw_line(d, 1378, split_hl(k, hl), fk, hl_pad=(10, 4))
    ew = d.textlength(e, font=fe)
    d.text(((W - ew) / 2, 1468), e, font=fe, fill=IVORY + (225,))
    L = soft_shadow(L, radius=9, opacity=0.75, offset=(0, 3))
    _cache[('sub', i)] = L
    return L

def emph_layer(j):
    if ('emph', j) in _cache: return _cache[('emph', j)]
    t0, t1, lines, eng = EMPH[j]
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = kr(88, 900); fe = en(42, 600)
    lh = 122
    y = 470 - lh * (len(lines) - 1) // 2
    # short brand accent bar
    d.rectangle((W / 2 - 34, y - 46, W / 2 + 34, y - 38), fill=RED + (255,))
    for segs in lines:
        draw_line(d, y, segs, f, hl_pad=(14, 2)); y += lh
    ew = d.textlength(eng, font=fe)
    d.text(((W - ew) / 2, y + 6), eng, font=fe, fill=IVORY + (235,))
    L = soft_shadow(L, radius=14, opacity=0.8, offset=(0, 5))
    _cache[('emph', j)] = L
    return L

def info_layer(j):
    if ('info', j) in _cache: return _cache[('info', j)]
    t0, t1, ktxt, etxt, kind = INFO[j]
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    fk = kr(38, 700) if any('가' <= c <= '힣' for c in ktxt) else en(40, 700, italic=False)
    fe = en(28, 500)
    kw = d.textlength(ktxt, font=fk); ew = d.textlength(etxt, font=fe)
    icon = 46 if kind == 'pin' else 0
    bw = max(kw + icon, ew) + 64; bh = 118
    x0 = (W - bw) / 2; y0 = 1170
    bg = NAVY if kind == 'pin' else GREEN
    d.rectangle((x0, y0, x0 + bw, y0 + bh), fill=bg + (232,))
    d.rectangle((x0, y0, x0 + 8, y0 + bh), fill=RED + (255,)) if kind != 'pin' else None
    kx = (W - kw - icon) / 2 + icon
    if kind == 'pin':
        px, py = kx - 30, y0 + 38
        d.ellipse((px - 14, py - 16, px + 14, py + 12), fill=RED)
        d.polygon([(px - 11, py + 3), (px + 11, py + 3), (px, py + 26)], fill=RED)
        d.ellipse((px - 5, py - 7, px + 5, py + 3), fill=IVORY)
    d.text((kx, y0 + 12), ktxt, font=fk, fill=IVORY + (255,))
    d.text(((W - ew) / 2, y0 + 68), etxt, font=fe, fill=IVORY + (215,))
    L = soft_shadow(L, radius=12, opacity=0.45, offset=(0, 4))
    _cache[('info', j)] = L
    return L

def brand_layer():
    if 'brand' in _cache: return _cache['brand']
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((56, 118), 'travel_rian', font=en(40, 600), fill=IVORY + (235,))
    d.rectangle((58, 176, 98, 180), fill=RED + (255,))
    d.text((110, 166), 'ITALY · EP.01', font=kr(22, 600), fill=IVORY + (200,))
    L = soft_shadow(L, radius=8, opacity=0.6, offset=(0, 2))
    _cache['brand'] = L
    return L

def tag_layer(text):
    if ('tag', text) in _cache: return _cache[('tag', text)]
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = kr(24, 700); tw = d.textlength(text, font=f)
    d.rectangle((W - tw - 76, 126, W - 40, 170), fill=NAVY + (220,), outline=RED + (255,), width=2)
    d.text((W - tw - 58, 131), text, font=f, fill=IVORY + (255,))
    _cache[('tag', text)] = L
    return L

def endcard_layer():
    if 'end' in _cache: return _cache['end']
    L = Image.new('RGBA', (W, H), GREEN + (205,)); d = ImageDraw.Draw(L)
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
    dt.rectangle((W / 2 - 34, 742, W / 2 + 34, 750), fill=RED + (255,))
    draw_line(dt, 790, [('다음 편에 계속…', 0)], kr(92, 900))
    fe = en(46, 500); s = 'To be continued'
    dt.text(((W - dt.textlength(s, font=fe)) / 2, 920), s, font=fe, fill=IVORY + (230,))
    draw_line(dt, 1060, [(' EP.02 ', 1), ('  산타크로체 성당 편', 0)], kr(40, 700), hl_pad=(6, 6))
    L.alpha_composite(soft_shadow(t, radius=10, opacity=0.5))
    _cache['end'] = L
    return L

def red_circle(img, cx, cy, r, prog):
    d = ImageDraw.Draw(img, 'RGBA')
    end = -90 + 360 * ease(prog)
    for k in range(3):
        rr = r + k
        d.arc((cx - rr, cy - rr * 1.15, cx + rr, cy + rr * 1.15), -90, end, fill=RED + (255,), width=9)

_vig = None
def vignette():
    global _vig
    if _vig is None:
        g = Image.new('L', (1, H))
        for y in range(H):
            yy = y / H; v = 0
            if yy > 0.58: v = int(165 * ((yy - 0.58) / 0.42) ** 1.3)
            if yy < 0.16: v = int(120 * ((0.16 - yy) / 0.16) ** 1.5)
            g.putpixel((0, y), v)
        _vig = Image.new('RGBA', (W, H), (0, 0, 0, 0)); _vig.putalpha(g.resize((W, H)))
    return _vig

def fade(layer, t, t0, t1, fin=0.15, fout=0.12, rise=0):
    a = max(0.0, min(1.0, (t - t0) / fin, (t1 - t) / fout))
    if a >= 1 and not rise: return layer
    l = layer.copy()
    if a < 1: l.putalpha(l.getchannel('A').point(lambda v: int(v * a)))
    if rise and a < 1:
        off = int(rise * (1 - ease(a)))
        m = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m.alpha_composite(l, (0, off)); l = m
    return l

# ====================== COMPOSITE ======================
_fit = {}
def fit_frame(name, z):
    """whole landscape photo fitted to frame width (scaled by z) over a blurred cover background."""
    if name not in _fit:
        im = src(name); iw, ih = im.size
        bgw = ih * 9 / 16
        bg = im.crop((int((iw - bgw) / 2), 0, int((iw + bgw) / 2), ih)).resize((W // 4, H // 4))
        bg = bg.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.Resampling.BICUBIC)
        bg = ImageEnhance.Brightness(bg).enhance(0.55)
        fw = int(W * 1.2); fh = int(fw * ih / iw)
        _fit[name] = (bg, im.resize((fw, fh), Image.Resampling.LANCZOS))
    bg, fg = _fit[name]
    w = int(W * z); h = int(fg.height * w / fg.width)
    f = fg.resize((w, h), Image.Resampling.BICUBIC)
    fr = bg.copy()
    fr.paste(f, ((W - w) // 2, int(900 - h / 2)))
    return fr

def shot_frame(s, t):
    p = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    if 'fit' in s:
        z0, z1 = s['fit']
        fr = fit_frame(s['src'], z0 + (z1 - z0) * ease(p))
        if 'dark' in s: fr = ImageEnhance.Brightness(fr).enhance(s['dark'])
        return fr
    e = ease(min(1, p * 4)) if s.get('punch') else ease(p)
    a, b = s['a'], s['b']
    cx = a[0] + (b[0] - a[0]) * e; cy = a[1] + (b[1] - a[1]) * e
    w = a[2] * (b[2] / a[2]) ** e
    fr, x0, y0, wr = crop_frame(src(s['src']), cx, cy, w, sharpen=s.get('sharp', False))
    if s.get('blur'): fr = fr.filter(ImageFilter.GaussianBlur(10))
    if 'dark' in s: fr = ImageEnhance.Brightness(fr).enhance(s['dark'])
    if s.get('circle'):
        c0, c1, sx, sy, sr = s['circle']
        if t >= c0:
            sc = W / wr
            red_circle(fr, (sx - x0) * sc, (sy - y0) * sc, sr * sc, (t - c0) / (c1 - c0))
    return fr

def render(t):
    i = next((k for k, s in enumerate(shots) if s['t0'] <= t < s['t1']), len(shots) - 1)
    s = shots[i]
    fr = shot_frame(s, t)
    XF = 0.18
    if i + 1 < len(shots) and s['t1'] - t < XF and not shots[i + 1].get('blur') and not s.get('blur'):
        fr = Image.blend(fr, shot_frame(shots[i + 1], shots[i + 1]['t0']), 1 - (s['t1'] - t) / XF)
    fr = fr.convert('RGBA')
    fr.alpha_composite(vignette())
    if s.get('endcard'):
        fr.alpha_composite(fade(endcard_layer(), t, s['t0'], 1e9, fin=0.4, rise=20))
    else:
        fr.alpha_composite(brand_layer())
        if 'tag' in s: fr.alpha_composite(tag_layer(s['tag']))
        for j, (t0, t1, *_r) in enumerate(EMPH):
            if t0 <= t < t1: fr.alpha_composite(fade(emph_layer(j), t, t0, t1, fin=0.18, rise=24))
        for j, (t0, t1, *_r) in enumerate(INFO):
            if t0 <= t < t1: fr.alpha_composite(fade(info_layer(j), t, t0, t1, fin=0.22, rise=14))
        for j in range(1, len(SUBS)):  # line 0 is shown as the big opening caption
            if T[j] <= t < T[j + 1]:
                fr.alpha_composite(fade(subtitle_layer(j), t, T[j], T[j + 1], fin=0.08, fout=0.06))
    if t > DUR - 0.35:
        fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, max(0, (DUR - t) / 0.35))
    return fr.convert('RGB')

def write_srt(path):
    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s_, ms = divmod(ms, 1000)
        return f'{h:02}:{m:02}:{s_:02},{ms:03}'
    with open(path, 'w', encoding='utf-8') as f:
        for j, (k, e, _) in enumerate(SUBS):
            f.write(f'{j + 1}\n{ts(T[j])} --> {ts(T[j + 1])}\n{k}\n{e}\n\n')

if __name__ == '__main__':
    print(f'narration {T[-1]:.1f}s + end card {END_CARD}s = {DUR:.1f}s')
    if PREVIEW:
        for x in PREVIEW.split(','):
            render(float(x)).save(os.path.join(BASE, f'p2_{x}.png'))
        sys.exit()
    write_srt(os.path.splitext(OUT)[0] + '.srt')
    n = int(DUR * FPS)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-'] + (['-i', AUDIO, '-af', 'apad', '-ac', '2'] if AUDIO else ['-f', 'lavfi', '-t', f'{DUR}', '-i', 'anullsrc=r=48000:cl=stereo']) + [
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
           '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(render(k / FPS).tobytes())
        if k % 300 == 0: print(f'{k}/{n}', flush=True)
    p.stdin.close(); p.wait(); print('done', OUT)

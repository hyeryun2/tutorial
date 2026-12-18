import math, random, subprocess, sys
from PIL import Image, ImageOps, ImageFilter, ImageDraw, ImageFont, ImageEnhance, ImageChops

S = '/tmp/claude-0/s/301121844829/scratchpad'
import os
PH = S + ('/photos_bi/' if os.environ.get('BI') == '1' else '/photos/')  # bilingual cut: bystanders blurred
FD = S + '/fonts/'
OUT = sys.argv[1] if len(sys.argv) > 1 else S + '/out.mp4'
PREVIEW = sys.argv[2:] if len(sys.argv) > 2 else None  # list of times for stills

W, H, FPS = 1080, 1920, 30
DUR = 37.0
import os
BI = os.environ.get('BI') == '1'  # Korean + English captions
RED = (232, 32, 42)
WHITE = (255, 255, 255)

def font(w, size):
    return ImageFont.truetype(FD + f'Pretendard-{w}.otf', size)

def ease_out(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def ease_back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

DEHAZE = {'u5'}
def load(n, box=None):
    im = ImageOps.exif_transpose(Image.open(PH + f'{n}.jpg')).convert('RGB')
    if n in DEHAZE:  # photo of a screen: lift the glare so it doesn't look see-through
        im = ImageOps.autocontrast(im, cutoff=(3, 1))
        im = ImageEnhance.Contrast(im).enhance(1.25)
        im = ImageEnhance.Color(im).enhance(1.25)
        im = ImageEnhance.Brightness(im).enhance(0.95)
    if box:
        w, h = im.size
        im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    return im

def grade(im, warm=True, sat=1.12, con=1.06, bright=1.02):
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    im = ImageEnhance.Brightness(im).enhance(bright)
    if warm:
        r, g, b = im.split()
        r = r.point(lambda v: min(255, int(v * 1.03 + 2)))
        b = b.point(lambda v: int(v * 0.97))
        im = Image.merge('RGB', (r, g, b))
    return im

def cover(im, tw, th, fx=0.5, fy=0.5):
    w, h = im.size
    s = max(tw / w, th / h)
    nw, nh = math.ceil(w * s), math.ceil(h * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = int(max(0, min(nw - tw, fx * nw - tw / 2)))
    y = int(max(0, min(nh - th, fy * nh - th / 2)))
    return im.crop((x, y, x + tw, y + th))

# ---------------- vignette / gradients ----------------
def make_grad():
    g = Image.new('L', (1, H))
    for y in range(H):
        a = 0
        # bottom darkening for captions
        if y > 1050:
            a = max(a, int(150 * ease_out((y - 1050) / 700)))
        # top darkening for info captions
        if y < 520:
            a = max(a, int(110 * (1 - y / 520) ** 1.6))
        g.putpixel((0, y), a)
    g = g.resize((W, H))
    black = Image.new('RGB', (W, H), (0, 0, 0))
    return black, g
BLACK, GRAD = make_grad()

# ---------------- scenes ----------------
class Full:
    """full-bleed ken burns"""
    def __init__(self, n, fx=0.5, fy=0.5, z0=1.0, z1=1.10, pan=(0, 0), box=None, punch=True, tint=None, sat=1.12):
        im = grade(load(n, box), sat=sat)
        if tint == 'cool':
            r, g, b = im.split()
            im = Image.merge('RGB', (r.point(lambda v: int(v * 0.92)), g.point(lambda v: int(v * 0.99)), b.point(lambda v: min(255, int(v * 1.08 + 8)))))
        if tint == 'mood':
            im = ImageEnhance.Color(im).enhance(0.8)
        self.M = 1.22
        self.base = cover(im, int(W * self.M), int(H * self.M), fx, fy).filter(ImageFilter.UnsharpMask(2, 60, 2))
        self.z0, self.z1, self.pan, self.punch = z0, z1, pan, punch
    def render(self, t, d):
        p = t / d
        z = self.z0 + (self.z1 - self.z0) * p
        if self.punch:
            z *= 1 + 0.07 * (1 - ease_out(t / 0.35))
        bw, bh = self.base.size
        cw, ch = bw / (z * self.M / 1.0), bh / (z * self.M / 1.0)
        cw, ch = W * self.M / (z * 1.0) / self.M * 1.0, None
        # crop size relative to base: base is M x canvas; zoom z => show W/z of canvas units
        cw = bw / self.M / z * 1.0 * (1.0)
        ch = bh / self.M / z
        cx = bw / 2 + self.pan[0] * (p - 0.5) * bw * 0.06
        cy = bh / 2 + self.pan[1] * (p - 0.5) * bh * 0.06
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        return self.base.transform((W, H), Image.EXTENT, box, Image.BILINEAR)

def rounded(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), r, fill=255)
    out = im.convert('RGBA'); out.putalpha(m); return out

def shadowed(card, blur=30, off=18, alpha=150):
    pad = blur * 3
    sh = Image.new('RGBA', (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    a = card.split()[3].point(lambda v: v * alpha // 255)
    blk = Image.new('RGBA', card.size, (0, 0, 0, 255)); blk.putalpha(a)
    sh.paste(blk, (pad, pad + off), blk)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(card, (pad, pad))
    return sh, pad

def blur_bg(n, box=None, fx=0.5, fy=0.5, dark=0.55):
    im = grade(load(n, box))
    bg = cover(im, W // 4, H // 4, fx, fy).filter(ImageFilter.GaussianBlur(10)).resize((int(W * 1.1), int(H * 1.1)), Image.BILINEAR)
    return ImageEnhance.Brightness(bg).enhance(dark)

class Card:
    """image card floating over blurred background"""
    def __init__(self, n, box=None, cw=960, radius=36, rot=0, bgbox=None, y=None):
        im = grade(load(n, box))
        s = cw / im.width
        ch = int(im.height * s)
        if ch > 1300:
            s = 1300 / im.height; ch = 1300; cw = int(im.width * s)
        card = rounded(im.resize((cw, ch), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2)), radius)
        if rot: card = card.rotate(rot, Image.BICUBIC, expand=True)
        self.card, self.pad = shadowed(card)
        self.bg = blur_bg(n, bgbox or box)
        self.y = y if y is not None else int(780 - self.card.height / 2)
    def render(self, t, d):
        p = t / d
        bw, bh = self.bg.size
        z = 1 + 0.04 * p
        cw, ch = bw / 1.1 / z, bh / 1.1 / z
        frame = self.bg.transform((W, H), Image.EXTENT, (bw / 2 - cw / 2, bh / 2 - ch / 2, bw / 2 + cw / 2, bh / 2 + ch / 2), Image.BILINEAR).convert('RGBA')
        sc = (0.92 + 0.08 * ease_back(t / 0.45)) * (1 + 0.025 * p)
        c = self.card
        if abs(sc - 1) > 1e-3:
            c = c.resize((int(c.width * sc), int(c.height * sc)), Image.BILINEAR)
        x = (W - c.width) // 2
        y = self.y + self.pad - int(self.pad * sc) + int((self.card.height - c.height) / 2 * 0) - 0
        y = int(self.y - (c.height - self.card.height) / 2 + (1 - ease_out(t / 0.4)) * 60)
        a = ease_out(t / 0.25)
        if a < 1:
            c = c.copy(); c.putalpha(c.split()[3].point(lambda v: int(v * a)))
        frame.alpha_composite(c, (x, y))
        return frame.convert('RGB')

class Polaroids:
    """shutter montage: polaroids dropping in"""
    def __init__(self, items, bg_n):
        self.bg = blur_bg(bg_n, dark=0.5)
        self.cards = []
        for (n, box, rot, dx, dy, t0) in items:
            im = grade(load(n, box))
            pw = 640
            ph = int(im.height * pw / im.width)
            if ph > 820: ph = 820; pw = int(im.width * 820 / im.height)
            ph_im = im.resize((pw, ph), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
            b = 26
            fr = Image.new('RGBA', (pw + b * 2, ph + b * 2 + 70), (250, 249, 246, 255))
            fr.paste(ph_im, (b, b))
            fr = rounded(fr.convert('RGB'), 10).rotate(rot, Image.BICUBIC, expand=True)
            c, pad = shadowed(fr, blur=24, off=14, alpha=170)
            self.cards.append((c, dx, dy, t0))
    def render(self, t, d):
        bw, bh = self.bg.size
        z = 1 + 0.04 * t / d
        cw, ch = bw / 1.1 / z, bh / 1.1 / z
        frame = self.bg.transform((W, H), Image.EXTENT, (bw / 2 - cw / 2, bh / 2 - ch / 2, bw / 2 + cw / 2, bh / 2 + ch / 2), Image.BILINEAR).convert('RGBA')
        flash = 0
        for c, dx, dy, t0 in self.cards:
            if t < t0: continue
            lt = t - t0
            sc = 1.35 - 0.35 * ease_out(lt / 0.22)
            cc = c.resize((int(c.width * sc), int(c.height * sc)), Image.BILINEAR) if sc != 1 else c
            x = W // 2 + dx - cc.width // 2
            y = 740 + dy - cc.height // 2
            frame.alpha_composite(cc, (x, y))
            flash = max(flash, 0.85 * (1 - lt / 0.13)) if lt < 0.13 else flash
        out = frame.convert('RGB')
        if flash > 0:
            out = Image.blend(out, Image.new('RGB', (W, H), WHITE), flash)
        return out

class Montage:
    def __init__(self, scenes, seg):
        self.scenes, self.seg = scenes, seg
    def render(self, t, d):
        i = min(int(t / self.seg), len(self.scenes) - 1)
        lt = t - i * self.seg
        f = self.scenes[i].render(lt, self.seg)
        if lt < 0.07 and i > 0:
            f = Image.blend(f, Image.new('RGB', (W, H), WHITE), 0.55 * (1 - lt / 0.07))
        return f

# ---------------- text layers ----------------
def text_layer(lines, size=66, weight='Bold', gap=18, color=WHITE, stroke=3):
    """lines: list of list of (text, red?) ; returns RGBA centered block with thin black shadow"""
    f = font(weight, size)
    asc, desc = f.getmetrics()
    lh = asc + desc
    widths = [sum(f.getlength(s) for s, _ in ln) for ln in lines]
    bw = int(max(widths)) + 80
    bh = lh * len(lines) + gap * (len(lines) - 1) + 80
    lay = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    sh = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    y = 40
    for ln, lw in zip(lines, widths):
        x = (bw - lw) / 2
        for s, red in ln:
            ds.text((x + 2, y + 4), s, font=f, fill=(0, 0, 0, 200), stroke_width=stroke + 1, stroke_fill=(0, 0, 0, 200))
            d.text((x, y), s, font=f, fill=RED if red else color, stroke_width=stroke, stroke_fill=(10, 10, 10, 235))
            x += f.getlength(s)
        y += lh + gap
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    sh.alpha_composite(lay)
    return sh

def parse(s):
    """'혼자 [디즈니랜드]' -> segments; [] marks red"""
    out = []
    for line in s.split('/'):
        line = line.strip(); segs = []; buf = ''; red = False
        for ch in line:
            if ch == '[':
                if buf: segs.append((buf, red)); buf = ''
                red = True
            elif ch == ']':
                if buf: segs.append((buf, red)); buf = ''
                red = False
            else: buf += ch
        if buf: segs.append((buf, red))
        out.append(segs)
    return out

CAPS = [
    (0.0, 3.0, '[혼자] 디즈니랜드 가보셨어요?'),
    (3.0, 6.0, '저는 파리 디즈니랜드를 / 혼자 다녀왔는데요'),
    (6.0, 8.0, '오히려 혼자라서 그런지'),
    (8.0, 12.0, '캐스트분들이 저를 더 / 신경 써서 챙겨주시는 느낌?'),
    (12.0, 15.0, '사진도 열심히 찍어주시고'),
    (15.0, 18.0, '[싱글라이더]를 이용하니까'),
    (18.0, 21.0, '놀이기구도 덜 기다리고 / 탈 수 있었어요'),
    (21.0, 25.0, '물론 이 즐거움을 / 함께 나눌 사람이 없다는 게'),
    (25.0, 27.0, '살짝 아쉽긴 했지만'),
    (27.0, 30.0, '혼자서도 아주 야무지게 / 놀다 왔답니다'),
    (30.0, 34.0, '올해는 [겨울왕국] 테마구역까지 / 새로 생겼다고 하는데요'),
    (34.0, 37.0, '다음에 파리에 가면 / [또] 가고 싶어요'),
]
EN = [
    'Ever been to Disneyland [alone]?',
    'I went to Disneyland Paris / all by myself',
    'And maybe because I was solo,',
    'the cast members looked after me / even more',
    'They even took photos for me',
    'With the [Single Rider] line,',
    'I waited way less / for the rides',
    'Sure, having no one / to share the fun with',
    'was a little sad, but',
    'I still had the best day / on my own',
    'And this year, a new [Frozen] land / just opened',
    "Next time I'm in Paris, / I'd love to go [again]",
]
def bi_layer(kr, en):
    K = text_layer(parse(kr), size=64)
    E = text_layer(parse(en), size=42, weight='SemiBold', gap=8, stroke=2)
    w = max(K.width, E.width); h = K.height + E.height - 72
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    L.alpha_composite(K, ((w - K.width) // 2, 0))
    L.alpha_composite(E, ((w - E.width) // 2, K.height - 72))
    return L
if BI:
    CAP_LAYERS = [(a, b, bi_layer(s, e)) for (a, b, s), e in zip(CAPS, EN)]
else:
    CAP_LAYERS = [(a, b, text_layer(parse(s))) for a, b, s in CAPS]
CAP_Y = 1330  # vertical centre of caption block

def draw_caption(fr, t):
    for a, b, lay in CAP_LAYERS:
        if a <= t < b:
            lt = t - a
            k = ease_out(lt / 0.22)
            sc = 0.9 + 0.1 * ease_back(min(1, lt / 0.28))
            L = lay
            if sc != 1:
                L = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.BILINEAR)
            if k < 1:
                L = L.copy(); L.putalpha(L.split()[3].point(lambda v: int(v * k)))
            fr.alpha_composite(L, ((W - L.width) // 2, int((830 if a < 3 else CAP_Y) - L.height / 2 + (1 - k) * 24)))

# ---- info captions ----
def pill(text, size=42, weight='SemiBold', bg=(0, 0, 0, 120), fg=WHITE, padx=34, pady=20, emoji=None, dot=True):
    f = font(weight, size)
    asc, desc = f.getmetrics()
    tw = f.getlength(text)
    ew = 0
    if emoji:
        em = Image.open(emoji).convert('RGBA').resize((int(size * 1.15),) * 2, Image.LANCZOS)
        ew = em.width + 12
    dw = 30 if dot else 0
    w = int(tw + ew + dw + padx * 2); h = asc + desc + pady * 2
    lay = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), h // 2, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2, fill=bg)
    x = 20 + padx
    if dot:
        d.ellipse((x, 20 + h // 2 - 9, x + 18, 20 + h // 2 + 9), fill=RED); x += dw
    d.text((x, 20 + pady), text, font=f, fill=fg)
    if emoji:
        lay.alpha_composite(em, (int(x + tw + 12), 20 + (h - em.height) // 2))
    sh.alpha_composite(lay)
    return sh

def single_rider_block():
    lay = Image.new('RGBA', (1000, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f1 = font('Black', 104)
    # letter-spaced title
    x = 40; y = 40
    for ch in 'SINGLE RIDER':
        d.text((x + 3, y + 5), ch, font=f1, fill=(0, 0, 0, 150))
        d.text((x, y), ch, font=f1, fill=WHITE, stroke_width=2, stroke_fill=(15, 15, 15, 200))
        x += f1.getlength(ch) + 4
    d.rectangle((44, 168, 44 + 120, 178), fill=RED)
    f2 = font('SemiBold', 42)
    d.text((44 + 2, 202 + 3), '빈 좌석에 1인씩 탑승하는 대기줄', font=f2, fill=(0, 0, 0, 170), stroke_width=3, stroke_fill=(0, 0, 0, 170))
    d.text((44, 202), '빈 좌석에 1인씩 탑승하는 대기줄', font=f2, fill=WHITE, stroke_width=2, stroke_fill=(15, 15, 15, 220))
    if BI:
        f3 = font('Medium', 32)
        tx = 'Solo riders fill the empty seats'
        d.text((44 + 2, 262 + 3), tx, font=f3, fill=(0, 0, 0, 170), stroke_width=3, stroke_fill=(0, 0, 0, 170))
        d.text((44, 262), tx, font=f3, fill=WHITE, stroke_width=2, stroke_fill=(15, 15, 15, 220))
    return lay

def badge(text, size=48):
    f = font('ExtraBold', size)
    asc, desc = f.getmetrics(); tw = f.getlength(text)
    w, h = int(tw + 64), asc + desc + 30
    lay = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + w, 28 + h), 18, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 18, fill=RED + (255,))
    d.text((20 + 32, 20 + 15), text, font=f, fill=WHITE)
    sh.alpha_composite(lay)
    return sh

def frozen_block():
    lay = Image.new('RGBA', (1080, 330), (0, 0, 0, 0))
    f1 = font('Black', 96)
    t = 'WORLD OF FROZEN'
    sp = 5
    tw = sum(f1.getlength(c) + sp for c in t) - sp
    glow = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow); d = ImageDraw.Draw(lay)
    x = (1080 - tw) / 2
    for c in t:
        gd.text((x, 40), c, font=f1, fill=(120, 200, 255, 255), stroke_width=6, stroke_fill=(120, 200, 255, 255))
        d.text((x, 40), c, font=f1, fill=WHITE, stroke_width=2, stroke_fill=(40, 90, 140, 255))
        x += f1.getlength(c) + sp
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    glow.alpha_composite(lay)
    return glow

INFO_CAST = pill('혼자 여행객도 챙겨주는 캐스트', emoji=FD + 'emoji_1f979.png')
INFO_CAST_EN = pill('Cast members who care for solo travelers', size=30, weight='Medium', padx=26, pady=12, dot=False)
INFO_SR = single_rider_block()
INFO_SAVE = badge('대기시간 절약! · Less waiting' if BI else '대기시간 절약!')
INFO_FROZEN = frozen_block()
INFO_OPEN = badge('2026.03.29 OPEN', size=46)
LOC = pill('DISNEYLAND PARIS', size=34, weight='Bold', bg=(255, 255, 255, 225), fg=(20, 20, 20), padx=26, pady=14)

def fade_in(lay, k, dx=0, dy=0):
    if k <= 0: return None
    L = lay
    if k < 1:
        L = lay.copy(); L.putalpha(L.split()[3].point(lambda v: int(v * k)))
    return L

def comp(fr, lay, x, y):
    fr.alpha_composite(lay, (int(x), int(y)))

def draw_info(fr, t):
    TOP = 230
    # location tag at open
    if t < 2.8:
        k = ease_out((t - 0.25) / 0.3) * (1 - ease_out((t - 2.5) / 0.3))
        L = fade_in(LOC, k)
        if L: comp(fr, L, (W - L.width) // 2, TOP - 20 + (1 - k) * -20)
    # cast
    if 8.2 <= t < 12.0:
        k = ease_out((t - 8.2) / 0.35) * (1 - ease_out((t - 11.75) / 0.25))
        L = fade_in(INFO_CAST, k)
        if L: comp(fr, L, 40 - (1 - k) * 80, TOP)
        if BI:
            L = fade_in(INFO_CAST_EN, k)
            if L: comp(fr, L, 40 - (1 - k) * 80, TOP + 105)
    # single rider
    if 15.15 <= t < 21.0:
        k = ease_out((t - 15.15) / 0.35) * (1 - ease_out((t - 20.75) / 0.25))
        L = fade_in(INFO_SR, k)
        if L: comp(fr, L, 10 - (1 - k) * 90, TOP - 50)
        if t >= 18.0:
            lt = t - 18.0
            sc = ease_back(min(1, lt / 0.35))
            kk = min(1, lt / 0.15) * (1 - ease_out((t - 20.75) / 0.25))
            if sc > 0.05:
                B = INFO_SAVE.resize((max(1, int(INFO_SAVE.width * sc)), max(1, int(INFO_SAVE.height * sc))), Image.BILINEAR)
                B = fade_in(B, kk)
                if B: comp(fr, B, 34 + (INFO_SAVE.width - B.width) / 2, TOP + (320 if BI else 275) + (INFO_SAVE.height - B.height) / 2)
    # frozen
    if 30.15 <= t < 34.0:
        k = ease_out((t - 30.15) / 0.45) * (1 - ease_out((t - 33.75) / 0.25))
        L = fade_in(INFO_FROZEN, k)
        if L: comp(fr, L, 0, TOP - 40 + (1 - k) * -30)
        if t >= 30.7:
            lt = t - 30.7
            sc = ease_back(min(1, lt / 0.35))
            kk = min(1, lt / 0.15) * (1 - ease_out((t - 33.75) / 0.25))
            if sc > 0.05:
                B = INFO_OPEN.resize((max(1, int(INFO_OPEN.width * sc)), max(1, int(INFO_OPEN.height * sc))), Image.BILINEAR)
                B = fade_in(B, kk)
                if B: comp(fr, B, (W - B.width) / 2, TOP + 150 + (INFO_OPEN.height - B.height) / 2)

# snow
random.seed(7)
FLAKES = [(random.random() * W, random.random() * H, random.uniform(3, 9), random.uniform(60, 180), random.uniform(0, 6.28)) for _ in range(140)]
def draw_snow(fr, t, k):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x0, y0, r, v, ph in FLAKES:
        y = (y0 + v * t) % (H + 40) - 20
        x = x0 + 30 * math.sin(t * 1.2 + ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(200 * k)))
    lay = lay.filter(ImageFilter.GaussianBlur(1.2))
    fr.alpha_composite(lay)

# ---------------- timeline ----------------
print('building scenes...', flush=True)
TL = [
    (0.0, 3.0, Full(5466, fx=0.25, fy=0.55, z0=1.12, z1=1.0), 'cut'),
    (3.0, 6.0, Full(5444, fx=0.53, fy=0.5, z0=1.0, z1=1.12), 'fade'),
    (6.0, 8.0, Full('u1', fx=0.5, fy=0.4, z0=1.0, z1=1.1), 'fade'),
    (8.0, 10.2, Full('u5', fx=0.52, fy=0.5, z0=1.0, z1=1.08), 'flash'),
    (10.2, 12.0, Card('u6', cw=900, radius=30), 'fade'),
    (12.0, 15.0, Polaroids([
        ('u4', None, -5, -110, -60, 0.0),
        ('u2', None, 4, 110, -20, 0.95),
        ('u6', (0.092, 0.738, 0.405, 0.932), -3, 0, 40, 1.9),
    ], 5424), 'cut'),
    (15.0, 18.0, Full(5358, fx=0.5, fy=0.55, z0=1.0, z1=1.12, pan=(0, -1)), 'flash'),
    (18.0, 21.0, Full(5368, fx=0.5, fy=0.45, z0=1.0, z1=1.1, pan=(1, 0)), 'fade'),
    (21.0, 25.0, Full(5379, fx=0.45, fy=0.5, z0=1.0, z1=1.1, tint='mood'), 'fade'),
    (25.0, 27.0, Full(5424, fx=0.3, fy=0.7, z0=1.0, z1=1.12), 'cut'),
    (27.0, 30.0, Montage([
        Full('u9', fx=0.55, fy=0.45, z0=1.0, z1=1.08),
        Full('u7', fx=0.55, fy=0.45, z0=1.0, z1=1.08),
        Full('u8', fx=0.5, fy=0.45, z0=1.0, z1=1.08),
    ], 1.0), 'cut'),
    (30.0, 34.0, Full(5506, fx=0.42, fy=0.42, z0=1.0, z1=1.12, tint='cool'), 'flash'),
    (34.0, 37.0, Full(5493, fx=0.5, fy=0.45, z0=1.0, z1=1.1), 'fade'),
]

def bg_at(t):
    for i, (a, b, sc, tr) in enumerate(TL):
        if a <= t < b or (i == len(TL) - 1 and t >= a):
            f = sc.render(t - a, b - a)
            lt = t - a
            if i > 0 and tr == 'fade' and lt < 0.2:
                pa, pb, psc, _ = TL[i - 1]
                pf = psc.render(min(pb - pa, t - pa), pb - pa)
                f = Image.blend(pf, f, ease_out(lt / 0.2))
            if i > 0 and tr == 'flash' and lt < 0.12:
                f = Image.blend(f, Image.new('RGB', (W, H), WHITE), 0.75 * (1 - lt / 0.12))
            return f

def frame_at(t):
    f = bg_at(t)
    f = Image.composite(BLACK, f, GRAD)
    fr = f.convert('RGBA')
    if 30.0 <= t < 34.2:
        draw_snow(fr, t - 30.0, min(1, (t - 30) / 0.4) * (1 - max(0, (t - 33.8) / 0.4)))
    draw_info(fr, t)
    draw_caption(fr, t)
    out = fr.convert('RGB')
    return out  # no fade-out: ends straight into frame one for a seamless Shorts loop

# 30s cut: scene timings are authored on the 37s grid and remapped piecewise-linearly
OLD_K = [0, 3, 6, 8, 12, 15, 18, 21, 25, 27, 30, 34, 37]
NEW_K = [0, 2, 3.8, 5.1, 7.9, 10.1, 11.9, 13.7, 16.1, 17.4, 19.2, 21.7, 24.0]
OUT_DUR = NEW_K[-1]
def remap(tn):
    for i in range(len(NEW_K) - 1):
        a, b = NEW_K[i], NEW_K[i + 1]
        if tn < b or i == len(NEW_K) - 2:
            return OLD_K[i] + (tn - a) / (b - a) * (OLD_K[i + 1] - OLD_K[i])

if PREVIEW:
    for ts in PREVIEW:
        frame_at(remap(float(ts))).save(S + f'/prev_{ts}.jpg', quality=85)
    sys.exit()

N = int(OUT_DUR * FPS)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
                      '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart',
                      '-c:a', 'aac', '-b:a', '128k', OUT], stdin=subprocess.PIPE)
for i in range(N):
    p.stdin.write(frame_at(remap(i / FPS)).tobytes())
    if i % 90 == 0: print(f'{i}/{N}', flush=True)
p.stdin.close(); p.wait()
print('done', OUT)

"""EP.01 미켈란젤로의 500년짜리 복수 - 9:16 draft renderer (PIL frames -> ffmpeg)."""
import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, 'img')
FONT_DIR = os.path.join(BASE, 'fonts')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'draft.mp4')
PREVIEW = os.environ.get('PREVIEW')  # comma list of seconds -> save PNGs instead

W, H, FPS = 1080, 1920, 30
RED = (230, 40, 40)

def font(size, bold=True, han=False):
    if han:
        return ImageFont.truetype(os.path.join(FONT_DIR, 'BlackHanSans.ttf'), size)
    f = ImageFont.truetype(os.path.join(FONT_DIR, 'NotoSansKR.ttf'), size)
    try:
        f.set_variation_by_axes([800 if bold else 500])
    except Exception:
        pass
    return f

# ---------- sources ----------
_src = {}
def src(name):
    if name not in _src:
        _src[name] = Image.open(os.path.join(IMG, name)).convert('RGB')
    return _src[name]

def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def crop_frame(im, cx, cy, w, sharpen=False):
    """9:16 crop centred on (cx,cy) with width w (source px)."""
    h = w * 16 / 9
    iw, ih = im.size
    if h > ih:
        h = ih; w = h * 9 / 16
    if w > iw:
        w = iw; h = w * 16 / 9
    x0 = min(max(cx - w / 2, 0), iw - w)
    y0 = min(max(cy - h / 2, 0), ih - h)
    fr = im.transform((W, H), Image.Transform.EXTENT, (x0, y0, x0 + w, y0 + h), Image.Resampling.BICUBIC)
    if sharpen and w < W * 0.8:
        fr = fr.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    return fr

# ---------- text layers ----------
_txt = {}
def text_layer(lines, size, han=False, y=1380, colors=None, shadow=True, stroke=0):
    """lines: list of list-of-(text,color) segments. Returns RGBA full-frame layer."""
    key = (repr(lines), size, han, y, stroke)
    if key in _txt:
        return _txt[key]
    f = font(size, han=han)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer); ds = ImageDraw.Draw(sh)
    lh = int(size * 1.32)
    yy = y - lh * len(lines) // 2
    for segs in lines:
        tw = sum(d.textlength(t, font=f) for t, _ in segs)
        x = (W - tw) / 2
        for t, c in segs:
            ds.text((x + 4, yy + 5), t, font=f, fill=(0, 0, 0, 230), stroke_width=stroke + 3, stroke_fill=(0, 0, 0, 200))
            d.text((x, yy), t, font=f, fill=c + (255,) if len(c) == 3 else c,
                   stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
            x += d.textlength(t, font=f)
        yy += lh
    if shadow:
        sh = sh.filter(ImageFilter.GaussianBlur(6))
        sh.alpha_composite(layer)
        layer = sh
    _txt[key] = layer
    return layer

def seg(s, red_words=()):
    """split string into (text,color) segments with red highlight words."""
    out = [(s, (255, 255, 255))]
    for rw in red_words:
        nxt = []
        for t, c in out:
            if c != (255, 255, 255) or rw not in t:
                nxt.append((t, c)); continue
            parts = t.split(rw)
            for i, p in enumerate(parts):
                if p: nxt.append((p, c))
                if i < len(parts) - 1: nxt.append((rw, RED))
        out = nxt
    return out

def info_layer(text, y=300):
    key = ('info', text, y)
    if key in _txt: return _txt[key]
    f = font(40, bold=True)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tw = d.textlength(text, font=f)
    x = (W - tw) / 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((x + 3, y + 4), text, font=f, fill=(0, 0, 0, 240), stroke_width=3, stroke_fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    d.line((x, y + 62, x + tw, y + 62), fill=(255, 255, 255, 200), width=3)
    d.text((x, y), text, font=f, fill=(255, 235, 200, 255))
    sh.alpha_composite(layer)
    _txt[key] = sh
    return sh

def pin_layer(text, y=300):
    key = ('pin', text, y)
    if key in _txt: return _txt[key]
    f = font(42, bold=True)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tw = d.textlength(text, font=f)
    x = (W - tw - 50) / 2
    # pin icon
    px, py = x + 16, y + 26
    d.ellipse((px - 16, py - 20, px + 16, py + 12), fill=RED)
    d.polygon([(px - 13, py + 2), (px + 13, py + 2), (px, py + 30)], fill=RED)
    d.ellipse((px - 6, py - 10, px + 6, py + 2), fill=(255, 255, 255))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((x + 53, y + 4), text, font=f, fill=(0, 0, 0, 240), stroke_width=3, stroke_fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    d.text((x + 50, y), text, font=f, fill=(255, 255, 255, 255))
    sh.alpha_composite(layer)
    _txt[key] = sh
    return sh

def tag_layer(text):
    key = ('tag', text)
    if key in _txt: return _txt[key]
    f = font(28, bold=True)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((W - tw - 70, 120, W - 30, 172), radius=10, fill=(255, 200, 0, 215))
    d.text((W - tw - 50, 125), text, font=f, fill=(20, 20, 20, 255))
    _txt[key] = layer
    return layer

def brand_layer():
    key = ('brand',)
    if key in _txt: return _txt[key]
    f = font(30, bold=True)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((48, 128), 'TRAVEL_RIAN · ITALY EP.01', font=f, fill=(255, 255, 255, 170),
           stroke_width=2, stroke_fill=(0, 0, 0, 120))
    _txt[key] = layer
    return layer

def red_circle(img, cx, cy, r, prog):
    """draw an animated red circle (prog 0..1 = draw-on) in frame coords."""
    d = ImageDraw.Draw(img, 'RGBA')
    end = -90 + 360 * ease(prog)
    for k in range(3):
        rr = r + k
        d.arc((cx - rr, cy - rr * 1.15, cx + rr, cy + rr * 1.15), -90, end, fill=RED + (255,), width=9)

# ---------- shot list ----------
# Each shot: (start, end, source, [(cx,cy,w) start], [(cx,cy,w) end], options)
LJ = 'lj_3840.jpg'
MINOS_BODY = (3612, 3930, 430)
MINOS_FACE = (3615, 3805, 300)
MINOS_EARS = (3613, 3790, 230)
shots = [
    # 1 hook
    dict(t0=0, t1=4, src=LJ, a=MINOS_BODY, b=MINOS_FACE, sharp=True, dark=0.85),
    # 2 portrait
    dict(t0=4, t1=6, src='portrait.jpg', a=(640, 700, 1000), b=(640, 650, 820), sharp=True),
    # 3 vatican
    dict(t0=6, t1=8.5, src='vatican.jpg', a=(1100, 1650, 1850), b=(1100, 1500, 1600), tag='교체 예정 · 직접 촬영 바티칸 외부'),
    dict(t0=8.5, t1=10.5, src='chapel.jpg', a=(700, 733, 820), b=(1500, 733, 820)),
    dict(t0=10.5, t1=13, src=LJ, a=(1920, 2300, 3000), b=(1920, 2400, 2250)),
    # 4 resurrection (lower-left)
    dict(t0=13, t1=21, src=LJ, a=(520, 3900, 900), b=(900, 3400, 1100), sharp=True),
    # 5 critic
    dict(t0=21, t1=28, src='ceiling.jpg', a=(1100, 1500, 1500), b=(1100, 1300, 1250), dark=0.6),
    # 6 look lower right
    dict(t0=28, t1=31, src=LJ, a=(1920, 2300, 3700), b=(3420, 3650, 1350), circle=(28.9, 30.0, 3615, 3900, 230)),
    # 7 minos reveal
    dict(t0=31, t1=35.3, src=LJ, a=MINOS_BODY, b=MINOS_FACE, sharp=True),
    dict(t0=35.3, t1=38, src=LJ, a=MINOS_FACE, b=MINOS_EARS, sharp=True, circle=(36.4, 37.0, 3615, 3765, 55)),
    # 8 reaction
    dict(t0=38, t1=40.6, src=LJ, a=(3615, 3805, 340), b=(3615, 3805, 260), sharp=True, punch=True),
    dict(t0=40.6, t1=45, src='chapel.jpg', a=(1100, 733, 820), b=(1100, 733, 700), dark=0.8),
    # 9 florence trip
    dict(t0=45, t1=49, src='flo1.jpg', a=(1100, 1500, 1650), b=(1100, 1350, 1400), tag='교체 예정 · 직접 촬영 피렌체 거리'),
    dict(t0=49, t1=53, src='flo2.jpg', a=(1100, 1700, 1500), b=(1100, 1500, 1700), tag='교체 예정 · 직접 촬영 피렌체 거리'),
    # 10 santa croce
    dict(t0=53, t1=54.8, src='sc_piazza.jpg', a=(1250, 1300, 1500), b=(1250, 1250, 1250), tag='교체 예정 · 직접 촬영 성당 외관'),
    dict(t0=54.8, t1=56, src='tomb_other.jpg', a=(1100, 825, 900), b=(1100, 825, 800), tag='교체 필요 · 미켈란젤로 무덤 촬영본'),
    # 11 teaser
    dict(t0=56, t1=58, src='sc_facade.jpg', a=(1100, 731, 820), b=(1250, 731, 760), dark=0.7),
    dict(t0=58, t1=58.6, src='tomb_other.jpg', a=(900, 825, 700), b=(950, 825, 640), dark=0.55, blur=True),
    dict(t0=58.6, t1=59.2, src='statue_other.jpg', a=(1100, 1500, 1400), b=(1100, 1450, 1250), dark=0.55, blur=True),
    dict(t0=59.2, t1=59.8, src='tomb_other.jpg', a=(1500, 825, 700), b=(1450, 825, 640), dark=0.55, blur=True),
    dict(t0=59.8, t1=62, src='sc_facade.jpg', a=(1250, 731, 760), b=(1250, 731, 680), dark=0.6),
    # end card
    dict(t0=62, t1=64.5, src='sc_facade.jpg', a=(1250, 731, 680), b=(1250, 731, 660), dark=0.3, blur=True),
]
DUR = shots[-1]['t1']

# narration subtitles: (t0, t1, text, red_words)
subs = [
    (0.0, 1.4, '자신을 비판한 사람을', ()),
    (1.4, 2.7, '지옥에 그려 넣었다는', ('지옥',)),
    (2.7, 4.0, '예술가가 있습니다.', ()),
    (4.0, 6.0, '바로 미켈란젤로인데요.', ('미켈란젤로',)),
    (6.0, 8.3, '로마 바티칸 시스티나 성당의', ()),
    (8.3, 9.6, '제단 뒤에는', ()),
    (9.6, 11.3, "'최후의 심판'이라는", ()),
    (11.3, 13.0, '거대한 벽화가 있습니다.', ()),
    (13.0, 15.0, '죽은 자들이 육체를 되찾아', ()),
    (15.0, 17.0, '부활하는 순간을 표현한 작품으로,', ()),
    (17.0, 19.0, '인간의 본래 모습을', ()),
    (19.0, 21.0, '나체로 표현한 것으로 해석되는데요.', ()),
    (21.0, 23.3, '당시 한 교황청 관리가', ()),
    (23.3, 25.6, '성당보다는 목욕탕이나 술집에', ()),
    (25.6, 28.0, '어울리는 그림이라고 비판했대요.', ()),
    (28.0, 31.0, '자, 그림의 오른쪽 아래를 보세요.', ('오른쪽 아래',)),
    (31.0, 33.3, '미켈란젤로는 이 사람을', ()),
    (33.3, 35.5, '지옥의 심판관으로 그려 넣고', ('지옥의 심판관',)),
    (35.5, 38.0, '당나귀 귀까지 달아줬다고 합니다.', ('당나귀 귀',)),
    (38.0, 40.6, '아니, 복수를 이렇게 한다고요? ㅎㅎ', ()),
    (40.6, 42.8, '500년 가까이 지난 지금도', ()),
    (42.8, 45.0, '전 세계 사람들이 보고 있잖아요.', ()),
    (45.0, 47.0, '저는 이 이야기가 뭔가 통쾌하고 웃겨서', ()),
    (47.0, 49.0, '그에 이끌려', ()),
    (49.0, 51.0, '피렌체에 있는 미켈란젤로의', ()),
    (51.0, 53.0, '무덤까지 찾아갔어요.', ()),
    (53.0, 56.0, '바로 산타크로체 성당입니다.', ('산타크로체 성당',)),
    (56.0, 57.6, '그런데 여러분,', ()),
    (57.6, 62.0, '이 성당에 또 누가 잠들어 있는지 아세요?', ()),
]

# info captions (t0,t1,text,kind)
infos = [
    (4.2, 6.0, 'Michelangelo (1475–1564)', 'info'),
    (10.7, 13.0, '최후의 심판 (1536–1541)', 'info'),
    (21.5, 28.0, '교황청 의전 담당관 비아조 다 체세나', 'info'),
    (31.5, 38.0, '지옥의 심판관 미노스', 'info'),
    (53.4, 56.0, 'Basilica di Santa Croce, Firenze', 'pin'),
]

# emphasis captions (t0,t1,lines, y)
emph = [
    (0.0, 4.0, [[('자신을 비판한 사람을', (255, 255, 255))], [('지옥', RED), ('에 그려 넣었다', (255, 255, 255))]], 520, 92),
    (38.0, 40.6, [[('아니, 복수를', (255, 255, 255))], [('이렇게 한다고요?', (255, 220, 60))]], 560, 110),
    (40.8, 45.0, [[('500년째', RED), (' 계속되는 복수', (255, 255, 255))]], 560, 96),
    (50.6, 53.0, [[('결국 ', (255, 255, 255)), ('무덤까지', RED), (' 찾아감', (255, 255, 255))]], 560, 96),
]

def shot_frame(s, t):
    p = (t - s['t0']) / (s['t1'] - s['t0'])
    e = ease(p)
    a, b = s['a'], s['b']
    if s.get('punch'):
        # quick punch-in in first 0.3s then hold
        e = ease(min(1, p * 4))
    cx = a[0] + (b[0] - a[0]) * e
    cy = a[1] + (b[1] - a[1]) * e
    w = a[2] * (b[2] / a[2]) ** e  # geometric zoom
    fr = crop_frame(src(s['src']), cx, cy, w, sharpen=s.get('sharp', False))
    if s.get('blur'):
        fr = fr.filter(ImageFilter.GaussianBlur(10))
    if 'dark' in s:
        fr = ImageEnhance.Brightness(fr).enhance(s['dark'])
    if s.get('circle'):
        c0, c1, sx, sy, sr = s['circle']
        if t >= c0:
            im = src(s['src']); iw, ih = im.size
            hh = w * 16 / 9
            x0 = min(max(cx - w / 2, 0), iw - w); y0 = min(max(cy - hh / 2, 0), ih - hh)
            sc = W / w
            red_circle(fr, (sx - x0) * sc, (sy - y0) * sc, sr * sc, (t - c0) / (c1 - c0))
    # vignette for text legibility
    return fr

_vig = None
def vignette():
    global _vig
    if _vig is None:
        g = Image.new('L', (1, H))
        for y in range(H):
            yy = y / H
            v = 0
            if yy > 0.6: v = int(150 * ((yy - 0.6) / 0.4) ** 1.4)
            if yy < 0.18: v = int(110 * ((0.18 - yy) / 0.18) ** 1.5)
            g.putpixel((0, y), v)
        g = g.resize((W, H))
        _vig = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        _vig.putalpha(g)
    return _vig

def alpha_fade(layer, t, t0, t1, fin=0.12, fout=0.10):
    a = min(1, (t - t0) / fin, (t1 - t) / fout)
    if a >= 1: return layer
    l = layer.copy()
    l.putalpha(l.getchannel('A').point(lambda v: int(v * max(0, a))))
    return l

def render(t):
    cur = None
    for i, s in enumerate(shots):
        if s['t0'] <= t < s['t1'] or (i == len(shots) - 1 and t >= s['t0']):
            cur = i; break
    s = shots[cur]
    fr = shot_frame(s, t)
    # crossfade into next shot over last 0.2s (not for flash cuts)
    XF = 0.2
    if cur + 1 < len(shots) and s['t1'] - t < XF and not shots[cur + 1].get('blur') and not s.get('blur'):
        nxt = shot_frame(shots[cur + 1], shots[cur + 1]['t0'])
        fr = Image.blend(fr, nxt, 1 - (s['t1'] - t) / XF)
    fr = fr.convert('RGBA')
    fr.alpha_composite(vignette())
    if t < 62:
        fr.alpha_composite(brand_layer())
    if 'tag' in s:
        fr.alpha_composite(tag_layer(s['tag']))
    for t0, t1, lines, y, size in emph:
        if t0 <= t < t1:
            lay = text_layer(lines, size, han=True, y=y, stroke=0)
            # pop-in scale feel via fade
            fr.alpha_composite(alpha_fade(lay, t, t0, t1, fin=0.15))
    for t0, t1, txt, kind in infos:
        if t0 <= t < t1:
            lay = info_layer(txt, y=1180) if kind == 'info' else pin_layer(txt, y=1180)
            fr.alpha_composite(alpha_fade(lay, t, t0, t1, fin=0.2, fout=0.15))
    for t0, t1, txt, red in subs:
        if t0 <= t < t1:
            lay = text_layer([seg(txt, red)], 64, y=1440)
            fr.alpha_composite(lay)
    if t >= 62:
        lay = text_layer([[('다음 편에 계속…', (255, 255, 255))]], 104, han=True, y=900)
        fr.alpha_composite(alpha_fade(lay, t, 62.0, 99, fin=0.5))
        sub2 = text_layer([[('EP.02 산타크로체 성당 편', (255, 220, 60))]], 52, y=1060)
        fr.alpha_composite(alpha_fade(sub2, t, 62.6, 99, fin=0.5))
    # final fade out
    if t > DUR - 0.4:
        k = (DUR - t) / 0.4
        fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, max(0, k))
    return fr.convert('RGB')

if PREVIEW:
    for ts in PREVIEW.split(','):
        render(float(ts)).save(os.path.join(BASE, f'prev_{ts}.png'))
    sys.exit()

n = int(DUR * FPS)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-f', 'lavfi', '-t', str(DUR), '-i', 'anullsrc=r=48000:cl=stereo',
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
       '-movflags', '+faststart', OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(n):
    p.stdin.write(render(i / FPS).tobytes())
    if i % 150 == 0: print(f'{i}/{n}', flush=True)
p.stdin.close(); p.wait()
print('done', OUT)

import sys, os
sys.argv = ['r']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render2 as R
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
W, H = R.W, R.H
OUT = sys.argv[1] if len(sys.argv) > 1 else 'thumb.png'
OUT = os.environ.get('OUT', OUT)
# background: Minos face + donkey ears, placed in the lower-middle of the frame
cx, cy, w = 3612, 3700, 640
fr, x0, y0, wr = R.crop_frame(R.src(R.LJ), cx, cy, w, sharpen=True)
fr = fr.filter(ImageFilter.UnsharpMask(radius=3, percent=80, threshold=2))
fr = ImageEnhance.Contrast(fr).enhance(1.12)
fr = ImageEnhance.Color(fr).enhance(1.08).convert('RGBA')
# top darkening for title legibility
g = Image.new('L', (1, H))
for y in range(H):
    yy = y / H
    v = int(225 * max(0, (0.56 - yy) / 0.56) ** 0.9) if yy < 0.56 else int(140 * ((yy - 0.82) / 0.18) ** 1.4) if yy > 0.82 else 0
    g.putpixel((0, y), v)
ov = Image.new('RGBA', (W, H), (10, 14, 18, 0)); ov.putalpha(g.resize((W, H))); fr.alpha_composite(ov)
# red circle on the donkey ears (source coords -> frame)
s = W / wr
ex, ey = (3615 - x0) * s, (3765 - y0) * s
R.red_circle(fr, int(ex), int(ey) - 18, int(62 * s), 1.0)
L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
# brand line
fb = R.en(40, 600)
t = 'travel_rian  ·  ITALY EP.01'
d.text(((W - d.textlength(t, font=fb)) / 2, 140), t, font=fb, fill=R.IVORY + (235,))
d.rectangle((W / 2 - 40, 226, W / 2 + 40, 232), fill=R.RED + (255,))
# hook box (square, navy)
fh = R.kr(50, 700)
hk = '아니, 복수를 이렇게 한다고요?'
hw = d.textlength(hk, font=fh)
bx0, by0 = (W - hw) / 2 - 34, 276
d.rectangle((bx0, by0, bx0 + hw + 68, by0 + 92), fill=R.NAVY + (235,))
d.rectangle((bx0, by0, bx0 + 8, by0 + 92), fill=R.RED + (255,))
d.text((bx0 + 38, by0 + 12), hk, font=fh, fill=R.IVORY + (255,))
# title
f1 = R.kr(132, 900)
for txt, y, col in (('미켈란젤로의', 410, R.IVORY), ('500년짜리 복수', 570, R.HLC)):
    tw = d.textlength(txt, font=f1)
    d.text(((W - tw) / 2, y), txt, font=f1, fill=col + (255,),
           stroke_width=3 if col == R.HLC else 0, stroke_fill=(40, 8, 10, 220))
fe = R.en(54, 500)
te = "Michelangelo's 500-Year Revenge"
d.text(((W - d.textlength(te, font=fe)) / 2, 760), te, font=fe, fill=R.IVORY + (240,))
# ear label next to the circle
fl = R.kr(44, 800)
lab = '당나귀 귀'
lw = d.textlength(lab, font=fl)
lx, ly = min(W - lw - 70, ex + 62 * s + 30), ey - 140
d.rectangle((lx - 22, ly - 10, lx + lw + 22, ly + 66), fill=R.RED + (255,))
d.text((lx, ly - 2), lab, font=fl, fill=R.IVORY + (255,))
fr.alpha_composite(R.soft_shadow(L, 12, 0.7))
fr.convert('RGB').save(OUT)
print('saved', OUT, f'ear at {ex:.0f},{ey:.0f} r={62*s:.0f}')

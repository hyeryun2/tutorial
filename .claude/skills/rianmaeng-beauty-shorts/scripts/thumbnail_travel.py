r"""rianmaeng 'travel_rian' style cover (1080x1920): natural photo, no colour wash,
small red bar + letter-spaced label, big left-aligned bold title (last line bigger), light subtitle.

Usage:
    python3 -I thumbnail_travel.py photo.jpg out.jpg --lang koen --label "BEAUTY_RIAN" \
        --title "20년째 쓰는|K-뷰티 브랜드|57,600원" --sub "My MISSHA haul|for about \$40" [--shift 0.5]

'|' separates lines. --lang picks fonts: koen (Korean title, English sub), en, zh.
"""
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H = 1080, 1920
X = 80                                  # left margin (ref: 70/941)
TOP = 497                               # red bar y (ref: 433/1672); lower with --top
RED = (214, 52, 56)
CREAM = (248, 242, 234)                 # title / label colour
TITLE_SIZE, TITLE_STEP, LAST_SCALE = 70, 86, 1.18
SUB_SIZE, SUB_STEP, SUB_GAP = 34, 44, 52
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
INTER = "/usr/share/fonts/opentype/inter/"

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--lang", default="koen", choices=["koen", "en", "zh"])
ap.add_argument("--label", default="BEAUTY_RIAN")
ap.add_argument("--title", required=True); ap.add_argument("--sub", default="")
ap.add_argument("--shift", type=float, default=0.5, help="vertical crop position 0..1")
ap.add_argument("--top", type=int, default=TOP, help="y of the red bar (text block start)")
ap.add_argument("--drop", type=int, default=0,
                help="push the photo down N px and mirror-extend its top (frees plain background for text)")
ap.add_argument("--shade", type=int, default=120, help="max alpha of the soft top-left shade (legibility)")
a = ap.parse_args()


def title_font(size):
    if a.lang == "en":
        return ImageFont.truetype(INTER + "Inter-ExtraBold.otf", size)
    return ImageFont.truetype(CJK, size, index=1 if a.lang == "koen" else 2)


def sub_font(size):
    if a.lang == "zh":
        return ImageFont.truetype(CJK, size, index=2)
    return ImageFont.truetype(INTER + "Inter-Regular.otf", size)


bg = ImageOps.exif_transpose(Image.open(a.src)).convert("RGB")
s = max(W / bg.width, H / bg.height)
bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
x, y = (bg.width - W) // 2, round((bg.height - H) * a.shift)
img = bg.crop((x, y, x + W, y + H))
if a.drop:   # mirror the top strip upward so a plain wall/sky continues seamlessly
    top = img.crop((0, 0, W, a.drop)).transpose(Image.FLIP_TOP_BOTTOM)
    out = Image.new("RGB", (W, H)); out.paste(img, (0, a.drop)); out.paste(top, (0, 0)); img = out
img = img.convert("RGBA")
BAR = (X, a.top, X + 62, a.top + 8)
LABEL_Y, TITLE_Y = a.top + 38, a.top + 103

# soft dark shade behind the text block only (photo itself stays natural)
m = Image.new("L", (W, H), 0)
ImageDraw.Draw(m).ellipse((-520, a.top - 240, 900, a.top + 680), fill=a.shade)
shade = Image.new("RGBA", (W, H), (20, 20, 28, 255)); shade.putalpha(m.filter(ImageFilter.GaussianBlur(160)))
img = Image.alpha_composite(img, shade)

txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
d.rectangle(BAR, fill=RED + (255,))
fl = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 24)
cx = X
for ch in a.label:                     # letter-spaced label
    d.text((cx, LABEL_Y), ch, font=fl, fill=CREAM + (255,)); cx += d.textlength(ch, font=fl) + 7

lines = a.title.split("|"); yy = TITLE_Y
for k, ln in enumerate(lines):
    last = k == len(lines) - 1 and len(lines) > 1
    f = title_font(round(TITLE_SIZE * (LAST_SCALE if last else 1)))
    d.text((X, yy), ln, font=f, fill=CREAM + (255,))
    if d.textlength(ln, font=f) > W - 2 * X:
        print("WARNING title line too wide:", ln)
    yy += round(TITLE_STEP * (LAST_SCALE if last else 1))
yy += SUB_GAP - 20
fs = sub_font(SUB_SIZE)
for ln in [l for l in a.sub.split("|") if l]:
    d.text((X + 2, yy), ln, font=fs, fill=(255, 255, 255, 240)); yy += SUB_STEP

# subtle drop shadow so text reads on light backgrounds
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(txt.getchannel("A").point(lambda v: v * 0.55))
img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(6)))
img = Image.alpha_composite(img, txt)
img.convert("RGB").save(a.out, quality=93)
print(a.out)

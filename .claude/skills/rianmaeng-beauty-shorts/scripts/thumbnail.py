"""rianmaeng 'purple' Shorts cover (1080x1920), matching the K-DRAMA cover template.

Usage:
    python3 -I thumbnail.py photo.jpg out.jpg --label "K-BEAUTY" --title "All this|MISSHA for|just $40" [--shift 0.5]

'|' separates title lines (keep to 3 short lines). The serif font has no ₩ glyph: use $ or words.
Font: Playfair Display Italic from npm (see SKILL.md) -> pass --serif if it lives elsewhere.
"""
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H = 1080, 1920
WASH, WASH_AMT = (150, 118, 190), 0.08      # very light purple over the photo (0.30 looked like a filter)
SHADE = (78, 56, 112)                        # bottom gradient for title legibility
SHADE_START, SHADE_MAX = 0.55, 150           # gradient starts at 55% height, max alpha 150
CIRCLE = ((-330, 1450, 560, 2340), (176, 146, 218, 200))   # lavender circle bottom-left
SANS = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--label", default="K-BEAUTY"); ap.add_argument("--title", required=True)
ap.add_argument("--shift", type=float, default=0.5, help="vertical crop position 0..1")
ap.add_argument("--serif", default="/tmp/fonts/package/files/playfair-display-latin-400-italic.woff")
a = ap.parse_args()

bg = ImageOps.exif_transpose(Image.open(a.src)).convert("RGB")
s = max(W / bg.width, H / bg.height)
bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
x, y = (bg.width - W) // 2, round((bg.height - H) * a.shift)
img = Image.blend(bg.crop((x, y, x + W, y + H)), Image.new("RGB", (W, H), WASH), WASH_AMT).convert("RGBA")

g = Image.new("L", (1, H))
for j in range(H):
    t = max(0.0, (j - H * SHADE_START) / (H * (1 - SHADE_START)))
    g.putpixel((0, j), int(SHADE_MAX * t ** 1.3))
shade = Image.new("RGBA", (W, H), SHADE + (255,)); shade.putalpha(g.resize((W, H)))
img = Image.alpha_composite(img, shade)

circ = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(circ).ellipse(CIRCLE[0], fill=CIRCLE[1])
img = Image.alpha_composite(img, circ.filter(ImageFilter.GaussianBlur(1.5)))

d = ImageDraw.Draw(img)
fs, xx = ImageFont.truetype(SANS, 34), 72
for ch in a.label.upper():                       # letter-spaced category label + short rule
    d.text((xx, 255), ch, font=fs, fill=(255, 255, 255)); xx += d.textlength(ch, font=fs) + 10
d.line((72, 330, 150, 330), fill=(255, 255, 255), width=3)

ft, lines, y0 = ImageFont.truetype(a.serif, 148), a.title.split("|"), 1230
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
for k, ln in enumerate(lines):
    sd.text((70, y0 + k * 165), ln, font=ft, fill=(40, 20, 60, 120))
img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(10)))
d = ImageDraw.Draw(img)
for k, ln in enumerate(lines):
    d.text((66, y0 + k * 165), ln, font=ft, fill=(255, 255, 255))
img.convert("RGB").save(a.out, quality=95)
print(a.out)

#!/usr/bin/env python3
"""Travel_rian reel cover generator (see THUMBNAIL_TEMPLATE.md).

Left-aligned block: red bar -> TRAVEL_RIAN label -> Korean title -> English subtitle.
Cream text, no stroke, soft shadow only. Output 1080x1920.
"""
import argparse
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1920
CREAM = (243, 236, 223)
RED = (187, 58, 54)


def fit_cover(img, focus_x=0.5, zoom=1.0, focus_y=0.5):
    img = ImageOps.exif_transpose(img).convert("RGB")
    iw, ih = img.size
    scale = max(W / iw, H / ih) * zoom
    img = img.resize((round(iw * scale), round(ih * scale)), Image.LANCZOS)
    iw, ih = img.size
    x = max(0, min(iw - W, int(focus_x * iw - W / 2)))
    y = max(0, min(ih - H, int(focus_y * ih - H / 2)))
    return img.crop((x, y, x + W, y + H))


def draw_spaced(draw, xy, text, font, fill, spacing):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + spacing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", required=True, help="Korean title, '|' = line break")
    ap.add_argument("--en", required=True, help="English subtitle, '|' = line break")
    ap.add_argument("--font-dir", required=True, help="@expo-google-fonts/noto-sans-kr package dir")
    ap.add_argument("--x", type=int, default=80, help="left margin")
    ap.add_argument("--y", type=int, default=500, help="top of the red bar")
    ap.add_argument("--focus-x", type=float, default=0.5, help="horizontal crop centre 0-1")
    ap.add_argument("--focus-y", type=float, default=0.5, help="vertical crop centre 0-1")
    ap.add_argument("--zoom", type=float, default=1.0, help="extra zoom, e.g. 1.15")
    ap.add_argument("--brightness", type=float, default=0.9, help="<1 = deeper, moodier tone")
    ap.add_argument("--title-size", type=int, default=72)
    ap.add_argument("--en-size", type=int, default=34)
    ap.add_argument("--label", default="TRAVEL_RIAN")
    a = ap.parse_args()

    fd = a.font_dir.rstrip("/")
    f_title = ImageFont.truetype(f"{fd}/700Bold/NotoSansKR_700Bold.ttf", a.title_size)
    f_en = ImageFont.truetype(f"{fd}/400Regular/NotoSansKR_400Regular.ttf", a.en_size)
    f_label = ImageFont.truetype(f"{fd}/500Medium/NotoSansKR_500Medium.ttf", 22)

    base = fit_cover(Image.open(a.image), a.focus_x, a.zoom, a.focus_y)
    base = ImageEnhance.Brightness(base).enhance(a.brightness)
    base = ImageEnhance.Color(base).enhance(1.12)
    base = ImageEnhance.Contrast(base).enhance(1.05).convert("RGBA")

    text = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(text)
    x, y = a.x, a.y
    d.rectangle((x, y, x + 62, y + 8), fill=RED)
    y += 30
    draw_spaced(d, (x, y), a.label, f_label, CREAM, spacing=9)
    y += 58
    t_pitch = int(a.title_size * 1.22)
    for line in a.title.split("|"):
        d.text((x - 3, y), line, font=f_title, fill=CREAM)
        y += t_pitch
    y += int(a.title_size * 0.42)
    for line in a.en.split("|"):
        d.text((x, y), line, font=f_en, fill=CREAM)
        y += int(a.en_size * 1.3)

    # soft shadow only (no stroke)
    alpha = text.getchannel("A")
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(alpha.point(lambda v: int(v * 0.45)).filter(ImageFilter.GaussianBlur(10)))
    out = Image.alpha_composite(base, shadow.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -4)))
    out = Image.alpha_composite(out, text)
    out.convert("RGB").save(a.out, quality=95)


if __name__ == "__main__":
    main()

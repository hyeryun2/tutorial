import sys, runpy
from PIL import Image, ImageDraw, ImageOps
FD, OUT, PH = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [sys.argv[0], FD, PH, OUT]
g = runpy.run_path(sys.argv[0].replace("thumb4.py", "thumb3_lib.py"))
W, H, F, chip, text = g["W"], g["H"], g["F"], g["chip"], g["text"]
WHITE, CORAL = g["WHITE"], g["CORAL"]

def cover(photo, name, off, ty=1110, gstart=None):
    ph = ImageOps.exif_transpose(Image.open(f"{PH}/{photo}")).convert("RGBA")
    ph = ph.resize((W, int(ph.height * W / ph.width)), Image.LANCZOS)
    im = Image.new("RGBA", (W, H), (12, 14, 16, 255)); im.alpha_composite(ph, (0, off))
    bot = off + ph.height
    gr = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(gr)
    g0 = gstart if gstart is not None else bot - 440
    for y in range(g0, H):
        gd.line([(0, y), (W, y)], fill=(12, 14, 16, int(255 * min(1, (y - g0) / max(1, bot - g0)) ** 1.3)))
    im = Image.alpha_composite(im, gr)
    chip(im, 64, 280, "TRAVEL_RIAN", F("Bold", 26), (120, 170, 235, 235), WHITE, padx=16)
    y = ty
    chip(im, 64, y, "천안 이색 실내데이트", F("Bold", 36), CORAL, WHITE, padx=20)
    T = F("Black", 104)
    im = text(im, [(60, y + 88, [("밥·카페 말고", WHITE)], T, -4),
                   (60, y + 210, [("이런 데이트 ", WHITE), ("어때?", CORAL)], T, -4),
                   (66, y + 362, [("세상에 하나뿐인 원석 키링 만들기", WHITE)], F("SemiBold", 44), -1)], sh=0.5, blur=8)
    im.convert("RGB").save(f"{OUT}/{name}.jpg", quality=95)

cover("user_xmas_smooth.jpg", "user", -110, ty=1190, gstart=1000)

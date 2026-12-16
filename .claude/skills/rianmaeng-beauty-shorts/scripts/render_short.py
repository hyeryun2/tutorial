"""Render a rianmaeng-style beauty unboxing Short from a JSON config.

Usage:
    python3 -I render_short.py config.json [--lang en|zh] [--skip-cut]

See ../SKILL.md for the style rules and examples/missha_unboxing.json for a full config.
"""
import argparse, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

# ---- house style ---------------------------------------------------------
W, H, FPS = 1080, 1920, 30
PINK = (255, 79, 139)           # price / hook box colour
WHITE, BLACK = (255, 255, 255), (0, 0, 0)
SAFE_CX = 495                   # text centre: safe zone x 90..900 (right side = app buttons)
SUB_MAXW = 780                  # subtitle line width limit (px)
SUB_CY = 1220                   # subtitle block centre (bottom ~440px = caption/UI area)
TAG_TOP = 230                   # price box top
FONTS = {
    "en": {"black": "/usr/share/fonts/opentype/inter/Inter-Black.otf",
           "bold": "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "index": 0, "fake_bold": 0},
    # apt-get install -y fonts-noto-cjk ; face index 2 = Simplified Chinese
    "zh": {"black": "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
           "bold": "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "index": 2, "fake_bold": 0},
    # Korean + English bilingual: Korean lines (face index 1 = KR) with smaller English below
    "koen": {"black": "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
             "bold": "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "index": 1, "fake_bold": 0},
}
EN_SECOND = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"   # English line under Korean
ZH_FALLBACK = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"   # single weight -> fake bold


def font(kind, size):
    f = FONTS[LANG]
    return ImageFont.truetype(f[kind], size, index=f["index"])


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout
    return float(out)


def raw(prefix):
    return next(f"{RAW}/{f}" for f in sorted(os.listdir(RAW)) if f.startswith(prefix))


def cut(i, src, ss, d):
    out = f"{WORK}/c{i:02d}.mp4"
    if SKIP_CUT and os.path.exists(out):
        return out
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p"
    af = f"afade=t=in:d=0.03,afade=t=out:st={d - 0.04:.2f}:d=0.04"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(d), "-i", raw(src), "-vf", vf, "-af", af,
         "-ar", "48000", "-ac", "2", "-c:v", "libx264", "-preset", "fast", "-crf", "17",
         "-c:a", "aac", "-b:a", "192k", out])
    return out


def outlined(d, xy, text, f, stroke=8):
    d.text(xy, text, font=f, fill=WHITE, stroke_width=stroke, stroke_fill=BLACK, anchor="mm", align="center")


def wrap(d, text, f):
    """Explicit \\n always wins. English also wraps on spaces at SUB_MAXW; Chinese relies on \\n only."""
    lines = []
    for para in text.split("\n"):
        if LANG in ("zh", "koen"):
            lines.append(para); continue
        cur = ""
        for w in para.split():
            nxt = (cur + " " + w).strip()
            if d.textlength(nxt, font=f) > SUB_MAXW and cur:
                lines.append(cur); cur = w
            else:
                cur = nxt
        lines.append(cur)
    return lines


def sub_png(i, text, tag):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font("bold", {"zh": 64, "koen": 58}.get(LANG, 56))
    if "||" in text:  # bilingual: "primary lines||secondary (English) lines"
        prim, sec = text.split("||", 1)
        fe = ImageFont.truetype(EN_SECOND, 40)
        pl, sl = prim.split("\n"), []
        for para in sec.split("\n"):   # hand breaks win; auto-wrap only a line that is too wide
            cur = ""
            for w in para.split():
                nxt = (cur + " " + w).strip()
                if d.textlength(nxt, font=fe) > SUB_MAXW and cur:
                    sl.append(cur); cur = w
                else:
                    cur = nxt
            sl.append(cur)
        for ln, ff in [(x, f) for x in pl] + [(x, fe) for x in sl]:
            if d.textlength(ln, font=ff) > SUB_MAXW:
                print(f"WARNING clip {i}: line too wide ({d.textlength(ln, font=ff):.0f}px): {ln}")
        h = len(pl) * 78 + 18 + len(sl) * 54
        y = SUB_CY - h / 2 + 39
        for ln in pl:
            outlined(d, (SAFE_CX, y), ln, f); y += 78
        y += 18 - 39 + 27
        for ln in sl:
            outlined(d, (SAFE_CX, y), ln, fe, 6); y += 54
    else:
        lines = wrap(d, text, f)
        y0 = SUB_CY - (len(lines) - 1) * 40
        for k, ln in enumerate(lines):
            outlined(d, (SAFE_CX, y0 + k * 80), ln, f)
    if tag:  # square pink box: spaced brand / product name [/ English name] / big price
        fb, fn, fp = font("black", 40), font("bold", 46), font("black", 84)
        fen = ImageFont.truetype(EN_SECOND, 32)
        en = tag.get("name_en")          # optional English name under a Korean/Chinese name
        brand = " ".join(BRAND.upper())
        bw = max(d.textlength(tag["name"], font=fn), d.textlength(tag["price"], font=fp),
                 d.textlength(brand, font=fb), d.textlength(en, font=fen) if en else 0) + 80
        cx, top, fb_w = SAFE_CX, TAG_TOP, FONTS[LANG]["fake_bold"]
        extra = 58 if en else 0
        usd = tag.get("usd") or tag.get("conv")   # optional small converted price (≈ $17 / ≈ ¥121)
        fu = ImageFont.truetype(EN_SECOND, 40)
        if usd:
            bw = max(bw, d.textlength(usd, font=fu) + 80)
        low = 50 if usd else 0
        d.rectangle((cx - bw / 2, top, cx + bw / 2, top + 250 + extra + low), fill=PINK + (255,))
        d.text((cx, top + 46), brand, font=fb, fill=WHITE, anchor="mm")
        d.line((cx - 60, top + 78, cx + 60, top + 78), fill=WHITE, width=3)
        d.text((cx, top + 112), tag["name"], font=fn, fill=WHITE, anchor="mm", stroke_width=fb_w, stroke_fill=WHITE)
        if en:
            d.text((cx, top + 162), en, font=fen, fill=WHITE, anchor="mm")
        d.text((cx, top + 190 + extra), tag["price"], font=fp, fill=WHITE, anchor="mm", stroke_width=fb_w, stroke_fill=WHITE)
        if usd:
            d.text((cx, top + 262 + extra), usd, font=fu, fill=WHITE, anchor="mm")
    p = f"{WORK}/s{i:02d}_{LANG}.png"; im.save(p); return p


def hook_png(h):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def fit(kind, size, text, maxw=960):   # shrink long (e.g. Korean) hook lines to fit
        while size > 40 and d.textlength(text, font=font(kind, size)) > maxw:
            size -= 4
        return font(kind, size)
    outlined(d, (W // 2, 300), h["title"], fit("black", 104, h["title"]), 10)
    fp = fit("black", 150, h["price"], 880)
    bb = d.textbbox((0, 0), h["price"], font=fp); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle((W / 2 - tw / 2 - 40, 470 - th / 2 - 36, W / 2 + tw / 2 + 40, 470 + th / 2 + 40), fill=PINK + (255,))
    d.text((W // 2, 470), h["price"], font=fp, fill=WHITE, anchor="mm",
           stroke_width=FONTS[LANG]["fake_bold"], stroke_fill=WHITE)
    if h.get("sub"):
        outlined(d, (W // 2, 640), h["sub"], fit("bold", 62, h["sub"]), 7)
    p = f"{WORK}/hook_{LANG}.png"; im.save(p); return p


def main():
    global RAW, WORK, LANG, SKIP_CUT, BRAND
    ap = argparse.ArgumentParser()
    ap.add_argument("config"); ap.add_argument("--lang", default="en"); ap.add_argument("--skip-cut", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    LANG, SKIP_CUT = a.lang, a.skip_cut
    if LANG == "zh" and not os.path.exists(FONTS["zh"]["bold"]):
        FONTS["zh"] = {"black": ZH_FALLBACK, "bold": ZH_FALLBACK, "index": 0, "fake_bold": 2}
    RAW, WORK, BRAND = cfg["raw_dir"], cfg["work_dir"], cfg["brand"]
    os.makedirs(WORK, exist_ok=True)
    text = cfg["text"][LANG]

    clips, overlays, t = [], [], 0.0
    for src, ss, d in cfg["hook_clips"]:
        clips.append(cut(len(clips), src, ss, d)); t += dur(clips[-1])
    overlays.append((hook_png(text["hook"]), 0.0, t))
    for (src, ss, d), (sub, tag) in zip(cfg["body_clips"], text["body"]):
        i = len(clips); clips.append(cut(i, src, ss, d))
        dd = dur(clips[-1]); overlays.append((sub_png(i, sub, tag), t, t + dd)); t += dd

    lst = f"{WORK}/list.txt"
    with open(lst, "w") as fh:
        fh.writelines(f"file '{c}'\n" for c in clips)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{WORK}/joined.mp4"])

    inputs, chain, last = ["-i", f"{WORK}/joined.mp4"], [], "0:v"
    for k, (png, s, e) in enumerate(overlays):
        inputs += ["-i", png]
        chain.append(f"[{k + 1}:v]format=rgba[o{k}]")
        chain.append(f"[{last}][o{k}]overlay=0:0:enable='between(t,{s:.2f},{e - 0.001:.3f})'[v{k}]")
        last = f"v{k}"
    chain.append("[0:a]highpass=f=60,loudnorm=I=-18:TP=-1.5:LRA=11[a]")   # keep the ASMR handling sound
    out = cfg["output"][LANG]
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    print(out, round(t, 2), "s")


if __name__ == "__main__":
    main()

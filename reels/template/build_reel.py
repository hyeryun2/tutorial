import subprocess, os
from PIL import Image, ImageOps

S = "/tmp/claude-0/s/357732916455/scratchpad"
V, I, W = f"{S}/vid", f"{S}/img", f"{S}/work"
os.makedirs(W, exist_ok=True)
FPS, OW, OH = 30, 1080, 1920

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-2000:]); raise SystemExit(1)

def fitphoto(name, dur, out):
    im = ImageOps.exif_transpose(Image.open(f"{I}/p{name}.jpg")).convert("RGB")
    src = f"{W}/f{name}.jpg"; im.save(src, quality=95)
    fc = (f"[0]split[a][b];[a]scale={OW}:{OH}:force_original_aspect_ratio=increase,crop={OW}:{OH},"
          f"gblur=sigma=40,eq=brightness=-0.08[bg];"
          f"[b]scale='{OW}*(1.0+0.06*t/{dur})':-2:eval=frame[fg];"
          f"[bg][fg]overlay=(W-w)/2:(H-h)/2-120,fps={FPS},setsar=1,eq=saturation=1.08")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", str(dur), "-i", src,
         "-filter_complex", fc, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out])

def video(src, ss, dur, out):
    vf = (f"scale=-2:{OH},crop={OW}:{OH},fps={FPS},setsar=1,"
          "eq=saturation=1.12:contrast=1.04")
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", f"{V}/{src}",
         "-vf", vf, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out])

def night(src, ss, srcdur, dur, xa, xb, out):
    k = dur/srcdur
    vf = (f"setpts=PTS*{k:.4f},scale=-2:{OH},crop={OW}:{OH}:x='(iw-{OW})*({xa}+({xb}-{xa})*t/{dur})':y=0,"
          f"fps={FPS},setsar=1,eq=gamma=1.35:saturation=1.15:contrast=1.05")
    run(["ffmpeg","-y","-v","error","-ss",str(ss),"-t",str(srcdur),"-i",f"{V}/{src}","-vf",vf,"-an","-t",str(dur),"-c:v","libx264","-pix_fmt","yuv420p","-crf","18",out])

def photo(name, dur, x0, x1, y0=0.5, y1=0.5, margin=1.10, out=None):
    im = ImageOps.exif_transpose(Image.open(f"{I}/p{name}.jpg")).convert("RGB")
    s = max(OW * margin / im.width, OH * margin / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    src = f"{W}/r{name}.jpg"; im.save(src, quality=95)
    sx, sy = im.width - OW, im.height - OH
    x = f"{sx}*({x0}+({x1}-{x0})*t/{dur})"
    y = f"{sy}*({y0}+({y1}-{y0})*t/{dur})"
    vf = f"crop={OW}:{OH}:x='{x}':y='{y}',fps={FPS},setsar=1,eq=saturation=1.08"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", str(dur), "-i", src,
         "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out])

# (kind, args) in storyboard order. Videos first; photos fill the gaps.
plan = [
    ("v", ("v151730.mp4", 0.0, 2.8)),                      # 0-2.8    hook
    ("v", ("v141532.mp4", 1.1, 2.5)),                      # 2.8-5.3  family
    ("n", ("v185638.mp4", 0.0, 2.0, 2.5, 0.70, 0.45)),     # 5.3-7.8  night swim
    ("f", ("banana", 1.7)),                                # 7.8-10.8 banana boat
    ("p", ("jetski", 1.3, 0.36, 0.46)),
    ("p", ("hammock1", 1.5, 0.32, 0.40)),                  # 10.8-13.6 hammock
    ("p", ("hammock2", 1.3, 0.42, 0.35)),
    ("p", ("swing", 0.9, 0.45, 0.49)),                     # 13.6-17.2 photos
    ("p", ("cabana", 0.9, 0.31, 0.36)),
    ("p", ("aodaibeach", 0.9, 0.80, 0.80, 0.4, 0.6)),
    ("p", ("redbeach", 0.9, 0.85, 0.85, 0.4, 0.6)),
    ("p", ("dolphin", 1.2, 0.52, 0.60)),                   # 17.2-19.6 never left
    ("p", ("mompalm", 1.2, 0.78, 0.84, 0.5, 0.5)),
    ("p", ("142813", 1.8, 0.58, 0.68)),                    # 19.6-21.4 day flew by
    ("p", ("152543", 4.0, 0.5, 0.5, 0.0, 0.6, 1.18)),      # 21.4-25.4 end card
]



parts = []
for i, (k, a) in enumerate(plan):
    out = f"{W}/seg{i:02d}.mp4"
    if k == "v":
        video(*a, out)
    elif k == "n":
        night(*a, out=out)
    elif k == "f":
        fitphoto(*a, out=out)
    else:
        name, dur, *rest = a
        photo(name, dur, *rest, out=out)
    parts.append(out)

with open(f"{W}/list.txt", "w") as f:
    for p in parts:
        f.write(f"file '{p}'\n")
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt",
     "-c", "copy", f"{W}/cut.mp4"])
print("cut ok")

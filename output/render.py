#!/usr/bin/env python3
"""Beat-synced magic-transition edit. Usage: render.py SRC_DIR REF_VIDEO OUT_DIR"""
import subprocess, sys, os

SRC, REF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FPS = 30

# (file, src_start, src_end, out_start, out_end, is_reveal)
# out times sit on beats of the reference track (~143 BPM, beat ~0.418s)
SEG = [
    ("IMG_6445", 2.50, 3.87,   0.000, 1.370, False),  # 손 제스처
    ("IMG_6445", 19.05, 19.886, 1.370, 2.206, True),  # 핑크 앰플 손 위에 삐릭
    ("IMG_6446", 0.30, 1.136,  2.206, 3.042, False),  # 앰플 위로 손 돌리기
    ("IMG_6448", 1.00, 2.254,  3.042, 4.296, True),   # 앰플 손등에 떨어짐
    ("IMG_6426", 2.00, 3.254,  4.296, 5.550, False),  # 손 당기기
    ("IMG_6426", 6.25, 7.504,  5.550, 6.803, True),   # 크림 삐릭 생성
    ("IMG_6427", 3.22, 4.451,  6.803, 8.034, False),  # 크림 돌리기
    ("IMG_6436", 5.75, 6.586,  8.034, 8.870, True),   # 크림 발려진 손
    ("IMG_6437", 0.70, 1.536,  8.870, 9.706, False),  # 손으로 쓸기
    ("IMG_6438", 17.90, 19.456, 9.706, 11.262, True), # 촉촉해진 손
    ("IMG_6454", 0.90, 1.748, 11.262, 12.110, True),  # 아웃트로: 두 제품
]

args, filters, labels = ["ffmpeg", "-v", "error", "-y"], [], []
for i, (f, s0, s1, o0, o1, rev) in enumerate(SEG):
    args += ["-ss", f"{s0:.3f}", "-t", f"{s1 - s0 + 0.2:.3f}", "-i", os.path.join(SRC, f + ".MOV")]
    speed = (s1 - s0) / (o1 - o0)
    nfr = round(o1 * FPS) - round(o0 * FPS)
    ch = (f"[{i}:v]setpts=(PTS-STARTPTS)/{speed:.5f},fps={FPS},"
          f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p")
    ch += f",trim=end_frame={nfr},setpts=PTS-STARTPTS[v{i}]"
    filters.append(ch)
    labels.append(f"[v{i}]")
filters.append("".join(labels) + f"concat=n={len(SEG)}:v=1:a=0[vout]")
n = len(SEG)
filters.append(f"[{n}:a]atrim=0:12.11,afade=t=out:st=11.8:d=0.3[aout]")
args += ["-i", REF, "-filter_complex", ";".join(filters)]

enc = ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
       "-r", str(FPS), "-movflags", "+faststart"]
# base edit (cuts only); shake.py adds the impact shake on reveal frames
subprocess.run(args + ["-map", "[vout]", "-map", "[aout]"] + enc +
               ["-c:a", "aac", "-b:a", "192k", os.path.join(OUT, "_base.mp4")], check=True)
hits = ",".join(str(round(o0 * FPS)) for (_, _, _, o0, _, rev) in SEG if rev)
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, "-I", os.path.join(here, "shake.py"), os.path.join(OUT, "_base.mp4"),
                os.path.join(OUT, "magic_transition_no_audio.mp4"), hits], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "magic_transition_no_audio.mp4"),
                "-i", os.path.join(OUT, "_base.mp4"), "-map", "0:v", "-map", "1:a", "-c", "copy",
                "-movflags", "+faststart", os.path.join(OUT, "magic_transition_with_music.mp4")], check=True)
os.remove(os.path.join(OUT, "_base.mp4"))
print("done", hits)

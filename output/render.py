#!/usr/bin/env python3
"""Beat-synced magic-transition edit. Usage: render.py SRC_DIR AUDIO_FILE AUDIO_START_SEC OUT_DIR"""
import subprocess, sys, os

SRC, AUD, AUD_START, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
FPS = 30

# "삐릭" hits land on the song's 4-beat accents, exactly as in the reference:
# every 1.672s (4 beats at 143.5 BPM), first hit 0.805s into the video, matching
# where the Delirious track sits in the user's Edits project.
BAR = 1.672
# measured on the track itself: the song runs a hair faster than a fixed grid, so the
# last accents are placed on their actual onsets (7.466 / 9.126) and the video ends on the 10.798 accent
H = [0.805, 2.485, 4.156, 5.828, 7.466, 9.276]   # last = end, just after the 9.126 accent rings
HOLD = 0.627                                    # reveal held 1.5 beats, then next gesture

# (file, src_start, out_start, out_end, is_reveal); src_end derived (real-time) unless given
SEG = [
    ("IMG_6445", 2.60,  0.0,         H[0],        False),  # 손 제스처
    ("IMG_6445", 19.05, H[0],        H[0] + HOLD, True),   # 핑크 앰플 손 위에 삐릭
    ("IMG_6446", 0.25,  H[0] + HOLD, H[1],        False),  # 앰플 위로 손 돌리기
    ("IMG_6448", 1.70,  H[1],        H[1] + HOLD, True),   # 방울이 손등에 똑 닿는 순간 = 박자
    ("IMG_6426", 1.55,  H[1] + HOLD, H[2],        False, 1.5),  # 손 당기기 (1.5배속, 합장부터)
    ("IMG_6426", 6.25,  H[2],        H[2] + HOLD, True),   # 크림 삐릭 생성
    ("IMG_6427", 3.30,  H[2] + HOLD, H[3],        False),  # 크림 돌리기
    ("IMG_6436", 5.75,  H[3],        H[3] + HOLD, True),   # 크림 발려진 손
    ("IMG_6437", 0.45,  H[3] + HOLD, H[4],        False),  # 손으로 쓸기
    ("IMG_6438", 17.90, H[4],        H[5],        True),   # 촉촉해진 손 (마지막 컷)
]
# optional 6th field = playback speed (default 1.0)
SEG = [(e[0], e[1], e[1] + (e[3] - e[2]) * (e[5] if len(e) > 5 else 1.0), e[2], e[3], e[4]) for e in SEG]
TOTAL = H[5]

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
filters.append(f"[{n}:a]atrim={AUD_START}:{AUD_START + TOTAL:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={TOTAL - 0.12:.3f}:d=0.12[aout]")
args += ["-i", AUD, "-filter_complex", ";".join(filters)]

enc = ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
       "-r", str(FPS), "-movflags", "+faststart"]
# base edit (cuts only); shake.py adds the impact shake on reveal frames
subprocess.run(args + ["-map", "[vout]", "-map", "[aout]"] + enc +
               ["-c:a", "aac", "-b:a", "192k", os.path.join(OUT, "_base.mp4")], check=True)
SHAKE = {"IMG_6448": 0.6}   # lighter shake so the falling drop stays visible
hits = ",".join(f"{round(o0 * FPS)}:{SHAKE.get(f, 1.0)}" for (f, _, _, o0, _, rev) in SEG if rev)
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, "-I", os.path.join(here, "shake.py"), os.path.join(OUT, "_base.mp4"),
                os.path.join(OUT, "magic_transition_no_audio.mp4"), hits], check=True)
# sparkle / glossy sheen on the moisturized-hand shot
mi = next(i for i, sg in enumerate(SEG) if sg[0] == "IMG_6438")
sf0, sf1 = round(SEG[mi][3] * FPS), round(SEG[mi][4] * FPS)
os.replace(os.path.join(OUT, "magic_transition_no_audio.mp4"), os.path.join(OUT, "_shaken.mp4"))
subprocess.run([sys.executable, "-I", os.path.join(here, "sparkle.py"), os.path.join(OUT, "_shaken.mp4"),
                os.path.join(OUT, "magic_transition_no_audio.mp4"), str(sf0), str(sf1)], check=True)
os.remove(os.path.join(OUT, "_shaken.mp4"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "magic_transition_no_audio.mp4"),
                "-i", os.path.join(OUT, "_base.mp4"), "-map", "0:v", "-map", "1:a", "-c", "copy",
                "-movflags", "+faststart", os.path.join(OUT, "magic_transition_with_music.mp4")], check=True)
os.remove(os.path.join(OUT, "_base.mp4"))
os.remove(os.path.join(OUT, "magic_transition_no_audio.mp4"))   # deliver the music version only
print("done", hits)

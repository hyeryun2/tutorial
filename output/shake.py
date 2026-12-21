#!/usr/bin/env python3
"""Add a '쿵' impact shake at reveal frames.
Usage: shake.py IN.mp4 OUT_VIDEO_ONLY.mp4 hit_frame1,hit_frame2,..."""
import sys, math, subprocess
import cv2, numpy as np

src, dst, hits = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
# each hit is "frame" or "frame:strength"
STR = [float(h.split(":")[1]) if ":" in h else 1.0 for h in hits]
hits = [int(h.split(":")[0]) for h in hits]
cap = cv2.VideoCapture(src)
W, H = int(cap.get(3)), int(cap.get(4))
fps = cap.get(5)
LEN = 13          # frames the shake lasts (~0.43s)

def params(k, sign, g=1.0):
    """camera state k frames after the hit (k may be fractional)."""
    if k < 0 or k > LEN:
        return 1.0, 0.0, 0.0, 0.0
    d = math.exp(-k / 3.2)
    d *= g
    zoom = 1.0 + 0.22 * d
    rot = sign * 9.0 * d * math.cos(k * 1.15)          # degrees
    dx = sign * 55 * d * math.sin(k * 1.7 + 0.6)
    dy = 85 * d * math.cos(k * 2.1)
    return zoom, rot, dx, dy

def warp(img, p):
    zoom, rot, dx, dy = p
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, zoom)
    M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                       "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                       "-crf", "17", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
n = 0
while True:
    ok, fr = cap.read()
    if not ok:
        break
    active = [(n - h, (1 if i % 2 == 0 else -1), STR[i]) for i, h in enumerate(hits) if 0 <= n - h <= LEN]
    if active:
        k, sign, g = active[-1]
        # motion blur: average several sub-frame camera positions between k-1 and k
        sub = 7 if k < 6 else 3
        acc = np.zeros_like(fr, dtype=np.float32)
        for s in range(sub):
            kk = k - 1 + (s + 1) / sub if k > 0 else 0
            acc += warp(fr, params(kk, sign, g)).astype(np.float32)
        fr = (acc / sub).astype(np.uint8)
    ff.stdin.write(fr.tobytes())
    n += 1
ff.stdin.close(); ff.wait()
print("frames", n)

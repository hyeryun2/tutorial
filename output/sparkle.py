#!/usr/bin/env python3
"""Glossy-skin sparkle on the moisturized-hand shot.
Usage: sparkle.py IN.mp4 OUT.mp4 START_FRAME END_FRAME
Adds (only on the hand): soft glow, one diagonal light sheen sweep, and
staggered 4-point star glints that sit on skin highlights and follow the hand."""
import sys, math, subprocess
import cv2, numpy as np

src, dst, F0, F1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
cap = cv2.VideoCapture(src)
W, H = int(cap.get(3)), int(cap.get(4)); fps = cap.get(5)

# hand-back polygon in the 1080x1920 frame (fist + back of hand + wrist), follows the hand via optical flow
POLY = np.array([(0, 800), (240, 770), (400, 820), (520, 940), (660, 1120), (840, 1260), (940, 1320),
                 (880, 1560), (760, 1600), (500, 1440), (200, 1380), (0, 1320)], np.float32)
EFFECT_DELAY = 6            # let the impact shake settle first

def star_sprite(size=301):
    c = size // 2
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) - c
    r = np.sqrt(x * x + y * y) + 1e-6
    core = np.exp(-(r / 7.0) ** 2) + 0.35 * np.exp(-(r / 22.0) ** 2)
    ray_h = np.exp(-(y / 1.6) ** 2) * np.exp(-np.abs(x) / 50.0)
    ray_v = np.exp(-(x / 1.6) ** 2) * np.exp(-np.abs(y) / 50.0)
    xd, yd = (x + y) / math.sqrt(2), (x - y) / math.sqrt(2)
    ray_d = 0.35 * (np.exp(-(yd / 1.3) ** 2) * np.exp(-np.abs(xd) / 16.0) +
                    np.exp(-(xd / 1.3) ** 2) * np.exp(-np.abs(yd) / 16.0))
    s = np.clip(core + ray_h + ray_v + ray_d, 0, 1)
    tint = np.array([0.93, 0.97, 1.0], np.float32)       # BGR: a touch warm
    return s[..., None] * tint

STAR = star_sprite()

def screen(base, over):
    return 1.0 - (1.0 - base) * (1.0 - np.clip(over, 0, 1))

frames = []
while True:
    ok, fr = cap.read()
    if not ok: break
    frames.append(fr)

# --- track the hand with sparse optical flow ---
def mask_from(poly):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [poly.astype(np.int32)], 255)
    return m

polys, offsets = {}, {}
g0 = cv2.cvtColor(frames[F0 + EFFECT_DELAY], cv2.COLOR_BGR2GRAY)
pts = cv2.goodFeaturesToTrack(g0, 200, 0.01, 12, mask=mask_from(POLY))
acc = np.zeros(2, np.float32); prev = g0; p = pts
for n in range(F0 + EFFECT_DELAY, F1):
    g = cv2.cvtColor(frames[n], cv2.COLOR_BGR2GRAY)
    if n > F0 + EFFECT_DELAY and p is not None and len(p):
        q, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p, None, winSize=(31, 31), maxLevel=3)
        good = st.ravel() == 1
        if good.sum() > 10:
            acc += np.median((q[good] - p[good]).reshape(-1, 2), axis=0)
            p = q[good].reshape(-1, 1, 2)
    offsets[n] = acc.copy(); prev = g

# skin-highlight anchors for glints (picked once, then moved with the hand)
f = frames[F0 + EFFECT_DELAY].astype(np.float32)
lum = cv2.GaussianBlur(cv2.cvtColor(frames[F0 + EFFECT_DELAY], cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 9)
hm = cv2.erode(mask_from(POLY), np.ones((61, 61), np.uint8))
cand = []
work = np.where(hm > 0, lum, 0)
for _ in range(7):
    _, mx, _, loc = cv2.minMaxLoc(work)
    if mx <= 0: break
    cand.append(loc)
    cv2.circle(work, loc, 150, 0, -1)
rng = np.random.default_rng(7)
N = F1 - (F0 + EFFECT_DELAY)
glints = []
for i, (x, y) in enumerate(cand):
    start = F0 + EFFECT_DELAY + 2 + int(i * (N - 16) / max(1, len(cand)))   # staggered across the shot
    glints.append(dict(x=x, y=y, t0=start, dur=int(rng.integers(12, 17)),
                       size=float(rng.uniform(0.7, 1.15)), rot=float(rng.uniform(-12, 12))))
# one hero glint on the brightest highlight, a little later and bigger
if cand:
    glints.append(dict(x=cand[0][0], y=cand[0][1], t0=F0 + EFFECT_DELAY + N // 2, dur=18, size=1.45, rot=0.0))

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                       "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                       "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
for n, fr in enumerate(frames):
    if F0 + EFFECT_DELAY <= n < F1:
        off = offsets[n]
        poly = POLY + off
        m = cv2.GaussianBlur(mask_from(poly).astype(np.float32) / 255, (0, 0), 25)[..., None]
        img = fr.astype(np.float32) / 255
        k = n - (F0 + EFFECT_DELAY)
        fade = min(1.0, k / 6.0) * min(1.0, (F1 - n) / 4.0)
        # 1) soft glow on skin highlights (dewy look)
        l = img.mean(axis=2, keepdims=True)
        hi = np.clip((l - 0.62) / 0.3, 0, 1) * img
        glow = cv2.GaussianBlur(hi, (0, 0), 18) * 0.38
        over = glow * m * fade
        # 2) one diagonal sheen sweeping across the hand
        u = k / 22.0                                   # sweep lasts ~0.73s
        if 0 <= u <= 1:
            y, x = np.mgrid[0:H, 0:W].astype(np.float32)
            pos = (x * 0.85 + y * 0.5)
            cpos = -200 + u * 1900
            band = np.exp(-((pos - cpos) / 110.0) ** 2) * math.sin(math.pi * u)
            over = over + (band[..., None] * 0.32 * np.clip(l * 1.4, 0, 1)) * m * np.array([0.95, 0.98, 1.0], np.float32)
        img = screen(img, over)
        # 3) star glints
        for g in glints:
            t = (n - g["t0"]) / g["dur"]
            if 0 <= t <= 1:
                e = math.sin(math.pi * t) ** 1.6
                sc = g["size"] * (0.45 + 0.55 * e)
                spr = cv2.resize(STAR, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
                M = cv2.getRotationMatrix2D((spr.shape[1] / 2, spr.shape[0] / 2), g["rot"] + 25 * t, 1.0)
                spr = cv2.warpAffine(spr, M, (spr.shape[1], spr.shape[0])) * e
                cx, cy = int(g["x"] + off[0]), int(g["y"] + off[1])
                h2, w2 = spr.shape[0] // 2, spr.shape[1] // 2
                x0, y0, x1, y1 = cx - w2, cy - h2, cx - w2 + spr.shape[1], cy - h2 + spr.shape[0]
                sx0, sy0 = max(0, -x0), max(0, -y0)
                x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
                if x1c > x0c and y1c > y0c:
                    roi = img[y0c:y1c, x0c:x1c]
                    img[y0c:y1c, x0c:x1c] = screen(roi, spr[sy0:sy0 + (y1c - y0c), sx0:sx0 + (x1c - x0c)])
        fr = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
print("sparkle", F0, F1, "glints", len(glints), "anchors", cand)

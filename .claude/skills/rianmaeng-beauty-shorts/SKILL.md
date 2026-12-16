---
name: rianmaeng-beauty-shorts
description: Edit rianmaeng-style beauty / K-beauty unboxing & haul Shorts (YouTube Shorts, Reels, Xiaohongshu) from raw clips in Google Drive "Rianmaeng_shorts" — price-shock hook, pink square price boxes with brand + product name, safe-zone subtitles, English and Simplified-Chinese caption versions, plus the purple cover thumbnail. Use when the user asks to edit/make a beauty, unboxing, haul or product Short for rianmaeng, or wants "the same colours/style as the MISSHA video".
---

# rianmaeng beauty Shorts

House style first established on the MISSHA unboxing (Nov 2026) and refined by the
user's feedback. Reuse it for every beauty/haul/unboxing Short unless the user says otherwise.

## 1. Inputs and asking

Raw footage lives in Google Drive `Rianmaeng_shorts/<project folder>` (videos + photos + price
screenshots). The user also gives a script (English, one line per product).

Ask (with AskUserQuestion) only what you can't see:
- prices per product + total (order screenshots often show only some items); what is a freebie
- hook style (default: **price-shock**), caption language(s) (default English; Chinese for Xiaohongshu)
- whether they recorded voice-over (default: none → keep original ASMR handling sound)

Never put order/receipt/shipping-label photos in the video (personal info + user said no).

## 2. Getting the footage

The Drive connector downloads only ≤10 MB and uploads only ≤10 MB. For bigger videos:
1. The user sets the folder/files to "anyone with the link".
2. The environment must allow `drive.google.com` and `drive.usercontent.google.com`
   (a personal environment "Drive video editing" was created for this — reuse it).
3. `curl -L -o vN_<name>.mp4 "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`
   — download in parallel, name them `v1_…`, `v2_…` so configs can refer to `v1`, `v2`.
4. Remind the user to turn link sharing off afterwards. Finished MP4s (>10 MB) are sent in
   chat with SendUserFile; small images (thumbnails) can go back to the Drive folder.

Phone clips are 4K60 with rotation metadata — ffmpeg auto-rotates; always seek with `-ss` before `-i`.

## 3. Picking cuts

Make contact sheets, coarse then dense around product moments:
```bash
ffmpeg -v error -y -i v3.mp4 -vf "fps=1/3,scale=180:-2,tile=10x3" -frames:v 1 sheet.jpg        # overview
ffmpeg -v error -y -ss 42 -t 38 -i v3.mp4 -vf "fps=2,scale=160:-2,tile=19x4" -frames:v 1 d.jpg  # 0.5s steps
```
Prefer for each product a close, hand-held shot where the product fills the frame.
Feedback rules:
- **Hook opens on the most eye-catching product** (holographic/rose-gold balm, red cushion) —
  never on a plain item like remover. 0.35–0.5 s flashes, then a 1.6 s full-haul shot.
- **Ending must be full-frame**: use the hand-held, slightly moving close-ups of the flat-lay,
  not a static wide shot with empty space.
- Body follows the script order, ~3.5–4.5 s per line; total ~35–40 s.

## 4. Look & layout (1080×1920, 30 fps)

| Element | Spec |
|---|---|
| Hook title | Inter Black 104, white, black stroke 10, centred y=300 — e.g. "MY MISSHA HAUL" (brand name in it) |
| Hook price | Inter Black 150, white in **square** pink box `#FF4F8B` (255,79,139), y=470 — "₩57,600?!" |
| Hook sub | Inter ExtraBold 62, stroke 7, y=640 — "(that's about $40)" (approximate, say so) |
| Price box | **square** (no rounded corners) pink `#FF4F8B`, top y=230, h=250, centred x=495: line 1 letter-spaced brand `M I S S H A` (Black 40) + short white rule, line 2 product name (ExtraBold 46), line 3 price (Black 84). Freebie with a purchase: "₩5,600 + 1 FREE"; gift item: "FREE GIFT". **English version: add `"usd": "≈ $17"` (small line under the won price; round so the parts add up to the hook total)**. Korean/Chinese name boxes can add `"name_en"`. |
| Subtitles | Inter ExtraBold 56 (zh: Noto Sans CJK SC Bold 64), white, black stroke 8, centred x=495, block centred y=1220, max width 780 px, line step 80. Break lines by hand — no single orphan word on the last line |
| Safe zone | keep all text inside x 90–900 and y < ~1480: the right ~160 px (like/comment buttons) and the bottom ~440 px (account/caption) are covered on Reels/Shorts/XHS |
| Audio | original sound, `highpass=60, loudnorm I=-18` — no music baked in (user picks in-app) |
| Brand | brand name must appear: hook title + every price box + script mentions |

## 5. Rendering

`scripts/render_short.py` takes a JSON config (see `examples/missha_unboxing.json`): clip list
`[prefix, start, dur]`, and per-language hook + `[subtitle, {name, price}|null]` per body clip.
```bash
python3 -I scripts/render_short.py my.json --lang en
python3 -I scripts/render_short.py my.json --lang zh --skip-cut   # reuse cut clips
```
Overlay timing comes from the real cut durations, so subtitles stay in sync with cuts.
Verify by sampling frames (`select='eq(n\,150)+…',tile=…`) and, once, draw red boxes over the
UI zones (`drawbox=x=920:y=850:w=160:h=800`, `drawbox=x=0:y=1480:w=1080:h=440`) to check nothing overlaps.

### Korean + English (한영) version
`--lang koen`: each subtitle is `"한국어 줄\n한국어 줄||English sentence"` — Korean in Noto Sans CJK KR
Bold 58 (face index 1), English below in Inter ExtraBold 40 (auto-wrapped to 780 px). Price boxes
use Korean product names ("퍼펙트 립앤아이 리무버", "₩13,500 / 2개", "+ 1개 증정", "증정품");
hook = "이거 다 합쳐서" / "₩57,600?!" / "MY MISSHA HAUL (about $40)".

### Chinese / Xiaohongshu version
- Simplified Chinese, natural XHS tone; brand as 谜尚 in the hook, MISSHA elsewhere.
- Prices stay ₩ with approx ¥ in the hook ("约¥290"); product names translated by meaning
  (tell the user they may differ from official CN names).
- Font: `apt-get install -y fonts-noto-cjk` (slow, run in background; face index 2 = SC).
  Fallback `wqy-zenhei.ttc` (single weight → fake bold stroke 2) is automatic.
- Offer an XHS caption + hashtags (#谜尚 #韩国美妆 #开箱 …).

## 6. Cover thumbnail (purple template)

Matches the user's K-DRAMA cover: photo with a *very light* purple wash, darker purple
gradient only on the bottom 45%, lavender circle bottom-left, letter-spaced category label
top-left with a short rule, big white italic serif title bottom-left in 3 short lines.
```bash
npm pack @fontsource/playfair-display@5.0.0 && mkdir -p /tmp/fonts && tar xzf fontsource-playfair-display-5.0.0.tgz -C /tmp/fonts
python3 -I scripts/thumbnail.py box_overhead.jpg cover.jpg --label "K-BEAUTY" --title "All this|MISSHA for|just \$40"
```
- Wash stays ~8 % — the first try at 30 % "looked like a filter".
- Playfair has no ₩ glyph → use $ or words in the title.
- Best background: top-down shot into the open box (products fill the frame); make a flat-lay
  alternative too and let the user choose. Upload both to the Drive project folder.

## 7. Report back

Send the MP4 with SendUserFile, list scene-by-scene what's on screen, state uncertain bits with
a confidence % (user preference), and note the >10 MB Drive limit.

## Travel_rian-style cover (alternative to the purple cover)

Natural photo, **no colour wash**; small red bar + letter-spaced label, big cream left-aligned bold title
(last line ~1.18x, e.g. the price), one light subtitle line. Text sits on plain background (wall/sky) —
if products are under the text area, `--drop N` pushes the photo down and mirror-extends the top.

```
# chosen for MISSHA: overhead open-box photo, text block bottom-left on plain cardboard
python3 -I scripts/thumbnail_travel.py box_overhead.jpg cover_koen.jpg --top 1130 --shade 130 --label "RIAN MAENG" \
  --lang koen --title "20년째 쓰는|K-뷰티 브랜드" --sub "My MISSHA haul · About \$40"
# --lang en : --title "20 years,|same K-beauty brand|₩57,600 (\$40)" --sub "Everything I got from MISSHA"  (EN: show won + dollar together)
# --lang zh : --title "用了20年的|韩妆品牌|约¥290" --sub "这一堆谜尚只要₩57,600"
```
Beauty label: `RIAN MAENG` (user's choice; travel videos use `TRAVEL_RIAN`). Keep text out of the bottom ~360px.
Alt layout: plain wall above products -> `--top 200 --drop 340 --shade 90`.

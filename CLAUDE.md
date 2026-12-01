# Notes for Claude

## Short-form video editing preferences (Rianmaeng shorts)

Source footage lives in Google Drive under `Rianmaeng_shorts/<topic>` (e.g. `GRWM`).

### Captions — style rules
- **Caption boxes must be square/sharp-cornered rectangles. Never use rounded corners or pill shapes.** This applies to every box: title, main captions, product tags, speed tags, accent marks.
- Font: Pretendard (ExtraBold for captions, Black for the big title, Bold for tags). Available from the npm registry (`pretendard` package) if the CDN is blocked.
- Main caption: cream box (#FFFCF8, slightly translucent), warm brown text (#4A342E), soft drop shadow, placed around 69% of frame height (clear of the Shorts UI).
- Product tag: pink box (#F4B6C4) with dark rose text (#963856), prefixed with "★", placed under the main caption.
- Speed tag (e.g. `x2`, `x2.5`): butter-yellow box (#FFE278) next to the product tag.
- Title card: cream box with the title line, then a large pink word (e.g. "GRWM") with a white outline and a small ♡.
- Avoid emoji in burned-in text (the font has no emoji glyphs); ♡ and ★ render fine.

- **Burned-in captions are in English** (product names in their official English spelling). Auto-shrink long captions so they never run past the frame edge.

### Content preferences
- Name the products used on screen (brand + product name). If a label is not readable, ask instead of guessing.
- Show skincare patting moments; don't cut them out. Cut skincare with rhythm, ~1–1.4s per shot: show product → apply → "pat pat" → next product → apply → "pat pat". No long gaps between steps.
- Only one wave/goodbye shot at the end.
- Tone: casual, "꾸안꾸" (effortless-but-styled) feel. Later steps can be sped up to show rushing, with a speed tag.

### Output defaults
- 9:16, 1080x1920, 30fps, H.264, around 30–60 seconds.
- No audio unless asked (music gets added in the app).
- Keep the front-camera mirroring as shot (do not flip horizontally).

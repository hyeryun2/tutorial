import json, subprocess, sys
base, cards, out = sys.argv[1], sys.argv[2], sys.argv[3]
ev = json.load(open(f"{cards}/events.json"))
DUR = 30.3
args = ["ffmpeg", "-v", "error", "-y", "-i", base]
for e in ev:
    args += ["-loop", "1", "-t", str(DUR), "-i", f"{cards}/{e['name']}.png"]
fc = []; cur = "[0:v]"
for i, e in enumerate(ev, 1):
    st, en = e["st"], min(e["en"], DUR)
    if "frost" in e:
        x, y, w, h = e["frost"]
        fc.append(f"{cur}split[a{i}][b{i}]")
        fc.append(f"[b{i}]crop={w}:{h}:{x}:{y},boxblur=36:3,eq=brightness=0.04:saturation=0.7[fz{i}]")
        fc.append(f"[a{i}][fz{i}]overlay={x}:{y}:enable='between(t,{st},{en})'[f{i}]")
        cur = f"[f{i}]"
    fi = 0.25; fo = 0.18
    fade = f"fade=in:st={st}:d={fi}:alpha=1"
    if en < DUR - 0.05:
        fade += f",fade=out:st={en - fo}:d={fo}:alpha=1"
    fc.append(f"[{i}:v]format=rgba,{fade}[c{i}]")
    yexp = "0" if e.get("noslide") else f"'if(lt(t-{st},{fi}),28*pow(1-(t-{st})/{fi},2),0)'"
    fc.append(f"{cur}[c{i}]overlay=0:{yexp}:enable='between(t,{st},{en})'[o{i}]")
    cur = f"[o{i}]"
args += ["-filter_complex", ";".join(fc), "-map", cur, "-map", "0:a", "-t", str(DUR),
         "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
subprocess.run(args, check=True)

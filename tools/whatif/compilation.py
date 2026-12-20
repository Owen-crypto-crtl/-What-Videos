# Weekly long-form compilation: our own In This Town Shorts placed in a 16:9 frame
# (blurred background, chapter title on the left, channel panel on the right), then joined.
# usage: python3 compilation.py <list.json> <workdir> <out.mp4>
#   list.json: [{"file": "...mp4", "title": "Everyone Has A Battery %", "music": false}, ...]
import json, os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
VW = 405                       # width of the vertical video in the frame
X0 = (W - VW) // 2             # left edge of the video
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL = (255, 214, 10, 255)
HERE = os.path.dirname(os.path.abspath(__file__))

def font(s): return ImageFont.truetype(FB, s)

def text_c(d, cx, y, s, f, fill=(255, 255, 255, 255), stroke=4):
    w = d.textlength(s, font=f)
    d.text((cx - w / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))

def pill(d, cx, y, s, f, bg=YEL, fg=(0, 0, 0, 255), pad=(18, 10)):
    w = d.textlength(s, font=f); a, b = f.getbbox(s)[1], f.getbbox(s)[3]
    d.rounded_rectangle((cx - w / 2 - pad[0], y - pad[1], cx + w / 2 + pad[0], y + (b - a) + pad[1] + 4), 14, fill=bg)
    d.text((cx - w / 2, y - a + 2), s, font=f, fill=fg)

def right_panel(d):
    cx = X0 + VW + (W - X0 - VW) / 2
    text_c(d, cx, 210, "WHAT?!", font(76), fill=YEL, stroke=5)
    text_c(d, cx, 305, "IN THIS TOWN", font(30))
    for i, ln in enumerate(["Comment your", "favourite town", "number below"]):
        text_c(d, cx, 400 + i * 40, ln, font(28), stroke=3)
    pill(d, cx, 545, "NEW TOWN EVERY DAY", font(22))

def overlay(i, n, title, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = X0 / 2
    lines = textwrap.wrap(title.upper(), 15)
    fs = 44 if len(lines) <= 3 else 36
    while fs > 26 and max(d.textlength(ln, font=font(fs)) for ln in lines) > 380: fs -= 2
    top = H / 2 - (len(lines) * (fs + 10)) / 2 + 20
    pill(d, cx, top - 70, f"TOWN {i} / {n}", font(26))
    for k, ln in enumerate(lines):
        text_c(d, cx, top + k * (fs + 10), ln, font(fs))
    right_panel(d)
    im.save(path)

def outro_card(path, n, bg_jpg):
    bg = Image.open(bg_jpg).convert("RGB").resize((W, H))
    im = Image.alpha_composite(bg.convert("RGBA"), Image.new("RGBA", (W, H), (0, 0, 0, 120))); d = ImageDraw.Draw(im)
    text_c(d, W / 2, 170, "WHICH TOWN WOULD", font(70))
    text_c(d, W / 2, 255, "YOU SURVIVE?", font(70), fill=YEL)
    text_c(d, W / 2, 370, f"Comment the number (1-{n}) below", font(36), stroke=3)
    pill(d, W / 2, 470, "SUBSCRIBE  ·  NEW TOWN EVERY DAY", font(32))
    im.convert("RGB").save(path)

ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-maxrate", "1500k", "-bufsize", "3000k",
       "-g", "60", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2"]

def run(cmd): subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main(lst, wd, out):
    items = json.load(open(lst)); n = len(items); os.makedirs(wd, exist_ok=True)
    segs, chapters, t = [], [], 0.0
    sys.path.insert(0, HERE)
    for i, it in enumerate(items, 1):
        src = it["file"]
        if it.get("music"):              # posted without a music bed (sound was added in the YouTube app)
            import music, soundfile as sf
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
            wav = f"{wd}/music_{i}.wav"; sf.write(wav, music.bouncy(dur + 1, 118), music.SR)
            mixed = f"{wd}/mixed_{i}.mp4"
            run(["ffmpeg", "-y", "-i", src, "-i", wav, "-filter_complex",
                 "[1:a]volume=0.22[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                 "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", mixed])
            src = mixed
        ov = f"{wd}/ov_{i:02d}.png"; overlay(i, n, it["title"], ov)
        seg = f"{wd}/seg_{i:02d}.mp4"
        if not os.path.exists(seg):
            fc = ("[0:v]fps=30,split[a][b];"
                  "[a]scale=320:-2,crop=320:180,boxblur=8:2,scale=1280:720,eq=brightness=-0.18:saturation=1.25[bg];"
                  f"[b]scale={VW}:720[fg];[bg][fg]overlay={X0}:0[v1];[v1][1:v]overlay=0:0:shortest=1[v]")
            run(["ffmpeg", "-y", "-i", src, "-loop", "1", "-i", ov, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                 "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", *ENC, seg])
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", seg]))
        chapters.append((t, it["title"])); t += d; segs.append(seg)
        print(f"{i}/{n} {it['title']} {d:.1f}s", flush=True)
    # outro: blurred frame of the last clip + call to action, with a short beat
    first = items[0]["file"]; still = f"{wd}/last.jpg"
    run(["ffmpeg", "-y", "-ss", "3", "-i", first, "-frames:v", "1", "-vf",
         "scale=320:-2,crop=320:180,boxblur=6:2,scale=1280:720", still])
    card = f"{wd}/outro.png"; outro_card(card, n, still)
    import music, soundfile as sf
    sf.write(f"{wd}/outro.wav", music.bouncy(6, 118), music.SR)
    seg = f"{wd}/seg_zz_outro.mp4"
    run(["ffmpeg", "-y", "-loop", "1", "-i", card, "-i", f"{wd}/outro.wav", "-t", "6",
         "-af", "volume=0.6,afade=t=out:st=4.5:d=1.5", "-vf", "fade=t=in:d=0.4", *ENC, seg])
    chapters.append((t, "Which town would you survive?")); segs.append(seg)
    with open(f"{wd}/concat.txt", "w") as f:
        for s in segs: f.write(f"file '{os.path.abspath(s)}'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{wd}/concat.txt", "-c", "copy", "-movflags", "+faststart", out])
    with open(f"{wd}/chapters.txt", "w") as f:
        for s, title in chapters: f.write(f"{int(s // 60)}:{int(s % 60):02d} {title}\n")
    print(open(f"{wd}/chapters.txt").read())

if __name__ == "__main__":
    main(*sys.argv[1:4])

# Compositor: 2.5D motion, particles, one-word captions, HUD, brand, audio bed. Output 1080x1920 @30fps.
import json, math, random, subprocess, sys
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
TL = json.load(open("timeline.json"))
TOTAL = TL[-1]["end"] + 0.25
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
fCap = ImageFont.truetype(FONT, 118); fBan = ImageFont.truetype(FONT, 50); fTiny = ImageFont.truetype(FONT, 26)
Y = (255, 222, 0); WH = (255, 255, 255); K = (0, 0, 0); PINK = (255, 60, 150)
random.seed(4)

PARALLAX = {"m01", "m03", "m04", "m09", "m14"}
RAIN = {"m01", "m03", "m14", "m15"}
STEAM = {"m05", "m06", "m07"}
FLASHES = {"m10", "m11"}
SHAKE_WORDS = {"NAH!", "bussin!", "F#@K?", "YOUR", "million"}
# camera move per shot: (zoom_start, zoom_end, pan_x_start, pan_x_end, pan_y_start, pan_y_end)
MOVE = {
 "m01": (1.10, 1.22, 0.0, 0.0, 0.03, -0.02), "m02": (1.18, 1.06, -0.03, 0.03, 0, 0),
 "m03": (1.05, 1.25, 0, 0, -0.05, -0.12), "m04": (1.25, 1.08, 0, 0, 0.04, 0.0),
 "m05": (1.08, 1.2, 0.04, -0.02, 0, 0), "m06": (1.12, 1.3, -0.02, -0.04, -0.05, -0.08),
 "m07": (1.2, 1.08, 0.02, -0.02, 0, 0), "m08": (1.05, 1.32, 0, 0, -0.08, -0.12),
 "m09": (1.1, 1.18, 0.05, -0.05, 0, 0), "m10": (1.3, 1.05, 0, 0, 0, 0.03),
 "m11": (1.05, 1.18, 0, 0, 0.04, -0.03), "m12": (1.2, 1.05, 0, 0, -0.04, 0.0),
 "m13": (1.06, 1.22, -0.03, 0.0, 0, -0.05), "m14": (1.15, 1.08, 0.04, -0.03, 0, 0),
 "m15": (1.08, 1.2, 0.03, -0.03, 0, -0.04), "m16": (1.0, 1.28, 0, 0, -0.04, -0.1),
}

def load(k):
    im = cv2.imread(f"sel/{k}.jpg")
    s = max(W / im.shape[1], H / im.shape[0]) * 1.02
    base = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    d = {"img": base}
    if k in PARALLAX:
        bg = cv2.resize(cv2.imread(f"layers/{k}_bg.jpg"), (base.shape[1], base.shape[0]), interpolation=cv2.INTER_CUBIC)
        fg = cv2.resize(cv2.imread(f"layers/{k}_fg.png", cv2.IMREAD_UNCHANGED), (base.shape[1], base.shape[0]), interpolation=cv2.INTER_CUBIC)
        d["bg"] = bg; d["fg"] = fg[..., :3]; d["a"] = fg[..., 3:4].astype(np.float32) / 255
    return d

CACHE = {}
def get(k):
    if k not in CACHE: CACHE[k] = load(k)
    return CACHE[k]

def warp(src, z, px, py, rot=0.0):
    h, w = src.shape[:2]
    cx, cy = w / 2 + px * w, h / 2 + py * h
    M = cv2.getRotationMatrix2D((cx, cy), rot, z)
    M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def ease(t): return t * t * (3 - 2 * t)

# particles
rain = [(random.uniform(0, W), random.uniform(0, H), random.uniform(28, 55), random.uniform(1.5, 3)) for _ in range(260)]
steam = [(random.uniform(250, 830), random.uniform(0, 1), random.uniform(40, 110)) for _ in range(28)]

def rain_layer(fr, t):
    ov = fr.copy()
    for x, y, sp, wd in rain:
        yy = (y + t * sp * 30) % H; xx = (x - t * sp * 6) % W
        cv2.line(ov, (int(xx), int(yy)), (int(xx - sp * 0.25), int(yy + sp)), (230, 225, 220), int(wd), cv2.LINE_AA)
    return cv2.addWeighted(ov, 0.35, fr, 0.65, 0)

def steam_layer(fr, t):
    ov = np.zeros_like(fr, np.float32)
    for x, ph, r in steam:
        p = (ph + t * 0.18) % 1
        yy = int(1350 - p * 900); xx = int(x + math.sin(t * 1.3 + ph * 9) * 40)
        cv2.circle(ov, (xx, yy), int(r * (0.6 + p)), (255, 255, 255), -1, cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 35)
    a = 0.22
    return np.clip(fr * (1 - a * ov / 255) + ov * a, 0, 255).astype(np.uint8)

def flashes_layer(fr, t):
    out = fr.astype(np.float32)
    rnd = random.Random(int(t * 12))
    for _ in range(3):
        if rnd.random() < 0.5:
            x, y = rnd.randint(60, W - 60), rnd.randint(500, 1500)
            g = np.zeros((H, W), np.float32); cv2.circle(g, (x, y), 70, 1.0, -1)
            g = cv2.GaussianBlur(g, (0, 0), 40)[..., None]
            out = out + g * 140
    return np.clip(out, 0, 255).astype(np.uint8)

logo = Image.open("/home/claude/brand2/What_corner_logo_for_videos.png").convert("RGBA").resize((96, 96))

def all_words():
    for sh in TL:
        for sg in sh["segs"]:
            for w, a, b in sg["words"]:
                yield w, a, b, sg["spk"]
WORDS = list(all_words())

def overlay(frame, t, shot_i):
    im = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # one big word at a time
    for w, a, b, spk in WORDS:
        if a <= t < b + 0.04:
            age = t - a; sc = 1.0 + 0.35 * max(0, 1 - age / 0.12)
            txt = w.strip(",.") if w.strip(",.?") in ("NAH!", "YOUR", "F#@K", "Mike", "Mike's", "NAH") else w.strip(",.").lower()
            col = Y if (spk != "n" or w.isupper() or any(c.isdigit() for c in w)) else WH
            if w in ("F#@K?",): col = (255, 70, 70)
            f = ImageFont.truetype(FONT, int(118 * sc))
            tw = d.textlength(txt, font=f)
            if tw > 960: f = ImageFont.truetype(FONT, int(118 * sc * 960 / tw))
            d.text((W / 2, 1230), txt, font=f, fill=col, anchor="mm", stroke_width=12, stroke_fill=K)
            break
    # hidden-?! banner, first 3 s
    if t < 3.0:
        a = 255 if t < 2.6 else int(255 * (3.0 - t) / 0.4)
        d.rounded_rectangle((250, 300, 830, 380), 22, fill=PINK + (a,))
        d.text((W / 2, 340), "SPOT THE HIDDEN ?!", font=fBan, fill=WH + (a,), anchor="mm")
    # hidden ?! (tiny, on the restaurant glass in shot m12)
    if TL[shot_i]["img"] == "m12":
        d.text((210, 760), "?!", font=fTiny, fill=(255, 222, 0, 150), anchor="mm")
    lg = logo.copy(); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * 0.8))); lay.alpha_composite(lg, (W // 2 - 48, 96))
    im.alpha_composite(lay)
    return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)

def render_frame(t):
    si = next(i for i, s in enumerate(TL) if t < s["end"] or i == len(TL) - 1)
    sh = TL[si]; k = sh["img"]; d = get(k)
    dur = max(0.1, sh["end"] - sh["start"]); p = ease(min(1, max(0, (t - sh["start"]) / dur)))
    z0, z1, x0, x1, y0, y1 = MOVE[k]
    z = z0 + (z1 - z0) * p; px = x0 + (x1 - x0) * p; py = y0 + (y1 - y0) * p
    since = t - sh["start"]
    z *= 1 + 0.06 * max(0, 1 - since / 0.18)          # punch-in on every cut
    sx = sy = 0.0
    for w, a, b, spk in WORDS:
        if w in SHAKE_WORDS and a <= t < a + 0.35:
            amp = 14 * (1 - (t - a) / 0.35); sx = math.sin(t * 90) * amp / W; sy = math.cos(t * 77) * amp / H
    rot = math.sin(t * 0.7) * 0.4
    if "bg" in d:
        bg = warp(d["bg"], z, px + sx, py + sy, rot)
        fgz = z * (1.0 + 0.04 * p)
        fpx = px * 1.6 + sx; fpy = py * 1.4 + sy - 0.004 * math.sin(t * 2.2)
        fg = warp(d["fg"], fgz, fpx, fpy, rot); a = warp(d["a"], fgz, fpx, fpy, rot)[..., None]
        fr = (fg * a + bg * (1 - a)).astype(np.uint8)
    else:
        fr = warp(d["img"], z, px + sx, py + sy, rot)
    if k in RAIN: fr = rain_layer(fr, t)
    if k in STEAM: fr = steam_layer(fr, t)
    if k in FLASHES: fr = flashes_layer(fr, t)
    if k == "m04": fr = np.clip(fr * (0.92 + 0.08 * math.sin(t * 13) * math.sin(t * 3.1)), 0, 255).astype(np.uint8)
    if since < 0.08 and si > 0 and k in ("m10", "m16", "m11"):
        fr = cv2.addWeighted(fr, 1 - (0.08 - since) / 0.08 * 0.8, np.full_like(fr, 255), (0.08 - since) / 0.08 * 0.8, 0)
    # vignette + slight contrast
    return overlay(fr, t, si)

VIG = None
def main(out="video.mp4"):
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(i / FPS).tobytes())
        if i % 150 == 0: print(i, "/", n, flush=True)
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        for t in [0.5, 2.0, 5.0, 12.0, 20.0, 27.0, 33.0, 40.0, 45.0, 49.0]:
            cv2.imwrite(f"test_{t:04.1f}.jpg", render_frame(t))
    else:
        main()

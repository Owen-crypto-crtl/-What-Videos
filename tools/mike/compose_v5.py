# Mike "Girls' trip" compositor: moving clips (or stills with camera moves), one-word captions,
# banners (no logo / no hidden ?! — removed 11 Dec per Owen), hook + rewind, SFX + music bed with ducking. Output 1080x1920 @30fps.
# Usage: python3 compose.py <voice_dir> <clip_dir> <out.mp4> [test]
import json, math, os, random, subprocess, sys, glob
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

VOICE, CLIPS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TEST = len(sys.argv) > 4 and sys.argv[4] == 'test'
W, H, FPS, SR = 1080, 1920, 30, 44100
IMG = '/home/claude/-what-videos/assets/mike4'
PLAN = json.load(open('/home/claude/mike5/plan.json'))
TXT = {}
for v, d in json.load(open('/home/claude/-what-videos/assets/mike4_lines.json')).items():
    for k, (t, ex) in d.items(): TXT[k] = t
TXT['M0'] = "She thought I was broke."
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
Y = (255, 222, 0); WH = (255, 255, 255); K = (0, 0, 0); PINK = (255, 60, 150); RED = (255, 70, 70)
random.seed(5)

# ---------- voices ----------
def load_voice(key):
    cands = [f'{VOICE}/K_{key}.mp3', f'{VOICE}/{key}.mp3']
    src = next((c for c in cands if os.path.exists(c)), None)
    if src is None: return np.zeros(int(0.075 * len(TXT[key]) * SR), np.float32)
    chain = ("silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,"
             "highpass=f=80,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,acompressor=threshold=-20dB:ratio=3:attack=5:release=80")
    if key in ('C2',): chain += ",volume=1.35,alimiter=limit=0.95"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', chain, '-ar', str(SR), '-ac', '1', '/tmp/_v.wav'], check=True)
    y, _ = sf.read('/tmp/_v.wav', dtype='float32'); return y

VO = {}
for sh in PLAN['shots']:
    for k in sh['lines']: VO[k] = load_voice(k)

# ---------- timeline ----------
GAP = 0.12
t = 0.0; TL = []
for sh in PLAN['shots']:
    st = t; t += sh['pre']; segs = []
    for i, k in enumerate(sh['lines']):
        if i: t += GAP
        d = len(VO[k]) / SR; segs.append((k, t, d)); t += d
    t += sh['post']; TL.append(dict(sh, start=st, end=t, segs=segs))
TOTAL = t
print('total', round(TOTAL, 2))

def words_of(k, a, d):
    txt = TXT[k].replace('fuck', 'F#@K').replace('shit', 'SH*T') if False else TXT[k]
    ws = txt.replace('...', '… ').split()
    L = sum(len(w) + 2 for w in ws); out = []; x = a
    for w in ws:
        dd = d * (len(w) + 2) / L; out.append((w, x, x + dd, k[0])); x += dd
    return out
WORDS = [w for sh in TL for (k, a, d) in sh['segs'] for w in words_of(k, a, d)]
SHOUT = {'Declined?!', 'fuck?', 'shit.', 'YOU\'RE', 'Lamborghini?!', 'Mike?!'}

# ---------- sources ----------
def fit(im):
    h, w = im.shape[:2]; s = max(W / w, H / h) * 1.02
    im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    bl = cv2.GaussianBlur(im, (0, 0), 1.2); return cv2.addWeighted(im, 1.5, bl, -0.5, 0)
SRC = {}
DCLIPS = '/home/claude/-what-videos/assets/mike4/dclips'
def get_src(img):
    if img in SRC: return SRC[img]
    dclip = f'{DCLIPS}/{img}.mp4'
    if os.path.exists(dclip):   # premium AI clip (Dreamina/Kling): play straight through
        cap = cv2.VideoCapture(dclip); fr = []; dfps = cap.get(cv2.CAP_PROP_FPS) or 24
        step = 2 if dfps >= 50 else 1; i = 0   # 60fps clips -> keep every 2nd frame (saves RAM)
        while True:
            ok, f = cap.read()
            if not ok: break
            if i % step == 0: fr.append(fit(f))
            i += 1
        SRC[img] = ('dclip', fr, dfps / step); return SRC[img]
    clip = f'{CLIPS}/{img}.mp4'
    if os.path.exists(clip):
        cap = cv2.VideoCapture(clip); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(fit(f))
        fps = cap.get(cv2.CAP_PROP_FPS) or 24
        sm = [cv2.resize(f, (64, 112)).astype(np.float32) for f in fr]
        cd = [0.0] + [float(np.abs(sm[i] - sm[i - 1]).mean()) for i in range(1, len(sm))]
        base = float(np.median(cd[1:20])) if len(cd) > 20 else 1.0
        K = min(len(fr), 44)
        for i in range(8, len(cd)):
            if cd[i] > max(2.0, 4 * base): K = min(K, i - 2); break
        K = max(18, K)
        print(img, 'usable frames', K, '/', len(fr))
        SRC[img] = ('clip', fr[:K], fps)
    else:
        SRC[img] = ('img', [fit(cv2.imread(f'{IMG}/{img}.jpg'))], 1)
    return SRC[img]

def warp(src, z, px, py, rot=0.0):
    h, w = src.shape[:2]; cx, cy = w / 2 + px * w, h / 2 + py * h
    M = cv2.getRotationMatrix2D((cx, cy), rot, z); M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def ease(u): return u * u * (3 - 2 * u)

fCap = {}
def cfont(sz):
    sz = int(sz)
    if sz not in fCap: fCap[sz] = ImageFont.truetype(FONT, sz)
    return fCap[sz]
fBan = ImageFont.truetype(FONT, 54); fTiny = ImageFont.truetype(FONT, 26)
logo = Image.open('/home/claude/brand2/What_corner_logo_for_videos.png').convert('RGBA').resize((96, 96))
logo.putalpha(logo.getchannel('A').point(lambda v: int(v * 0.85)))

def overlay(fr, t, sh):
    im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for w, a, b, spk in WORDS:
        if a <= t < b + 0.05:
            age = t - a; sc = 1.0 + 0.3 * max(0, 1 - age / 0.12)
            raw = w.strip('"')
            txt = raw if (raw.isupper() and len(raw) > 1) or raw.startswith(('Mike', 'Lambo')) else raw.lower()
            txt = txt.replace('fuck', 'F#@K').replace('shit', 'SH!T')
            col = Y if spk == 'M' else WH
            if raw in SHOUT or 'F#@K' in txt or 'SH!T' in txt: col = RED if 'F#@K' in txt or 'SH!T' in txt else Y
            f = cfont(112 * sc); tw = d.textlength(txt, font=f)
            if tw > 980: f = cfont(112 * sc * 980 / tw)
            d.text((W / 2, 1240), txt, font=f, fill=col, anchor='mm', stroke_width=12, stroke_fill=K)
            break
    ban = sh.get('banner')
    if ban:
        since = t - sh['start']; a = int(255 * min(1, since / 0.15))
        tw = d.textlength(ban, font=fBan)
        d.rounded_rectangle((W / 2 - tw / 2 - 30, 560, W / 2 + tw / 2 + 30, 640), 18, fill=Y + (a,))
        d.text((W / 2, 600), ban, font=fBan, fill=K + (a,), anchor='mm')
    im.alpha_composite(lay)
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

def render(t):
    si = next((i for i, s in enumerate(TL) if t < s['end']), len(TL) - 1); sh = TL[si]
    kind, frames, sfps = get_src(sh['img'])
    since = t - sh['start']; dur = max(0.1, sh['end'] - sh['start']); p = ease(min(1, since / dur))
    if kind == 'dclip':
        idx = max(0, min(len(frames) - 1, int((since + sh.get('dstart', 0.2)) * sfps))); src = frames[idx]
    elif kind == 'clip':
        local = since
        if sh['id'] in ('s10',): local = since + 0.6
        if sh['id'] in ('s11',): local = since + 0.8
        if sh['id'] == 's13': local = since + 0.3
        if sh['fx'] if 'fx' in sh else False: pass
        K = len(frames)
        if sh['id'] == 'rew':   # play the hook clip backwards, fast
            idx = int(max(0, K - 1 - since * sfps * 3)) % K
        else:
            pos = int(local * sfps * 0.8); per = 2 * K - 2
            q = pos % per; idx = q if q < K else per - q   # forward, then gentle boomerang
        idx = max(0, min(K - 1, idx))
        src = frames[idx]
    else:
        src = frames[0]
    z0, z1, x0, x1, y0, y1 = sh['move']
    if kind == 'dclip': z0, z1, x0, x1, y0, y1 = 1 + (z0 - 1) * 0.25, 1 + (z1 - 1) * 0.25, x0 * 0.3, x1 * 0.3, y0 * 0.3, y1 * 0.3
    z = z0 + (z1 - z0) * p; px = x0 + (x1 - x0) * p; py = y0 + (y1 - y0) * p
    z *= 1 + 0.05 * max(0, 1 - since / 0.16)                 # punch-in on every cut
    sx = sy = 0.0
    for w, a, b, spk in WORDS:
        if (w in SHOUT or 'fuck' in w) and a <= t < a + 0.35:
            amp = 16 * (1 - (t - a) / 0.35); sx = math.sin(t * 90) * amp / W; sy = math.cos(t * 77) * amp / H
    fr = warp(src, z, px + sx, py + sy, math.sin(t * 0.7) * 0.3)
    if sh.get('fx') == 'rewind':
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); fr = cv2.merge([g, g, g])
        off = int((t * 900) % H); cv2.rectangle(fr, (0, off), (W, off + 14), (255, 255, 255), -1)
        fr = cv2.addWeighted(fr, 0.85, np.full_like(fr, 30), 0.15, 0)
    if since < 0.07 and si > 0 and sh['id'] in ('s3', 's9', 's13', 'rew'):
        a = (0.07 - since) / 0.07 * 0.7
        fr = cv2.addWeighted(fr, 1 - a, np.full_like(fr, 255), a, 0)
    return overlay(fr, t, sh)

# ---------- audio ----------
N = int((TOTAL + 0.3) * SR); rng = np.random.default_rng(3)
voice = np.zeros(N, np.float32); mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
def add(buf, sig, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: buf[i:j] += sig[: j - i] * g
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e *= np.exp(-np.arange(n) / (r * SR)); return e
for sh in TL:
    for k, a, d in sh['segs']: add(voice, VO[k], a)
def kick():
    n = int(0.35 * SR); tt = np.arange(n) / SR; f = 110 * np.exp(-tt * 18) + 45
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.18)).astype(np.float32)
def hat():
    n = int(0.05 * SR); x = np.diff(rng.standard_normal(n), prepend=0); return (x * env(n, 0.001, 0.015) * 0.22).astype(np.float32)
def snare():
    n = int(0.2 * SR); tt = np.arange(n) / SR
    return ((rng.standard_normal(n) * env(n, 0.001, 0.06) + np.sin(2 * np.pi * 190 * tt) * env(n, 0.001, 0.05)) * 0.3).astype(np.float32)
def keys(freqs, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 1.2) + 0.25 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 3) for f in freqs)
    return (x * 0.05).astype(np.float32)
def sub(f, dur):
    n = int(dur * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * f * tt) * env(n, 0.01, dur * 0.6) * 0.35).astype(np.float32)
# lofi trap bed, 75 bpm half-time; drops out for the decline moment, hits hard after Mike pays
BPM = 150; bt = 60 / BPM
DRUMS = os.environ.get('DRUMS', '0') == '1'
start = {s['id']: s['start'] for s in TL}
chords = [[220, 261.6, 329.6, 392], [174.6, 220, 261.6, 329.6], [196, 246.9, 293.7, 349.2], [164.8, 207.7, 246.9, 329.6]]
roots_ = [55, 43.65, 49, 41.2]
b = 0
while b * bt < TOTAL:
    tb = b * bt; bar = b // 8
    quiet = start['s8'] <= tb < start['s9']          # tension: only heartbeat
    if b % 8 == 0 and not quiet: add(mus, keys(chords[bar % 4], bt * 8), tb, 1.0); add(mus, sub(roots_[bar % 4], bt * 6), tb, 1.0)
    if not DRUMS: b += 1; continue          # 12 Dec: Owen heard the drum/hat loop "on repeat" -> soft chords only
    if quiet:
        if b % 4 == 0: add(mus, kick(), tb, 0.6); add(mus, kick(), tb + 0.22, 0.4)
    elif tb >= start['s1']:
        if b % 8 in (0, 3): add(mus, kick(), tb, 0.7)
        if b % 8 == 4: add(mus, snare(), tb, 0.7)
        add(mus, hat(), tb, 0.5 if b % 2 else 0.8)
        if tb >= start['s9'] and b % 2 == 1: add(mus, hat(), tb + bt / 2, 0.5)
    b += 1
def whoosh(d=0.35):
    n = int(d * SR); x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same'); e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return (x * e * 0.5).astype(np.float32)
def boom():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (60 * np.exp(-tt * 3) + 30) * tt) * env(n, 0.003, 0.5) + rng.standard_normal(n) * env(n, 0.001, 0.08) * 0.3).astype(np.float32)
def scratch():
    n = int(0.6 * SR); tt = np.arange(n) / SR; f = 500 + 450 * np.sin(2 * np.pi * 6 * tt)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.002, 0.25) * 0.12 + rng.standard_normal(n) * 0.04 * env(n, 0.002, 0.25)).astype(np.float32)
def ching():
    n = int(0.8 * SR); tt = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * tt) for f in (2093, 2637, 3136)) * env(n, 0.001, 0.25) * 0.12).astype(np.float32)
def engine():
    n = int(2.2 * SR); tt = np.arange(n) / SR; f = 40 + 90 * (1 - np.exp(-tt * 1.6)) + 25 * np.maximum(0, tt - 1.2)
    ph = 2 * np.pi * np.cumsum(f) / SR; x = np.tanh(3 * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3.01 * ph)))
    e = np.minimum(1, tt / 0.15) * np.minimum(1, (2.2 - tt) / 0.4); return (x * e * 0.22).astype(np.float32)
def ting():
    n = int(0.6 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * 4186 * tt) * env(n, 0.001, 0.12) * 0.08).astype(np.float32)
for i, sh in enumerate(TL):
    if i and (DRUMS or sh.get('banner') or sh.get('fx')): add(sfx, whoosh(0.3), sh['start'] - 0.15, 0.5)
    fx = sh.get('fx')
    if fx == 'rewind': add(sfx, scratch(), sh['start'], 1.0)
    if fx == 'boom':
        c2 = next(a for k, a, d in sh['segs'] if k == 'C2'); add(sfx, boom(), sh['segs'][0][1] + sh['segs'][0][2] - 0.05, 0.9)
    if fx == 'card': add(sfx, ching(), sh['segs'][0][1] + sh['segs'][0][2] + 0.05, 1.0)
    if fx == 'engine': add(sfx, engine(), sh['start'] + 0.1, 1.0)
    if fx == 'watch': add(sfx, ting(), sh['start'] + 0.35, 1.0)
venv = np.convolve(np.abs(voice), np.ones(2205) / 2205, 'same')
duck = 1 - 0.7 * np.clip(venv * 14, 0, 1)
bed = np.tanh(mus * 1.2) / 1.2
BEDG = 0.0 if os.environ.get('NOMUSIC', '0') == '1' else 0.2
if os.environ.get('PAD', '0') == '1':   # smooth pad bed: no drums, no note attacks, slow crossfades (nothing that "repeats")
    pad = np.zeros(N, np.float32); seg = 6.4; tt0 = np.arange(int((seg + 3) * SR)) / SR
    shape = np.clip(tt0 / 2.0, 0, 1) * np.clip((seg + 3 - tt0) / 2.5, 0, 1)
    k = 0
    while k * seg < TOTAL:
        ch = chords[k % 4]
        x = sum(np.sin(2*np.pi*f*0.5*tt0 + 0.3*np.sin(2*np.pi*0.21*tt0)) + 0.5*np.sin(2*np.pi*f*1.003*tt0) for f in ch)
        add(pad, (x * shape * 0.04).astype(np.float32), k * seg - 1.0); k += 1
    pad = np.convolve(pad, np.ones(40) / 40, 'same').astype(np.float32)   # soften highs
    bed = pad / max(1e-6, np.abs(pad).max()); BEDG = 0.07   # NOMUSIC=1: no built-in bed (song added in the YouTube app)
mix = voice + bed * BEDG * duck + sfx * 0.55
sf.write('/tmp/mike_mix.wav', mix / max(1e-6, np.abs(mix).max()) * 0.9, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/mike_mix.wav', '-af', 'loudnorm=I=-14:TP=-1.0', '-ar', '44100', '/tmp/mike_mix_n.wav'], check=True)

if TEST:
    for tt in [0.5, 1.8, 3.5, 7, 12, 16, 20, 25, 30, 36, 40, TOTAL - 1]:
        if tt < TOTAL: cv2.imwrite(f'/tmp/mk_{tt:05.1f}.jpg', cv2.resize(render(tt), (360, 640)))
    sys.exit()
n = int(TOTAL * FPS)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', '/tmp/mike_mix_n.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], stdin=subprocess.PIPE)
for i in range(n):
    p.stdin.write(render(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('done', OUT)

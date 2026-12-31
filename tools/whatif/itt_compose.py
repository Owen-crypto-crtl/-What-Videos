# In This Town — generic compositor (retention edit): rendered shot frames + narrator lines -> 1080x1920 Short.
# usage: python3 itt_compose.py <workdir> <out.mp4>
# workdir has: plan.json [{shot,line,dur}], lines.json {key:text}, vo/<key>.wav, fr/<shot>/f_####.jpg, cfg.json
# cfg.json: {"banner": "EVERY LAUGH = -$1", "banner_secs": 3.4, "sfx": {"L02": "siren", ...}, "src_fps": 24}
import json, os, sys, glob, re, subprocess, math
import numpy as np, soundfile as sf, cv2
from PIL import Image, ImageDraw, ImageFont

WD, OUT = sys.argv[1], sys.argv[2]
plan = json.load(open(f'{WD}/plan.json')); LINES = json.load(open(f'{WD}/lines.json')); cfg = json.load(open(f'{WD}/cfg.json'))
if os.path.exists(f'{WD}/subs.json'): LINES.update(json.load(open(f'{WD}/subs.json')))   # 22 Dec: English subtitles over non-English voice
W, H, FPS, SR = 1080, 1920, 30, 44100
SRC_FPS = cfg.get('src_fps', 24)
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
fCap = ImageFont.truetype(FB, 92); fBan = ImageFont.truetype(FB, 60)
YEL, WHT, BLK = (255, 214, 10), (255, 255, 255), (0, 0, 0)

# ---------- timeline ----------
t = 0.0; TL = []
for p in plan:
    a, sr = sf.read(f"{WD}/vo/{p['line']}.wav", dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    if sr != SR: a = np.interp(np.linspace(0, len(a), int(len(a) * SR / sr), endpoint=False), np.arange(len(a)), a).astype(np.float32)
    TL.append(dict(p, start=t, vo=a, vo_at=t + 0.1, vo_dur=len(a) / SR)); t += p['dur']
TOTAL = t; N = int(TOTAL * SR) + SR

# ---------- word timings (weighted by letters, inside the voiced span) ----------
WORDS = []
for s in TL:
    a = s['vo']; env = np.convolve(np.abs(a), np.ones(441) / 441, 'same'); thr = env.max() * 0.08
    on = np.where(env > thr)[0]; v0, v1 = (on[0] / SR, on[-1] / SR) if len(on) else (0, s['vo_dur'])
    ws = LINES[s['line']].split(); wts = [max(2, len(re.sub(r'[^A-Za-z0-9$]', '', w))) + 1.5 for w in ws]; tot = sum(wts); acc = 0
    for w, k in zip(ws, wts):
        WORDS.append((s['vo_at'] + v0 + (v1 - v0) * acc / tot, s['vo_at'] + v0 + (v1 - v0) * (acc + k) / tot, w)); acc += k
# group into chunks of up to 3 words / 14 chars, break on punctuation
CHUNKS = []; cur = []
for w in WORDS:
    cur.append(w)
    if len(cur) == 3 or sum(len(x[2]) for x in cur) > 13 or re.search(r'[.?!,]$', w[2]): CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)

def caption_at(tt):
    for i, ch in enumerate(CHUNKS):
        end = CHUNKS[i + 1][0][0] if i + 1 < len(CHUNKS) else ch[-1][1] + 0.4
        end = min(end, ch[-1][1] + 0.5)
        for sh in TL:                                    # never let a caption linger over the next shot
            if sh['start'] <= ch[0][0] < sh['start'] + sh['dur']: end = min(end, sh['start'] + sh['dur'] - 0.02)
        if ch[0][0] <= tt < end: return ch
    return None

# ---------- POV story mode (28 Dec, cfg "pov"): speaker colours, message cards, part tag, black ending ----------
AT = {s['line']: s for s in TL}
def pov_layer(d, tt):
    f1, f2, f3 = (ImageFont.truetype(FB, z) for z in (34, 54, 38))
    for c in cfg.get('cards', []):
        a, b = AT[c['from']], AT[c['to']]; e = b['start'] + b['dur']
        st = e + c['at'] if c.get('at') else a['start']; en = e + c['until'] if c.get('until') else e
        if not st <= tt < en: continue
        h = 200 if c.get('sub') else 150; y = 210 - int(30 * max(0, 1 - (tt - st) / 0.12)) if st > 0 else 210
        d.rounded_rectangle((60, y, W - 60, y + h), 26, fill=(250, 248, 240, 255), outline=(0, 0, 0, 255), width=6)
        d.text((95, y + 20), c['who'], font=f1, fill=(90, 90, 100, 255)); d.text((95, y + 66), c['text'], font=f2, fill=(0, 0, 0, 255))
        if c.get('sub'): d.text((95, y + 136), c['sub'], font=f3, fill=(200, 20, 30, 255))
    if cfg.get('tag') and tt < 3.0:
        y = 400 + cfg.get('tag_dy', 0)
        d.rounded_rectangle((W / 2 - 110, y, W / 2 + 110, y + 64), 14, fill=(205, 30, 40, 255)); d.text((W / 2, y + 32), cfg['tag'], font=f3, fill=(255, 255, 255, 255), anchor='mm')

# ---------- frames ----------
FR = {s['shot']: sorted(glob.glob(f"{WD}/fr/{s['shot']}/f_*.jpg")) for s in TL}
_cache = {}
def src_frame(shot, local):
    fs = FR[shot]; i = min(len(fs) - 1, int(local * SRC_FPS))
    if (shot, i) not in _cache:
        if len(_cache) > 6: _cache.clear()
        im = cv2.imread(fs[i]); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(im, (0, 0), 2.0); im = cv2.addWeighted(im, 1.35, bl, -0.35, 0)
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.int16); hsv[..., 1] = np.clip(hsv[..., 1] * 1.12, 0, 255)
        _cache[(shot, i)] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return _cache[(shot, i)]

def zoom(im, z, ox=0, oy=0):
    if z <= 1.001: return im
    M = np.float32([[z, 0, (1 - z) * W / 2 + ox], [0, z, (1 - z) * H / 2 + oy]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def stroke_text(d, xy, txt, font, fill, sw=9): d.text(xy, txt, font=font, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=BLK)

def overlay(im, tt):
    ch = caption_at(tt); ban = tt < cfg.get('banner_secs', 3.4)
    endt = cfg.get('end_text') and tt > TOTAL - 1.5
    lab = None                                  # 18 Dec: per-shot labels ("DAY 1") in the banner spot
    if not ban and cfg.get('labels'):
        for s_ in TL:
            if s_['start'] <= tt < s_['start'] + s_['dur']: lab = cfg['labels'].get(s_['shot']); break
    if not ch and not ban and not endt and not lab and not cfg.get('pov'): return im
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if cfg.get('pov'): pov_layer(d, tt)
    if ban:
        k = 1.0; txt = cfg["banner"]                    # full banner from frame 1 (it is the thumbnail)
        fB = fBan
        if d.textlength(txt, font=fB) + 70 > W - 60: fB = ImageFont.truetype(FB, int(60 * (W - 130) / d.textlength(txt, font=fB)))
        bw = d.textlength(txt, font=fB) + 70; y = 300
        d.rounded_rectangle((W / 2 - bw / 2, y - 55, W / 2 + bw / 2, y + 55), 26, fill=(255, 214, 10, int(255 * k)))
        d.text((W / 2, y), txt, font=fB, fill=(0, 0, 0, int(255 * k)), anchor="mm")
    if lab:
        k = min(1.0, (tt - next(s_['start'] for s_ in TL if cfg['labels'].get(s_['shot']) == lab)) / 0.12)
        bw = d.textlength(lab, font=fBan) + 70; y = 300
        d.rounded_rectangle((W / 2 - bw / 2 * k, y - 55, W / 2 + bw / 2 * k, y + 55), 26, fill=(255, 255, 255, 255))
        if k > 0.6: d.text((W / 2, y), lab, font=fBan, fill=(0, 0, 0, 255), anchor="mm")
    if endt:                                   # 14 Dec test: small follow prompt in the last 1.5 s
        k = min(1, (tt - (TOTAL - 1.5)) / 0.25); fE = ImageFont.truetype(FB, 54)
        d.text((W / 2, 330), cfg['end_text'], font=fE, fill=(255, 214, 10, int(255 * k)), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, int(255 * k)))
    if ch:
        words = [w[2].upper() for w in ch]; full = ' '.join(words)
        pop = min(1.0, (tt - ch[0][0]) / 0.08); fs = 92 * (0.85 + 0.15 * pop)
        wfull = d.textlength(full, font=fCap)
        if wfull > W - 90: fs *= (W - 90) / wfull                     # shrink long chunks to fit the width
        f = fCap if abs(fs - 92) < 0.5 else ImageFont.truetype(FB, int(fs))
        x = W / 2 - d.textlength(full, font=f) / 2; y = int(H * cfg.get('cap_y', 0.66))
        for (a, b, w), wu in zip(ch, words):
            wl = d.textlength(wu, font=f); col = YEL if a <= tt < b + 0.05 else WHT
            if cfg.get('speakers'): col = tuple(next((cfg['speakers'].get(s_['line'], WHT) for s_ in TL if s_['start'] <= ch[0][0] < s_['start'] + s_['dur']), WHT))
            stroke_text(d, (x + wl / 2, y), wu, f, col); x += wl + d.textlength(' ', font=f)
    base = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA'); base.alpha_composite(lay)
    return cv2.cvtColor(np.array(base.convert('RGB')), cv2.COLOR_RGB2BGR)

FLASH = cfg.get('flash')          # 15 Dec test: flash-forward cold open (ending first), then a VHS rewind into the story
F_SECS = FLASH['secs'] if FLASH else 0.0; F_REW = FLASH.get('rew', 0.45) if FLASH else 0.0
if FLASH and FLASH['shot'] not in FR: FR[FLASH['shot']] = sorted(glob.glob(f"{WD}/fr/{FLASH['shot']}/f_*.jpg"))

def vhs(im, u):
    out = im.copy(); r = np.random.default_rng(int(u * 1000))
    y = 0
    while y < H:
        h = int(r.integers(20, 140)); dx = int(r.integers(-28, 29)); out[y:y + h] = np.roll(out[y:y + h], dx, axis=1); y += h
    b, g, rr = cv2.split(out); out = cv2.merge([np.roll(b, 7, axis=1), g, np.roll(rr, -7, axis=1)])
    out[::4] = (out[::4] * 0.72).astype(np.uint8)
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV); hsv[..., 1] = (hsv[..., 1] * 0.7).astype(np.uint8)
    out = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    for k in range(2):                                                    # rewind icon (two left-pointing triangles)
        x0 = 80 + k * 62; cv2.fillPoly(out, [np.array([[x0 + 60, 150], [x0 + 60, 230], [x0, 190]], np.int32)], (255, 255, 255), cv2.LINE_AA)
    return out

def render(tt):
    if cfg.get('pov'):
        if tt > TOTAL - cfg.get('black_end', 0):
            im = Image.new('RGB', (W, H)); ImageDraw.Draw(im).text((W / 2, H / 2), cfg.get('black_text', ''), font=fCap, fill=WHT, anchor='mm')
            return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
        s = next((s for s in TL if s['start'] <= tt < s['start'] + s['dur']), TL[-1])
        return overlay(src_frame(s['shot'], tt - s['start']), tt)
    if FLASH and tt < F_SECS:                                             # the ending, shown first
        fs = FR[FLASH['shot']]; local = FLASH.get('from', 0.0) + tt
        im = src_frame(FLASH['shot'], local); return overlay(zoom(im, 1.06 + 0.03 * tt / F_SECS), tt)
    if FLASH and tt < F_SECS + F_REW:                                     # fast rewind back through every shot
        u = (tt - F_SECS) / F_REW; seq = [FLASH['shot']] + [s['shot'] for s in reversed(TL)]
        k = min(len(seq) - 1, int(u * len(seq))); frac = u * len(seq) - k
        sh = seq[k]; d = next((s['dur'] for s in TL if s['shot'] == sh), 1.0)
        im = src_frame(sh, max(0.0, d * (1 - frac) - 0.05)); return overlay(vhs(zoom(im, 1.04), u), tt)
    for i, s in enumerate(TL):
        if s['start'] <= tt < s['start'] + s['dur'] or i == len(TL) - 1:
            local = tt - s['start']; im = src_frame(s['shot'], local)
            u = local / s['dur']; z = 1.0 + 0.05 * u                       # slow push on every shot
            if local < 0.12: z += 0.06 * (1 - local / 0.12)                # punch-in on the cut
            if FLASH and i == 0 and 0 <= tt - F_SECS - F_REW < 0.12: z += 0.06 * (1 - (tt - F_SECS - F_REW) / 0.12)
            return overlay(zoom(im, z), tt)

# ---------- audio ----------
rng = np.random.default_rng(1)
voice = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
def add(buf, sig, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N and j > i: buf[i:j] += sig[:j - i] * g
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e *= np.exp(-np.arange(n) / (r * SR)); return e
def tone(f, d, a=0.005, r=0.3, g=0.3):
    n = int(d * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * f * tt) * env(n, a, r) * g).astype(np.float32)
def ching():
    n = int(0.8 * SR); tt = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * tt) for f in (2093, 2637, 3136)) * env(n, 0.001, 0.25) * 0.12).astype(np.float32)
def whoosh(d=0.3):
    n = int(d * SR); x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same'); return (x * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 0.35).astype(np.float32)
def siren(d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR; f = np.where((tt * 2.5) % 1 < 0.5, 960, 770)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.1) * np.minimum(1, (d - tt) / 0.3); return (x * 0.1).astype(np.float32)
def slide(d=0.9):
    n = int(d * SR); tt = np.arange(n) / SR; f = 1400 * np.exp(-tt * 2.2) + 200
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.1) * 0.15).astype(np.float32)
def trombone():
    out = []
    for f, d in ((311, 0.38), (294, 0.38), (277, 0.38), (262, 1.0)):
        n = int(d * SR); tt = np.arange(n) / SR; vib = 1 + (0.012 * np.sin(2 * np.pi * 5.5 * tt) if d > 0.5 else 0)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR; x = np.tanh(2.2 * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)))
        out.append(x * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.08) * 0.09)
    return np.concatenate(out).astype(np.float32)
def pops(d, rate=6):
    n = int(d * SR); x = np.zeros(n, np.float32)
    for k in range(int(d * rate)):
        i = int((k + rng.uniform(0, 0.6)) / rate * SR); m = int(0.03 * SR)
        if i + m < n: x[i:i + m] += (rng.standard_normal(m) * env(m, 0.0005, 0.006)).astype(np.float32) * 0.18
    return x
def boom():
    n = int(1.6 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (35 + 45 * np.exp(-tt * 5)) * tt) * np.exp(-tt * 2.2) * 0.6 + rng.standard_normal(n) * np.exp(-tt * 30) * 0.08).astype(np.float32)
def rewind(d=0.5):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    f = 700 + 2600 * u ** 1.5 + 500 * np.sin(2 * np.pi * 38 * tt)       # tape warble sweeping up
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 19 * tt)))
    x = x * 0.11 + np.convolve(rng.standard_normal(n), np.ones(6) / 6, 'same') * 0.05
    return (x * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.05)).astype(np.float32)
def ring(d=1.5):                                             # phone: two short warbles
    n = int(d * SR); tt = np.arange(n) / SR; g = ((tt % 0.75) < 0.5) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * tt)))
    return (0.22 * g * (np.sin(2 * np.pi * 1250 * tt) + 0.6 * np.sin(2 * np.pi * 1600 * tt))).astype(np.float32)
def buzz(d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR; return (0.3 * np.sign(np.sin(2 * np.pi * 155 * tt)) * np.minimum(1, (d - tt) / 0.05) * np.minimum(1, tt / 0.01)).astype(np.float32)
def crickets(d):
    n = int(d * SR); tt = np.arange(n) / SR; return (0.035 * np.sin(2 * np.pi * 4300 * tt) * np.clip(np.sin(2 * np.pi * 28 * tt), 0, 1) * ((tt % 0.9) < 0.45)).astype(np.float32)
def engine(d):
    n = int(d * SR); tt = np.arange(n) / SR; nz = np.convolve(rng.standard_normal(n), np.ones(90) / 90, 'same')
    return (0.10 * np.sin(2 * np.pi * 62 * tt + 0.6 * np.sin(2 * np.pi * 5 * tt)) + 0.05 * np.sin(2 * np.pi * 124 * tt) + 0.7 * nz).astype(np.float32)
FX = dict(ring=ring, buzz=buzz, ching=ching, siren=siren, slide=slide, trombone=trombone, boom=boom, rewind=rewind)

if FLASH: add(sfx, rewind(F_REW + 0.05), F_SECS - 0.02, 1.2)
for i, s in enumerate(TL):
    add(voice, s['vo'], s['vo_at'])
    if cfg.get('amb', {}).get(s['line']):                      # quiet background until the next one starts
        nx = [x['start'] for x in TL[i + 1:] if x['line'] in cfg['amb']] or [TOTAL - cfg.get('black_end', 0)]
        add(sfx, dict(crickets=crickets, engine=engine)[cfg['amb'][s['line']]](nx[0] - s['start']), s['start'], 1.0)
    if i and (not cfg.get('pov') or s['line'] in cfg.get('cuts', [])): add(sfx, whoosh(), s['start'] - 0.15, 0.6)
    for name in (cfg.get('sfx', {}).get(s['line'], '') or '').split(','):
        name = name.strip()
        if not name: continue
        if name == 'pops': add(sfx, pops(s['dur']), s['start'], 1.0)
        elif name == 'breath':        # our own synthesized 'huss' breath on every word of the line
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import music
            for (a, b, w) in WORDS:
                if s['vo_at'] <= a < s['vo_at'] + s['vo_dur']: add(sfx, music.huss(1.6).astype(np.float32), a + 0.02, 1.0)
        elif name.startswith('end:'): add(sfx, FX[name[4:]](), s['vo_at'] + s['vo_dur'] - 0.05, 1.0)
        elif '@' in name: nm, off = name.split('@'); add(sfx, FX[nm](), s['start'] + float(off), 1.0)     # fx@seconds-into-shot
        else: add(sfx, FX[name](), s['start'] + 0.05, 1.0)

# soft pad (no rhythm, slow crossfades)
pad = np.zeros(N, np.float32); seg = 6.4; tt0 = np.arange(int((seg + 3) * SR)) / SR
shape = np.clip(tt0 / 2.0, 0, 1) * np.clip((seg + 3 - tt0) / 2.5, 0, 1)
chords = cfg.get('chords', [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]])
k = 0
while k * seg < TOTAL:
    x = sum(np.sin(2 * np.pi * f * 0.5 * tt0 + 0.3 * np.sin(2 * np.pi * 0.21 * tt0)) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt0) for f in chords[k % len(chords)])
    add(pad, (x * shape).astype(np.float32), k * seg - 1.0); k += 1
pad = np.convolve(pad, np.ones(40) / 40, 'same').astype(np.float32); pad /= max(1e-6, np.abs(pad).max())
venv = np.convolve(np.abs(voice), np.ones(2205) / 2205, 'same'); duck = 1 - 0.6 * np.clip(venv * 14, 0, 1)
if cfg.get('music') or cfg.get('music_file'):          # 13 Dec: Owen wants a clearly audible beat (original, synthesized: tools/whatif/music.py)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import music
    if cfg.get('music_file'):      # 24 Dec: licensed track from assets/music (credit needed, see CREDITS.md); it starts at the drop if there is one
        mf = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/music', cfg['music_file'])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(cfg.get('music_ss', 0)), '-i', mf, '-t', str(TOTAL + 5), '-af', f"atempo={cfg.get('music_tempo', 1.0)}", '-ac', '1', '-ar', str(SR), '/tmp/itt_bed.wav'], check=True)
        trk = sf.read('/tmp/itt_bed.wav', dtype='float32')[0]
        if cfg.get('drop_at') is not None: trk = np.concatenate([np.zeros(int(cfg['drop_at'] * SR), np.float32), trk])
    else:
        trk = music.TRACKS[cfg['music']](TOTAL + 0.5, cfg.get('bpm')) if cfg.get('bpm') else music.TRACKS[cfg['music']](TOTAL + 0.5)
    bed = np.zeros(N, np.float32); bed[:min(N, len(trk))] = trk[:N]
    if cfg.get('music_from'):
        m0 = int(AT[cfg['music_from']]['start'] * SR); bed = np.concatenate([np.zeros(m0, np.float32), bed])[:N]
    if cfg.get('music_to'): bed[int(AT[cfg['music_to']]['start'] * SR):] = 0        # 29 Dec: music stops dead at this line (twist)
    if cfg.get('black_end'): bed[int((TOTAL - cfg['black_end']) * SR):] = 0
    vr = np.sqrt((voice[np.abs(voice) > 0.02] ** 2).mean()) if (np.abs(voice) > 0.02).any() else 0.1
    br = np.sqrt((bed ** 2).mean()) + 1e-9
    duck2 = 1 - 0.45 * np.clip(venv * 14, 0, 1)                  # dip under the narrator, full level in gaps
    if cfg.get('drop_at') is not None:                            # 23 Dec: beat DROP — near-silent bed, then it slams in and cuts the narrator off
        da = int((TL[0]['start'] + cfg['drop_at']) * SR); gate = np.ones(N, np.float32); gate[:da] = 0.0
        bed = bed * gate; duck2 = np.where(np.arange(N) >= da, np.maximum(duck2, 0.85), duck2)
        voice[da:da + int(0.04 * SR)] *= np.linspace(1, 0, len(voice[da:da + int(0.04 * SR)]))
        cut = TL[0]; end = int((cut['vo_at'] + cut['vo_dur']) * SR); voice[da + int(0.04 * SR):min(end, N)] = 0
        add(sfx, FX['boom'](), da / SR, 1.4)
    mix = voice + bed / br * vr * cfg.get('music_level', 0.32) * duck2 + sfx * 0.6
else:
    mix = voice + pad * cfg.get('pad_gain', 0.07) * duck + sfx * 0.6
mix = mix[:int((TOTAL + 0.05) * SR)]
sf.write('/tmp/itt_mix.wav', mix / max(1e-6, np.abs(mix).max()) * 0.9, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/itt_mix.wav', '-af', 'loudnorm=I=-14:TP=-1.0', '-ar', '44100', '/tmp/itt_mix_n.wav'], check=True)

if os.environ.get('TEST'):
    for tt in [float(x) for x in os.environ['TEST'].split(',')]: cv2.imwrite(f'/tmp/itt_{tt:05.1f}.jpg', cv2.resize(render(tt), (360, 640)))
    sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', '/tmp/itt_mix_n.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], stdin=subprocess.PIPE)
for i in range(int(TOTAL * FPS)): p.stdin.write(render(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('done', OUT, round(TOTAL, 2))

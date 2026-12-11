# Compose "In this town: PATRICK" — 540x960 Blender frames -> 1080x1920, one-word captions, narration, Patrick slots, beat.
import json, os, re, sys, subprocess, math
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = '/home/claude/-what-videos'
FR = os.environ.get('FRAMES', os.path.join(HERE, 'frames'))
VOX = os.environ.get('VOX', '')                  # folder with N##_i.wav (narrator lines)
PCLIP = os.environ.get('PCLIP', '')              # the "Patrick" sound clip (from Owen)
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/patrick.mp4'
FPS = 24; W, H = 1080, 1920; SR = 44100; WPS = 3.35; GAP = 0.12; PSLOT = 0.8

lines = json.load(open(os.path.join(REPO, 'assets/scripts/patrick_lines.json')))
plan = json.load(open(os.path.join(HERE, 'plan_durs.json')))

def words(s): return re.findall(r"[A-Za-z0-9'$!?]+", s)

def load_wav(p):
    y, sr = sf.read(p, dtype='float32')
    if y.ndim > 1: y = y.mean(1)
    if sr != SR:
        tmp = '/tmp/_rs.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-ar', str(SR), '-ac', '1', tmp]); y, _ = sf.read(tmp, dtype='float32')
    return y

def stretch(y, factor):
    """speed up by factor (>1 shorter) with ffmpeg atempo."""
    if abs(factor - 1) < 0.02: return y
    sf.write('/tmp/_a.wav', y, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_a.wav', '-filter:a', f'atempo={factor:.4f}', '/tmp/_b.wav'])
    return sf.read('/tmp/_b.wav', dtype='float32')[0]

# ---------- timeline ----------
segs = []   # (start, dur, kind, text, audio)
t = 0.0; unit_start = {}
for k, parts in lines:
    unit_start[k] = t; u = t; i = 0
    for p in parts:
        if p is None:
            segs.append((u, PSLOT, 'P', 'PATRICK!', None)); u += PSLOT + GAP
        else:
            d = len(words(p)) / WPS; a = None
            f = os.path.join(VOX, f'{k}_{i}.wav') if VOX else ''
            if f and os.path.exists(f):
                y = load_wav(f); ad = len(y) / SR
                fac = max(0.8, min(1.6 if len(words(p)) <= 3 else 1.3, ad / d)); a = stretch(y, fac); d = len(a) / SR
            segs.append((u, d, 'T', p, a)); u += d + GAP; i += 1
    t = max(t + plan[k], u + 0.08)
    plan[k] = t - unit_start[k]
T = t + 0.4
print('total', round(T, 2))

# ---------- captions ----------
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
_fc = {}
def font(sz):
    if sz not in _fc:
        f = ImageFont.truetype(FONT, sz)
        try: f.set_variation_by_name('Black')
        except Exception: pass
        _fc[sz] = f
    return _fc[sz]
YEL = (255, 222, 0); K = (0, 0, 0); WH = (255, 255, 255); RED = (230, 30, 40)
cap_words = []   # (start, end, word, kind)
for (s0, d, kind, text, a) in segs:
    if kind == 'P': cap_words.append((s0, s0 + d, 'PATRICK!', 'P')); continue
    ws = words(text); L = sum(len(w) + 2 for w in ws); c = s0
    for w in ws:
        dd = d * (len(w) + 2) / L; cap_words.append((c, c + dd, w.upper(), 'T')); c += dd

def caption(img, tt):
    cur = [c for c in cap_words if c[0] <= tt < c[1] + 0.05]
    if not cur: return img
    s0, s1, w, kind = cur[-1]
    pop = min(1.0, (tt - s0) / 0.08); sc = 0.85 + 0.15 * pop
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    if kind == 'P':
        f = font(int(150 * sc)); tw = d.textlength(w, font=f)
        if tw > 1000: f = font(int(150 * sc * 1000 / tw))
        d.text((W / 2, 1300), w, font=f, fill=WH, anchor='mm', stroke_width=14, stroke_fill=RED)
    else:
        f = font(int(118 * sc)); tw = d.textlength(w, font=f)
        if tw > 980: f = font(int(118 * sc * 980 / tw))
        d.text((W / 2, 1340), w, font=f, fill=YEL, anchor='mm', stroke_width=12, stroke_fill=K)
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

# ---------- video ----------
order = [k for k, _ in lines]
def frame_at(tt):
    k = order[-1]
    for kk in order:
        if unit_start[kk] <= tt < unit_start[kk] + plan[kk]: k = kk; break
    loc = tt - unit_start[k]; fold = os.path.join(FR, k)
    files = sorted(os.listdir(fold)) if os.path.isdir(fold) else []
    if not files: return np.zeros((H, W, 3), np.uint8), k, loc
    n = min(len(files) - 1, int(loc / plan[k] * len(files)))   # stretch the clip to fill the unit (no freezes)
    im = cv2.imread(os.path.join(fold, files[n]))
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(im, (0, 0), 2.0); im = cv2.addWeighted(im, 1.35, bl, -0.35, 0)
    return im, k, loc

pslots = [(s0, d) for (s0, d, kind, _, _) in segs if kind == 'P']
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '/tmp/_pv.mp4'], stdin=subprocess.PIPE)
nF = int(T * FPS)
for fi in range(nF):
    tt = fi / FPS; im, k, loc = frame_at(tt)
    for (s0, d) in pslots:     # shake on PATRICK
        if s0 <= tt < s0 + 0.3:
            a = 1 - (tt - s0) / 0.3; dx, dy = int(14 * a * math.sin(tt * 90)), int(10 * a * math.cos(tt * 70))
            im = cv2.warpAffine(im, np.float32([[1.04, 0, dx - W * 0.02], [0, 1.04, dy - H * 0.02]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    im = caption(im, tt)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()

# ---------- audio ----------
N = int(T * SR) + SR; vox = np.zeros(N, np.float32); pch = np.zeros(N, np.float32)
for (s0, d, kind, text, a) in segs:
    if kind == 'T' and a is not None:
        i = int(s0 * SR); vox[i:i + len(a)] += a[:N - i]
pc = load_wav(PCLIP) if PCLIP and os.path.exists(PCLIP) else None
if pc is not None:
    pc = pc / (np.max(np.abs(pc)) + 1e-6) * 0.9
    for (s0, d) in pslots:
        i = int(s0 * SR); seg = pc[:int((d + 0.25) * SR)]; pch[i:i + len(seg)] += seg[:N - i]
voice = vox + pch
vr = np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)) if np.any(np.abs(voice) > 0.01) else 0.1
beat = load_wav(os.path.join(REPO, 'assets/music/town_beat_108.wav'))
bed = np.tile(beat, N // len(beat) + 1)[:N]
br = np.sqrt(np.mean(bed ** 2)); bed = bed / br * vr * 10 ** (-18 / 20)
fade = np.ones(N, np.float32); fe = int(1.0 * SR); fade[-fe:] = np.linspace(1, 0, fe)
mix = (voice + bed * fade)[:int(T * SR)]
sf.write('/tmp/_mix.wav', mix / max(1.0, np.max(np.abs(mix))) * 0.95, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_pv.mp4', '-i', '/tmp/_mix.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', OUT])
json.dump(dict(plan=plan, unit_start=unit_start, T=T), open(os.path.join(HERE, 'final_timing.json'), 'w'))
print('wrote', OUT)

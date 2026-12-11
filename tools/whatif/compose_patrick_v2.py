# PATRICK v2 — timed to Owen's own read. Voice = Owen's read converted to the Fable voice; Patrick call at every "Patrick";
# bed = the music Owen layered (separated, notes only) or none. Shots are re-timed to his words.
import json, os, re, sys, subprocess, math, difflib
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = '/home/claude/-what-videos'
FR = os.path.join(HERE, 'frames'); IN = os.environ.get('OVC', '/home/claude/ovc')
OUT = sys.argv[1]; WITH_MUSIC = os.environ.get('MUSIC', '1') == '1'
FPS = 24; W, H = 1080, 1920; SR = 44100

UNITS = [("N01", "Patrick,"), ("N02", "in this town, every time you say Patrick, you get $1."), ("N03", "You see, the money just falls from the sky."),
 ("N04", "Grandma says it while knitting. Patrick."), ("N05", "She owns the yarn factory now."), ("N06", "The mailman says it at every door."),
 ("N07", "Now he delivers by helicopter."), ("N08", "Kevin says it in his sleep."), ("N09", "He woke up under 2 meters of money."),
 ("N10", "The mayor says it in every speech, 9 hours long."), ("N11", "Me, I say it everywhere."), ("N12", "In the shower,"), ("N13", "at dinner,"),
 ("N14", "on the toilet."), ("N15", "By Monday, the money was up to our knees."), ("N16", "By Friday, the school was gone."),
 ("N17", "Just a mountain of dollars with a roof."), ("N18", "Then I noticed something. Patrick."), ("N19", "Patrick wasn't smiling anymore."),
 ("N20", "Nobody ever asked where the money comes from."), ("N21", "I followed the dollars up the hill to Patrick's cave."),
 ("N22", "No carrots, no bed, just one sad giant bunny."), ("N23", "Every dollar we got, he had to pay."), ("N24", "He sold his carrots, his blanket, his favorite rock."),
 ("N25", "He looked at me. Patrick. $1 more fell on my head."), ("N26", "He was my best friend, and we made him poor."), ("N27", "I ran back down."),
 ("N28", "Stop! Everybody, stop saying it!"), ("N29", "Nobody listened, not even the mayor."), ("N30", "So I did something nobody does here."),
 ("N31", "I gave $1 back. I threw it up the hill."), ("N32", "Then Grandma threw her yarn factory."), ("N33", "The mailman threw his helicopter."),
 ("N34", "Kevin threw 2 meters of money."), ("N35", "A river of dollars rolled back up the hill into Patrick's cave."),
 ("N36", "That night, Patrick had carrots again, and a new blanket made of money."), ("N37", "Now we have a new rule."),
 ("N38", "Every time you say Patrick, you give him $1."), ("N39", "Grandma is broke."), ("N40", "The mailman walks again."),
 ("N41", "Patrick. He says his own name all day. Patrick."), ("N42", "He's the richest bunny in the world.")]
NUM = {'one': '1', 'two': '2', 'nine': '9', 'won': '1'}
def norm(w):
    w = w.lower().replace("’", "'"); w = re.sub(r"[^a-z0-9']", "", w)
    w = re.sub(r"'s$", "", w); return NUM.get(w, w)
def toks(s): return [t for t in (norm(x) for x in re.findall(r"[\w$'’]+", s)) if t]

# ---------- align Owen's words to the script ----------
words = json.load(open(os.path.join(IN, 'words.json')))
wt = [(norm(w['w']), w['s'], w['e'] if w['e'] is not None else w['s'] + 0.3, w['w']) for w in words]
wt = [x for x in wt if x[0]]
script = []; unit_of = []
for k, s in UNITS:
    for t in toks(s): script.append(t); unit_of.append(k)
sm = difflib.SequenceMatcher(a=script, b=[x[0] for x in wt], autojunk=False)
s2w = {}
for a, b, n in sm.get_matching_blocks():
    for i in range(n): s2w[a + i] = b + i
print('matched', len(s2w), '/', len(script), 'words', len(wt))
unit_start = {}
for idx, k in enumerate(unit_of):
    if k not in unit_start and idx in s2w: unit_start[k] = wt[s2w[idx]][1]
order = [k for k, _ in UNITS]
# fill missing by interpolation
known = [(i, unit_start[k]) for i, k in enumerate(order) if k in unit_start]
for i, k in enumerate(order):
    if k not in unit_start:
        prev = max([p for p in known if p[0] < i], default=(0, 0.0)); nxt = min([p for p in known if p[0] > i], default=(len(order), wt[-1][2]))
        unit_start[k] = prev[1] + (nxt[1] - prev[1]) * (i - prev[0]) / max(1, nxt[0] - prev[0])
unit_start[order[0]] = 0.0
CLEAN = os.environ.get('CLEAN') == '1'
VF = os.path.join(IN, 'voice_clean.flac' if CLEAN else 'voice_fable.flac')
voice = sf.read(VF, dtype='float32')[0]
vsr = sf.info(VF).samplerate
if voice.ndim > 1: voice = voice.mean(1)
if vsr != SR:
    sf.write('/tmp/_v.wav', voice, vsr); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_v.wav', '-ar', str(SR), '/tmp/_v2.wav']); voice = sf.read('/tmp/_v2.wav', dtype='float32')[0]
orig_len = sf.info(os.path.join(IN, 'vocals.flac')).duration
scale = (len(voice) / SR) / orig_len      # voice conversion length drift
FD = os.environ.get('FABLE_DIR')
if FD:   # clean TTS parts in the Fable voice, each stretched onto Owen's timing for that phrase
    scale = 1.0; parts = json.load(open(os.path.join(HERE, 'parts_fable.json')))
    voice = np.zeros(int((orig_len + 2) * SR), np.float32)
    for pt in parts:
        f = os.path.join(FD, pt['key'] + '.wav')
        if not os.path.exists(f): continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-ar', str(SR), '-ac', '1', '/tmp/_p.wav'])
        y = sf.read('/tmp/_p.wav', dtype='float32')[0]; tgt = max(0.25, pt['e'] - pt['s']); fac = max(0.75, min(1.5, (len(y) / SR) / tgt))
        sf.write('/tmp/_p.wav', y, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_p.wav', '-filter:a', f'atempo={fac:.4f}', '/tmp/_p2.wav'])
        y = sf.read('/tmp/_p2.wav', dtype='float32')[0]; i = int(pt['s'] * SR); voice[i:i + len(y)] += y[:len(voice) - i]
    sf.write('/tmp/_vraw.wav', voice, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_vraw.wav', '-af', 'highpass=f=80,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2,deesser=i=0.3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,alimiter=limit=0.9', '/tmp/_vpol.wav'])
    voice = sf.read('/tmp/_vpol.wav', dtype='float32')[0]
print('vc scale', round(scale, 4))
T = max(wt[-1][2] * scale + 0.9, len(voice) / SR + 0.3)
ends = {k: (unit_start[order[i + 1]] * scale if i + 1 < len(order) else T) for i, k in enumerate(order)}
starts = {k: unit_start[k] * scale for k in order}
dur = {k: ends[k] - starts[k] for k in order}
print('T', round(T, 2), 'min unit', min(dur.values()))

# ---------- Patrick calls ----------
PW = ('patrick', 'trick', 'patricks')
raw_slots = [(s, e) for (t, s, e, raw) in wt if t in PW]
for idx, t in enumerate(script):            # script Patricks that Whisper missed -> the gap between matched neighbours
    if t != 'patrick' or idx in s2w: continue
    pj = max([j for j in s2w if j < idx], default=None); nj = min([j for j in s2w if j > idx], default=None)
    a0 = wt[s2w[pj]][2] + 0.02 if pj is not None else 0.0
    b0 = wt[s2w[nj]][1] - 0.02 if nj is not None else a0 + 0.8
    if b0 - a0 < 0.35: b0 = a0 + 0.6
    raw_slots.append((a0, min(b0, a0 + 1.1)))
raw_slots.sort(); merged = []
for s0, e0 in raw_slots:
    if merged and s0 < merged[-1][1] + 0.05: merged[-1] = (merged[-1][0], max(merged[-1][1], e0))
    else: merged.append((s0, e0))
pslots = [(s0 * scale, e0 * scale) for s0, e0 in merged]
if CLEAN: pslots = [tuple(x) for x in json.load(open(os.path.join(IN, 'slots_clean.json')))]
print('patrick slots', len(pslots))
CF = os.path.join(IN, 'patrick_call_clean.flac') if CLEAN else os.path.join(REPO, 'assets/owen/patrick_call.flac')
call = sf.read(CF, dtype='float32')[0]
csr = sf.info(CF).samplerate
if call.ndim > 1: call = call.mean(1)
if csr != SR:
    sf.write('/tmp/_c.wav', call, csr); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_c.wav', '-ar', str(SR), '/tmp/_c2.wav']); call = sf.read('/tmp/_c2.wav', dtype='float32')[0]
N = int(T * SR) + SR; vtrack = np.zeros(N, np.float32); vtrack[:len(voice)] = voice[:N]
ptrack = np.zeros(N, np.float32)
vr = np.sqrt(np.mean(voice[np.abs(voice) > 0.02] ** 2))
cr = np.sqrt(np.mean(call[np.abs(call) > 0.02] ** 2)); callg = call / cr * vr * 1.25
for s, e in pslots:
    a, b = max(0, int((s - 0.03) * SR)), int((e + 0.05) * SR); f = int(0.015 * SR)
    env = np.ones(b - a, np.float32); env[:f] = np.linspace(1, 0, f); env[f:] = 0
    vtrack[a:b] *= env; vtrack[b:b + f] *= np.linspace(0, 1, f)
    nc = 1 if CLEAN else max(1, int(round((e - s) / 0.8)))
    for c in range(nc):
        i = int((s + c * (e - s) / nc) * SR); seg = callg[:N - i]; ptrack[i:i + len(seg)] += seg
mixv = vtrack + ptrack

# ---------- bed ----------
if WITH_MUSIC:
    m = sf.read(os.path.join(IN, 'music.flac'), dtype='float32')[0]; msr = sf.info(os.path.join(IN, 'music.flac')).samplerate
    if m.ndim > 1: m = m.mean(1)
    if msr != SR:
        sf.write('/tmp/_m.wav', m, msr); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_m.wav', '-ar', str(SR), '/tmp/_m2.wav']); m = sf.read('/tmp/_m2.wav', dtype='float32')[0]
    if abs(scale - 1) > 0.005:
        sf.write('/tmp/_m.wav', m, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_m.wav', '-filter:a', f'atempo={1/scale:.5f}', '/tmp/_m3.wav']); m = sf.read('/tmp/_m3.wav', dtype='float32')[0]
    bed = np.zeros(N, np.float32); bed[:min(N, len(m))] = m[:N]
    if len(m) < N:  # loop the music to cover the end
        k = len(m)
        while k < N: n2 = min(len(m), N - k); bed[k:k + n2] = m[:n2]; k += n2
    br = np.sqrt(np.mean(bed[np.abs(bed) > 0.005] ** 2)) + 1e-6; bed = bed / br * vr * 10 ** (-16 / 20)
    fe = int(1.0 * SR); bed[int(T * SR) - fe:int(T * SR)] *= np.linspace(1, 0, fe)
    mix = mixv + bed
else:
    mix = mixv
mix = mix[:int(T * SR)]
sf.write('/tmp/_mix2.wav', mix / max(1.0, float(np.max(np.abs(mix)))) * 0.95, SR)

# ---------- captions ----------
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'; _fc = {}
def font(sz):
    if sz not in _fc:
        f = ImageFont.truetype(FONT, sz)
        try: f.set_variation_by_name('Black')
        except Exception: pass
        _fc[sz] = f
    return _fc[sz]
YEL = (255, 222, 0); K = (0, 0, 0); WH = (255, 255, 255); RED = (230, 30, 40)
caps = []
disp = []
for k, txt in UNITS:
    for x in re.findall(r"[\w$'’]+[!?]?", txt):
        if norm(x): disp.append(x)
assert len(disp) == len(script), (len(disp), len(script))
tim = [None] * len(script)
for i in range(len(script)):
    if i in s2w: tim[i] = wt[s2w[i]][1]
for i in range(len(script)):
    if tim[i] is None:
        pj = max([j for j in range(i) if tim[j] is not None], default=None); nj = min([j for j in range(i + 1, len(script)) if tim[j] is not None], default=None)
        a0 = tim[pj] if pj is not None else 0.0; b0 = tim[nj] if nj is not None else a0 + 0.4
        tim[i] = a0 + (b0 - a0) * 0.5
def in_slot(t): return any(s0 - 0.05 <= t * scale <= e0 + 0.05 for s0, e0 in pslots)
for i, w in enumerate(disp):
    if script[i] == 'patrick': continue
    s2 = tim[i] * scale; e2 = (tim[i + 1] * scale if i + 1 < len(tim) else s2 + 0.5); e2 = min(max(e2, s2 + 0.12), s2 + 1.2)
    if in_slot(tim[i]): continue
    caps.append((s2, e2, w.upper().replace("’", "'"), 'T'))
for s0, e0 in pslots: caps.append((s0, max(e0, s0 + 0.7), 'PATRICK!', 'P'))
caps.sort()
if os.environ.get('DRY'):
    print('slots', [(round(a,2),round(b,2)) for a,b in pslots]); print('units', {k: round(dur[k],2) for k in order}); sys.exit()
def caption(img, tt):
    cur = [c for c in caps if c[0] <= tt < c[1]]
    if not cur: return img
    s0, s1, w, kind = cur[-1]; sc = 0.85 + 0.15 * min(1.0, (tt - s0) / 0.08)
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
_files = {k: sorted(os.listdir(os.path.join(FR, k))) for k in order}
def frame_at(tt):
    k = order[-1]
    for kk in order:
        if starts[kk] <= tt < ends[kk]: k = kk; break
    fl = _files[k]; loc = (tt - starts[k]) / max(0.05, dur[k]); rate = len(fl) / FPS / max(0.05, dur[k])
    n = min(len(fl) - 1, int((tt - starts[k]) * FPS * 1.5) if rate > 1.5 else int(loc * len(fl)))
    im = cv2.imread(os.path.join(FR, k, fl[n])); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(im, (0, 0), 2.0); return cv2.addWeighted(im, 1.35, bl, -0.35, 0)
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '/tmp/_pv2.mp4'], stdin=subprocess.PIPE)
for fi in range(int(T * FPS)):
    tt = fi / FPS; im = frame_at(tt)
    for (s0, e0) in pslots:
        if s0 <= tt < s0 + 0.3:
            a = 1 - (tt - s0) / 0.3; dx, dy = int(14 * a * math.sin(tt * 90)), int(10 * a * math.cos(tt * 70))
            im = cv2.warpAffine(im, np.float32([[1.04, 0, dx - W * 0.02], [0, 1.04, dy - H * 0.02]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    proc.stdin.write(caption(im, tt).tobytes())
proc.stdin.close(); proc.wait()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_pv2.mp4', '-i', '/tmp/_mix2.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT])
json.dump(dict(starts=starts, dur=dur, T=T, pslots=pslots), open(os.path.join(HERE, 'timing_v2.json'), 'w'))
print('wrote', OUT)

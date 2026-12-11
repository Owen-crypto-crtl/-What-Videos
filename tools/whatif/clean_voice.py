# Clean the converted voice: exact Patrick-shout slots from energy bursts, gate out babble in pauses, denoise + EQ.
import json, os, subprocess, numpy as np, soundfile as sf, librosa, noisereduce as nr
IN = os.environ.get('OVC', '/home/claude/ovc'); SR = 44100
t = json.load(open(os.path.join(os.path.dirname(__file__), 'timing_v2.json')))
slots = t['pslots']
v16, _ = librosa.load(os.path.join(IN, 'vocals.flac'), sr=16000)
hop = 160; r = librosa.feature.rms(y=v16, frame_length=400, hop_length=hop)[0]; db = 20 * np.log10(r + 1e-5)
fr = lambda s: int(s * 16000 / hop); ts = lambda i: i * hop / 16000
def bursts(a, b, thr=-30, gap=0.15, minlen=0.32):
    i0, i1 = max(0, fr(a)), min(len(db), fr(b)); on = db[i0:i1] > thr; out = []; i = 0
    while i < len(on):
        if on[i]:
            j = i; last = i
            while j < len(on) and (on[j] or (j - last) * hop / 16000 < gap):
                if on[j]: last = j
                j += 1
            if ts(last - i) >= minlen: out.append((ts(i0 + i), ts(i0 + last) + 0.03))
            i = j
        else: i += 1
    return out
new = []
for s, e in slots:
    bs = bursts(s - 0.15, e + 0.35)
    if not bs: new.append((s, e)); continue
    if e - s < 1.25: bs = [max(bs, key=lambda x: x[1] - x[0])]   # single Patrick: the strongest burst
    bs = [(max(a0, s - 0.15), min(b0, e + 0.2, max(a0, s - 0.15) + 0.9)) for a0, b0 in bs]
    new.extend(bs)
new = sorted(new); print('slots', [(round(a, 2), round(b, 2)) for a, b in new])
# voice (Fable) at 44.1k
y, vsr = sf.read(os.path.join(IN, 'voice_fable.flac'), dtype='float32')
if y.ndim > 1: y = y.mean(1)
y = librosa.resample(y, orig_sr=vsr, target_sr=SR)
# gate: speech activity from the separated vocals (before conversion), 120 ms hangover, 20 ms fades
act = db > -40
k = int(0.12 * 16000 / hop); act = np.convolve(act.astype(float), np.ones(2 * k + 1), 'same') > 0
for a, b in new: act[max(0, fr(a - 0.05)):fr(b + 0.06)] = False      # Patrick shouts are replaced by the real call
g = np.interp(np.arange(len(y)) / SR, np.arange(len(act)) * hop / 16000, act.astype(float))
g = np.convolve(g, np.ones(int(0.02 * SR)) / int(0.02 * SR), 'same')
y = y * g[:len(y)]
# light denoise on what's left
y = nr.reduce_noise(y=y, sr=SR, stationary=True, prop_decrease=0.6)
sf.write('/tmp/_vg.wav', y, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_vg.wav', '-af',
    'highpass=f=80,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=8000:t=q:w=1:g=1.5,deesser=i=0.4,'
    'acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,alimiter=limit=0.9',
    '-ar', str(SR), os.path.join(IN, 'voice_clean.flac')])
# Patrick call cleanup (phone-recorded)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/home/claude/-what-videos/assets/owen/patrick_call.flac', '-af',
    'highpass=f=110,afftdn=nf=-30,equalizer=f=2800:t=q:w=1:g=2,acompressor=threshold=-18dB:ratio=3:makeup=2',
    '-ar', str(SR), os.path.join(IN, 'patrick_call_clean.flac')])
json.dump(new, open(os.path.join(IN, 'slots_clean.json'), 'w'))
print('done')

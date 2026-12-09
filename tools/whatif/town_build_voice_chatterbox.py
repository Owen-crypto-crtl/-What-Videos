# In this town v2 — Chatterbox (emotion) clips, one per phrase.
import json, subprocess, zipfile, numpy as np, soundfile as sf, os
SR = 24000
os.makedirs('cb', exist_ok=True)
zipfile.ZipFile('/home/claude/-what-videos/assets/voices/cb_town.zip').extractall('cb')
def load(k):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'cb/{k}.mp3', '-ar', str(SR), '-ac', '1', f'cb/{k}.wav'], check=True)
    a, _ = sf.read(f'cb/{k}.wav', dtype='float32')
    idx = np.where(np.abs(a) > 0.012)[0]
    return a[max(0, idx[0] - 240): idx[-1] + 1200] if len(idx) else a
def fx(x, chain):
    sf.write('_i.wav', x, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '_i.wav', '-af', chain, '-ar', str(SR), '_o.wav'], check=True)
    y, _ = sf.read('_o.wav', dtype='float32'); return y
C = {k: load(k) for k in [f[:-4] for f in os.listdir('cb') if f.endswith('.mp3')]}
C['f3'] = fx(C['f3'], 'volume=1.8,aecho=0.8:0.5:40:0.15,alimiter=limit=0.95')
w = C['h2'].copy(); k = int(len(w) * 0.55); t = np.arange(len(w) - k) / SR
w[k:] = 0.45 * np.sin(2 * np.pi * 1000 * t)
C['h2'] = fx(w, 'volume=1.8,aecho=0.8:0.5:50:0.2,alimiter=limit=0.95')
LINES = [
 (['a1', 'a2'], [.1, .5], "In this town, | your phone battery is your actual life.", "battery", "t1", None),
 (['b1', 'b2', 'b3'], [.3, .2, .5], "Hit zero percent? | You're gone. | Deleted.", "Deleted.", "t2", "0% = GONE"),
 (['c1', 'c2', 'c3'], [.25, .25, .5], "So nobody doomscrolls. | My grandma hasn't opened Candy Crush since 2019. | Respect.", "2019.", "t3", None),
 (['d1', 'd2', 'd3'], [.2, .35, .5], "And me? | Two percent. | My hands are literally shaking.", "Two", "t4", "2% BATTERY"),
 (['e1', 'e2'], [.25, .5], "Then the prettiest girl in town walks up. | Can I get your number?", "prettiest", "t5", None),
 (['f1', 'f2', 'f3'], [.15, .35, .5], "I go to type it... | and my screen goes black. | Oh, you have GOT to be SHITTING me!", "SHITTING", "t6", None),
 (['g1', 'g2', 'g3'], [.25, .2, .45], "Then I see it. | One charger. | Glowing in the park like a side quest.", "charger.", "t7", None),
 (['h1', 'h2'], [.2, .45], "The whole town saw it too. | WHAT THE F#@K?!", "F#@K?!", "t8", None),
 (['i1', 'i2'], [.2, .45], "I have never run that fast in my life. | Deadass.", "fast", "t9", None),
 (['j1', 'j2', 'j3', 'j4', 'j5'], [.2, .2, .15, .3, .5], "I got there first. | Plugged in. | One percent. | Ten. | I could breathe again.", "Ten.", "t10", None),
 (['k1', 'k2', 'k3'], [.3, .2, .5], "Then I had an idea. | I started renting it out. | Five dollars a percent.", "Five", "t11", "$5 PER 1%"),
 (['l1', 'l2', 'l3', 'l4'], [.3, .25, .25, .5], "Two weeks later? | Richest guy in town. | Even the mayor is paying me. | Main character energy.", "Richest", "t12", "2 WEEKS LATER"),
 (['m1', 'm2', 'm3', 'm4'], [.2, .4, .2, .5], "Then she texts me. | Hey, can I borrow your charger? | Sorry, gorgeous. | Five dollars a percent.", "gorgeous.", "t13", None),
 (['n1'], [.15], "Because in this town...", "town...", "t14", None),
]
durs = []; segs = []
for i, (keys, pauses, text, *_r) in enumerate(LINES):
    caps = [x.strip() for x in text.split('|')]; out = []; pos = 0; ls = []
    for key, pz, cap in zip(keys, pauses, caps):
        a = C[key]; ls.append((cap, pos / SR, len(a) / SR)); out.append(a); pos += len(a)
        z = int(pz * SR); out.append(np.zeros(z, np.float32)); pos += z
    x = np.concatenate(out); sf.write(f'raw{i}.wav', x, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'raw{i}.wav', '-af', 'highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120', '-ar', str(SR), f'l{i}.wav'], check=True)
    durs.append(len(x) / SR); segs.append(ls)
json.dump({'durs': durs, 'sr': SR, 'segs': segs}, open('durs.json', 'w'))
open('lines.py', 'w').write('LINES = [\n' + ''.join(f' ({t!r}, {k!r}, {s!r}, None, {l!r}),\n' for _k, _p, t, k, s, l in LINES) + ']\n')
print(round(sum(durs), 1))

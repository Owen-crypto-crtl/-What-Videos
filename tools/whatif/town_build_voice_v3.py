# Town v3 voice: whole-line Chatterbox takes (natural flow), voice polish. Usage: python3 build_voice3.py mi|df
import json, subprocess, zipfile, sys, re, numpy as np, soundfile as sf, os
TAG = sys.argv[1]; SR = 24000
os.makedirs('cb3', exist_ok=True)
zipfile.ZipFile('/home/claude/-what-videos/assets/voices/cb_town_v3.zip').extractall('cb3')
POLISH = 'highpass=f=85,equalizer=f=200:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,equalizer=f=7000:t=q:w=2:g=-2,acompressor=threshold=-20dB:ratio=3:attack=6:release=90'
def load(k, extra=''):
    chain = POLISH + (',' + extra if extra else '')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'cb3/{TAG}_{k}.mp3', '-af', chain, '-ar', str(SR), '-ac', '1', '_c.wav'], check=True)
    a, _ = sf.read('_c.wav', dtype='float32')
    idx = np.where(np.abs(a) > 0.01)[0]
    return a[max(0, idx[0] - 240): idx[-1] + 1500] if len(idx) else a
L = {k: load(k) for k in ['L0','L1','L2','L3','L4','L5','L6','L7','L8','L9','L10','L11','L12','L13']}
S5 = load('S5', 'volume=1.5,alimiter=limit=0.95')
w = load('S7'); k = int(len(w) * 0.55); t = np.arange(len(w) - k) / SR
w[k:] = 0.4 * np.sin(2 * np.pi * 1000 * t); S7 = w
TXT = {'L0': "In this town, your phone battery is your actual life.", 'L1': "Hit zero percent? You're gone. Deleted.",
 'L2': "So nobody doomscrolls. My grandma hasn't opened Candy Crush since 2019. Respect.", 'L3': "And me? Two percent. My hands are literally shaking.",
 'L4': "Then the prettiest girl in town walks up. Can I get your number?", 'L5': "I go to type it... and my screen goes black.",
 'L6': "Then I see it. One charger. Glowing in the park like a side quest.", 'L7': "The whole town saw it too.",
 'L8': "I have never run that fast in my life. Deadass.", 'L9': "I got there first. Plugged in. One percent. Ten. I could breathe again.",
 'L10': "Then I had an idea. I started renting it out. Five dollars a percent.", 'L11': "Two weeks later? Richest guy in town. Even the mayor is paying me. Main character energy.",
 'L12': "Then she texts me. Hey, can I borrow your charger? Sorry, gorgeous. Five dollars a percent.", 'L13': "Because in this town..."}
SHOTS = [(['L0'], "battery", "t1", None), (['L1'], "Deleted.", "t2", "0% = GONE"), (['L2'], "2019.", "t3", None), (['L3'], "Two", "t4", "2% BATTERY"),
 (['L4'], "prettiest", "t5", None), (['L5', 'S5'], "SHITTING", "t6", None), (['L6'], "charger.", "t7", None), (['L7', 'S7'], "F#@K?!", "t8", None),
 (['L8'], "fast", "t9", None), (['L9'], "Ten.", "t10", None), (['L10'], "Five", "t11", "$5 PER 1%"), (['L11'], "Richest", "t12", "2 WEEKS LATER"),
 (['L12'], "gorgeous.", "t13", None), (['L13'], "town...", "t14", None)]
CLIP = dict(L, S5=S5, S7=S7); TXT['S5'] = "Oh, you have GOT to be SHITTING me!"; TXT['S7'] = "WHAT THE F#@K?!"
def sentences(s): return [x for x in re.split(r'(?<=[.?!])\s+', s) if x]
durs = []; segs = []; lines = []
for i, (keys, kw, shot, lab) in enumerate(SHOTS):
    out = []; pos = 0; ls = []; caps = []
    for key in keys:
        a = CLIP[key]; parts = sentences(TXT[key]); tot = sum(len(p) for p in parts)
        p0 = pos
        for p in parts:
            d = len(a) / SR * len(p) / tot; ls.append((p, p0 / SR, d)); p0 += int(d * SR); caps.append(p)
        out.append(a); pos += len(a)
        z = int(0.3 * SR); out.append(np.zeros(z, np.float32)); pos += z
    x = np.concatenate(out); sf.write(f'l{i}.wav', x, SR)
    durs.append(len(x) / SR); segs.append(ls); lines.append((' | '.join(caps), kw, shot, None, lab))
json.dump({'durs': durs, 'sr': SR, 'segs': segs}, open('durs.json', 'w'))
open('lines.py', 'w').write('LINES = [\n' + ''.join(f' {l!r},\n' for l in lines) + ']\n')
print(round(sum(durs), 1))

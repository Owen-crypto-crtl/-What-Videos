import json, subprocess, numpy as np, soundfile as sf
SR = 24000
def load(f): a, _ = sf.read(f + '.wav', dtype='float32'); return a
P1, P2, P3, NAH = load('town_p1'), load('town_p2'), load('town_p3'), load('fable_nah')
def cut(a, s, d, pad=0.06): return a[max(0, int((s - pad) * SR)): int((s + d + pad) * SR)].copy()
A = [(0.22, 0.68), (1.3, 1.72), (3.7, 0.8), (5.02, 0.38), (5.88, 0.24), (6.72, 1.0), (8.22, 0.76), (9.48, 3.16), (13.08, 0.3), (13.88, 0.9), (15.28, 0.72), (16.48, 1.06), (17.94, 0.76)]
B = [(0.24, 0.22), (0.96, 1.34), (2.78, 0.28), (3.58, 0.48), (4.6, 0.58), (5.62, 0.98), (7.1, 0.96), (8.58, 1.22), (10.32, 0.8), (11.6, 0.4), (12.46, 0.62), (13.58, 0.26), (14.28, 0.28)]
C = [(0.18, 0.98), (1.64, 1.18), (3.4, 1.04), (4.96, 0.68), (6.18, 1.18), (7.82, 1.0), (9.32, 0.54), (10.28, 1.08), (11.86, 0.98), (13.36, 1.14), (14.96, 0.8)]
a = [cut(P1, *x) for x in A]; b = [cut(P2, *x) for x in B]; c = [cut(P3, *x) for x in C]
def fx(x, chain):
    sf.write('_i.wav', x, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '_i.wav', '-af', chain, '-ar', str(SR), '_o.wav'], check=True)
    y, _ = sf.read('_o.wav', dtype='float32'); return y
nah = fx(cut(NAH, 0.22, 0.46, 0.1), 'rubberband=tempo=0.62:pitch=1.22:formant=preserved,volume=2.2,aecho=0.8:0.6:60:0.25,alimiter=limit=0.95')
damn = fx(b[2], 'rubberband=tempo=0.85:pitch=1.12:formant=preserved,volume=2.0,alimiter=limit=0.95')
poof = fx(a[4], 'volume=1.4')
# (clips with pauses, caption text, key word, shot, counter, label)
LINES = [
 ([(a[0], .1), (a[1], .5)], "In this town, | your phone battery is your actual life.", "battery", "t1", None, None),
 ([(a[2], .3), (a[3], .2), (poof, .5)], "Hit zero percent? | You're gone. | Poof.", "Poof.", "t2", None, "0% = GONE"),
 ([(a[5], .2), (a[6], .25), (a[7], .5)], "So nobody scrolls. | Nobody games. | My grandma has been on airplane mode since 2019.", "2019.", "t3", None, None),
 ([(a[8], .2), (a[9], .3), (a[10], .5)], "And me? | I'm on two percent. | Lowkey sweating.", "two", "t4", None, "2% BATTERY"),
 ([(a[11], .25), (a[12], .5)], "Then my crush walks up. | Can I get your number?", "crush", "t5", None, None),
 ([(b[0], .15), (b[1], .25), (damn, .5)], "Bro. | I can't even open my keyboard. | DAMN!", "DAMN!", "t6", None, None),
 ([(b[3], .25), (b[4], .2), (b[5], .45)], "Then I see it. | One charger. | In the middle of the park.", "charger.", "t7", None, None),
 ([(b[6], .2), (nah, .4)], "Everybody saw it too. | OH, HELL NAH!", "NAH!", "t8", None, None),
 ([(b[7], .4)], "I ran like my rent was due.", "ran", "t9", None, None),
 ([(b[8], .2), (b[9], .2), (b[10], .15), (b[11], .15), (b[12], .5)], "I got there first. | Plugged in. | One percent. | Two. | Ten.", "Ten.", "t10", None, None),
 ([(c[0], .3), (c[1], .2), (c[2], .5)], "And then I had an idea. | I started charging people. | Five dollars a percent.", "Five", "t11", None, "$5 PER 1%"),
 ([(c[3], .3), (c[4], .25), (c[5], .2), (c[6], .5)], "Two weeks later? | I'm the richest guy in town. | Even the mayor pays me. | No cap.", "richest", "t12", None, "2 WEEKS LATER"),
 ([(c[7], .2), (c[8], .35), (c[9], .5)], "Then my crush texts me. | Can I borrow your charger? | That's five dollars, twin.", "twin.", "t13", None, None),
 ([(c[10], .15)], "Because in this town...", "town...", "t14", None, None),
]
durs = []; segs = []
for i, (parts, text, *_r) in enumerate(LINES):
    caps = [x.strip() for x in text.split('|')]; out = []; pos = 0; ls = []
    for (clip, pause), cap in zip(parts, caps):
        ls.append((cap, pos / SR, len(clip) / SR)); out.append(clip); pos += len(clip)
        z = int(pause * SR); out.append(np.zeros(z, np.float32)); pos += z
    x = np.concatenate(out); sf.write(f'raw{i}.wav', x, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'raw{i}.wav', '-af', 'highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120', '-ar', str(SR), f'l{i}.wav'], check=True)
    durs.append(len(x) / SR); segs.append(ls)
json.dump({'durs': durs, 'sr': SR, 'segs': segs}, open('durs.json', 'w'))
open('lines.py', 'w').write('LINES = [\n' + ''.join(f' ({t!r}, {k!r}, {s!r}, {c!r}, {l!r}),\n' for _p, t, k, s, c, l in LINES) + ']\n')
print(round(sum(durs), 1))

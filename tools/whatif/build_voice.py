# Assemble the Fable (TTSMaker) narration into per-line clips for the Space compositor.
import json, subprocess, numpy as np, soundfile as sf
SR = 24000
def load(f): a, _ = sf.read(f + '.wav', dtype='float32'); return a
P1, P2, P3, NAH = load('fable_p1'), load('fable_p2'), load('fable_p3'), load('fable_nah')
def cut(a, s, d, pad=0.06): return a[max(0, int((s - pad) * SR)): int((s + d + pad) * SR)].copy()
seg = {
 'q1': cut(P1, 0.22, 1.68), 'q2': cut(P1, 2.2, 0.68), 'door': cut(P1, 3.38, 0.78), 'zero': cut(P1, 4.62, 0.86),
 'air': cut(P1, 5.98, 1.48), 'hold': cut(P1, 7.96, 0.7), 'real': cut(P1, 9.36, 0.4), 'pop': cut(P1, 10.28, 0.96),
 'five': cut(P1, 11.74, 0.72), 'boil': cut(P1, 12.96, 1.74), 'heat': cut(P1, 15.22, 0.64), 'press': cut(P1, 16.4, 0.8),
 'shit': cut(P2, 0.22, 0.4), 'lowkey': cut(P2, 1.3, 0.86), 'ten': cut(P2, 2.64, 0.7), 'swell': cut(P2, 3.82, 1.08),
 'butnah': cut(P2, 5.42, 0.38), 'explode': cut(P2, 5.98, 0.8), 'damn': cut(P2, 7.28, 1.32), 'fifteen': cut(P2, 9.12, 0.84),
 'dark': cut(P2, 10.44, 0.94), 'wtf': cut(P2, 11.9, 0.44), 'cooked': cut(P2, 12.88, 0.46), 'y1966': cut(P2, 13.84, 1.28),
 'nasa': cut(P2, 15.46, 2.16),
 'memory': cut(P3, 1.62, 0.68), 'spit': cut(P3, 2.8, 0.54), 'bubbling': cut(P3, 3.64, 0.78), 'team': cut(P3, 4.94, 1.28),
 'woke': cut(P3, 6.74, 0.52), 'nocap': cut(P3, 7.66, 0.66), 'fine': cut(P3, 8.5, 0.54), 'after': cut(P3, 9.52, 1.48),
 'noback': cut(P3, 11.54, 0.84), 'so': cut(P3, 13.0, 0.3), 'door2': cut(P3, 13.78, 0.8), 'twin': cut(P3, 15.08, 1.06),
 'hellnah': cut(NAH, 0.22, 0.46, 0.1),
}
def fx(a, chain):
    sf.write('_i.wav', a, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '_i.wav', '-af', chain, '-ar', str(SR), '_o.wav'], check=True)
    b, _ = sf.read('_o.wav', dtype='float32'); return b
# belted shouts: stretch, pitch up, louder, a little room echo
seg['hellnah'] = fx(seg['hellnah'], 'rubberband=tempo=0.62:pitch=1.22:formant=preserved,volume=2.2,aecho=0.8:0.6:60:0.25,alimiter=limit=0.95')
seg['shit'] = fx(seg['shit'], 'rubberband=tempo=0.8:pitch=1.18:formant=preserved,volume=2.0,aecho=0.8:0.6:50:0.2,alimiter=limit=0.95')
# "WHAT THE HECK" -> keep "what the", bleep the last word
w = seg['wtf']; k = int(len(w) * 0.58)
t = np.arange(len(w) - k) / SR
w[k:] = 0.45 * np.sin(2 * np.pi * 1000 * t)
seg['wtf'] = fx(w, 'volume=1.6,alimiter=limit=0.95')
seg['damn'] = fx(seg['damn'], 'volume=1.25')

# (key list, caption text per part) per line, with pause after each part
LINES = [
 ([('q1', 0.25), ('q2', 0.6)], "What happens if you step into space... | with no suit?", "space...", "s1", None, None),
 ([('door', 0.25), ('hellnah', 0.35), ('zero', 0.8), ('air', 0.4)], "The door opens. | Oh, hell nah! | Zero seconds. | The air rushes out of your lungs.", "nah!", "s2", 0, None),
 ([('hold', 0.25), ('real', 0.25), ('pop', 0.45)], "Don't hold your breath. | For real. | That could pop your lungs.", "breath.", "s3", 2, None),
 ([('five', 0.8), ('boil', 0.3), ('heat', 0.25), ('press', 0.3), ('shit', 0.3), ('lowkey', 0.45)], "Five seconds... | The spit on your tongue starts to boil. | Not from heat. | From zero pressure. | OH SHIT! | Lowkey terrifying.", "boil.", "s4", 5, None),
 ([('ten', 0.8), ('swell', 0.3), ('butnah', 0.05), ('explode', 0.3), ('damn', 0.45)], "Ten seconds... | Your body starts to swell. | But nah, | you won't explode. | Your skin is too damn strong.", "swell.", "s5", 10, None),
 ([('fifteen', 0.8), ('dark', 0.35), ('wtf', 0.3), ('cooked', 0.6)], "Fifteen seconds... | Everything goes dark. | WHAT THE F#@K?! | You're cooked.", "dark.", "s6", 15, None),
 ([('y1966', 0.15), ('nasa', 0.4), ('memory', 0.45), ('spit', 0.15), ('bubbling', 0.5)], "In 1966, | this actually happened to a NASA test subject. | His last memory? | His spit... | bubbling on his tongue.", "1966,", "s7", None, "1966 · NASA"),
 ([('team', 0.25), ('woke', 0.35), ('nocap', 0.15), ('fine', 0.55)], "His team got him back in time. | He woke up. | And no cap... | he was fine.", "fine.", "s8", None, "SAVED · 87 SEC"),
 ([('after', 0.2), ('noback', 0.55)], "But after about two minutes out there... | there's no coming back.", "two", "s6", 120, None),
 ([('so', 0.35), ('door2', 0.3), ('twin', 0.1)], "So. | Would you open the door? | Or stay inside, twin?", "door?", "s9", None, None),
]
durs = []; segs = []
for i, (parts, text, *_rest) in enumerate(LINES):
    caps = [c.strip() for c in text.split('|')]
    out = []; pos = 0; ls = []
    for (key, pause), cap in zip(parts, caps):
        a = seg[key]; ls.append((cap, pos / SR, len(a) / SR)); out.append(a); pos += len(a)
        z = int(pause * SR); out.append(np.zeros(z, np.float32)); pos += z
    a = np.concatenate(out); sf.write(f'raw{i}.wav', a, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'raw{i}.wav', '-af', 'highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120', '-ar', str(SR), f'l{i}.wav'], check=True)
    durs.append(len(a) / SR); segs.append(ls)
json.dump({'durs': durs, 'sr': SR, 'segs': segs}, open('durs.json', 'w'))
with open('lines.py', 'w') as f:
    f.write('LINES = [\n' + ''.join(f' ({t!r}, {k!r}, {s!r}, {c!r}, {l!r}),\n' for _p, t, k, s, c, l in LINES) + ']\n')
print(round(sum(durs), 1))

# Music bed + sound effects, mixed under the voice with ducking, loudnorm -14 LUFS.
import json, subprocess
import numpy as np, soundfile as sf
SR = 44100
TL = json.load(open("timeline.json"))
TOTAL = TL[-1]["end"] + 0.25
N = int(TOTAL * SR)
rng = np.random.default_rng(3)
t = np.arange(N) / SR
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)

def add(buf, sig, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if i < N: buf[i:j] += sig[: j - i] * g

def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = int(a * SR); e[:na] = np.linspace(0, 1, na)
    e *= np.exp(-np.arange(n) / (r * SR)); return e

def kick():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    f = 120 * np.exp(-tt * 18) + 45
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.18)).astype(np.float32)
def hat():
    n = int(0.05 * SR); x = rng.standard_normal(n); x = np.diff(x, prepend=0)
    return (x * env(n, 0.001, 0.015) * 0.25).astype(np.float32)
def snare():
    n = int(0.2 * SR); x = rng.standard_normal(n) * env(n, 0.001, 0.06)
    tt = np.arange(n) / SR; x += np.sin(2 * np.pi * 190 * tt) * env(n, 0.001, 0.05)
    return (x * 0.35).astype(np.float32)
def bass(freq, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.tanh(2 * np.sin(2 * np.pi * freq * tt)) * env(n, 0.005, dur * 0.7) * 0.5).astype(np.float32)
def pad(freqs, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.003 * tt) for f in freqs)
    e = np.minimum(1, np.minimum(tt / 0.4, (dur - tt) / 0.4)); return (x * e * 0.06).astype(np.float32)

# Section map: sad (start..m09), build (m09..m10), hype (m10..m13), tense (m13..m16), cool ending
start = {s["img"]: s["start"] for s in TL}
BPM = 140; beat = 60 / BPM
sad_end = start["m09"]; hype_start = start["m10"]; tense = start["m13"]; win = start["m16"]
# sad: soft pad + sparse kick
chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7], [164.8, 196, 246.9]]
i = 0; x = 0.0
while x < TOTAL:
    add(mus, pad(chords[i % 4], beat * 8), x, 1.0); i += 1; x += beat * 8
b = 0
while b * beat < TOTAL:
    tb = b * beat
    if tb < sad_end:
        if b % 8 == 0: add(mus, kick(), tb, 0.5)
        if b % 2 == 1: add(mus, hat(), tb, 0.4)
    elif tb < hype_start:
        add(mus, kick(), tb, 0.6); add(mus, hat(), tb + beat / 2, 0.6)
    elif tb < tense or tb >= win:
        if b % 4 in (0, 3): add(mus, kick(), tb, 0.8)
        if b % 4 == 2: add(mus, snare(), tb, 0.8)
        for h in range(4): add(mus, hat(), tb + h * beat / 4, 0.5 if h % 2 else 0.8)
        if b % 2 == 0: add(mus, bass([55, 55, 43.65, 49][(b // 8) % 4], beat * 1.8), tb, 0.8)
    b += 1
# tense: silence the beat, heartbeat
x = tense
while x < win:
    add(mus, kick(), x, 0.7); add(mus, kick(), x + 0.22, 0.45); x += 0.9

# SFX
def whoosh(d=0.35):
    n = int(d * SR); x = rng.standard_normal(n)
    tt = np.linspace(0, 1, n); e = np.sin(np.pi * tt) ** 2
    x = np.convolve(x, np.ones(30) / 30, "same"); return (x * e * 0.6).astype(np.float32)
def boom():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (60 * np.exp(-tt * 3) + 30) * tt) * env(n, 0.003, 0.5) + rng.standard_normal(n) * env(n, 0.001, 0.08) * 0.3).astype(np.float32)
def scratch():
    n = int(0.45 * SR); tt = np.arange(n) / SR
    f = 600 + 500 * np.sin(2 * np.pi * 7 * tt)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.002, 0.2) * 0.15 + rng.standard_normal(n) * 0.05 * env(n, 0.002, 0.2)).astype(np.float32)
def chaching():
    n = int(0.7 * SR); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * tt) for f in (2093, 2637, 3136)) * env(n, 0.002, 0.25) * 0.15
    return x.astype(np.float32)
def rainbed(d):
    n = int(d * SR); x = rng.standard_normal(n); x = np.convolve(x, np.ones(6) / 6, "same")
    tt = np.arange(n) / SR; e = np.minimum(1, np.minimum(tt / 0.3, (d - tt) / 0.3)); return (x * e * 0.08).astype(np.float32)

for s in TL[1:]: add(sfx, whoosh(), s["start"] - 0.12, 0.5)
for s in TL:
    if s["img"] in ("m01", "m03", "m14", "m15"): add(sfx, rainbed(s["end"] - s["start"]), s["start"], 1.0)
add(sfx, boom(), start["m10"], 0.9)
add(sfx, scratch(), start["m08"], 0.8)
add(sfx, chaching(), start["m12"] + 0.2, 0.7)
add(sfx, boom(), start["m16"], 0.6)
# sting at very start (2-note brand jingle) — kept subtle
def tone(f, d):
    n = int(d * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * f * tt) * env(n, 0.003, 0.15) * 0.2).astype(np.float32)

v, vsr = sf.read("voice.wav", dtype="float32")
if vsr != SR:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voice.wav", "-ar", str(SR), "voice44.wav"], check=True)
    v, _ = sf.read("voice44.wav", dtype="float32")
vo = np.zeros(N, np.float32); vo[: min(N, len(v))] = v[:N]
# ducking
envv = np.convolve(np.abs(vo), np.ones(int(0.15 * SR)) / (0.15 * SR), "same")
duck = 1 - 0.55 * np.clip(envv / (envv.max() * 0.25 + 1e-9), 0, 1)
mix = vo * 1.0 + mus * 0.45 * duck + sfx * 0.6
mix = mix / (np.abs(mix).max() + 1e-9) * 0.9
sf.write("mix_raw.wav", mix, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "mix.wav"], check=True)
print("ok", TOTAL)

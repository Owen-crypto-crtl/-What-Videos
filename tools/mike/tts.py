# Free expressive TTS: Kokoro + per-segment speed / pitch (rubberband, formant preserved) / volume.
import json, subprocess, sys, re
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
sys.path.insert(0, '.')
from lines import SHOTS, VOICES

k = Kokoro("/home/claude/tts/kokoro.onnx", "/home/claude/tts/voices.bin")
SR = 24000

def bleep(dur):
    t = np.arange(int(SR * dur)) / SR
    return (0.35 * np.sin(2 * np.pi * 1000 * t)).astype(np.float32)

def synth(spk, text, speed, pitch, vol):
    parts = re.split(r"(\[BLEEP\])", text)
    out = []
    for p in parts:
        if p == "[BLEEP]":
            out.append(bleep(0.32)); continue
        p = p.strip()
        if not p: continue
        a, _ = k.create(p, voice=VOICES[spk], speed=speed, lang="en-us")
        idx = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, idx[0] - 200): idx[-1] + 600]
        sf.write("_x.wav", a, SR)
        r = 2 ** (pitch / 12)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "_x.wav", "-af",
                        f"rubberband=pitch={r}:formant=preserved,volume={vol}", "-ar", str(SR), "_y.wav"], check=True)
        b, _ = sf.read("_y.wav", dtype="float32")
        out.append(b)
    return np.concatenate(out)

timeline = []   # per shot: start, end, segments with word timings
audio = []; pos = 0
for img, segs in SHOTS:
    shot = {"img": img, "start": pos / SR, "segs": []}
    for spk, text, speed, pitch, vol, pause, tone in segs:
        a = synth(spk, text, speed, pitch, vol)
        st = pos / SR; d = len(a) / SR
        words = text.replace("[BLEEP]", "F#@K").split()
        w = np.array([len(x) + 2 for x in words], float); w = w / w.sum() * d
        t0 = st; wt = []
        for word, wd in zip(words, w):
            wt.append((word, t0, t0 + wd)); t0 += wd
        shot["segs"].append({"spk": spk, "text": text, "start": st, "end": st + d, "tone": tone, "words": wt})
        audio.append(a); pos += len(a)
        z = int(pause * SR); audio.append(np.zeros(z, np.float32)); pos += z
    shot["end"] = pos / SR
    timeline.append(shot)

v = np.concatenate(audio)
sf.write("voice_raw.wav", v, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voice_raw.wav", "-af",
                "highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120", "voice.wav"], check=True)
json.dump(timeline, open("timeline.json", "w"), indent=1)
print("total", pos / SR)

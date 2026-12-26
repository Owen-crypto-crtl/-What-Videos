# In This Town — narrator voice for a workdir (Kokoro bm_fable, offline).
# usage: python3 itt_voice.py <workdir> [voice] [lang]
# reads  lines.json {key: text}, optional speeds.json {key: speed}, pads.json {key: extra seconds after the line},
#        optional voice.json {"voice", "lang", "speed" (default line speed), "speed_mult" (applied to speeds.json), "semitones"}
# 15 Dec (Owen's cousin: voice sounds AI + boring): livelier default = bm_fable at 1.12x, +1.5 semitones (ffmpeg rubberband).
# writes vo/<key>.wav, durs.json, plan.json [{shot, line, dur}] (shot = line key; dur = voice + 0.3 s + pad)
import json, os, sys, subprocess
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

WD = sys.argv[1]; VOICE = sys.argv[2] if len(sys.argv) > 2 else 'bm_fable'; LANG = sys.argv[3] if len(sys.argv) > 3 else 'en-gb'
TTS = os.environ.get('TTS_DIR', '/home/claude/tts')   # folder holding kokoro.onnx + voices.bin
lines = json.load(open(f'{WD}/lines.json'))
speeds = json.load(open(f'{WD}/speeds.json')) if os.path.exists(f'{WD}/speeds.json') else {}
tts = json.load(open(f'{WD}/tts.json')) if os.path.exists(f'{WD}/tts.json') else {}   # spoken text overrides (captions keep lines.json)
cast = json.load(open(f'{WD}/voices.json')) if os.path.exists(f'{WD}/voices.json') else {}   # 19 Dec: per-line character voices {key: {voice, lang, speed, semitones}}
pads = json.load(open(f'{WD}/pads.json')) if os.path.exists(f'{WD}/pads.json') else {}
vc = json.load(open(f'{WD}/voice.json')) if os.path.exists(f'{WD}/voice.json') else {}
VOICE = vc.get('voice', VOICE); LANG = vc.get('lang', LANG); SEMI = vc.get('semitones', 0); MULT = vc.get('speed_mult', 1.0)
k = Kokoro(f'{TTS}/kokoro.onnx', f'{TTS}/voices.bin')
CB = vc.get('engine') == 'chatterbox'   # 21 Dec: voice B. Narrator lines come from vo_cb/ (made by cbx_voice.py); cast lines stay Kokoro.
F5 = vc.get('engine') == 'f5'           # 22 Dec: voice B in Afrikaans / Zulu / Xhosa (f5_voice.py, Sema Afro TTS)
if CB:
    subprocess.run(['/home/claude/cbx/venv/bin/python', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cbx_voice.py'), WD], check=True)
if F5:
    subprocess.run(['/home/claude/f5/venv/bin/python', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'f5_voice.py'), WD], check=True); CB = True
GAIN = {'calm': 0.85, 'hyped': 1.08, 'shock': 1.15}; EMO = json.load(open(f'{WD}/emo.json')) if os.path.exists(f'{WD}/emo.json') else {}
os.makedirs(f'{WD}/vo', exist_ok=True); durs = {}; plan = []
for key, text in lines.items():
    sp = speeds[key] * MULT if key in speeds else vc.get('speed', 1.03)
    cv = cast.get(key, {}); v_, l_, semi = cv.get('voice', VOICE), cv.get('lang', LANG), cv.get('semitones', SEMI); sp = cv.get('speed', sp)
    if CB and key not in cast:
        a, sr = sf.read(f'{WD}/vo_cb/{key}.wav', dtype='float32'); semi = 0
        if a.ndim > 1: a = a.mean(axis=1)
    else:
        a, sr = k.create(tts.get(key, text).replace('…', '...'), voice=v_, speed=sp, lang=l_)
    if semi:
        sf.write('/tmp/_v.wav', a, sr)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_v.wav', '-af', f'rubberband=pitch={2 ** (semi / 12):.5f}:pitchq=quality', '/tmp/_v2.wav'], check=True)
        a, sr = sf.read('/tmp/_v2.wav', dtype='float32')
    i = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, i[0] - 240): i[-1] + 1200]
    a = (a / max(1e-6, np.abs(a).max()) * min(0.98, 0.82 * GAIN.get(EMO.get(key), 1.0) if CB else 0.82)).astype(np.float32)   # calm lines quieter, shock lines louder
    sf.write(f'{WD}/vo/{key}.wav', a, sr); d = round(len(a) / sr, 2); durs[key] = d
    plan.append(dict(shot=key, line=key, dur=round(d + 0.3 + pads.get(key, 0.0), 2)))
json.dump(durs, open(f'{WD}/durs.json', 'w'))
json.dump(plan, open(f'{WD}/plan.json', 'w'), indent=0)
print(durs); print('total', round(sum(p['dur'] for p in plan), 2))

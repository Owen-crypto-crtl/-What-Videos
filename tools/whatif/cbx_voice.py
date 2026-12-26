# Voice B (Owen's pick, 21 Dec): Chatterbox clone of our narrator, with per-line emotion.
# Run with the Chatterbox venv:  /home/claude/cbx/venv/bin/python cbx_voice.py <workdir>
# reads lines.json {key: text}, optional tts.json {key: spoken text}, emo.json {key: level}, voices.json (skips cast lines)
# level: calm 0.35 | normal 0.6 | hyped 0.9 | shock 1.1  (number or name). Hyped/shock lines use cfg_weight 0.3 (faster, punchier).
# writes <workdir>/vo_cb/<key>.wav ; itt_voice.py picks them up when voice.json has "engine": "chatterbox".
import json, os, sys
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
import numpy as np, soundfile as sf, torch, voice_fx
from chatterbox.tts import ChatterboxTTS
WD = sys.argv[1]
REF = os.environ.get('CBX_REF') or next((p for p in ('/home/claude/cbx/ref.wav', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/voices/narrator_ref.wav')) if os.path.exists(p)))
LEVELS = {'calm': 0.35, 'normal': 0.6, 'hyped': 0.9, 'shock': 1.1}
lines = json.load(open(f'{WD}/lines.json'))
tts = json.load(open(f'{WD}/tts.json')) if os.path.exists(f'{WD}/tts.json') else {}
emo = json.load(open(f'{WD}/emo.json')) if os.path.exists(f'{WD}/emo.json') else {}
cast = json.load(open(f'{WD}/voices.json')) if os.path.exists(f'{WD}/voices.json') else {}
torch.manual_seed(7)
m = ChatterboxTTS.from_pretrained(device='cpu')
os.makedirs(f'{WD}/vo_cb', exist_ok=True)
for key, text in lines.items():
    out = f'{WD}/vo_cb/{key}.wav'
    if key in cast or os.path.exists(out):
        continue
    lv = emo.get(key, 'normal'); ex = LEVELS.get(lv, lv) if isinstance(lv, str) else float(lv)
    cfg = 0.3 if ex >= 0.85 else 0.5
    # 26 Dec: 3 takes with rising energy; keep the liveliest one that isn't rushed or rambling, then widen its tone (voice_fx.py)
    takes = []
    for i in range(int(os.environ.get('TAKES', 3))):
        torch.manual_seed(7 + 13 * i)
        w = m.generate(tts.get(key, text).replace('…', '...'), audio_prompt_path=REF, exaggeration=ex + 0.12 * i, cfg_weight=cfg)
        a = w.squeeze().numpy(); on = np.where(np.abs(a) > 0.01)[0]
        if len(on): a = a[on[0]:on[-1] + int(0.05 * m.sr)]; takes.append((voice_fx.spread(a, m.sr), len(a) / m.sr, a))
    n = len(tts.get(key, text)); lo, hi = n / 20, n / 11 + 0.45      # natural length for this many letters: longer = stutter/ramble, shorter = swallowed words
    ok = [t for t in takes if lo <= t[1] <= hi] or [min(takes, key=lambda t: abs(t[1] - (lo + hi) / 2))]
    best = max(ok, key=lambda t: min(t[0], 14)); a = voice_fx.express(best[2], m.sr, lv if lv in voice_fx.STYLE else 'normal')
    sf.write(out, a, m.sr)
    print(key, lv, 'takes', [(round(t[0], 1), round(t[1], 2)) for t in takes], '-> spread', round(voice_fx.spread(a, m.sr), 1), flush=True)

# Voice B (Owen's pick, 21 Dec): Chatterbox clone of our narrator, with per-line emotion.
# Run with the Chatterbox venv:  /home/claude/cbx/venv/bin/python cbx_voice.py <workdir>
# reads lines.json {key: text}, optional tts.json {key: spoken text}, emo.json {key: level}, voices.json (skips cast lines)
# level: calm 0.35 | normal 0.6 | hyped 0.9 | shock 1.1  (number or name). Hyped/shock lines use cfg_weight 0.3 (faster, punchier).
# writes <workdir>/vo_cb/<key>.wav ; itt_voice.py picks them up when voice.json has "engine": "chatterbox".
import json, os, sys
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
import torch, torchaudio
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
    wav = m.generate(tts.get(key, text).replace('…', '...'), audio_prompt_path=REF, exaggeration=ex, cfg_weight=cfg)
    torchaudio.save(out, wav, m.sr)
    print(key, ex, cfg, flush=True)

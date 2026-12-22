# 22 Dec: voice B in Afrikaans, Zulu and Xhosa. Sema Afro TTS (Apache-2.0, F5-TTS fine-tune) clones the
# narrator reference into the target language. Writes vo_cb/<key>.wav so itt_voice.py picks it up like Chatterbox.
# Run with the f5 venv: /home/claude/f5/venv/bin/python f5_voice.py <wd>
import json, os, sys
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
from huggingface_hub import hf_hub_download
WD = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.environ.get('CBX_REF') or next(p for p in ('/home/claude/cbx/ref.wav', os.path.join(HERE, '../../assets/voices/narrator_ref.wav')) if os.path.exists(p))
REF_TXT = os.path.join(HERE, '../../assets/voices/narrator_ref.txt')   # transcript of REF; made once by whisper if missing
SPEED = {'calm': 0.85, 'normal': 0.9, 'hyped': 1.0, 'shock': 0.95}
lines = json.load(open(f'{WD}/lines.json'))
tts_over = json.load(open(f'{WD}/tts.json')) if os.path.exists(f'{WD}/tts.json') else {}
emo = json.load(open(f'{WD}/emo.json')) if os.path.exists(f'{WD}/emo.json') else {}
cast = set(json.load(open(f'{WD}/voices.json'))) if os.path.exists(f'{WD}/voices.json') else set()
os.makedirs(f'{WD}/vo_cb', exist_ok=True)
todo = [(k, tts_over.get(k, t)) for k, t in lines.items() if k not in cast and not os.path.exists(f'{WD}/vo_cb/{k}.wav')]
if not todo: sys.exit(0)
from f5_tts.api import F5TTS
ckpt = hf_hub_download('travis-moore/sema-tts-afro', 'sema_afro_v1.pt')
vocab = hf_hub_download('travis-moore/sema-tts-afro', 'vocab.txt')
tts = F5TTS(model='F5TTS_v1_Base', ckpt_file=ckpt, vocab_file=vocab, use_ema=True, device='cpu')
if os.path.exists(REF_TXT): ref_text = open(REF_TXT).read().strip()
else:
    ref_text = tts.transcribe(REF).strip(); open(REF_TXT, 'w').write(ref_text + '\n')
for k, text in todo:
    tts.infer(ref_file=REF, ref_text=ref_text, gen_text=text, file_wave=f'{WD}/vo_cb/{k}.wav',
              nfe_step=32, speed=SPEED.get(emo.get(k, 'normal'), 0.9), seed=42)
    print(k, 'ok', flush=True)

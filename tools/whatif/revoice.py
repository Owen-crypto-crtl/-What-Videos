# Put a new narrator voice on an already rendered video without re-rendering: each new line is paced to fit its old shot.
# usage: revoice.py <wd> [express]   (express = only widen the tone of the existing vo_cb lines, e.g. the Zulu voice)
# Otherwise it reads the new lines from <wd>/vo_new/vo_cb (made by cbx_voice.py). Run with the cbx venv, then itt_compose.py.
import json, os, sys, numpy as np, soundfile as sf, voice_fx
WD = sys.argv[1]; only_fx = len(sys.argv) > 2
plan = {p['line']: p['dur'] for p in json.load(open(f'{WD}/plan.json'))}; emo = json.load(open(f'{WD}/emo.json'))
for k, dur in plan.items():
    a, sr = sf.read(f'{WD}/vo_cb/{k}.wav' if only_fx else f'{WD}/vo_new/vo_cb/{k}.wav', dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    if only_fx: a = voice_fx.express(a, sr, emo.get(k, 'normal'))
    on = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, on[0] - 240):on[-1] + 1200]; room = dur - 0.2
    if len(a) / sr > room: a = voice_fx.pace(a, sr, len(a) / sr / room)
    g = {'calm': 0.7, 'hyped': 0.89, 'shock': 0.94}.get(emo.get(k), 0.82)
    sf.write(f'{WD}/vo/{k}.wav', a / max(1e-6, np.abs(a).max()) * g, sr); print(k, 'shot', dur, 'voice', round(len(a) / sr, 2), 'spread', round(voice_fx.spread(a, sr), 1))

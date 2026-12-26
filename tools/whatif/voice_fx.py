# 26 Dec (Owen: "more variety in tone, not boring"): widen the highs and lows of a narrator line, per emotion.
# WORLD vocoder: keeps the voice, stretches pitch movement around the line's median, shifts it, and sets the pace.
import numpy as np, pyworld as pw
#          shift (semitones), pitch range x, pace x, loudness x
STYLE = {'calm': (-2.0, 1.15, 0.92, 0.85), 'normal': (0.0, 1.35, 1.03, 1.0), 'hyped': (1.5, 1.5, 1.08, 1.08), 'shock': (3.0, 1.6, 1.0, 1.15)}

def f0_of(x, sr):
    x = x.astype(np.float64); f, t = pw.harvest(x, sr, f0_floor=70, f0_ceil=420); return x, f, t

def spread(x, sr):
    """how much the pitch moves, in semitones (robust, ignores octave slips)"""
    _, f, _ = f0_of(x, sr); v = f[f > 0]
    if len(v) < 10: return 0.0
    st = 12 * np.log2(v / np.median(v)); return float(np.percentile(st, 90) - np.percentile(st, 10))

def express(x, sr, emo='normal'):
    shift, rng, pace, gain = STYLE.get(emo, STYLE['normal'])
    x, f, t = f0_of(x, sr); sp = pw.cheaptrick(x, f, t, sr); ap = pw.d4c(x, f, t, sr); v = f > 0
    if v.sum() > 10:
        st = np.clip(12 * np.log2(f[v] / np.median(f[v])) * rng, -10, 11)
        f = f.copy(); f[v] = np.median(f[v]) * 2 ** ((st + shift) / 12)
    idx = np.clip(np.round(np.arange(0, len(f), pace)).astype(int), 0, len(f) - 1)
    y = pw.synthesize(f[idx], np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap[idx]), sr)
    return (y / max(1e-6, np.abs(y).max()) * 0.8 * gain).clip(-1, 1).astype(np.float32)

def pace(x, sr, k):
    """speed up (k > 1) without changing pitch"""
    x, f, t = f0_of(x, sr); sp = pw.cheaptrick(x, f, t, sr); ap = pw.d4c(x, f, t, sr)
    i = np.clip(np.round(np.arange(0, len(f), k)).astype(int), 0, len(f) - 1)
    return pw.synthesize(f[i], np.ascontiguousarray(sp[i]), np.ascontiguousarray(ap[i]), sr).astype(np.float32)

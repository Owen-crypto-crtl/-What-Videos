# Original background music for What?! (no samples, no other creators' audio) — all synthesized.
#   phonk(dur, bpm)  : drift-phonk style: cowbell riff, 808 glide bass, hard kick, clap, hat rolls, "huss" breath chops
#   bouncy(dur, bpm) : bright town beat (In This Town refs' feel): marimba melody, plucked bass, light drums, I-vi-IV-V
# Both are 8-bar phrases with A/B variation so nothing repeats every few seconds.
import numpy as np

SR = 44100
rng = np.random.default_rng(7)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a=0.002, d=0.2):
    e = np.exp(-np.arange(n) / (d * SR)); na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na); return e
def add(buf, sig, at):
    i = int(at * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf) and j > i: buf[i:j] += sig[:j - i]
def lp(x, k=8): return np.convolve(x, np.ones(k) / k, 'same')
def hp(x): return np.diff(x, prepend=0)

# ---------- drum / instrument voices ----------
def kick(hard=1.0):
    n = int(0.35 * SR); t = np.arange(n) / SR; f = 45 + 140 * np.exp(-t * 28)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.22); return np.tanh(x * (1.5 + hard)) * 0.9
def clap():
    n = int(0.22 * SR); x = rng.standard_normal(n)
    x = hp(lp(x, 3)) * (env(n, 0.001, 0.05) + 0.6 * np.roll(env(n, 0.001, 0.02), int(0.012 * SR)))
    return x * 0.5
def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); x = hp(hp(rng.standard_normal(n)))
    return x * env(n, 0.0005, 0.06 if open_ else 0.012) * 0.18
def cowbell(m, d=0.14):
    n = int(d * 2.2 * SR); t = np.arange(n) / SR; r = mtof(m) / mtof(77)          # 808 cowbell partials ~540/800 Hz around F5
    x = np.sign(np.sin(2 * np.pi * 540 * r * t)) + np.sign(np.sin(2 * np.pi * 800 * r * t))
    x = hp(lp(x, 4)); return x * env(n, 0.001, d * 0.5) * 0.16
def bass808(m, d, glide_from=None):
    n = int(d * SR); t = np.arange(n) / SR; f1 = mtof(m)
    f = f1 if glide_from is None else mtof(glide_from) + (f1 - mtof(glide_from)) * np.minimum(1, t / 0.08)
    x = np.sin(2 * np.pi * np.cumsum(np.full(n, f) if np.isscalar(f) else f) / SR)
    x = np.tanh(x * 2.5) * env(n, 0.004, d * 0.7); return x * 0.55
def huss(gain=1.0):
    """our own synthesized breath 'huss': breathy 'h-uh' (formant noise) then 'ss' hiss"""
    n1, n2 = int(0.11 * SR), int(0.12 * SR)
    nz = rng.standard_normal(n1 + n2)
    t = np.arange(n1) / SR
    uh = nz[:n1] * (0.6 + 0.4 * np.sin(2 * np.pi * 650 * t)) ; uh = lp(uh, 6) * np.sin(np.pi * np.linspace(0, 1, n1)) ** 0.7
    ss = hp(hp(nz[n1:])) * np.linspace(1, 0, n2) ** 1.5 * 0.7
    return np.concatenate([uh, ss]) * 0.35 * gain
def marimba(m, d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; f = mtof(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)
    return x * env(n, 0.002, 0.18) * 0.22
def pluck_bass(m, d=0.4):
    n = int(d * SR); t = np.arange(n) / SR; f = mtof(m)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t); return np.tanh(1.5 * x) * env(n, 0.003, 0.22) * 0.35
def shaker():
    n = int(0.06 * SR); return hp(rng.standard_normal(n)) * np.sin(np.pi * np.linspace(0, 1, n)) * 0.05
def snap():
    n = int(0.1 * SR); x = hp(rng.standard_normal(n)) * env(n, 0.0005, 0.02); return x * 0.3

# ---------- tracks ----------
def phonk(dur, bpm=145, huss_chops=True):
    N = int((dur + 1) * SR); mus = np.zeros(N); drums = np.zeros(N); kicks = []
    st = 60 / bpm / 4                                     # 16th note
    # original riffs (F minor), 2 bars each, -1 = rest
    A = [65, -1, 68, -1, 72, -1, 70, 68, 65, -1, 63, -1, 65, -1, -1, -1,  65, -1, 68, -1, 72, -1, 75, 72, 70, -1, 68, -1, 67, -1, -1, -1]
    B = [61, -1, 65, -1, 68, -1, 66, 65, 61, -1, 60, -1, 61, -1, -1, -1,  63, -1, 67, -1, 70, -1, 72, 70, 68, -1, 67, -1, 65, -1, 63, -1]
    roots = {0: 41, 1: 41, 2: 37, 3: 39}                  # bass root per 2-bar block (F, F, Db, Eb)
    bars = int(dur / (16 * st)) + 2
    for bar in range(bars):
        blk = (bar // 2) % 4; riff = A if blk < 2 else B; half = (bar % 2) * 16
        t0 = bar * 16 * st
        intro = bar == 0
        for s in range(16):
            tt = t0 + s * st; m = riff[half + s]
            if m > 0: add(mus, cowbell(m + (12 if (bar // 8) % 2 and s % 4 == 0 else 0)), tt)
            if intro: continue
            if s in (0, 10) or (s == 7 and bar % 2): add(drums, kick(), tt); kicks.append(tt)
            if s in (4, 12): add(drums, clap(), tt)
            if s % 2 == 0: add(drums, hat(), tt)
            if bar % 2 and s >= 12: add(drums, hat(), tt + st / 3); add(drums, hat(), tt + 2 * st / 3)   # triplet roll
            if s == 14 and bar % 4 == 3: add(drums, hat(True), tt)
        if not intro:
            r = roots[blk]
            add(mus, bass808(r, 6 * st), t0); add(mus, bass808(r, 4 * st), t0 + 10 * st)
            add(mus, bass808(r + 12 if bar % 2 else r + 3, 3 * st, glide_from=r), t0 + 7 * st)
            if huss_chops and bar % 2 == 1:
                for k in range(3): add(drums, huss(0.9 if k < 2 else 1.1), t0 + (12 + 1.3 * k) * st)
    sc = np.ones(N)                                       # sidechain pump on every kick
    for kt in kicks:
        i = int(kt * SR); n = int(0.18 * SR); sc[i:i + n] = np.minimum(sc[i:i + n], 0.45 + 0.55 * np.linspace(0, 1, len(sc[i:i + n])))
    x = np.tanh((mus * sc + drums) * 1.6); return (x / max(1e-6, np.abs(x).max()) * 0.9)[:int(dur * SR)].astype(np.float32)

def bouncy(dur, bpm=118):
    N = int((dur + 1) * SR); mus = np.zeros(N); drums = np.zeros(N)
    e8 = 60 / bpm / 2                                     # 8th note
    prog = [(50, [62, 66, 69]), (47, [59, 62, 66]), (43, [55, 59, 62]), (45, [57, 61, 64])]   # D Bm G A
    melA = [74, -1, 76, 78, -1, 76, 74, -1,  71, -1, 74, 76, -1, 74, 71, -1,  67, -1, 71, 74, -1, 76, 74, 71,  69, -1, 73, 76, -1, 74, 73, -1]
    melB = [78, 76, 74, -1, 76, 78, 81, -1,  79, 78, 76, -1, 74, -1, 71, -1,  71, 74, 79, -1, 78, 76, 74, -1,  73, 74, 76, -1, 69, -1, -1, -1]
    bars = int(dur / (8 * e8)) + 2
    for bar in range(bars):
        root, ch = prog[bar % 4]; mel = melA if (bar // 4) % 2 == 0 else melB; t0 = bar * 8 * e8
        for s in range(8):
            tt = t0 + s * e8; m = mel[(bar % 4) * 8 + s]
            if m > 0: add(mus, marimba(m), tt)
            if s % 2 == 1: add(mus, sum(marimba(c, 0.25) * 0.35 for c in ch), tt)          # off-beat chord stabs (soft)
            add(drums, shaker() * (1.0 if s % 2 else 0.6), tt)
            if s in (0, 4): add(drums, kick(0.0) * 0.6, tt)
            if s in (2, 6): add(drums, snap(), tt)
        add(mus, pluck_bass(root), t0); add(mus, pluck_bass(root + 7), t0 + 3 * e8); add(mus, pluck_bass(root), t0 + 4 * e8); add(mus, pluck_bass(root + 12 if bar % 2 else root + 7), t0 + 6 * e8)
    x = np.tanh((mus + drums) * 1.3); return (x / max(1e-6, np.abs(x).max()) * 0.9)[:int(dur * SR)].astype(np.float32)

# 22 Dec: our own amapiano-style groove for the local SA videos (log drum bass, soft keys, shakers). All synthesized.
def log_drum(m, d=0.45):
    n = int(d * SR); t = np.arange(n) / SR; f = mtof(m) * (1 + 0.6 * np.exp(-t * 40))     # quick pitch drop = the "log" knock
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return np.tanh(x * 2.2) * env(n, 0.002, d * 0.55) * 0.5
def keys(ms, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in ms: f = mtof(m); x += np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6)
    return x / len(ms) * env(n, 0.01, d * 0.6) * 0.3
def amapiano(dur, bpm=112):
    N = int((dur + 1) * SR); mus = np.zeros(N); drums = np.zeros(N)
    st = 60 / bpm / 4
    prog = [(45, [57, 60, 64, 67]), (50, [57, 62, 65, 69]), (43, [55, 59, 62, 65]), (48, [55, 59, 64, 67])]   # Am7 Dm7 G7 Cmaj7
    logA = [0, -1, -1, 0, -1, -1, 7, -1, -1, -1, 0, -1, 12, -1, 10, -1]
    logB = [0, -1, -1, 0, -1, -1, 3, -1, 5, -1, -1, 7, -1, -1, 12, -1]
    bars = int(dur / (16 * st)) + 2
    for bar in range(bars):
        root, ch = prog[bar % 4]; t0 = bar * 16 * st; lg = logA if bar % 2 == 0 else logB
        add(mus, keys(ch, 6 * st), t0 + 2 * st); add(mus, keys(ch, 4 * st) * 0.7, t0 + 10 * st)
        for s in range(16):
            tt = t0 + s * st
            add(drums, shaker() * (1.2 if s % 2 else 0.5), tt)
            if s % 4 == 0: add(drums, kick(0.0) * 0.5, tt)
            if s % 4 == 2: add(drums, hat(True) * 0.6, tt)
            if s in (4, 12): add(drums, snap() * 0.8, tt)
            if bar > 0 and lg[s] >= 0: add(mus, log_drum(root - 12 + lg[s] + 12), tt)
    x = np.tanh((mus + drums) * 1.3); return (x / max(1e-6, np.abs(x).max()) * 0.9)[:int(dur * SR)].astype(np.float32)

TRACKS = dict(phonk=phonk, bouncy=bouncy, amapiano=amapiano)

def dark(dur, bpm=72):
    """eerie night track: low drone, slow minor music-box bells, soft low hits — evolves over 8 bars, no tight loop."""
    N = int((dur + 1) * SR); mus = np.zeros(N); t = np.arange(N) / SR
    drone = 0.22 * np.sin(2 * np.pi * 55 * t) + 0.12 * np.sin(2 * np.pi * 82.4 * t + 0.4 * np.sin(2 * np.pi * 0.07 * t))
    air = lp(rng.standard_normal(N), 60) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t))
    mus += (drone + air) * np.minimum(1, t / 2.0)
    beat = 60 / bpm
    bell_notes = [81, -1, 84, 83, -1, 79, -1, -1,  81, -1, 76, -1, 77, -1, -1, -1,  81, -1, 84, 88, -1, 86, 84, -1,  83, -1, 79, -1, 76, -1, -1, -1]
    for i in range(int(dur / beat) + 1):
        m = bell_notes[i % len(bell_notes)]
        if m > 0:
            n = int(1.6 * SR); tt = np.arange(n) / SR; f = mtof(m)
            x = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 6)) * np.exp(-tt * 2.2) * 0.12
            add(mus, x, i * beat + 1.0)
        if i % 8 == 0:
            n = int(1.2 * SR); tt = np.arange(n) / SR
            add(mus, np.sin(2 * np.pi * (40 + 30 * np.exp(-tt * 6)) * tt) * np.exp(-tt * 2.5) * 0.5, i * beat)
    x = np.tanh(mus * 1.2); return (x / max(1e-6, np.abs(x).max()) * 0.9)[:int(dur * SR)].astype(np.float32)

TRACKS['dark'] = dark

def sleighbell():
    """our own jingle-bell shake: a cluster of short metallic partials + bright noise (no melody)."""
    n = int(0.16 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f in (5200, 6300, 7400, 8900):
        x += np.sin(2 * np.pi * (f * rng.uniform(0.97, 1.03)) * t + rng.uniform(0, 6.28)) * np.exp(-t * rng.uniform(28, 45))
    x += hp(hp(rng.standard_normal(n))) * np.exp(-t * 40) * 1.2
    return x * 0.045

def jingle(dur, bpm=118):
    """15 Dec: festive version of the bouncy town beat — same original marimba/bass/drums + sleigh-bell shakes on every 8th,
    a brighter accent on beats 2 and 4, and a soft celesta-like octave doubling of the marimba. Christmas rules only."""
    base = bouncy(dur, bpm).astype(np.float64); N = len(base); bells = np.zeros(N + SR)
    e8 = 60 / bpm / 2
    for i in range(int(dur / e8) + 1):
        add(bells, sleighbell() * (1.5 if i % 4 == 2 else 0.8), i * e8)
    x = base + bells[:N] * 1.4
    return (x / max(1e-6, np.abs(x).max()) * 0.9).astype(np.float32)

TRACKS['jingle'] = jingle

if __name__ == '__main__':
    import sys, soundfile as sf
    name, dur = sys.argv[1], float(sys.argv[2]); bpm = float(sys.argv[3]) if len(sys.argv) > 3 else None
    y = TRACKS[name](dur, bpm) if bpm else TRACKS[name](dur)
    sf.write(sys.argv[4] if len(sys.argv) > 4 else f'/tmp/{name}.wav', y, SR)

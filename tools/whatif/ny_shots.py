# In This Town: "Your New Year's resolution comes true at midnight" (posts ~29 Dec).
# Grandma wished to be UNSTOPPABLE. She hasn't stopped running since, and on day three she goes airborne.
# Frame 1 = the craziest moment (Grandma rocketing over the night street through fireworks) + hook text;
# the last shot is the same picture, so the video loops.
import math, random
import bpy
from kit2 import *
import toy
from patrick_shots import text3d, S, CROWD
from huss2_shots import GRANNY, TEEN, dawn
from huss1_shots import lamp_light
from huss3_shots import headband
from santa_shots import badge
from words_shots import MIA
from height_shots import grow, poof
from santa_shots import MAYOR

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

FW_COLS = [(1, 0.3, 0.3), (1, 0.85, 0.2), (0.3, 0.8, 1), (0.6, 1, 0.4), (1, 0.45, 0.9)]

def night_street(seed=11):
    toy.ground((0.22, 0.4, 0.25), 600); paving(-40, 40, -30, 14); hills(160)
    rnd = random.Random(seed)
    for i, x in enumerate(range(-30, 31, 10)):
        building((x, 10, 0), w=9.6, floors=rnd.choice([2, 3]), d=8, seed=140 + i, shop=False)
    for x in (-12, 4, 18):
        cylz((x, 0.5, 3.2), 0.1, 6.4, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0)
        sph((x, 0.5, 6.5), 0.3, mat("lampbulb", (1, 0.9, 0.7), 0.2, emit=10)); lamp_light((x + 0.5, 0.2, 6.0), 700)
    # bunting across the street (party night)
    for i in range(14):
        box((-26 + i * 4, 6.0, 9.5 + 0.4 * math.sin(i)), (0.9, 0.05, 1.1), mat("flag%d" % (i % 5), FW_COLS[i % 5], 0.6, emit=0.4), 0.02)
    dawn(0.0)

def fireworks(center=(0, 16, 17), n=5, seed=4, period=1.4, spread=14):
    """bursting rings of glowing sparks, staggered so something is always popping."""
    rnd = random.Random(seed); bursts = []
    for b in range(n):
        col = FW_COLS[b % len(FW_COLS)]; m = mat("fw%d" % b, col, 0.3, emit=3.5)
        c = (center[0] + rnd.uniform(-spread, spread), center[1] + rnd.uniform(-4, 4), center[2] + rnd.uniform(-5, 6))
        sparks = []
        for i in range(22):
            a = 2 * math.pi * i / 22; e = rnd.uniform(-0.6, 0.6)
            sparks.append((sph((0, -999, 0), 0.5, m), math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)))
        bursts.append((c, sparks, rnd.uniform(0, period)))
    def f(t):
        for c, sparks, off in bursts:
            a = ((t + off) % period) / period
            r = 8.5 * ease(a * 1.6); s = max(0.0, 1.0 - a) * 1.0 + 0.05
            for o, dx, dy, dz in sparks:
                o.location = (c[0] + dx * r, c[1] + dy * r, c[2] + dz * r - 2.0 * a * a); o.scale = (s, s, s)
    UPD.append(f)

def gran(loc, rot_z=0, face="smug"):
    G = char(loc, rot_z=rot_z, **dict(GRANNY, face=face)); headband(G); return G

def aura(P, t0=0.0, col=(1.0, 0.8, 0.15), trail=False):
    """'unstoppable' power-up: a pulsing gold glow disc behind her (+ a rocket trail under her feet)."""
    m = mat("aura", col, 0.2, emit=1.6)
    d = cylz((0, 1.2, 2.8), 3.0, 0.05, m, 0.0, parent=P['root'], rot=(math.radians(90), 0, 0))
    tr = []
    if trail:
        tm = mat("trail", (1.0, 0.45, 0.1), 0.2, emit=2.5)
        for i in range(9): tr.append((sph((0, 0, -0.4 - 0.9 * i), 0.55 - 0.05 * i, tm, parent=P['root']), i))
    def f(t):
        k = 0.0 if t < t0 else min(1.0, (t - t0) * 3)
        s_ = k * (1.0 + 0.1 * math.sin(t * 14)); d.scale = (s_, s_, s_)
        for o, i in tr: w = 0.8 + 0.4 * math.sin(t * 30 + i * 1.7); o.scale = (w, w, w)
    UPD.append(f); return d

def rocket_shot(dur):
    """Grandma blasting up over the street, arms forward like a superhero, fireworks behind her."""
    night_street(); fireworks()
    G = gran((0, -1.5, 3.0), rot_z=0, face="smug"); aura(G, trail=True)
    r = G['root']
    def f(t):
        r.location = (0.4 * math.sin(t * 2), -1.5, 3.0 + 2.2 * t)
        r.rotation_euler.x = math.radians(-35)
        pose(G, arm_l=-175, arm_r=-175, legs=12 * math.sin(t * 9))
    UPD.append(f)
    badge("2027", (5.5, 1.0, 9.5), 0.7, (1, 0.84, 0.1))
    c = cam_rig(24)
    def track(t):
        z = 3.0 + 2.2 * t
        look(c, (1.2, -8.0, z + 0.2), (0.2, -1.5, z + 2.0))
    UPD.append(track)

# ---------- shots ----------
@shot
def NY_00(dur):   # "In this town, your New Year's resolution comes true at midnight." — Grandma rocketing up through fireworks
    rocket_shot(dur)

@shot
def NY_06(dur):   # "Day three. She just went airborne." — same picture as frame 1 (loop)
    rocket_shot(dur)

@shot
def NY_01(dur):   # "The mayor wished to be taller. Now he can't fit through any door." — giant mayor stuck in the town hall door
    night_street(seed=12); fireworks(n=3, seed=9)
    M = char((0, 3.0, 0.1), rot_z=0, **dict(MAYOR, face="shock")); grow(M, 4.4)
    box((0, 5.6, 3.0), (3.4, 0.3, 6.0), mat("door", (0.35, 0.2, 0.1), 0.7), 0.05)
    box((0, 5.5, 6.3), (4.2, 0.4, 0.6), mat("doorframe", (0.9, 0.88, 0.8), 0.6), 0.05)
    def f(t):
        M['root'].rotation_euler.y = 0.12 * math.sin(t * 3)
        pose(M, arm_l=-150 + 20 * math.sin(t * 4), arm_r=-60)
    UPD.append(f)
    T = char((-3.2, -2.0, 0.1), rot_z=30, **dict(TEEN, face="shock"))
    UPD.append(lambda t: pose(T, arm_l=-160, arm_r=-20))
    c = cam_rig(18); cam_path(c, (1.0, -17.0, 4.0), (0.6, -15.5, 4.6), (0, 3.0, 9.0), (0, 3.0, 10.0), dur, shake=0.015)

@shot
def NY_02(dur):   # "Mia wished for more followers. Literally." — Mia strolling, a long line of townspeople following her
    night_street(seed=13); fireworks(n=3, seed=10)
    pts = [(2.0, -1.5, 0.1), (9, -1.5, 0.1)]
    Mia = char(pts[0], rot_z=90, **dict(MIA, face="happy")); walk(Mia, pts, speed=1.6)
    fol = []
    for i in range(7):
        P = char((pts[0][0] - 1.7 * (i + 1), -1.5, 0.1), rot_z=90, **dict(TEEN, top=CROWD[i % len(CROWD)], face="happy"))
        walk(P, [(pts[0][0] - 1.7 * (i + 1), -1.5, 0.1), (pts[1][0] - 1.7 * (i + 1), -1.5, 0.1)], speed=1.6)
    badge("FOLLOWERS: 1,000,000", (-1.0, 0.0, 7.5), 0.45, (1, 0.84, 0.1))
    c = cam_rig(20); cam_path(c, (9.0, -10.0, 4.2), (10.0, -9.5, 4.2), (-2.5, -1.5, 2.6), (-1.5, -1.5, 2.6), dur, shake=0.01)

@shot
def NY_03(dur):   # "And Grandma? She wished to be… unstoppable." — slow push-in on Grandma under the lamp, smug
    night_street(seed=11)
    G = gran((4.0, -1.5, 0.1), rot_z=0, face="smug")
    UPD.append(lambda t: pose(G, arm_l=-20 - 4 * math.sin(t * 2), arm_r=-20 + 4 * math.sin(t * 2)))
    c = cam_rig(30); cam_path(c, (4.3, -11.0, 3.2), (4.1, -7.5, 3.3), (4.0, -1.5, 2.6), (4.0, -1.5, 2.8), dur, shake=0.005)

@shot
def NY_04(dur):   # "Three. Two. One." — midnight: fireworks explode, Grandma's aura switches on
    night_street(seed=11); fireworks(n=6, seed=12, period=1.1)
    G = gran((4.0, -1.5, 0.1), rot_z=0, face="shock")
    aura(G, t0=max(0.2, dur - 1.0))
    UPD.append(lambda t: pose(G, arm_l=-170 if t > dur - 1.0 else -20, arm_r=-170 if t > dur - 1.0 else -20))
    badge("00:00", (4.0, 1.0, 8.0), 0.7, (1, 0.84, 0.1))
    c = cam_rig(24); cam_path(c, (4.2, -9.0, 3.6), (4.0, -8.0, 4.6), (4.0, -1.0, 4.2), (4.0, -1.0, 6.0), dur, shake=0.03)

@shot
def NY_05(dur):   # "She hasn't stopped running since." — Grandma sprinting down the street, townspeople diving out of the way
    night_street(seed=14); fireworks(n=3, seed=13)
    G = gran((-14, -1.5, 0.1), rot_z=90, face="smug")
    walk(G, [(-14, -1.5, 0.1), (16, -1.5, 0.1)], speed=12.0, mode="run")
    dv = []
    for i, x in enumerate((-4, 3, 9)):
        P = char((x, -2.6 + (i % 2) * 2.2, 0.1), rot_z=0, **dict(TEEN, top=CROWD[i], face="shock")); dv.append((P, x, i))
    def dive(t):
        gx = -14 + 12.0 * t
        for P, x, i in dv:
            k = ease((gx - (x - 3.0)) / 2.0)
            P['root'].rotation_euler.y = (1 if i % 2 else -1) * 1.3 * k
            P['root'].location.z = 0.1 + 0.8 * math.sin(math.pi * k)
            pose(P, arm_l=-170, arm_r=-170)
    UPD.append(dive)
    badge("DAY 3", (0, 2.0, 8.0), 0.6, (1, 0.84, 0.1))
    c = cam_rig(22)
    UPD.append(lambda t: look(c, (-14 + 12.0 * t + 1.0, -9.5, 3.0), (-14 + 12.0 * t + 1.5, -1.5, 2.8)))

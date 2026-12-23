# In This Town: "Everyone has to dance." (23 Dec) — the format behind @talesbyyoshi (14.3M) and @studgang (808k), our own take.
# The narrator starts the rule, the beat DROPS and cuts him off, the whole town dances in sync.
# Stakes: stop dancing and Grandma finds you. Kevin stopped to tie his shoe... we only found the shoe.
# Frame 1 = the town frozen mid-pose, Grandma front and centre glaring at us; the beat drops at DROP seconds.
# YouTube gets our own Huss drop (music.phonk); Instagram/TikTok can carry a licensed trending song instead.
import math, random
from kit2 import *
import toy
from patrick_shots import text3d, S, CROWD
from huss2_shots import GRANNY, TEEN, dawn
from huss3_shots import headband
from santa_shots import MAYOR, badge
from height_shots import grow

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn
BPM = 128; BEAT = 60.0 / BPM
DROP = 2.0          # seconds into DN_00 when the beat drops (cfg.json "drop_at" matches)

def party_street(seed=51):
    toy.ground((0.35, 0.55, 0.85), 600); paving(-40, 40, -30, 14); hills(160)   # blue ground = a new look for this town
    rnd = random.Random(seed)
    cols = [(1, 0.55, 0.75), (0.55, 0.9, 1), (1, 0.9, 0.4), (0.7, 1, 0.6), (0.85, 0.7, 1)]
    for i, x in enumerate(range(-30, 31, 10)): building((x, 10, 0), w=9.6, floors=rnd.choice([2, 3]), d=8, wall=cols[i % 5], seed=510 + i, shop=False)
    dawn(1.0)

def dance(P, t0=0.0, style=0, amp=1.0, stop=None):
    """beat-synced dance. style 0 arms pump, 1 side sway + clap, 2 jump + wave. stop(t) -> True freezes them."""
    r = P['root']; z0 = r.location.z; yaw0 = r.rotation_euler.z
    def f(t):
        if t < t0 or (stop and stop(t)):
            r.location.z = z0; r.rotation_euler.z = yaw0; pose(P, arm_l=-15, arm_r=-15); return
        b = (t - t0) / BEAT * math.pi; s = math.sin(b); c = math.cos(b)
        if style == 0:
            r.location.z = z0 + 0.18 * amp * abs(s); r.rotation_euler.z = yaw0 + 0.25 * amp * s
            pose(P, arm_l=-170 + 70 * (0.5 + 0.5 * s), arm_r=-170 + 70 * (0.5 - 0.5 * s), legs=12 * s * amp)
        elif style == 1:
            r.location.x += 0.0; r.rotation_euler.y = 0.15 * amp * s; r.location.z = z0 + 0.1 * abs(c)
            pose(P, arm_l=-90 - 40 * abs(c), arm_r=-90 - 40 * abs(c), legs=18 * s)
        else:
            r.location.z = z0 + 0.45 * amp * max(0.0, s); r.rotation_euler.z = yaw0 + 0.6 * math.sin(b / 2)
            pose(P, arm_l=-175, arm_r=-30 + 40 * s, legs=25 * c)
    UPD.append(f); return f

def gran(loc, rot_z=0, face="smug"):
    G = char(loc, rot_z=rot_z, **dict(GRANNY, face=face)); headband(G); return G

def crowd(n=10, y0=-0.5, t0=0.0, seed=3, skip=()):
    rnd = random.Random(seed); out = []
    for i in range(n):
        if i in skip: continue
        x = -7.5 + 15.0 * i / max(1, n - 1) + rnd.uniform(-0.4, 0.4); y = y0 + (1.6 if i % 2 else 0.0)
        P = char((x, y, 0.1), rot_z=rnd.uniform(-15, 15), **dict(TEEN, top=CROWD[i % 6], face="happy"))
        dance(P, t0=t0, style=i % 3, amp=rnd.uniform(0.8, 1.1)); out.append(P)
    return out

def town_dance(dur, t0=0.0, frozen_face="puff"):
    party_street()
    G = gran((0, -3.2, 0.1), face="smug" if t0 == 0 else frozen_face); dance(G, t0=t0, style=2, amp=1.2)
    crowd(10, t0=t0)
    M = char((5.6, -2.2, 0.1), rot_z=-20, **dict(MAYOR, face="happy")); dance(M, t0=t0, style=1)
    c = cam_rig(22); cam_path(c, (0.5, -10.2, 2.9), (0.4, -9.2, 2.8), (0, -2.0, 2.3), (0, -2.0, 2.4), dur, shake=0.015 if t0 == 0 else 0.0)
    return G

# ---------- shots ----------
@shot
def DN_00(dur):   # "In this town, everyone has to—" ... BEAT DROPS: the frozen town bursts into dance
    town_dance(dur, t0=DROP)

@shot
def DN_06(dur):   # "Would you survive in this town?" — the whole town dancing (loop back to frame 1's picture)
    town_dance(dur, t0=0.0)

@shot
def DN_01(dur):   # "Even the mayor." — the mayor dancing alone on the town hall steps, very seriously
    party_street(seed=52)
    for i in range(3): box((0, 2.0 + 0.9 * i, 0.25 + 0.5 * i), (8, 0.9, 0.5 + 1.0 * i), mat("steps", (0.9, 0.88, 0.82), 0.7), 0.03)
    text3d("TOWN HALL", (0, 4.9, 6.0), 0.7, (0.2, 0.2, 0.3))
    M = char((0, -0.5, 0.1), rot_z=0, **dict(MAYOR, face="smug")); dance(M, style=0, amp=1.3)
    c = cam_rig(26); cam_path(c, (0.3, -9.0, 2.4), (0.2, -7.8, 2.4), (0, -0.5, 2.0), (0, -0.5, 2.1), dur, shake=0.01)

@shot
def DN_02(dur):   # "But if you stop dancing…" — Kevin (green) stops, panting; everyone around him keeps dancing
    party_street(seed=53)
    crowd(8, y0=0.5, skip=(3,))
    K = char((0, -2.6, 0.1), rot_z=0, **dict(TEEN, top=(0.2, 0.75, 0.3), face="puff"))
    dance(K, style=0, stop=lambda t: t > 0.5)
    c = cam_rig(28); cam_path(c, (0.2, -9.5, 2.3), (0.1, -7.2, 2.2), (0, -2.6, 1.9), (0, -2.6, 1.9), dur, shake=0.008)

@shot
def DN_03(dur):   # "…Grandma finds you." — Grandma rises up behind Kevin, eyes narrowed; he panics and dances again
    party_street(seed=54)
    K = char((0, -2.6, 0.1), rot_z=0, **dict(TEEN, top=(0.2, 0.75, 0.3), face="shock"))
    dance(K, t0=1.0, style=0, amp=1.4)
    G = gran((1.3, -0.4, 0.1), rot_z=-15, face="smug"); grow(G, 1.7)
    def rise(t):
        k = ease(t / 0.6); G['root'].location.z = -5.0 + 5.1 * k; pose(G, arm_l=-120, arm_r=-120)
    UPD.append(rise)
    c = cam_rig(26); cam_path(c, (0.3, -9.5, 2.8), (0.2, -8.6, 3.0), (0.5, -1.5, 2.8), (0.5, -1.5, 3.2), dur, shake=0.01)

@shot
def DN_04(dur):   # "Kevin stopped to tie his shoe." — Kevin kneels in the dancing crowd; a shadow falls over him
    party_street(seed=55)
    crowd(8, y0=0.5, skip=(3,))
    K = char((0, -2.6, 0.1), rot_z=0, **dict(TEEN, top=(0.2, 0.75, 0.3), face="happy"))
    K['root'].location.z = -0.6; K['root'].rotation_euler.x = math.radians(25)
    UPD.append(lambda t: pose(K, arm_l=-60, arm_r=-60, legs=40))
    c = cam_rig(26); cam_path(c, (0.4, -8.8, 2.0), (0.2, -7.6, 1.8), (0, -2.6, 1.0), (0, -2.6, 1.0), dur, shake=0.006)

@shot
def DN_05(dur):   # "We only found the shoe." — one lonely green shoe on the road; the crowd dances on; Grandma dances past, smug
    party_street(seed=56)
    box((0, -3.0, 0.25), (0.6, 1.0, 0.45), mat("kshoe", (1, 1, 1), 0.4), 0.15)
    box((0, -3.1, 0.52), (0.5, 0.6, 0.12), mat("klace", (0.2, 0.75, 0.3), 0.6), 0.05)
    crowd(8, y0=1.5)
    G = gran((-4.0, -1.0, 0.1), rot_z=-90, face="smug")
    walk(G, [(-4.0, -1.0, 0.1), (6.0, -1.0, 0.1)], speed=2.2, arms_up=True)
    c = cam_rig(28); cam_path(c, (0.5, -8.0, 1.4), (0.3, -7.0, 1.3), (0, -3.0, 0.6), (0, -2.5, 1.2), dur, shake=0.006)

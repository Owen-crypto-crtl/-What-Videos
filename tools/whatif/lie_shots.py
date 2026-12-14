# In This Town: THE LIE INCH — every lie makes you one inch shorter. The narrator never lies, so he's a giant.
import math, random
from kit2 import *
from patrick_shots import room, text3d, podium, S, ME, GRAN, MAYOR, CROWD
from pay_shots import poof

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

GIANT = dict(ME, face="smile", scale=1.45)
GIRL = dict(skin="tan", top=(0.3, 0.75, 0.95), pants=(0.15, 0.15, 0.2), hair="bun", hair_col=(1.0, 0.25, 0.6), face="happy", hood=False, scale=S)
NEIGH = dict(skin="light", top=(0.9, 0.6, 0.15), pants=(0.25, 0.25, 0.3), hair="fade", hair_col=(0.4, 0.25, 0.1), face="smile", hood=False, scale=S)

def plaza(seed=3, n=5):
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.4); hills(160); paving(-40, 40, -30, 14)
    for i in range(n): building((-20 + i * 10, 10, 0), w=9.6, floors=random.Random(seed + i).choice([2, 3]), d=8, seed=seed * 10 + i)

def townsfolk(spots, seed=4):
    """tiny / short people of different heights (they lie a lot)."""
    rnd = random.Random(seed); out = []
    for (x, y, sc) in spots:
        P = char((x, y, 0.1), rot_z=rnd.uniform(-30, 30), skin=rnd.choice(list(toy.SKINS)), top=rnd.choice(CROWD),
                 hair=rnd.choice(["fade", "long", "bun", "blond", "braids"]), face=rnd.choice(["happy", "smile"]), hood=False, scale=sc)
        idle(P, sway=0.6); out.append(P)
    return out

def giant_scene(with_girl=False, shrink_at=None):
    plaza(seed=3)
    G = char((1.2, -1.0, 0.1), rot_z=-10, **GIANT); idle(G, sway=0.4)
    townsfolk([(-2.5, -4, 0.35), (-1.2, -5.5, 0.22), (3.8, -4.5, 0.28), (5.0, -2.5, 0.4), (-4.0, -2.0, 0.18), (0.2, -6.5, 0.3)])
    if with_girl:
        Gi = char((-1.4, -3.0, 0.1), rot_z=160, **GIRL); idle(Gi, sway=0.5)
    return G

@shot
def LI_00(dur):   # frame 1: a giant among tiny people
    giant_scene()
    c = cam_rig(22); cam_path(c, (-1.5, -13, 1.0), (-1.0, -11.5, 1.2), (0.8, -1, 4.5), (0.8, -1, 5.0), dur, shake=0.02)

@shot
def LI_08(dur):   # loop: same street, the girl beside him (he's one inch shorter and happy)
    G = giant_scene(with_girl=True)
    s = G['root'].scale.copy(); G['root'].scale = (s.x * 0.97, s.y * 0.97, s.z * 0.97)
    c = cam_rig(22); cam_path(c, (-1.5, -13, 1.0), (-1.0, -11.5, 1.2), (0.8, -1, 4.5), (0.8, -1, 5.0), dur, shake=0.02)

@shot
def LI_01(dur):   # dinner: neighbour says he loves his mother-in-law's cooking — and shrinks
    room(w=12, d=10, h=7, wall=(0.95, 0.85, 0.6))
    box((0, 1.2, 1.0), (5, 2.4, 0.15), mat("tablew", (0.55, 0.32, 0.15), 0.6), 0.04)
    for x in (-2.2, 2.2):
        for y in (0.2, 2.2): cylz((x, y, 0.5), 0.08, 1.0, mat("tablew", (0.55, 0.32, 0.15), 0.6), 0)
    cylz((0.3, 1.0, 1.15), 0.55, 0.12, mat("plate", (1, 1, 1), 0.3), 0.02); sph((0.3, 1.0, 1.3), 0.35, mat("mush", (0.45, 0.55, 0.25), 0.8), scale=(1, 1, 0.5))
    N = char((1.6, -0.6, 0.1), rot_z=20, **NEIGH)
    M = char((-1.4, 2.6, 0.1), rot_z=180, **dict(GRAN, face="happy")); idle(M, sway=0.5)
    base = N['root'].scale.copy(); tp = dur * 0.62
    def f(t):
        pose(N, arm_r=-150 if t < tp else -40, arm_l=-10)          # thumbs up, then drop
        k = 1 - 0.35 * ease((t - tp) / 0.3); N['root'].scale = (base.x * k, base.y * k, base.z * k)
    UPD.append(f); poof((1.6, -0.6, 1.8), tp - 0.05)
    c = cam_rig(26); cam_path(c, (3.8, -6.5, 2.4), (3.2, -5.4, 2.3), (0.6, 0.8, 1.7), (0.8, 0.6, 1.5), dur, shake=0.015)

@shot
def LI_02(dur):   # he lives in a shoebox now
    plaza(seed=5, n=3)
    box((0, -2, 0.75), (3.0, 1.8, 1.5), mat("shoebox", (0.95, 0.45, 0.1), 0.6), 0.04)
    box((0, -2, 1.55), (3.2, 2.0, 0.18), mat("shoelid", (0.9, 0.4, 0.08), 0.6), 0.03)
    text3d("SIZE 9", (0, -2.92, 0.95), 0.32, (1, 1, 1), extrude=0.01)
    box((0.9, -2.92, 0.35), (0.3, 0.04, 0.5), mat("tinydoor", (0.4, 0.25, 0.12), 0.6), 0.01)
    N = char((0.9, -3.3, 0.1), rot_z=0, **dict(NEIGH, scale=0.12)); idle(N, wave=True)
    c = cam_rig(30); cam_path(c, (1.6, -7.0, 1.2), (1.1, -5.6, 0.8), (0.4, -2.4, 0.8), (0.8, -3.0, 0.4), dur, shake=0.012)

@shot
def LI_03(dur):   # the car salesman is so small he sells toy cars
    plaza(seed=7, n=3)
    box((0, -1, 0.12), (8, 5, 0.04), mat("lot", (0.3, 0.3, 0.33), 0.8), 0)
    rnd = random.Random(2)
    for i in range(6):
        o = toy.car((rnd.uniform(-2.5, 2.5), rnd.uniform(-3, 0.5), 0.14), col=rnd.choice([(0.9, 0.15, 0.15), (0.1, 0.4, 0.9), (1, 0.8, 0.1), (0.2, 0.8, 0.4)]), rot_z=rnd.choice([0, 90, 180]))
        o.scale = (0.12, 0.12, 0.12)
    sig = text3d("CARS 4 SALE", (0, 2.2, 1.6), 0.45, (0.95, 0.1, 0.1))
    P = char((0.4, -1.8, 0.14), rot_z=10, **dict(skin="tan", top=(0.15, 0.15, 0.2), pants=(0.15, 0.15, 0.2), hair="fade", face="smile", hood=False, scale=0.11)); idle(P, talk=True)
    c = cam_rig(30); cam_path(c, (1.2, -6.5, 1.0), (0.8, -4.8, 0.6), (0.2, -1, 0.3), (0.4, -1.8, 0.25), dur, shake=0.012)

@shot
def LI_04(dur):   # the mayor: a tiny voice at the podium ("trust me")
    plaza(seed=9, n=4); podium((0, 3, 0))
    sph((0, 1.0, 2.62), 0.03, mat("micb", (0.05, 0.05, 0.05), 0.3))
    M = char((0, 1.25, 2.4), rot_z=0, **dict(MAYOR, scale=0.06)); idle(M, talk=True)
    townsfolk([(-3, -3.5, 0.45), (-1.2, -4.2, 0.38), (1.4, -3.8, 0.5), (3.2, -3.2, 0.4)], seed=11)
    c = cam_rig(26); cam_path(c, (0, -9.5, 2.6), (0, -0.6, 2.55), (0, 2, 2.4), (0, 1.25, 2.45), dur, shake=0.01)

@shot
def LI_05(dur):   # "I'm the tallest guy in town" — he can't fit in his own house
    plaza(seed=13, n=3)
    G = char((-2.5, -3.5, 0.1), rot_z=60, **GIANT)
    G['root'].rotation_euler.x = math.radians(25)
    def f(t): pose(G, arm_l=-60, arm_r=-30 + 10 * math.sin(t * 3))
    UPD.append(f)
    c = cam_rig(20); cam_path(c, (5, -15, 2.0), (4, -13.5, 2.6), (0, 2, 4.5), (-0.5, 2, 5.0), dur, shake=0.015)

@shot
def LI_06(dur):   # a girl asks if he likes her haircut
    plaza(seed=3)
    G = char((1.2, -1.0, 0.1), rot_z=-10, **GIANT); idle(G, sway=0.3)
    Gi = char((-1.0, -3.2, 0.1), rot_z=160, **GIRL)
    def f(t): pose(Gi, arm_r=-150 + 15 * math.sin(t * 5), arm_l=-10)   # pointing at her new hair
    UPD.append(f)
    c = cam_rig(24); cam_path(c, (-3.5, -8.0, 1.0), (-3.0, -7.0, 1.1), (-0.4, -2.5, 2.6), (0.2, -2.0, 3.2), dur, shake=0.015)

@shot
def LI_07(dur):   # "I said yes." — he shrinks one inch (poof)
    plaza(seed=3)
    G = char((1.2, -1.0, 0.1), rot_z=-10, **dict(GIANT, face="smug")); base = G['root'].scale.copy(); tp = 0.45
    def f(t):
        k = 1 - 0.03 * ease((t - tp) / 0.15); G['root'].scale = (base.x * k, base.y * k, base.z * k)
        pose(G, arm_r=-150 if t < tp + 0.1 else -20, arm_l=-10)
    UPD.append(f); poof((1.2, -1.6, 6.0), tp)
    Gi = char((-1.0, -3.2, 0.1), rot_z=160, **GIRL); idle(Gi, sway=0.4)
    c = cam_rig(26); cam_path(c, (2.8, -9.0, 4.0), (2.4, -7.8, 4.6), (1.1, -1, 6.0), (1.1, -1, 6.2), dur, shake=0.012)

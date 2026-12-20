# In This Town: YOUR HEIGHT IS YOUR BANK BALANCE (20 Dec, retention rules: frame 1 = craziest moment,
# main character on screen every shot, 20 s, twist mid-way and at the end, last shot loops to the first).
import math, random
from kit2 import *
from patrick_shots import text3d, S, ME, CROWD
from huss2_shots import TEEN
from huss3_shots import sleepy_street
from santa_shots import MAYOR, badge

def poof(loc, t0, n=12, seed=3, size=1.0):
    rnd = random.Random(seed); m = mat("poof", (1, 1, 1), 0.9, emit=0.6); ps = []
    for i in range(n):
        o = sph((0, -999, 0), 1.0, m); ps.append((o, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1), rnd.uniform(0.25, 0.5)))
    def f(t):
        a = t - t0
        for o, dx, dy, dz, r in ps:
            if a < 0 or a > 0.7: o.location = (0, -999, 0); continue
            sc = size * r * (0.4 + a * 1.6) * (1 - a / 0.7 * 0.7)
            o.location = (loc[0] + dx * a * 2.2 * size, loc[1] + dy * a * 2.2 * size, loc[2] + dz * a * 2.2 * size); o.scale = (sc, sc, sc)
    UPD.append(f)

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

KID = dict(ME, face="happy")
MOM = dict(skin="brown", top=(0.55, 0.2, 0.65), pants=(0.2, 0.2, 0.3), hair="long", face="smug", hood=False, scale=S)
GOLDM = (1.0, 0.78, 0.1)

def grow(P, k):
    P['root'].scale = (S * k, S * k, S * k)

def coin(loc, r=0.22):
    c = empty(loc)
    cylz((0, 0, 0), r, 0.06, mat("coin", GOLDM, 0.25, metal=1), 0.01, parent=c, rot=(math.radians(90), 0, 0))
    UPD.append(lambda t: setattr(c.rotation_euler, 'z', t * 4.0))
    return c

def stomp_mayor(x, y_from, y_to, dur, rot_z=0):
    M = char((x, y_from, 0.1), rot_z=rot_z, **dict(MAYOR, face="smug"))
    def f(t):
        k = min(1.0, t / dur); M['root'].location.y = y_from + (y_to - y_from) * k
        pose(M, legs=35 * math.sin(t * 6), arm_l=-15 * math.sin(t * 6), arm_r=15 * math.sin(t * 6))
    UPD.append(f); return M

def lemon_stand(loc=(0, -1.0, 0)):
    x, y, z = loc
    wood = mat("standw", (0.85, 0.65, 0.35), 0.7)
    box((x, y, 0.55), (2.6, 0.9, 1.1), wood, 0.04)
    box((x, y - 0.47, 0.6), (2.4, 0.06, 0.7), mat("standsign", (1, 0.95, 0.4), 0.6), 0.03)
    text3d("LEMONADE 50c", (x, y - 0.52, 0.6), 0.3, (0.85, 0.2, 0.1), extrude=0.02)
    for sx in (-0.8, -0.4, 0.4): cylz((x + sx, y - 0.2, 1.22), 0.12, 0.25, mat("cupy", (1, 0.9, 0.3), 0.2), 0.02)
    box((x, y + 0.9, 0.45), (0.9, 0.9, 0.9), mat("crate", (0.6, 0.4, 0.2), 0.8), 0.03)   # crate he stands on

# ---------- shots ----------
@shot
def HB_00(dur):   # rule + "I'm broke": the kid is ankle-high, the mayor's giant shoes stomp past him, a coin glints
    sleepy_street(0.9)
    K = char((0, -2.0, 0.1), rot_z=0, **dict(KID, face="sad")); grow(K, 0.22)
    def f(t): pose(K, arm_l=-20, arm_r=-20 + 10 * math.sin(t * 3))
    UPD.append(f)
    stomp_mayor(0.9, 3.0, -4.5, dur, rot_z=180)
    coin((-0.5, -2.3, 0.14), 0.12)
    c = cam_rig(22); cam_path(c, (0.2, -4.4, 0.45), (0.1, -3.9, 0.42), (0, -2.0, 0.5), (0, -2.0, 0.55), dur, shake=0.01)

@shot
def HB_01(dur):   # found a coin, grew an inch: he grabs it, POP, a little taller
    sleepy_street(0.9)
    K = char((0, -2.0, 0.1), rot_z=0, **dict(KID, face="happy")); r = K['root']
    cn = coin((0.0, -2.35, 0.14), 0.12)
    T = 0.7
    def f(t):
        if t < T: grow(K, 0.22); pose(K, arm_l=-20, arm_r=-60 * (t / T)); return
        a = t - T; k = 0.22 + 0.06 * min(1.0, a * 6) + 0.012 * math.sin(a * 30) * max(0.0, 1 - a * 3)
        grow(K, k); pose(K, arm_l=-160, arm_r=-160)
        cn.location = (0, -999, 0)
    UPD.append(f)
    poof((0, -2.0, 0.4), T, n=8, seed=5, size=0.25)
    c = cam_rig(24); cam_path(c, (0.2, -4.3, 0.55), (0.1, -3.9, 0.55), (0, -2.0, 0.55), (0, -2.0, 0.65), dur, shake=0.01)

@shot
def HB_02(dur):   # so I opened a lemonade stand: tiny kid on a crate behind the stand
    sleepy_street(0.9); lemon_stand()
    K = char((0, -0.1, 0.92), rot_z=0, **dict(KID, face="smug")); grow(K, 0.3)
    def f(t): pose(K, arm_l=-100 + 15 * math.sin(t * 5), arm_r=-20)
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (0.3, -6.0, 1.5), (0.2, -5.2, 1.5), (0, -0.6, 1.5), (0, -0.6, 1.5), dur, shake=0.01)

@shot
def HB_03(dur):   # every cup, I got taller: customers pay, he pops up taller with each coin
    sleepy_street(0.9); lemon_stand()
    K = char((0, -0.1, 0.92), rot_z=0, **dict(KID, face="happy"))
    q = []
    for i in range(3):
        P = char((1.6 + i * 1.3, -2.4 - i * 0.2, 0.1), rot_z=-60, **dict(TEEN, top=CROWD[i], face="happy")); q.append(P)
    steps = 5
    def f(t):
        n = min(steps, int(t / (dur / steps)) + 1); a = (t % (dur / steps)) / (dur / steps)
        k = 0.3 + 0.13 * (n - 1) + 0.13 * min(1.0, a * 5) + 0.02 * math.sin(a * 25) * max(0.0, 1 - a * 3)
        grow(K, k); pose(K, arm_l=-150, arm_r=-150)
        for i, P in enumerate(q): pose(P, arm_r=-90 + 20 * math.sin(t * 6 + i), arm_l=-10)
    UPD.append(f)
    c = cam_rig(24); cam_path(c, (0.6, -7.5, 2.0), (0.6, -9.0, 2.6), (0.4, -0.8, 1.8), (0.4, -0.8, 2.4), dur, shake=0.01)

@shot
def HB_04(dur):   # by Friday, taller than the mayor: kid as tall as the roofs, mayor and crowd look up
    sleepy_street(0.95)
    K = char((0, 1.5, 0.1), rot_z=0, **dict(KID, face="smug")); grow(K, 4.3)
    def f(t): pose(K, arm_l=-160 + 10 * math.sin(t * 3), arm_r=-15)
    UPD.append(f)
    M = char((1.6, -3.0, 0.1), rot_z=160, **dict(MAYOR, face="shock"))
    crowd = []
    for i, (x, y) in enumerate(((-2.8, -3.6), (-1.2, -4.2), (3.4, -4.0))):
        crowd.append(char((x, y, 0.1), rot_z=180 + (15 if x < 0 else -15), **dict(TEEN, top=CROWD[i + 3], face="shock")))
    def g(t):
        pose(M, arm_l=-40, arm_r=-40)
        for i, P in enumerate(crowd): pose(P, arm_l=-150, arm_r=-150 + 20 * math.sin(t * 7 + i))
    UPD.append(g)
    badge("FRIDAY", (-5.0, 3.0, 6.0), 0.5, (1, 0.84, 0.1))
    c = cam_rig(16); cam_path(c, (0.4, -15.5, 1.2), (0.2, -14.5, 1.3), (0, 0, 8.0), (0, 0, 8.8), dur, shake=0.01)

@shot
def HB_05(dur):   # then Mom asked for rent: Mom at his feet, hand out; giant kid gulps
    sleepy_street(0.95)
    K = char((0, 1.5, 0.1), rot_z=0, **dict(KID, face="shock")); grow(K, 4.3)
    def f(t): pose(K, arm_l=-20, arm_r=-20); K['root'].location.z = 0.1 + 0.03 * math.sin(t * 20)
    UPD.append(f)
    Mo = char((1.9, -1.4, 0.1), rot_z=200, **MOM)
    def g(t): pose(Mo, arm_r=-95 + 5 * math.sin(t * 4), arm_l=-10)
    UPD.append(g)
    badge("RENT DUE", (2.2, -1.2, 3.7), 0.4, (1, 0.35, 0.3))
    c = cam_rig(18); cam_path(c, (1.0, -9.5, 1.0), (0.9, -8.8, 1.1), (0.3, 0, 6.8), (0.3, 0, 7.3), dur, shake=0.01)

@shot
def HB_06(dur):   # back to finding coins: POOF, he shrinks to ankle height next to a coin (loops to frame 1)
    sleepy_street(0.9)
    K = char((0, -2.0, 0.1), rot_z=0, **dict(KID, face="sad"))
    T = 0.5
    def f(t):
        k = 4.3 if t < T else max(0.22, 4.3 - (t - T) * 12.0)
        grow(K, k); pose(K, arm_l=-20, arm_r=-20)
    UPD.append(f)
    poof((0, -2.0, 1.2), T + 0.25, n=12, seed=8, size=0.8)
    coin((-0.5, -2.3, 0.14), 0.12)
    c = cam_rig(22)
    cam_path(c, (0.2, -9.0, 3.5), (0.2, -4.4, 0.45), (0, -2.0, 4.0), (0, -2.0, 0.5), dur, shake=0.01)

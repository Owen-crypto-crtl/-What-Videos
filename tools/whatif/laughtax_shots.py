# In This Town: THE LAUGH TAX — shot builders (kit2). Every laugh costs $1.
import math, random
from kit2 import *
from sets import street
from patrick_shots import room, text3d, stream, money_box, night, S, ME, CROWD

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

COP = dict(skin="tan", top=(0.12, 0.2, 0.55), pants=(0.08, 0.1, 0.25), hair="fade", face="smile", hood=False, hat="cap", scale=S)
COMIC = dict(skin="light", top=(0.95, 0.45, 0.1), pants=(0.15, 0.15, 0.18), hair="blond", hair_col=(0.9, 0.75, 0.3), face="happy", hood=False, scale=S)
CLOWN = dict(skin="light", top=(1.0, 0.85, 0.1), pants=(0.9, 0.12, 0.12), hair="long", hair_col=(1.0, 0.4, 0.05), face="sad", hood=False, scale=S)
GRIM = dict(skin="light", top=(0.08, 0.08, 0.1), pants=(0.08, 0.08, 0.1), hair="fade", hair_col=(0.75, 0.75, 0.78), face="sad", hood=False, hat="top", glasses=True, scale=S)
BABY = dict(skin="brown", top=(0.55, 0.8, 1.0), pants=(0.55, 0.8, 1.0), hair="fade", face="happy", hood=False, scale=0.38)
GOLD = (1.0, 0.72, 0.15)

# ---------- helpers ----------
def laugh(P, t0=0.0, k=1.0, belly=True):
    """Big laugh: fast bounce, lean back, hands on belly."""
    r = P['root']; z0 = r.location.z; rx0 = r.rotation_euler.x
    def f(t):
        if t < t0: return
        b = abs(math.sin((t - t0) * 11)) * k
        r.location.z = z0 + 0.12 * b * P.get('s', 1.0)
        r.rotation_euler.x = rx0 + math.radians(-10 * k - 4 * b)
        if belly: pose(P, arm_l=-40 - 15 * b, arm_r=-40 - 15 * b)
    UPD.append(f); return f

def bill_burst(src, t0=0.0, rate=5.0, life=1.6, up=4.0, spread=2.5, seed=1, n=40, scale=1.0):
    """Dollar bills popping out of a point and flying off (spawned continuously after t0)."""
    bill_proto(); rnd = random.Random(seed)
    bills = []
    for i in range(n):
        o = inst("bill", (0, -999, -50), scale=scale)
        bills.append((o, i / rate, rnd.uniform(-spread, spread), rnd.uniform(-spread * 0.6, spread * 0.3), rnd.uniform(up * 0.7, up * 1.2), rnd.uniform(0, 6.28)))
    cyc = n / rate
    def f(t):
        for o, off, vx, vy, vz, ph in bills:
            a = (t - t0 - off) % cyc if t >= t0 + off else -1
            if a < 0 or a > life: o.location = (0, -999, -50); continue
            sx, sy, sz = src() if callable(src) else src
            o.location = (sx + vx * a, sy + vy * a, sz + vz * a - 2.2 * a * a)
            o.rotation_euler = (ph + a * 6, ph * 0.5 + a * 4, ph + a * 3)
    UPD.append(f)

def head_of(P, dz=0.0):
    def g():
        r = P['root']; return (r.location.x, r.location.y - 0.3, r.location.z + 2.3 * P.get('s', 1.0) / 0.55 * 0.55 + dz)
    return g

def mic(loc):
    cylz((loc[0], loc[1], loc[2] + 1.3), 0.04, 2.6, mat("iron", (0.08, 0.1, 0.12), 0.4, metal=0.6), 0)
    sph((loc[0], loc[1], loc[2] + 2.65), 0.13, mat("micb", (0.05, 0.05, 0.05), 0.3))

def stage_set():
    room(w=18, d=16, h=9, wall=(0.25, 0.06, 0.08), window=False)
    box((0, 4.5, 0.6), (12, 5, 1.2), mat("stagew", (0.35, 0.2, 0.1), 0.6), 0.05)
    box((0, 7.6, 4.5), (14, 0.3, 9), mat_stripes("curtain", (0.6, 0.02, 0.05), (0.45, 0.01, 0.03), 14.0), 0)
    bpy.ops.object.light_add(type='SPOT', location=(0, -2, 8)); L = bpy.context.object; L.data.energy = 2500; L.data.spot_size = 0.6
    look(L, (0, -2, 8), (0, 4.5, 1.5))
    C = char((0, 4.5, 1.2), rot_z=0, **COMIC); mic((0, 3.6, 1.2))
    aud = []
    rnd = random.Random(4)
    for i, (x, y) in enumerate([(-4.5, -1), (-2.2, -1.2), (2.2, -1), (4.5, -1.2), (-3.5, -4), (3.5, -4)]):
        A = char((x, y, 0.1), rot_z=180 + rnd.uniform(-10, 10), skin=rnd.choice(list(toy.SKINS)), top=rnd.choice(CROWD),
                 hair=rnd.choice(["fade", "long", "bun", "blond", "braids"]), face="puff", hood=False, scale=S)
        box((x, y + 0.6, 0.6), (1.6, 1.4, 1.2), mat("seat", (0.3, 0.05, 0.08), 0.7), 0.08)
        idle(A, sway=0.4); aud.append(A)
    return C, aud

# ---------- shots ----------
@shot
def L00(dur):   # a guy laughs on the street, bills fly off him
    street(crowd=5, seed=8)
    P = char((0, -20, 0.1), rot_z=0, **dict(ME, face="happy")); laugh(P, 0.2)
    F = char((2.2, -19.2, 0.1), rot_z=-60, **dict(skin="light", top=(0.3, 0.8, 0.4), pants=(0.2, 0.2, 0.22), hair="long", face="smile", hood=False, scale=S)); idle(F, talk=True)
    bill_burst((0, -20.4, 2.3), t0=0.3, rate=6, seed=2)
    c = cam_rig(24); cam_path(c, (-1.0, -27.5, 1.4), (-0.4, -25.0, 1.7), (0.6, -19, 1.9), (0.4, -19, 2.1), dur)

@shot
def L01(dur):   # comedy club: money streams from the audience to the comedian
    C, aud = stage_set(); idle(C, talk=True)
    stream([(-4, -2, 2.4), (-1, 1, 3.6), (0, 4.2, 2.6)], n=22, speed=5, seed=3)
    stream([(4, -4, 2.4), (1, 1, 3.8), (0.2, 4.2, 2.6)], n=22, speed=5, seed=5)
    c = cam_rig(24); cam_path(c, (0.6, -10.5, 6.0), (0.2, -7.5, 5.4), (0, 4.5, 3.0), (0, 4.5, 3.2), dur)

@shot
def L02(dur):   # police walk on stage and arrest the comedian
    C, aud = stage_set()
    for h in C['shs']: pass
    def hands(t): pose(C, arm_l=-170 + 6 * math.sin(t * 8), arm_r=-170 - 6 * math.sin(t * 8))
    UPD.append(hands)
    for i, sx in enumerate((-1, 1)):
        P = char((sx * 6.5, 4.6, 1.2), rot_z=90 * sx, **COP)
        walk(P, [(sx * 6.5, 4.6, 1.2), (sx * 1.3, 4.6, 1.2)], speed=3.0, t0=0.1 + 0.25 * i, face_end=-90 * sx)
    c = cam_rig(24); cam_path(c, (3.2, 0.2, 3.6), (2.2, 1.0, 3.3), (0, 4.5, 2.6), (0, 4.5, 2.7), dur)

@shot
def L03(dur):   # birthday party nobody came to
    room(w=14, d=12, h=7, wall=(1.0, 0.75, 0.82))
    box((0, 1.5, 1.0), (6, 3, 0.2), mat("tablecl", (1, 1, 1), 0.7), 0.05)
    for x in (-2.6, 2.6):
        for y in (0.4, 2.6): cylz((x, y, 0.45), 0.1, 0.9, mat("leg", (0.9, 0.9, 0.9), 0.5), 0)
    cylz((0, 1.5, 1.45), 0.7, 0.7, mat("cake", (0.98, 0.6, 0.75), 0.6), 0.05)
    for a in range(5):
        cylz((0.4 * math.cos(a * 1.25), 1.5 + 0.4 * math.sin(a * 1.25), 2.0), 0.04, 0.35, mat("candle", (0.3, 0.6, 1), 0.5), 0)
        sph((0.4 * math.cos(a * 1.25), 1.5 + 0.4 * math.sin(a * 1.25), 2.25), 0.06, mat("flame", (1, 0.7, 0.2), 0.3, emit=6))
    for i, x in enumerate((-2.5, -1.2, 1.2, 2.5)):
        box((x, -0.6, 0.6), (1.0, 1.0, 1.2), mat("chair", (0.95, 0.85, 0.3), 0.6), 0.08)
        if i == 0:
            K = char((x, -0.6, 0.9), rot_z=180, **dict(ME, face="sad", top=(0.4, 0.75, 1.0), scale=0.4))
            cylz((x, -0.6, 3.0), 0.18, 0.45, mat("phat", (0.95, 0.2, 0.6), 0.5), 0.02)
            idle(K, sway=0.5)
    rnd = random.Random(2); balloons = []
    for i in range(6):
        b = sph((rnd.uniform(-5, 5), rnd.uniform(2, 5), rnd.uniform(4.6, 5.8)), 0.5, mat("bal%d" % i, rnd.choice(CROWD), 0.25), scale=(1, 1, 1.2)); balloons.append((b, b.location.z, rnd.uniform(0, 6)))
    def f(t):
        for b, z0, ph in balloons: b.location.z = z0 + 0.15 * math.sin(t * 1.5 + ph)
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (0, -9.5, 3.4), (-0.8, -7.5, 2.8), (0, 1, 1.8), (-1.2, 0, 1.6), dur, shake=0.02)

@shot
def L04(dur):   # CLOWNS ILLEGAL — cop leads a sad clown past the sign
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.6); hills(160); paving(-30, 30, -30, 10)
    for i, x in enumerate((-16, -7, 2, 11)): building((x, 0, 0), w=8.8, floors=3, d=8, seed=40 + i)
    cylz((-5.5, -12, 2.2), 0.12, 4.4, mat("post", (0.6, 0.6, 0.65), 0.4, metal=0.5), 0)
    box((-5.5, -12, 4.6), (4.6, 0.15, 2.0), mat("signw", (1, 1, 1), 0.5), 0.05)
    text3d("NO CLOWNS", (-5.5, -12.1, 4.95), 0.62, (0.9, 0.05, 0.05), rot=(math.radians(90), 0, 0))
    text3d("BY LAW", (-5.5, -12.1, 4.15), 0.45, (0.1, 0.1, 0.1), rot=(math.radians(90), 0, 0))
    Cl = char((3, -12.5, 0.1), rot_z=90, **CLOWN); sph((0, -0.72, 4.55), 0.16, mat("nose", (1, 0.02, 0.02), 0.2), parent=Cl['root'])
    Co = char((4.4, -12.0, 0.1), rot_z=90, **COP)
    walk(Cl, [(1.5, -13.2, 0.1), (-6, -13.2, 0.1)], speed=1.5); walk(Co, [(2.9, -12.8, 0.1), (-4.6, -12.8, 0.1)], speed=1.5)
    c = cam_rig(22); cam_path(c, (-1.5, -25, 2.4), (-2.5, -23.5, 2.5), (-2.0, -12, 2.9), (-3.0, -12, 3.0), dur)

@shot
def L05(dur):   # tickling is a felony — guy in a jail cell holding a feather
    room(w=10, d=8, h=6, wall=(0.55, 0.57, 0.6), window=False)
    box((0, 3.2, 0.5), (4, 1.4, 1.0), mat("bunk", (0.4, 0.4, 0.45), 0.6), 0.05)
    P = char((0.5, 1.4, 0.1), rot_z=0, **dict(skin="tan", top=(1, 0.5, 0.05), pants=(1, 0.5, 0.05), hair="braids", face="sad", hood=False, scale=S))
    def f(t): pose(P, arm_l=None, arm_r=-95 + 8 * math.sin(t * 2))
    UPD.append(f)
    fe = box((1.35, 0.5, 2.1), (0.08, 0.05, 1.1), mat("feather", (1, 1, 1), 0.8), 0.02, rot=(0, math.radians(-25), 0))
    for i in range(-6, 7): cylz((i * 0.55, -1.0, 3.0), 0.06, 6, mat("bars", (0.2, 0.2, 0.22), 0.3, metal=0.8), 0)
    box((0, -1.0, 5.9), (8, 0.2, 0.2), mat("bars", (0.2, 0.2, 0.22), 0.3, metal=0.8), 0)
    c = cam_rig(28); cam_path(c, (0.3, -6.5, 2.3), (0.4, -4.2, 2.2), (0.6, 1.4, 1.9), (0.8, 1.2, 2.0), dur, shake=0.02)

@shot
def L06(dur):   # Grimsby's gold mansion on a hill of money
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.6); hills(160)
    for i in range(5): cloud((-50 + i * 25, 120, 38), 2.0, i)
    building((0, 14, 0), w=20, floors=4, d=12, wall=GOLD, shut=(0.6, 0.4, 0.05), shop=False, seed=4)
    box((0, 6.5, 0.15), (24, 6, 0.3), mat("marble", (0.95, 0.94, 0.9), 0.3), 0.05)
    for x in (-8, -4, 4, 8): cylz((x, 7.8, 3.5), 0.45, 7, mat("pillar", (1, 0.98, 0.92), 0.4), 0.05)
    for i, (x, y) in enumerate([(-11, 3), (11, 3), (-9, -2), (9, -1), (-13, 8), (13, 8)]): money_box((x, y, 0.8), (3, 2, 1.6))
    falling_money((0, 8), (30, 20), 20, 40, 1.5, seed=6)
    c = cam_rig(22); cam_path(c, (0, -16, 1.2), (0, -11, 7.5), (0, 12, 5), (0, 14, 8), dur, shake=0.02)

@shot
def L07(dur):   # Grimsby on a gold throne, stone face, a clown juggles for him — nothing
    room(w=14, d=12, h=8, wall=(0.85, 0.65, 0.15))
    box((0, 3.5, 1.0), (3.4, 2.4, 2.0), mat("gold", GOLD, 0.25, metal=1.0), 0.1)
    box((0, 4.6, 3.2), (3.4, 0.4, 4.4), mat("gold", GOLD, 0.25, metal=1.0), 0.1)
    G = char((0, 3.3, 2.0), rot_z=0, **GRIM)
    for h in G['hips']: h.rotation_euler.x = math.radians(-80)
    def g(t):
        for h in G['hips']: h.rotation_euler.x = math.radians(-80)
    UPD.append(g)
    money_box((-4.5, 3.5, 1.2), (2.6, 2.2, 2.4)); money_box((4.5, 3.5, 1.0), (2.6, 2.2, 2.0))
    Cl = char((2.2, -0.4, 0.1), rot_z=200, **dict(CLOWN, face="happy")); sph((0, -0.72, 4.55), 0.16, mat("nose", (1, 0.02, 0.02), 0.2), parent=Cl['root'])
    balls = [sph((0, 0, 0), 0.18, mat("jb%d" % i, CROWD[i], 0.3)) for i in range(3)]
    def j(t):
        pose(Cl, arm_l=-70 + 25 * math.sin(t * 9), arm_r=-70 - 25 * math.sin(t * 9))
        for i, b in enumerate(balls):
            a = t * 5 + i * 2.09; b.location = (2.2 + 0.8 * math.cos(a), -1.0, 3.2 + 0.9 * abs(math.sin(a)))
    UPD.append(j)
    c = cam_rig(26); cam_path(c, (-2.2, -8.5, 3.0), (-1.2, -5.5, 3.2), (0.8, 2.0, 3.0), (0.4, 2.5, 3.4), dur, shake=0.015)

def my_room(stack=False):
    room(w=12, d=10, h=7, wall=(0.75, 0.88, 0.75))
    box((3.8, 3.5, 1.5), (2.6, 2.0, 3.0), mat("safe", (0.2, 0.22, 0.25), 0.4, metal=0.6), 0.1)
    cylz((3.8, 2.45, 1.8), 0.35, 0.15, mat("dial", (0.8, 0.8, 0.85), 0.3, metal=1), 0.02, rot=(math.radians(90), 0, 0))
    if stack:
        for i, (x, y, h) in enumerate([(-3.5, 3, 2.4), (-1.5, 3.6, 3.2), (0.6, 3.4, 1.8)]): money_box((x, y, h / 2), (1.8, 1.2, h))

@shot
def L08(dur):   # "Me? I'm careful." — narrator holding in a laugh, hands over mouth
    my_room()
    P = char((0, 0.5, 0.1), rot_z=0, **dict(ME, face="puff"))
    def f(t): pose(P, arm_l=-12 + 4 * math.sin(t * 9), arm_r=-12 - 4 * math.sin(t * 9)); P['root'].location.z = 0.1 + 0.02 * math.sin(t * 13)
    UPD.append(f)
    c = cam_rig(32); cam_path(c, (0.2, -6.0, 2.2), (0.1, -4.6, 2.3), (0, 0.5, 2.2), (0, 0.5, 2.4), dur, shake=0.015)

@shot
def L09(dur):   # $400,000 saved — narrator smug next to stacks of cash
    my_room(stack=True)
    P = char((1.0, 0.5, 0.1), rot_z=-15, **dict(ME, face="smug"))
    def f(t): pose(P, arm_l=-20, arm_r=-150 + 10 * math.sin(t * 3))
    UPD.append(f)
    text3d("$400,000", (-1.2, 2.2, 5.0), 1.0, (0.1, 0.75, 0.2))
    c = cam_rig(22); cam_path(c, (1.5, -8.5, 2.2), (0.5, -7.0, 2.8), (0, 2, 2.4), (-0.4, 2, 3.0), dur, shake=0.015)

def nursery(dog=False, bubbles=False, cake=False, baby=None):
    room(w=12, d=10, h=7, wall=(0.7, 0.85, 1.0))
    # high chair
    box((0, 1.5, 1.4), (1.6, 1.6, 0.2), mat("hc", (1, 1, 1), 0.5), 0.05)
    for x in (-0.65, 0.65):
        for y in (0.85, 2.15): cylz((x, y, 0.7), 0.06, 1.4, mat("hc", (1, 1, 1), 0.5), 0)
    box((0, 0.6, 1.8), (1.8, 0.4, 0.12), mat("tray", (1, 0.8, 0.2), 0.5), 0.04)
    B = char((0, 1.6, 1.5), rot_z=0, **(baby or BABY)); B['s'] = 0.38
    bill_burst(lambda: (B['root'].location.x, B['root'].location.y - 0.3, B['root'].location.z + 1.6), t0=0.15, rate=4, up=3.2, spread=2.4, seed=7, n=24, scale=0.5)
    laugh(B, 0.0, 1.0, belly=False)
    def armsf(t): pose(B, arm_l=-150 + 30 * math.sin(t * 10), arm_r=-150 - 30 * math.sin(t * 10))
    UPD.append(armsf)
    if bubbles:
        rnd = random.Random(9); bs = []
        for i in range(14):
            o = sph((0, 0, 0), rnd.uniform(0.12, 0.3), mat("bubble", (0.75, 0.9, 1.0), 0.05, emit=0.4)); bs.append((o, rnd.uniform(-3, 3), rnd.uniform(-1, 2), rnd.uniform(0, 4), rnd.uniform(0.5, 0.9)))
        def bf(t):
            for o, x, y, ph, sp in bs: o.location = (x + 0.3 * math.sin(t + ph), y, 0.8 + ((t * sp + ph) % 4.5))
        UPD.append(bf)
    if dog:
        d = empty((-6, -0.5, 0)); m = mat("dog", (0.8, 0.55, 0.3), 0.7)
        box((0, 0, 0.9), (1.6, 0.7, 0.7), m, 0.15, parent=d); box((0.95, 0, 1.35), (0.7, 0.6, 0.6), m, 0.15, parent=d)
        box((1.15, -0.32, 1.65), (0.15, 0.1, 0.3), mat("dogk", (0.3, 0.2, 0.1), 0.7), 0.03, parent=d)
        for x in (-0.55, 0.55):
            for y in (-0.22, 0.22): box((x, y, 0.3), (0.2, 0.2, 0.6), m, 0.05, parent=d)
        def df(t): d.location = (-6 + 2.2 * t, -0.5, 0.06 * abs(math.sin(t * 9))); d.rotation_euler.z = 0
        UPD.append(df)
    if cake:
        cylz((-0.55, 0.6, 2.06), 0.3, 0.4, mat("cake2", (0.98, 0.6, 0.75), 0.6), 0.04)
        text3d("1", (-0.55, 0.6, 2.6), 0.5, (0.3, 0.6, 1.0), rot=(math.radians(90), 0, 0), extrude=0.06)
    return B

@shot
def L10(dur):   # baby brother laughs at everything — bills flying off him
    nursery()
    c = cam_rig(38); cam_path(c, (1.2, -5.5, 3.0), (0.4, -4.2, 2.9), (0, 1.6, 2.75), (0, 1.6, 2.85), dur, shake=0.02)

@shot
def L11(dur):   # peekaboo, bubbles, the dog
    B = nursery(dog=True, bubbles=True)
    P = char((-2.2, -0.3, 0.1), rot_z=200, **ME)
    def f(t):
        ph = (t * 1.6) % 2
        if ph < 1: pose(P, arm_l=-150, arm_r=-150)
        else: pose(P, arm_l=-100, arm_r=-100)
    UPD.append(f)
    c = cam_rig(22); cam_path(c, (0.5, -8.0, 3.2), (0.0, -7.0, 3.0), (-0.8, 1, 2.3), (-0.6, 1, 2.4), dur, shake=0.02)

@shot
def L12(dur):   # he's one year old (cake with a 1)
    nursery(cake=True)
    c = cam_rig(34); cam_path(c, (0.3, -4.6, 3.0), (0.1, -3.8, 2.95), (-0.1, 1.2, 2.6), (-0.1, 1.2, 2.65), dur, shake=0.012)

@shot
def L13(dur):   # ...and $40,000 in debt — pull back, big red number, narrator facepalm
    nursery()
    text3d("-$40,000", (0, 3.5, 4.6), 1.1, (0.95, 0.05, 0.05))
    P = char((2.4, 0.2, 0.1), rot_z=-25, **dict(ME, face="sad"))
    def f(t): pose(P, arm_l=-10, arm_r=-160)
    UPD.append(f)
    c = cam_rig(24); cam_path(c, (0.2, -4.8, 2.9), (0.0, -9.5, 3.6), (0, 1.6, 2.7), (0, 2, 3.4), dur, shake=0.015)

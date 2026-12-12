# In This Town: PAY WITH YOUR AGE — shot builders (kit2). Prices are in years of your life.
import math, random
from kit2 import *
from sets import street
from patrick_shots import room, text3d, money_box, S, ME, GRAN, CROWD, rocking_chair
from laughtax_shots import nursery, GOLD

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

KID = dict(skin="tan", top=(0.2, 0.7, 0.4), pants=(0.12, 0.2, 0.45), hair="fade", face="happy", hood=False, scale=0.42)
GRANDPA = dict(skin="light", top=(0.45, 0.32, 0.2), pants=(0.3, 0.3, 0.32), hair="fade", hair_col=(0.85, 0.85, 0.88), face="smile", hood=False, glasses=True, scale=S)
CASH = dict(skin="brown", top=(0.9, 0.2, 0.2), pants=(0.15, 0.15, 0.18), hair="bun", face="smile", hood=False, scale=S)

def recolor(name, col_fn):
    m = bpy.data.materials.get(name)
    if not m: return
    b = m.node_tree.nodes["Principled BSDF"]
    def f(t): b.inputs["Base Color"].default_value = (*col_fn(t), 1)
    UPD.append(f)

def poof(loc, t0, n=16, seed=3):
    rnd = random.Random(seed); m = mat("poof", (1, 1, 1), 0.9, emit=0.6); ps = []
    for i in range(n):
        o = sph((0, -999, 0), 1.0, m); ps.append((o, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1), rnd.uniform(0.25, 0.5)))
    def f(t):
        a = t - t0
        for o, dx, dy, dz, r in ps:
            if a < 0 or a > 0.9: o.location = (0, -999, 0); continue
            s = r * (0.4 + a * 1.6) * (1 - a / 0.9 * 0.6)
            o.location = (loc[0] + dx * a * 2.2, loc[1] + dy * a * 2.2, loc[2] + dz * a * 2.2); o.scale = (s, s, s)
    UPD.append(f)

def shop():
    room(w=14, d=12, h=7, wall=(1.0, 0.93, 0.7))
    box((0, 1.5, 0.9), (8, 1.6, 1.8), mat("counter", (0.55, 0.3, 0.15), 0.6), 0.05)
    box((0, 5.6, 4.3), (9, 0.2, 3.6), mat("board", (0.12, 0.14, 0.12), 0.8), 0.05)
    for i, (item, price) in enumerate([("CANDY", "1 DAY"), ("PHONE", "1 YEAR"), ("CAR", "20 YEARS")]):
        text3d(item, (-2.0, 5.45, 5.4 - i * 1.0), 0.55, (1, 1, 1), extrude=0.02)
        text3d(price, (2.2, 5.45, 5.4 - i * 1.0), 0.55, (1, 0.85, 0.1), extrude=0.02)
    C = char((0, 3.0, 0.1), rot_z=0, **CASH); idle(C, talk=True)
    return C

@shot
def P00(dur):   # the shop price board: prices in years
    shop()
    c = cam_rig(26); cam_path(c, (0.5, -7.5, 3.2), (0.2, -3.0, 3.9), (0, 4, 3.8), (0, 5, 4.4), dur, shake=0.015)

@shot
def P01(dur):   # chocolate bar on the counter, tag 1 DAY
    shop()
    box((-0.6, 1.2, 1.9), (1.2, 0.5, 0.15), mat("choco", (0.35, 0.18, 0.08), 0.5), 0.03)
    box((-0.6, 1.2, 1.98), (0.8, 0.52, 0.02), mat("wrap", (0.9, 0.1, 0.15), 0.4), 0.0)
    box((0.9, 0.9, 2.3), (1.1, 0.06, 0.6), mat("tag", (1, 1, 1), 0.5), 0.02)
    text3d("1 DAY", (0.9, 0.86, 2.3), 0.3, (0.9, 0.1, 0.1), extrude=0.01)
    c = cam_rig(34); cam_path(c, (0.3, -3.2, 2.9), (0.2, -2.4, 2.7), (0.1, 1.2, 2.0), (0.1, 1.2, 2.0), dur, shake=0.01)

@shot
def P02(dur):   # phone costs a year — customer's hair goes grey as she pays
    shop()
    box((0.6, 1.2, 1.95), (0.5, 0.9, 0.06), mat("phone", (0.05, 0.05, 0.08), 0.2), 0.02)
    box((0.6, 1.17, 1.99), (0.42, 0.8, 0.01), mat("screen", (0.3, 0.6, 1.0), 0.1, emit=1.5), 0.0)
    P = char((0.3, -0.6, 0.1), rot_z=180, **dict(skin="light", top=(0.3, 0.5, 0.95), pants=(0.15, 0.15, 0.2), hair="long", hair_col=(0.15, 0.08, 0.03), face="smile", hood=False, scale=S))
    recolor("hair_%s" % str((0.15, 0.08, 0.03)), lambda t: tuple(a + (b - a) * ease((t - 0.8) / 0.8) for a, b in zip((0.15, 0.08, 0.03), (0.6, 0.6, 0.62))))
    c = cam_rig(26); cam_path(c, (2.8, -4.5, 3.0), (2.2, -3.6, 3.0), (0.3, 0, 2.4), (0.3, 0, 2.5), dur, shake=0.012)

@shot
def P03(dur):   # kids are broke — sitting on the curb, pockets out
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.6); hills(160); paving(-30, 30, -30, 10)
    building((0, -9.5, 0), w=14, floors=2, d=8, wall=(1.0, 0.75, 0.85), shop=True, seed=12)
    text3d("CANDY", (0, -13.6, 6.2), 1.4, (0.95, 0.2, 0.5))
    box((0, -15.0, 0.18), (10, 1.2, 0.36), mat("curb", (0.95, 0.95, 0.92), 0.6), 0.03)
    for i, x in enumerate((-1.4, 0.0, 1.4)):
        K = char((x, -15.3, 0.36), rot_z=0, **dict(KID, top=CROWD[i], face="sad"))
        for h in K['hips']: h.rotation_euler.x = math.radians(-80)
        K['root'].location.z = 0.36 - 0.35
        def g(t, K=K):
            for h in K['hips']: h.rotation_euler.x = math.radians(-80)
            pose(K, arm_l=-15, arm_r=-15)
        UPD.append(g)
    c = cam_rig(26); cam_path(c, (0.6, -22.5, 1.6), (0.2, -21.0, 1.8), (0, -15, 1.8), (0, -14, 2.2), dur, shake=0.015)

@shot
def P04(dur):   # a kid buys a bike and turns into a baby (poof)
    street(crowd=3, seed=23)
    bike = empty((0, -14, 0.1)); m = mat("bike", (0.95, 0.2, 0.2), 0.4, metal=0.3); tm = mat("tyre", (0.05, 0.05, 0.05), 0.8)
    for y in (-1.0, 1.0):
        bpy.ops.mesh.primitive_torus_add(location=(0, y, 0.6), major_radius=0.55, minor_radius=0.08, rotation=(0, math.radians(90), 0)); w = bpy.context.object; w.data.materials.append(tm); w.parent = bike
    box((0, 0, 1.0), (0.12, 2.0, 0.12), m, 0.03, parent=bike); box((0, -0.2, 1.35), (0.4, 0.6, 0.12), m, 0.03, parent=bike)
    box((0, -1.0, 1.5), (0.9, 0.08, 0.08), m, 0.02, parent=bike)
    K = char((0, -14.2, 1.2), rot_z=0, **KID)
    for h in K['hips']: h.rotation_euler.x = math.radians(-60)
    tp = dur * 0.55; base = K['root'].scale.copy()
    def f(t):
        for h in K['hips']: h.rotation_euler.x = math.radians(-60)
        k = 1 - 0.38 * ease((t - tp) / 0.25); K['root'].scale = (base.x * k, base.y * k, base.z * k)
        pose(K, arm_l=-80, arm_r=-80)
    UPD.append(f); poof((0, -14.6, 2.0), tp - 0.05)
    c = cam_rig(28); cam_path(c, (2.5, -20.5, 2.0), (1.8, -19.0, 1.9), (0, -14, 1.6), (0, -14, 1.5), dur, shake=0.015)

@shot
def P05(dur):   # old people are the rich ones — elders in top hats outside a gold bank
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.6); hills(160); paving(-30, 30, -30, 10)
    building((0, 6, 0), w=16, floors=3, d=8, wall=GOLD, shut=(0.6, 0.4, 0.05), shop=False, seed=5)
    text3d("BANK", (0, 1.85, 9.0), 1.6, (0.3, 0.2, 0.05))
    rnd = random.Random(3)
    for i, x in enumerate((-4.5, -1.5, 1.5, 4.5)):
        E = char((x, -2.5 + rnd.uniform(-0.6, 0.6), 0.1), rot_z=rnd.uniform(-20, 20), **dict(GRANDPA if i % 2 else GRAN, top=CROWD[i], hat="top" if i % 2 else None))
        idle(E, sway=0.6)
        money_box((x + 0.9, -3.2, 0.5), (0.8, 0.5, 0.8))
    falling_money((0, -2), (16, 10), 14, 30, 1.4, seed=8)
    c = cam_rig(22); cam_path(c, (0.6, -14, 2.0), (0.2, -11.5, 3.0), (0, -2, 2.4), (0, 0, 3.5), dur, shake=0.015)

def mall(door_open=True):
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.6); hills(160); paving(-30, 30, -30, 10)
    building((0, 6, 0), w=22, floors=2, d=8, wall=(0.85, 0.9, 1.0), shop=True, seed=9)
    text3d("MALL", (0, 1.85, 6.4), 1.5, (0.9, 0.2, 0.5))
    box((0, 1.95, 1.6), (3.2, 0.2, 3.2), mat("doorglass", (0.2, 0.25, 0.3), 0.05), 0.02)

@shot
def P06(dur):   # Grandma (80) walks into the mall
    mall(); G = char((-1.5, -9, 0.1), rot_z=0, **GRAN)
    walk(G, [(-1.5, -9, 0.1), (0, -4, 0.1), (0, 1.2, 0.1)], speed=2.0)
    c = cam_rig(26); cam_path(c, (2.5, -14, 2.2), (1.8, -12.0, 2.3), (-0.8, -5, 2.4), (0, -1, 2.4), dur, shake=0.015)

@shot
def P07(dur):   # ...walks out at 25 with six shopping bags
    mall()
    G = char((0, 1.0, 0.1), rot_z=180, **dict(GRAN, hair="long", hair_col=(0.12, 0.06, 0.03), top=(0.95, 0.3, 0.55), glasses=False, face="happy"))
    walk(G, [(0, 1.0, 0.1), (0, -5, 0.1), (1.0, -8, 0.1)], speed=1.9)
    cols = [(0.95, 0.2, 0.3), (0.2, 0.6, 0.95), (1, 0.8, 0.1), (0.3, 0.8, 0.4), (0.7, 0.3, 0.9), (1, 0.5, 0.1)]
    for i, col in enumerate(cols):
        sx = -1 if i % 2 else 1
        box((sx * (1.15 + 0.25 * (i // 2)), 0.1 * (i // 2), 1.2 - 0.1 * (i // 2)), (0.5, 0.8, 0.9), mat("bag%d" % i, col, 0.6), 0.04, parent=G['root'])
    c = cam_rig(26); cam_path(c, (-0.8, -14, 2.2), (-0.4, -13.0, 2.2), (0.4, -5, 2.6), (0.6, -6.5, 2.4), dur, shake=0.015)

@shot
def P08(dur):   # Grandpa, 97, saved his whole life
    room(w=12, d=10, h=7, wall=(0.9, 0.8, 0.65))
    ch = rocking_chair((0, 1.0, 0.5))
    G = char((0, 1.2, 0.3), rot_z=0, **GRANDPA)
    for h in G['hips']: h.rotation_euler.x = math.radians(-80)
    def f(t):
        a = math.radians(5 * math.sin(t * 2.2)); ch.rotation_euler.x = a; G['root'].rotation_euler.x = a
        for h in G['hips']: h.rotation_euler.x = math.radians(-80)
    UPD.append(f)
    for i, (x, h) in enumerate([(-3.5, 3.0), (3.5, 2.4), (-4.2, 1.2), (4.3, 1.6)]): money_box((x, 3.0, h / 2), (1.6, 1.2, h))
    text3d("AGE 97", (0, 4.6, 5.3), 1.0, (1, 0.85, 0.1))
    c = cam_rig(28); cam_path(c, (0.4, -7.5, 2.6), (0.2, -5.6, 2.5), (0, 1.5, 2.2), (0, 1.5, 2.4), dur, shake=0.012)

@shot
def P09(dur):   # he bought the whole town — SOLD over the town
    street(crowd=10, seed=31)
    text3d("SOLD", (0, 12, 13), 9.0, (0.95, 0.1, 0.1), extrude=0.8)
    G = char((0, -30, 0.1), rot_z=0, **GRANDPA); pose(G, arm_r=-170, arm_l=-20)
    def f(t): pose(G, arm_r=-165 + 10 * math.sin(t * 6), arm_l=-20)
    UPD.append(f)
    c = cam_rig(20); cam_path(c, (0, -40, 2.0), (0, -46, 14), (0, -28, 3), (0, 10, 10), dur, shake=0.015)

@shot
def P10(dur):   # He's two now — baby grandpa with top hat and glasses
    B = nursery(baby=dict(skin="light", top=(0.95, 0.95, 1), pants=(0.95, 0.95, 1), hair="fade", hair_col=(0.85, 0.85, 0.88), face="happy", hood=False, glasses=True, scale=0.38))
    cylz((0, 1.6, 3.58), 0.35, 0.05, mat("hatk", (0.03, 0.03, 0.03), 0.4), 0.01); cylz((0, 1.6, 3.88), 0.25, 0.55, mat("hatk", (0.03, 0.03, 0.03), 0.4), 0.01)
    text3d("AGE 2", (0, 3.8, 4.8), 0.9, (1, 0.85, 0.1))
    c = cam_rig(38); cam_path(c, (0.6, -5.0, 2.9), (0.2, -4.0, 2.85), (0, 1.6, 2.75), (0, 1.6, 2.8), dur, shake=0.015)

@shot
def P11(dur):   # babysitting the richest man in the world — gold nursery, baby throws a gold card
    room(w=12, d=10, h=7, wall=(0.85, 0.65, 0.15))
    box((0, 1.5, 1.4), (1.6, 1.6, 0.2), mat("gold", GOLD, 0.25, metal=1.0), 0.05)
    for x in (-0.65, 0.65):
        for y in (0.85, 2.15): cylz((x, y, 0.7), 0.06, 1.4, mat("gold", GOLD, 0.25, metal=1.0), 0)
    Bb = char((0, 1.6, 1.5), rot_z=0, **dict(skin="light", top=(0.95, 0.95, 1), pants=(0.95, 0.95, 1), hair="fade", hair_col=(0.85, 0.85, 0.88), face="smug", hood=False, glasses=True, scale=0.38))
    cylz((0, 1.6, 3.58), 0.35, 0.05, mat("hatk", (0.03, 0.03, 0.03), 0.4), 0.01); cylz((0, 1.6, 3.88), 0.25, 0.55, mat("hatk", (0.03, 0.03, 0.03), 0.4), 0.01)
    card = box((0.4, 1.2, 2.4), (0.5, 0.05, 0.32), mat("gold", GOLD, 0.25, metal=1.0), 0.02)
    def f(t):
        k = (t * 0.9) % 1.6
        pose(Bb, arm_r=-100 - 60 * math.sin(min(1, k * 3) * math.pi), arm_l=-20)
        u = min(1, k / 0.6); card.location = (0.4 + 2.4 * u, 1.2 - 1.4 * u, 2.4 + 1.2 * u - 1.6 * u * u); card.rotation_euler.z = u * 12
    UPD.append(f)
    P = char((2.6, -0.4, 0.1), rot_z=-30, **dict(ME, face="sad")); idle(P, sway=0.5)
    for i, (x, h) in enumerate([(-3.8, 2.4), (-2.4, 1.6), (4.0, 2.0)]): money_box((x, 3.2, h / 2), (1.4, 1.1, h))
    c = cam_rig(26); cam_path(c, (0.2, -7.5, 2.9), (0.6, -6.0, 2.9), (0.8, 1.0, 2.4), (1.0, 1.0, 2.5), dur, shake=0.015)

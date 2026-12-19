# In This Town: "The more friends you have, the taller you get" (19 Dec overnight).
# Emotional/wholesome twist (what's trending in Roblox-story Shorts this week), ~26 s.
# Popular kid towers over the school; the new kid is pencil-sized. Nobody sits with him at lunch. I do.
# He grows every day; by Friday the class sits with him. Now he's the tallest kid in school... and still sits next to me.
import math, random
from kit2 import *
from patrick_shots import text3d, S, ME, CROWD, school, room
from gta_shots import sit, person

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

NAR = dict(ME, face="happy")
POP = dict(skin="light", top=(0.95, 0.75, 0.1), pants=(0.15, 0.2, 0.4), hair="blond", hair_col=(0.95, 0.8, 0.3), face="smug", hood=False, scale=S)
NEW = dict(skin="dark", top=(0.2, 0.75, 0.55), pants=(0.15, 0.15, 0.25), hair="fade", face="sad", hood=True, scale=S)

def kid(loc, base, k=1.0, rot_z=0, face=None):
    d = dict(base, scale=S * k)
    if face: d['face'] = face
    return char(loc, rot_z=rot_z, **d)

def schoolyard(seed=4):
    toy.ground((0.36, 0.72, 0.3), 600); paving(-30, 30, -24, 8)
    school((0, 14, 0)); hills(170)
    rnd = random.Random(seed)
    for i in range(5): cloud((rnd.uniform(-50, 50), 70 + rnd.uniform(0, 40), rnd.uniform(28, 40)), 2.0, seed + i)
    for x in (-16, 16): toy.tree((x, 6, 0), 1.3)
    toy.sun((50, -20, 30), 3.6)

def fans(n, cx, cy, r=3.0, seed=2, faces=("happy", "smile")):
    rnd = random.Random(seed); out = []
    for i in range(n):
        a = math.pi * (0.15 + 0.7 * i / max(1, n - 1)); x, y = cx + r * math.cos(a) * 1.6, cy - r * math.sin(a) * 0.7
        P = char((x, y, 0.1), rot_z=rnd.uniform(-20, 20), **person(seed * 10 + i, face=rnd.choice(faces))); out.append((P, i))
    def cheer(t):
        for P, i in out: pose(P, arm_l=-150 + 25 * math.sin(t * 7 + i), arm_r=-150 - 25 * math.sin(t * 7 + i))
    UPD.append(cheer); return out

@shot
def F_00(dur):   # COLD OPEN: giant popular kid towering over the school yard; the pencil-sized new kid at his feet
    schoolyard()
    P = kid((1.8, 0.0, 0.1), POP, 5.0); idle(P, sway=0.3)
    N = kid((-0.6, -3.2, 0.1), NEW, 0.13)
    c = cam_rig(18); cam_path(c, (-1.6, -7.5, 0.25), (-1.3, -6.6, 0.3), (0.0, -1.0, 3.5), (0.3, -1.0, 4.5), dur, shake=0.012)

@shot
def F_01(dur):   # "The popular kid is taller than the school." — wide, fans cheering round his ankles
    schoolyard()
    P = kid((0.0, 7.0, 0.1), POP, 5.4); idle(P, wave=True, sway=0.3)
    fans(7, 0.0, 4.5, r=4.0)
    c = cam_rig(20); cam_path(c, (0, -24, 3.0), (0, -21, 3.4), (0, 6, 8.5), (0, 6, 9.5), dur, shake=0.01)

def cafeteria():
    room(w=18, d=14, h=7, wall=(0.98, 0.92, 0.8))
    tw = mat("lunchtable", (0.85, 0.55, 0.3), 0.6); leg = mat("tableleg", (0.3, 0.3, 0.32), 0.4, metal=0.6)
    tables = [(-4.5, 1.5), (4.5, 1.5), (0.0, -2.5)]
    for x, y in tables:
        box((x, y, 1.35), (5.0, 1.8, 0.16), tw, 0.04)
        for sx in (-2.2, 2.2): box((x + sx, y, 0.67), (0.18, 1.4, 1.34), leg, 0.02)
        for sy in (-1.35, 1.35): box((x, y + sy, 0.75), (4.6, 0.5, 0.12), tw, 0.03)
    text3d("LUNCH", (0, 6.8, 5.6), 0.9, (0.9, 0.2, 0.2))
    return tables

def tray(loc, s=1.0, parent=None):
    r = empty(loc, 0, parent=parent); r.scale = (s, s, s)
    box((0, 0, 0.04), (0.9, 0.6, 0.06), mat("tray", (0.3, 0.55, 0.85), 0.5), 0.02, parent=r)
    sph((-0.2, 0, 0.14), 0.13, mat("apple", (0.85, 0.1, 0.1), 0.4), parent=r)
    box((0.2, 0, 0.12), (0.3, 0.3, 0.12), mat("sandw", (0.95, 0.8, 0.5), 0.7), 0.03, parent=r)
    return r

def pencil(loc, rot_z=0):
    r = empty(loc, rot_z)
    cylz((0, 0, 0), 0.06, 1.2, mat("pencilY", (1, 0.8, 0.1), 0.5), 0.01, parent=r, rot=(0, math.radians(90), 0))
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.06, depth=0.18, location=(0.69, 0, 0), rotation=(0, math.radians(90), 0))
    o = bpy.context.object; o.data.materials.append(mat("wood", (0.95, 0.8, 0.6), 0.6)); o.parent = r
    cylz((-0.64, 0, 0), 0.062, 0.1, mat("eraser", (1, 0.55, 0.6), 0.6), 0.01, parent=r, rot=(0, math.radians(90), 0))
    return r

@shot
def F_02(dur):   # "The new kid? He's the size of a pencil." — macro on the table top
    cafeteria()
    N = kid((0.0, -2.6, 1.43), NEW, 0.13); idle(N, sway=0.4)
    pencil((0.15, -2.9, 1.49), rot_z=8); tray((-0.9, -2.3, 1.43), 1.0)
    c = cam_rig(40); cam_path(c, (0.35, -4.6, 1.75), (0.3, -4.2, 1.72), (0.05, -2.6, 1.6), (0.05, -2.6, 1.6), dur, shake=0.004)
    dof(c, 1.7, 2.2)

@shot
def F_03(dur):   # "Nobody sat with him at lunch." — wide: two packed tables, his table empty
    cafeteria()
    rnd = random.Random(3)
    for tx in (-4.5, 4.5):
        for i, dx in enumerate((-1.6, 0, 1.6)):
            for sy, rz in ((-1.35, 0), (1.35, 180)):
                P = char((tx + dx, 1.5 + sy, -0.35), rot_z=rz, **person(int(tx) * 7 + i * 3 + int(sy * 10), face="happy")); sit(P)
                idle(P, talk=rnd.random() < 0.5, sway=0.5)
    N = kid((0.0, -2.6, 1.43), NEW, 0.13)
    tray((-0.5, -2.4, 1.43), 1.0)
    c = cam_rig(24); cam_path(c, (0.3, -7.4, 2.4), (0.2, -6.6, 2.1), (0.0, -1.2, 1.5), (0.0, -2.2, 1.45), dur, shake=0.01)

@shot
def F_04(dur):   # "So I did." — I sit down next to him; he looks up
    cafeteria()
    M = kid((0.6, -3.95, -0.35), NAR, 1.0, rot_z=180 + 180); sit(M); idle(M, sway=0.4)
    tray((0.6, -2.2, 1.43), 1.0)
    N = kid((-0.6, -2.6, 1.43), NEW, 0.13, rot_z=-40, face="happy")
    def hop(t): N['root'].location.z = 1.43 + 0.08 * abs(math.sin(t * 6)) * (t > 0.8)
    UPD.append(hop)
    c = cam_rig(30); cam_path(c, (-1.0, 1.6, 2.4), (-0.8, 1.2, 2.3), (0.0, -3.0, 1.6), (0.0, -3.0, 1.6), dur, shake=0.01)

def growing(N, k0, k1, t0=0.4, t1=1.6):
    def g(t):
        k = k0 + (k1 - k0) * ease((t - t0) / (t1 - t0)); N['root'].scale = (S * k,) * 3
    UPD.append(g)

@shot
def F_05(dur):   # "The next day, he was up to my knee." — outside school, he grows a bit with a sparkle
    schoolyard()
    M = kid((0.9, -2.0, 0.1), NAR, 1.0, rot_z=-25); idle(M, sway=0.5)
    N = kid((-0.6, -2.3, 0.1), NEW, 0.3, rot_z=25, face="happy"); growing(N, 0.13, 0.32)
    c = cam_rig(28); cam_path(c, (0.2, -9.0, 1.4), (0.1, -8.0, 1.3), (0.1, -2.0, 1.4), (0.1, -2.0, 1.5), dur, shake=0.01)

@shot
def F_06(dur):   # "By Friday, the whole class sat with him." — his table packed, everyone laughing
    cafeteria()
    for i, dx in enumerate((-1.8, 1.8)):
        for sy, rz in ((-1.35, 0), (1.35, 180)):
            P = char((dx, -2.5 + sy, -0.35), rot_z=rz, **person(40 + i * 5 + int(sy * 10), face="happy")); sit(P); idle(P, talk=True, sway=0.6)
    N = kid((0.0, -3.85, -0.12), NEW, 0.85, face="happy"); sit(N); idle(N, talk=True, sway=0.6)
    M = kid((1.8, -3.85, -0.35), NAR, 1.0); sit(M)
    c = cam_rig(24); cam_path(c, (0.6, -10.0, 2.6), (0.4, -9.0, 2.4), (0.0, -2.5, 1.6), (0.0, -2.5, 1.6), dur, shake=0.01)

@shot
def F_07(dur):   # "Now he's the tallest kid in school." — he towers over the school; popular kid normal-size beside the fans
    schoolyard()
    N = kid((0.0, 7.0, 0.1), NEW, 5.6, face="happy"); idle(N, wave=True, sway=0.3)
    fans(8, 0.0, 4.5, r=4.2, seed=6)
    P = kid((5.5, 1.5, 0.1), POP, 1.0, rot_z=-30, face="shock")
    c = cam_rig(20); cam_path(c, (0, -24, 3.0), (0, -21, 3.4), (0, 6, 8.5), (0, 6, 10.0), dur, shake=0.01)

@shot
def F_08(dur):   # "And he still sits next to me." — giant him sitting on the grass beside me on the bench
    schoolyard()
    bench_proto(); inst("bench", (2.2, -2.0, 0.1), rot_z=0)
    M = kid((2.2, -2.0, -0.2), NAR, 1.0); sit(M); idle(M, sway=0.4)
    N = kid((-3.2, 2.5, -3.4), NEW, 4.0, rot_z=-15, face="happy"); sit(N); idle(N, sway=0.2)
    c = cam_rig(22); cam_path(c, (1.4, -12.5, 2.2), (1.0, -11.0, 2.4), (-0.3, -0.5, 4.5), (-0.4, -0.5, 5.0), dur, shake=0.01)

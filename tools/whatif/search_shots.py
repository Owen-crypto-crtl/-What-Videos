# In This Town: YOUR LAST SEARCH FLOATS ABOVE YOUR HEAD (15 Dec).
# Dad (the boss): "how to look busy at work". Teacher: "do kids know I didn't read their essays". Grandma: "what does rizz mean".
# The narrator only searches homework... until she walks past. Hers: "who is that weird kid".
import math, random
import bpy
from kit2 import *
import toy
from patrick_shots import room, text3d, S, ME, GRAN, CROWD
from pay_shots import poof

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

NAR = dict(ME, face="happy")
DAD = dict(skin="brown", top=(0.95, 0.95, 0.97), pants=(0.12, 0.12, 0.16), hair="fade", face="smug", hood=False, scale=S * 1.12)
TEACH = dict(skin="light", top=(0.55, 0.35, 0.65), pants=(0.25, 0.25, 0.3), hair="long", hair_col=(0.55, 0.3, 0.1), face="smile", hood=False, glasses=True, scale=S * 1.05)
GRANNY = dict(GRAN, face="happy")
OLDMAN = dict(skin="light", top=(0.55, 0.38, 0.22), pants=(0.3, 0.3, 0.35), hair="fade", hair_col=(0.85, 0.85, 0.88), face="smile", hood=False, glasses=True, scale=S)
GIRL = dict(skin="tan", top=(0.3, 0.75, 0.95), pants=(0.15, 0.15, 0.2), hair="bun", hair_col=(1.0, 0.25, 0.6), face="smile", hood=False, scale=S)

WHITE = None
def search_bar(text, loc, size=0.4, bob=True, t_show=None, t_hide=None, pop=False):
    """white search pill with a magnifier icon + dark text, facing the camera (-Y). Returns its root empty.
    t_show/t_hide: seconds when it appears / disappears (moved far away when hidden)."""
    x, y, z = loc; r = empty((0, 0, 0))
    o = text3d(text, (0.0, -0.09, 0.0), size, (0.08, 0.08, 0.1), extrude=0.004); o.parent = r
    o.data.space_line = 1.05; bpy.context.view_layer.update()
    tw, th = o.dimensions.x, o.dimensions.y
    w, h = tw + size * 2.6, max(size * 1.9, th + size * 1.1)
    o.location.x = size * 0.55
    box((0, 0, 0), (w, 0.12, h), mat("sbar", (1, 1, 1), 0.35, emit=0.25), min(0.3, h * 0.42), parent=r)
    box((0, 0.03, 0), (w + 0.08, 0.1, h + 0.08), mat("sbarrim", (0.75, 0.78, 0.85), 0.4), min(0.32, h * 0.44), parent=r)
    ix = -w / 2 + size * 0.85; gm = mat("sbicon", (0.45, 0.47, 0.52), 0.4)
    bpy.ops.mesh.primitive_torus_add(location=(ix, -0.09, size * 0.1), rotation=(math.radians(90), 0, 0), major_radius=size * 0.26, minor_radius=size * 0.07)
    ic = bpy.context.object; ic.data.materials.append(gm); ic.parent = r
    box((ix + size * 0.28, -0.09, -size * 0.2), (size * 0.32, 0.03, size * 0.1), gm, 0.01, rot=(0, math.radians(45), 0), parent=r)
    st = dict(z=z)
    def f(t):
        vis = (t_show is None or t >= t_show) and (t_hide is None or t < t_hide)
        if not vis: r.location = (x, y, -999); return
        k = 1.0
        if pop and t_show is not None: a = t - t_show; k = 1.0 + 0.25 * math.exp(-a * 9) * math.sin(a * 30) if a < 0.6 else 1.0
        r.location = (x, y, z + (0.05 * math.sin(t * 2.4 + x) if bob else 0)); r.scale = (k, k, k)
    UPD.append(f); f(0.0); return r

def head_z(P): return P['root'].location.z + 5.9 * P['root'].scale.z

def street(seed=3, n=4):
    toy.ground((0.36, 0.72, 0.3), 600); toy.sun((50, -20, 30), 3.2); hills(160); paving(-40, 40, -30, 14)
    for i in range(n): building((-20 + i * 10, 10, 0), w=9.6, floors=random.Random(seed + i).choice([2, 3]), d=8, seed=seed * 10 + i)

def park(seed=5):
    toy.ground((0.32, 0.68, 0.3), 600); toy.sun((50, -20, 30), 3.2); hills(150)
    for k, (x, y) in enumerate(((-7, 6), (6, 7), (-3, 12), (9, 14), (-11, 13))): toy.tree((x, y, 0), 1.3 + 0.2 * (k % 2))
    box((0, -2, 0.03), (3.2, 40, 0.06), mat("path", (0.85, 0.75, 0.55), 0.9), 0)

# ---------- shots ----------
@shot
def SB_00(dur):   # the rule: everyone on the street has their last search floating above them
    street(seed=3)
    spots = [(-2.2, 0.6, "is cereal a soup", 20), (0.2, -2.6, "how to whistle", -5), (2.4, 1.0, "cheap pizza near me", -20)]
    for i, (x, y, q, rz) in enumerate(spots):
        P = char((x, y, 0.1), rot_z=rz, **dict(skin=["tan", "light", "dark"][i], top=CROWD[i + 1], pants=(0.15, 0.2, 0.4),
                 hair=["long", "fade", "braids"][i], face=["smile", "happy", "smile"][i], hood=False, scale=S))
        idle(P, sway=0.5, talk=(i == 1)); search_bar(q, (x, y - 0.3, head_z(P) + [1.5, 0.5, 2.5][i]), 0.32)
    c = cam_rig(24); cam_path(c, (0.2, -10.5, 3.2), (0.2, -9.0, 3.4), (0.2, -0.5, 3.6), (0.2, -1, 3.8), dur, shake=0.015)

@shot
def SB_01(dur):   # Dad, the boss: "how to look busy at work"
    room(w=12, d=10, h=7, wall=(0.85, 0.9, 0.95))
    wood = mat("desk", (0.35, 0.2, 0.1), 0.5)
    box((0, -0.6, 1.0), (4.4, 1.8, 0.15), wood, 0.04); box((0, -1.45, 0.5), (4.4, 0.1, 1.0), wood, 0.02)
    box((0, -1.52, 0.55), (1.8, 0.05, 0.45), mat("plate", (0.85, 0.7, 0.25), 0.3, metal=0.6), 0.02)
    text3d("THE BOSS", (0, -1.56, 0.55), 0.26, (0.1, 0.07, 0.03), extrude=0.005)
    box((-1.2, -0.3, 1.6), (1.4, 0.12, 0.9), mat("mon", (0.05, 0.05, 0.06), 0.3), 0.04)
    box((-1.2, -0.37, 1.6), (1.25, 0.02, 0.75), mat("screen", (0.4, 0.75, 1.0), 0.2, emit=1.2), 0.01)
    D = char((0.3, 0.7, 0.1), rot_z=0, **DAD); box((0, -0.68, 3.4), (0.28, 0.06, 1.2), mat("tie", (0.85, 0.1, 0.12), 0.5), 0.03, parent=D['root'])
    def f(t): pose(D, arm_l=-45 + 10 * math.sin(t * 9), arm_r=-45 - 10 * math.sin(t * 9))        # fake-typing
    UPD.append(f)
    search_bar("how to look busy\nat work", (0.3, 0.3, head_z(D) + 0.75), 0.4)
    c = cam_rig(26); cam_path(c, (0.6, -8.6, 3.0), (0.4, -7.4, 3.1), (0.2, 0.5, 2.9), (0.3, 0.5, 3.1), dur, shake=0.01)

@shot
def SB_02(dur):   # the teacher: "do kids know I didn't read their essays"
    room(w=12, d=10, h=7, wall=(0.98, 0.92, 0.75))
    box((0, 4.85, 3.4), (7.0, 0.1, 2.8), mat("chalk", (0.1, 0.3, 0.2), 0.8), 0.03)
    for i, g in enumerate(("A+", "A+", "A+")): text3d(g, (-2.2 + i * 2.2, 4.75, 3.5), 0.9, (1, 1, 1), extrude=0.005)
    wood = mat("desk2", (0.55, 0.35, 0.18), 0.6)
    box((0, -0.6, 1.0), (3.6, 1.6, 0.12), wood, 0.03); box((0, -1.35, 0.5), (3.6, 0.1, 1.0), wood, 0.02)
    paper = mat("paper", (0.98, 0.98, 0.95), 0.7)
    for k in range(9): box((-1.0 + 0.02 * math.sin(k * 3), -0.6, 1.1 + k * 0.07), (0.9, 1.2, 0.05), paper, 0.01, rot=(0, 0, math.radians(6 * math.sin(k * 2))))
    T = char((0.6, 0.5, 0.1), rot_z=-8, **TEACH)
    def f(t): pose(T, arm_r=-25 + 6 * math.sin(t * 2), arm_l=-15); T['root'].location.z = 0.1 + 0.02 * math.sin(t * 2)
    UPD.append(f)
    search_bar("do kids know I didn't\nread their essays", (0.6, 0.1, head_z(T) + 0.75), 0.38)
    c = cam_rig(26); cam_path(c, (0.8, -8.8, 3.0), (0.6, -7.6, 3.1), (0.4, 0.5, 2.9), (0.5, 0.5, 3.1), dur, shake=0.01)

@shot
def SB_03(dur):   # Grandma: "what does rizz mean" (on her phone, on a park bench)
    park(seed=5); bench_proto(); inst("bench", (0, -1.0, 0.0), rot_z=0, scale=1.0)
    G = char((0, -0.9, 0.5), rot_z=0, **dict(GRANNY, face="smile"))
    ph = box((0, 0, 0), (0.5, 0.08, 0.85), mat("phone", (0.05, 0.05, 0.06), 0.3), 0.04)
    box((0, -0.05, 0), (0.42, 0.02, 0.72), mat("pscreen", (0.5, 0.8, 1.0), 0.2, emit=1.5), 0.01).parent = ph
    def f(t):
        pose(G, arm_l=-70, arm_r=-70, legs=-70); r = G['root'].location
        ph.location = (r.x + 0.55, r.y - 1.2, r.z + 1.55); ph.rotation_euler = (math.radians(-35), 0, math.radians(-15))
    UPD.append(f)
    search_bar("what does rizz mean", (0, -1.2, head_z(G) + 0.45), 0.4)
    c = cam_rig(26); cam_path(c, (0.4, -9.0, 2.8), (0.3, -7.8, 2.9), (0, -1, 2.6), (0, -1, 2.8), dur, shake=0.01)

@shot
def SB_04(dur):   # "She has a boyfriend now." — walking in the park with an old man ("how to text back fast")
    park(seed=7)
    G = char((-0.9, -1.5, 0.1), rot_z=0, **GRANNY); O = char((0.9, -1.5, 0.1), rot_z=0, **OLDMAN)
    walk(G, [(-0.9, 1.5, 0.1), (-0.9, -2.2, 0.1)], speed=1.2); walk(O, [(0.9, 1.5, 0.1), (0.9, -2.2, 0.1)], speed=1.2)
    hm = mat("heart", (1, 0.15, 0.3), 0.3, emit=2.5); hr = empty((0, 0, 0))
    for sx in (-0.22, 0.22): sph((sx, 0, 0.12), 0.27, hm, parent=hr)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.42, depth=0.55, location=(0, 0, -0.2), rotation=(math.radians(180), 0, math.radians(45)))
    cn = bpy.context.object; cn.data.materials.append(hm); cn.parent = hr; cn.scale = (1, 0.45, 1)
    bG = search_bar("what does rizz mean", (0, 0, 0), 0.34); bO = search_bar("how to text back fast", (0, 0, 0), 0.34)
    def f(t):
        g, o = G['root'].location, O['root'].location
        hr.location = ((g.x + o.x) / 2, g.y - 0.3, 3.55 + 0.08 * math.sin(t * 4)); s = 1 + 0.1 * abs(math.sin(t * 5)); hr.scale = (s, s, s)
        bG.location = (g.x + 0.45, g.y - 0.3, 4.35 + 0.04 * math.sin(t * 2)); bO.location = (o.x - 0.35, o.y - 0.3, 5.2 + 0.04 * math.sin(t * 2 + 1))
    UPD.append(f)
    c = cam_rig(24); cam_path(c, (0, -9.0, 2.9), (0, -8.2, 3.0), (0, -1.5, 3.2), (0, -2.0, 3.3), dur, shake=0.012)

@shot
def SB_05(dur):   # "Me? I'm careful. I only search homework." — backpack, "photosynthesis definition"
    street(seed=9)
    N = char((0, 1.0, 0.1), rot_z=0, **NAR)
    box((0, 0.75, 3.1), (1.2, 0.6, 1.4), mat("backpack", (0.15, 0.35, 0.8), 0.6), 0.12, parent=N['root'])
    walk(N, [(0, 1.0, 0.1), (0, -1.6, 0.1)], speed=1.1)
    b = search_bar("photosynthesis\ndefinition", (0, 0, 0), 0.38)
    def f(t): r = N['root'].location; b.location = (r.x, r.y - 0.35, head_z(N) + 0.85 + 0.04 * math.sin(t * 2.4))
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (0.3, -9.0, 3.0), (0.2, -8.2, 3.1), (0, -0.2, 2.9), (0, -1.2, 3.0), dur, shake=0.012)

def pair_scene():
    street(seed=11)
    N = char((-1.4, -1.6, 0.1), rot_z=-20, **NAR)
    box((0, 0.75, 3.1), (1.2, 0.6, 1.4), mat("backpack", (0.15, 0.35, 0.8), 0.6), 0.12, parent=N['root'])
    return N

@shot
def SB_06(dur):   # "Then she walked past... and mine changed." — his bar flips to "how to talk to girls"
    N = pair_scene(); tc = dur * 0.55
    Gi = char((6.0, -0.6, 0.1), rot_z=90, **GIRL); walk(Gi, [(6.0, -0.6, 0.1), (1.6, -0.6, 0.1)], speed=2.2, face_end=200)
    search_bar("photosynthesis\ndefinition", (-1.4, -1.95, head_z(N) + 0.85), 0.36, t_hide=tc)
    search_bar("how to talk to girls", (-1.4, -1.95, head_z(N) + 0.7), 0.36, t_show=tc, pop=True)
    poof((-1.4, -2.0, head_z(N) + 0.8), tc - 0.05)
    def f(t): pose(N, arm_l=-8, arm_r=-8); N['root'].rotation_euler.z = math.radians(-20 + (40 * ease((t - 0.6) / 0.6)))
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (-0.6, -9.0, 3.0), (-0.9, -7.8, 3.2), (-0.9, -1.5, 3.0), (-1.2, -1.6, 3.3), dur, shake=0.012)

@shot
def SB_07(dur):   # "Hers said: who is that weird kid." — camera starts on him, pans to her bar
    N = pair_scene()
    N['root'].rotation_euler.z = math.radians(20)
    def f(t): pose(N, arm_l=-8, arm_r=-8)
    UPD.append(f)
    Gi = char((1.6, -0.6, 0.1), rot_z=200, **dict(GIRL, face="smug")); idle(Gi, sway=0.4)
    search_bar("how to talk to girls", (-1.4, -1.95, head_z(N) + 0.7), 0.36)
    search_bar("who is that weird kid", (1.7, -0.95, head_z(Gi) + 0.7), 0.36)
    c = cam_rig(26); cam_path(c, (-1.0, -8.4, 3.0), (1.2, -8.6, 3.1), (-1.2, -1.6, 3.2), (1.5, -0.8, 3.3), dur * 0.75, t0=dur * 0.25, shake=0.01)

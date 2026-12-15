# In This Town: SNOW ONLY FALLS ON GOOD PEOPLE (15 Dec, Christmas rule).
# The bully lives in permanent summer, the teacher gets buried, Grandma has her own blizzard, the narrator gets nothing.
# He gives the bully his scarf on Christmas Eve... and next morning it finally snows. On the bully.
import math, random
import bpy
from kit2 import *
import toy
from patrick_shots import text3d, S, ME, GRAN, CROWD

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

toy.SKINS["sunburn"] = (0.95, 0.36, 0.26)
NAR = dict(ME, face="happy")
BULLY = dict(skin="light", top=(0.3, 0.32, 0.38), pants=(0.15, 0.15, 0.2), hair="fade", hair_col=(0.45, 0.25, 0.1), face="smug", hood=False, scale=S * 1.18)
BULLY_SUN = dict(BULLY, skin="sunburn", top=(1.0, 0.55, 0.12), face="puff")
TEACH = dict(skin="tan", top=(0.2, 0.62, 0.5), pants=(0.3, 0.3, 0.35), hair="bun", hair_col=(0.25, 0.15, 0.08), face="happy", hood=False, glasses=True, scale=S)
GRANNY = dict(GRAN, face="happy")
def kid(seed, face="happy"):
    r = random.Random(seed)
    return dict(skin=r.choice(list(("brown", "tan", "light", "dark"))), top=r.choice(CROWD), pants=(0.15, 0.2, 0.4),
                hair=r.choice(["fade", "long", "bun", "blond", "braids"]), face=face, hood=False, scale=S * 0.85)

# ---------- snow ----------
def flake_proto():
    def b():
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.065); o = bpy.context.object
        o.data.materials.append(mat("flake", (1, 1, 1), 0.6, emit=0.9))
    proto("flake", b)

def snowfall(cx, cy, r=1.1, top=4.6, floor=0.1, n=90, speed=1.3, seed=1, wind=0.0, t_on=None, size=1.0, follow=None):
    """a personal column of falling snow. t_on: snow starts falling from the top at that time. follow: dict char to stay above."""
    flake_proto(); rnd = random.Random(seed); fl = []
    for i in range(n):
        o = inst("flake", (0, -999, 0), scale=size * rnd.uniform(0.7, 1.3)); a = rnd.uniform(0, 6.283); rr = r * math.sqrt(rnd.random())
        fl.append((o, rr * math.cos(a), rr * math.sin(a), rnd.random(), rnd.uniform(0.75, 1.25), rnd.uniform(0, 6.28)))
    Hh = top - floor
    def f(t):
        bx, by = (follow['root'].location.x, follow['root'].location.y) if follow else (cx, cy)
        for o, dx, dy, ph, sp, w in fl:
            v = speed * sp
            if t_on is not None:
                td = t - t_on - ph * Hh / v * 0.6
                if td < 0: o.location = (0, -999, 0); continue
                z = top - (v * td) % Hh
            else:
                z = top - ((v * t + ph * Hh) % Hh)
            o.location = (bx + dx + 0.12 * math.sin(t * 1.7 + w) + wind * (top - z), by + dy + 0.1 * math.cos(t * 1.3 + w), z)
    UPD.append(f); return fl

def pcloud(x, y, z, s=0.32, dark=False, seed=0, parent=None):
    rnd = random.Random(seed); m = mat("stormcl" if dark else "pcloud", (0.38, 0.41, 0.48) if dark else (0.8, 0.85, 0.93), 0.9, emit=0.05 if dark else 0.15)
    objs = []
    for i in range(6):
        objs.append(sph((x + rnd.uniform(-2.6, 2.6) * s, y + rnd.uniform(-0.8, 0.8) * s, z + rnd.uniform(-0.4, 0.8) * s), rnd.uniform(1.4, 2.3) * s, m, scale=(1.3, 1, 0.8), parent=parent))
    return objs

def snow_patch(x, y, r=1.4):
    m = mat("snowg", (0.96, 0.97, 1.0), 0.7)
    cylz((x, y, 0.13), r, 0.08, m, 0.03)
    for k in range(3): sph((x + 0.5 * math.cos(k * 2.1), y + 0.5 * math.sin(k * 2.1), 0.12), 0.45, m, scale=(1.2, 1.2, 0.35))

def good_person(P, x, y, seed, n=80, cloud_s=0.3):
    snow_patch(x, y); pcloud(x, y, 4.9, cloud_s, seed=seed); snowfall(x, y, 1.0, 4.4, 0.15, n, 1.2, seed)

def own_sun(x, y, z=5.4):
    m = mat("ownsun", (1, 0.8, 0.15), 0.3, emit=7); objs = [sph((x, y, z), 0.45, m)]
    for k in range(8):
        a = k * math.pi / 4
        objs.append(box((x + 0.85 * math.cos(a), y, z + 0.85 * math.sin(a)), (0.5, 0.06, 0.11), m, 0.02, rot=(0, -a, 0)))
    bpy.ops.object.light_add(type='POINT', location=(x, y - 1.2, z - 0.8)); L = bpy.context.object; L.data.energy = 350; L.data.color = (1, 0.75, 0.4)
    gm = mat("summergrass", (0.25, 0.8, 0.25), 0.8); cylz((x, y, 0.12), 1.5, 0.05, gm, 0.02)
    for k in range(6): sph((x + 1.1 * math.cos(k), y + 1.1 * math.sin(k), 0.2), 0.1, mat("fl%d" % (k % 3), [(1, 0.3, 0.5), (1, 0.9, 0.1), (1, 1, 1)][k % 3], 0.5))
    return objs + [L]

def sweat(P, n=5, seed=2):
    rnd = random.Random(seed); m = mat("sweat", (0.55, 0.85, 1.0), 0.05, emit=0.3); ds = []
    for i in range(n): ds.append((sph((0, -999, 0), 0.07, m, scale=(1, 1, 1.4)), rnd.uniform(-0.5, 0.5), rnd.random()))
    sc = P['root'].scale.z
    def f(t):
        r = P['root'].location
        for o, dx, ph in ds:
            a = (t * 1.6 + ph) % 1.0
            o.location = (r.x + dx * sc * 1.6, r.y - 0.45 * sc * 1.6, r.z + (5.2 - a * 2.6) * sc)
    UPD.append(f)

def xmas_tree(loc, s=1.0, seed=0):
    x, y, z = loc
    cylz((x, y, z + 0.5 * s), 0.25 * s, 1.0 * s, mat("trunk", (0.4, 0.24, 0.1), 0.8), 0.03)
    for dz, r in ((1.7, 1.6), (2.9, 1.25), (4.0, 0.9)):
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r * s, depth=1.8 * s, location=(x, y, z + dz * s)); c = bpy.context.object
        c.data.materials.append(mat("pine", (0.06, 0.42, 0.18), 0.7)); bpy.ops.object.shade_smooth()
    sph((x, y, z + 5.0 * s), 0.3 * s, mat("star", (1, 0.85, 0.2), 0.3, emit=5))
    rnd = random.Random(seed)
    for k in range(16):
        hh = rnd.uniform(1.0, 4.3); rr = (1.78 - hh * 0.33) * s; a = rnd.uniform(3.4, 6.0)     # front half (camera side)
        sph((x + rr * math.cos(a), y + rr * math.sin(a), z + hh * s), 0.13 * s, mat("bauble%d" % (k % 4), [(1, 0.15, 0.2), (1, 0.8, 0.1), (0.2, 0.5, 1), (1, 1, 1)][k % 4], 0.2, emit=2.0))

WALLS = [(0.62, 0.22, 0.2), (0.2, 0.36, 0.55), (0.28, 0.48, 0.36), (0.5, 0.3, 0.5), (0.7, 0.45, 0.2)]   # deeper winter walls so white snow pops
def town(seed=3, n=4, sun_e=3.2, trees=True):
    toy.ground((0.3, 0.55, 0.3), 600); toy.sun((50, -20, 30), sun_e); hills(160)
    box((0, -8, 0.05), (80, 44, 0.1), mat_bricks("cobwin", (0.42, 0.4, 0.4), (0.5, 0.48, 0.47), (0.3, 0.28, 0.28), 1.2), 0)
    for i in range(n): building((-20 + i * 10, 10, 0), w=9.6, floors=random.Random(seed + i).choice([2, 3]), d=8, wall=WALLS[(seed + i) % len(WALLS)], seed=seed * 10 + i)
    if trees:
        for x, sd in ((-8.5, 1), (8.5, 2)): xmas_tree((x, 3.5, 0.1), 1.1, sd)

def scarf_mat(): return mat_stripes("scarf", (0.9, 0.1, 0.15), (1, 1, 1), 9.0)
def scarf_on(P):
    """striped scarf around the neck + a hanging tail (parented, in character units)."""
    m = scarf_mat(); r = P['root']
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 4.12), major_radius=0.72, minor_radius=0.2); o = bpy.context.object
    o.data.materials.append(m); o.parent = r; bpy.ops.object.shade_smooth()
    box((0.35, -0.72, 3.5), (0.38, 0.12, 1.1), m, 0.05, parent=r)

# ---------- shots ----------
@shot
def SN_00(dur):   # the rule: snow falls only on the good (a kid catching flakes); the guy next to him is bone dry
    town(seed=3)
    K = char((0.0, -2.0, 0.1), rot_z=0, **kid(5, "happy")); good_person(K, 0.0, -2.0, 1)
    def f(t): pose(K, arm_l=-150 + 10 * math.sin(t * 4), arm_r=-150 - 10 * math.sin(t * 4))
    UPD.append(f)
    G = char((-3.0, -0.5, 0.1), rot_z=20, **dict(GRANNY)); idle(G, sway=0.5); good_person(G, -3.0, -0.5, 2, 60, 0.26)
    D = char((3.0, -1.0, 0.1), rot_z=-25, **dict(kid(9, "sad"), scale=S)); idle(D, sway=0.6)
    c = cam_rig(24); cam_path(c, (0, -13, 2.2), (0, -10.5, 2.4), (0, -1, 2.4), (0, -1.5, 2.6), dur, shake=0.015)

@shot
def SN_01(dur):   # the bully: permanent summer, sunburn since March (others in snow around him)
    town(seed=5, n=3)
    B = char((0.0, -2.0, 0.1), rot_z=0, **BULLY_SUN); own_sun(0.0, -2.0); sweat(B)
    def f(t): pose(B, arm_l=-20, arm_r=-150 + 25 * math.sin(t * 7))        # fanning himself
    UPD.append(f)
    for i, (x, y) in enumerate(((-4.2, 0.5), (4.0, 0.2))):
        P = char((x, y, 0.1), rot_z=0, **kid(20 + i)); idle(P, sway=0.5); good_person(P, x, y, 10 + i, 60, 0.26)
    c = cam_rig(26); cam_path(c, (0.6, -12, 2.4), (0.3, -9.0, 2.6), (0, -1, 2.8), (0, -2, 3.0), dur, shake=0.015)

@shot
def SN_02(dur):   # the teacher gets buried every morning; two kids dig her out
    town(seed=7, n=3, trees=False)
    m = mat("snowg", (0.96, 0.97, 1.0), 0.7)
    sph((0, -1.0, 0.0), 1.9, m, scale=(1.25, 1.2, 0.78))
    for k in range(5): sph((math.cos(k * 1.3) * 1.9, -1.0 + math.sin(k * 1.3) * 1.2, 0.1), 0.7, m, scale=(1.2, 1.2, 0.5))
    T = char((0, -1.0, -0.35), rot_z=0, **TEACH); idle(T, sway=0.3)
    pcloud(0, -1.0, 5.6, 0.42, seed=4); snowfall(0, -1.0, 1.7, 5.2, 0.2, 150, 1.6, 3, size=1.2)
    for i, x in enumerate((-2.3, 2.3)):
        P = char((x, -2.9, 0.1), rot_z=(-60 if x < 0 else 60), **kid(30 + i))
        sh = empty((0, 0, 0)); sh.parent = P['shs'][1]
        cylz((0, 0, -2.0), 0.08, 2.6, mat("shovelh", (0.5, 0.3, 0.12), 0.7), 0.02, parent=sh)
        box((0, 0, -3.4), (0.7, 0.12, 0.7), mat("shovelb", (0.2, 0.25, 0.3), 0.4, metal=0.5), 0.03, parent=sh)
        def f(t, P=P, ph=i * 1.5): pose(P, arm_r=-60 + 45 * math.sin(t * 6 + ph), arm_l=-40 + 30 * math.sin(t * 6 + ph))
        UPD.append(f)
    c = cam_rig(24); cam_path(c, (0, -11.5, 2.8), (0, -9.5, 2.6), (0, -1, 1.9), (0, -1, 1.8), dur, shake=0.012)

@shot
def SN_03(dur):   # Grandma's so good she has her own blizzard
    town(seed=9, n=4)
    G = char((-4.0, -2.0, 0.1), rot_z=90, **GRANNY)
    walk(G, [(-4.0, -2.0, 0.1), (3.0, -2.0, 0.1)], speed=1.8)
    cl = empty((0, 0, 0)); objs = pcloud(0, 0, 0, 0.75, dark=True, seed=6, parent=cl)
    def fc(t): cl.location = (G['root'].location.x, G['root'].location.y, 7.0)
    UPD.append(fc)
    snowfall(0, 0, 3.2, 6.5, 0.1, 420, 2.6, 7, wind=0.35, follow=G, size=1.1)
    for i, x in enumerate((-7.0, 6.5)):
        P = char((x, 1.0, 0.1), rot_z=(30 if x < 0 else -30), **dict(kid(40 + i, "shock"), scale=S)); idle(P, sway=0.4)
    c = cam_rig(24); cam_path(c, (-2.0, -12.5, 3.0), (0.8, -11.5, 3.3), (-2.0, -2, 3.0), (1.5, -2, 3.2), dur, shake=0.02)

@shot
def SN_04(dur):   # flights get cancelled: departure board in front, a snowed-in plane behind
    toy.ground((0.45, 0.47, 0.5), 600); toy.sun((50, -20, 30), 3.0); hills(160)
    box((0, 6, 0.05), (60, 30, 0.08), mat("runway", (0.2, 0.2, 0.22), 0.8), 0)
    m = mat("snowg", (0.96, 0.97, 1.0), 0.7); pm = mat("plane", (0.82, 0.88, 0.97), 0.35); bl = mat("tail", (0.1, 0.35, 0.85), 0.4)
    cylz((0, 8, 2.2), 1.3, 12, pm, 0.3, rot=(0, math.radians(90), 0))
    sph((6.0, 8, 2.2), 1.3, pm, scale=(1.4, 1, 1)); box((0, 8, 2.0), (3.0, 14, 0.25), pm, 0.08)
    box((-5.6, 8, 3.8), (2.0, 0.25, 2.6), bl, 0.08); box((0, 6.68, 1.75), (11.5, 0.1, 0.35), bl, 0.03)
    for k in range(9): box((-4.2 + k * 1.05, 6.7, 2.55), (0.45, 0.1, 0.4), mat("pwin", (0.08, 0.12, 0.2), 0.1), 0.05)
    box((6.9, 7.1, 2.55), (0.6, 0.6, 0.5), mat("pwin", (0.08, 0.12, 0.2), 0.1), 0.1)
    for k in range(4): sph((-4 + k * 2.6, 8, 3.45), 0.8, m, scale=(1.4, 1.3, 0.4))
    sph((0, 8, 0.2), 4.5, m, scale=(2.2, 1.2, 0.35))
    pcloud(0, 8, 9.5, 1.0, dark=True, seed=8); snowfall(0, 8, 7.0, 9.0, 0.1, 380, 2.8, 9, wind=0.3, size=1.2)
    box((0, -1.0, 1.3), (6.4, 0.3, 2.5), mat("board", (0.05, 0.06, 0.08), 0.4), 0.06)
    text3d("DEPARTURES", (0, -1.2, 2.2), 0.42, (1, 1, 1), extrude=0.01)
    for i, city in enumerate(("PARIS", "LONDON", "NEW YORK")):
        text3d(city, (-1.35, -1.2, 1.55 - i * 0.55), 0.31, (1, 0.85, 0.15), extrude=0.01)
        text3d("CANCELLED", (1.55, -1.2, 1.55 - i * 0.55), 0.34, (1, 0.15, 0.12), extrude=0.01)
    c = cam_rig(26); cam_path(c, (0.3, -9.0, 3.6), (0.2, -7.6, 3.4), (0.5, 3, 2.2), (0.5, 2, 2.0), dur, shake=0.012)

@shot
def SN_05(dur):   # "Me? Not one flake." — everyone around him has snow; he's dry, looking up
    town(seed=11, n=4)
    N = char((0, -2.0, 0.1), rot_z=0, **dict(NAR, face="sad"))
    def f(t): N['root'].rotation_euler.x = math.radians(-6); pose(N, arm_l=-8, arm_r=-8)
    UPD.append(f)
    for i, (x, y) in enumerate(((-3.6, -0.6), (3.4, -0.8), (-1.8, 2.4), (2.0, 2.6))):
        P = char((x, y, 0.1), rot_z=(25 if x < 0 else -25), **kid(50 + i)); idle(P, sway=0.5); good_person(P, x, y, 20 + i, 55, 0.24)
    c = cam_rig(26); cam_path(c, (0, -11.5, 4.5), (0, -8.5, 3.6), (0, -1, 2.0), (0, -2, 2.6), dur, shake=0.012)

@shot
def SN_06(dur):   # Christmas Eve: he gives the bully his scarf (evening, tree lights)
    town(seed=13, n=4, sun_e=1.2)
    nt = bpy.context.scene.world.node_tree
    for nd in nt.nodes:
        if nd.type == 'VALTORGB': nd.color_ramp.elements[0].color = (0.95, 0.45, 0.3, 1); nd.color_ramp.elements[1].color = (0.12, 0.1, 0.32, 1)
    nt.nodes["Background"].inputs[1].default_value = 0.6
    xmas_tree((0, 3.0, 0.1), 1.6, 5)
    for x in (-3, 3):
        bpy.ops.object.light_add(type='POINT', location=(x, -4, 4)); L = bpy.context.object; L.data.energy = 600; L.data.color = (1, 0.8, 0.55)
    N = char((-1.3, -2.0, 0.1), rot_z=-55, **NAR)
    B = char((1.4, -1.8, 0.1), rot_z=55, **dict(BULLY_SUN, face="shock")); own_sun(1.4, -1.8, 5.6)
    tg = dur * 0.55
    sc = box((0, 0, 0), (1.3, 0.25, 0.3), scarf_mat(), 0.08)
    def f(t):
        k = ease((t - 0.3) / (tg - 0.3))
        sc.location = (-0.6 + 1.5 * k, -2.3, 2.2 + 0.25 * math.sin(k * math.pi))
        pose(N, arm_r=-80 if t < tg + 0.2 else -15, arm_l=-10)
        pose(B, arm_l=-80 if t > tg - 0.2 else -10, arm_r=-10)
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (0.2, -10.5, 2.6), (0.1, -8.4, 2.5), (0.1, -1.5, 2.2), (0.1, -1.8, 2.3), dur, shake=0.012)

def morning_pair(with_snow_at=None):
    town(seed=15, n=4)
    N = char((-1.3, -2.0, 0.1), rot_z=-8, **dict(NAR, face="happy"))
    B = char((1.5, -1.8, 0.1), rot_z=8, **dict(BULLY, face="happy")); scarf_on(B)
    return N, B

@shot
def SN_07(dur):   # "this morning, it finally snowed..." — a cloud forms above them; he looks up, hopeful
    N, B = morning_pair()
    cl = empty((0, 0, 0)); pcloud(0, 0, 0, 0.42, seed=12, parent=cl)
    def f(t):
        k = ease(t / (dur * 0.8)); cl.location = (0.1, -1.9, 6.0); cl.scale = (0.2 + 0.8 * k,) * 3
        N['root'].rotation_euler.x = math.radians(-10); pose(N, arm_l=-150 * k, arm_r=-150 * k)
        idle_y = math.radians(-8 + 3 * math.sin(t * 2)); N['root'].rotation_euler.z = idle_y
    UPD.append(f)
    snowfall(0.1, -1.9, 0.6, 5.5, 3.6, 12, 0.9, 13, t_on=dur * 0.6)
    c = cam_rig(24); cam_path(c, (-0.5, -10, 1.6), (-0.4, -8.2, 1.4), (0, -1, 4.0), (0, -1.5, 4.6), dur, shake=0.012)

@shot
def SN_08(dur):   # "On him." — the cloud drifts over the bully and pours; the narrator stays dry (deadpan)
    town(seed=15, n=4)
    N = char((-1.3, -2.0, 0.1), rot_z=-8, **dict(NAR, face="sad"))
    B = char((1.5, -1.8, 0.1), rot_z=8, **dict(BULLY, face="happy")); scarf_on(B)
    def fb(t): pose(B, arm_l=-150 + 15 * math.sin(t * 5), arm_r=-150 - 15 * math.sin(t * 5)); pose(N, arm_l=-5, arm_r=-5)
    UPD.append(fb)
    pcloud(1.5, -1.8, 5.6, 0.42, seed=12); snow_patch(1.5, -1.8, 1.3)
    snowfall(1.5, -1.8, 1.1, 5.2, 0.15, 140, 1.5, 14, size=1.15)
    cap = sph((0, 0, 5.15), 0.6, mat("snowg", (0.96, 0.97, 1.0), 0.7), parent=B['root'], scale=(1.1, 1.1, 0.45))
    c = cam_rig(24); cam_path(c, (0.1, -10.8, 2.4), (0.1, -9.6, 2.5), (0.1, -1.8, 2.5), (0.1, -1.8, 2.6), dur, shake=0.01)

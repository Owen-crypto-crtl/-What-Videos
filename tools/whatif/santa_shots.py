# In This Town: SANTA GIVES PRESENTS BASED ON YOUR SCREEN TIME (18 Dec, format v2: 7-beat story, ~65 s).
# Mayor 11 h -> one sock; brother 14 h -> coal shaped like a charger; Grandma 2 min -> biggest present, 40 years running.
# Narrator (9 h, got one grape) wants to beat Grandma: freezer, dog, buries the phone; the whole town watches; 0 minutes.
# Santa lands on his roof: the biggest box in town... a knitted sweater. Grandma's been getting sweaters for 40 years.
import math, random
import bpy
from kit2 import *
import toy
from patrick_shots import room, text3d, S, ME, GRAN, CROWD
from snow_shots import town, xmas_tree, snowfall, pcloud
from gta_shots import couch, arms, sit, person
from pay_shots import poof

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

NAR = dict(ME, face="happy")
MAYOR = dict(skin="light", top=(0.22, 0.24, 0.32), pants=(0.18, 0.18, 0.24), hair="fade", hair_col=(0.7, 0.7, 0.72), face="smug", hood=False, scale=S * 1.08)
BRO = dict(skin="brown", top=(0.2, 0.55, 0.9), pants=(0.15, 0.15, 0.2), hair="fade", face="smug", hood=False, scale=S * 0.8)
GRANNY = dict(GRAN, face="happy")
RED = (0.85, 0.08, 0.1)

def santa(loc, rot_z=0, face="happy"):
    P = char(loc, rot_z=rot_z, **dict(skin="light", top=RED, pants=RED, hair="fade", hair_col=(0.95, 0.95, 0.95), face=face, hood=False, scale=S * 1.3))
    r = P['root']; wh = mat("santawhite", (1, 1, 1), 0.8); blk = mat("belt", (0.05, 0.05, 0.05), 0.4)
    box((0, -0.66, 4.25), (1.25, 0.32, 0.55), wh, 0.15, parent=r); box((0, -0.7, 3.95), (0.9, 0.3, 0.5), wh, 0.15, parent=r)   # beard
    box((0, 0, 2.35), (2.1, 1.1, 0.35), blk, 0.05, parent=r); box((0, -0.56, 2.35), (0.45, 0.05, 0.3), mat("buckle", (1, 0.8, 0.2), 0.3, metal=1), 0.02, parent=r)
    cylz((0, 0, 5.3), 0.72, 0.25, wh, 0.08, parent=r)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.62, depth=1.3, location=(0.15, 0, 6.0), rotation=(0, math.radians(18), 0))
    h = bpy.context.object; h.data.materials.append(mat("santahat", RED, 0.6)); h.parent = r
    sph((0.42, 0, 6.6), 0.2, wh, parent=r)
    return P

def phone(P, label=None, col=(0.45, 0.75, 1.0)):
    """phone held up in the right hand, screen glowing toward the face."""
    sr = P['shs'][1]
    ph = box((-0.25, -0.35, -2.05), (0.6, 0.1, 0.95), mat("phonebody", (0.06, 0.06, 0.07), 0.3), 0.06, parent=sr)
    box((-0.25, -0.41, -2.05), (0.5, 0.02, 0.82), mat("phonescr%s" % str(col), col, 0.2, emit=1.8), 0.02, parent=sr)
    return ph

def badge(text, loc, size=0.5, col=(1, 0.84, 0.1)):
    """floating screen-time badge: dark pill + phone icon + big yellow text, facing the camera."""
    r = empty(loc); o = text3d(text, (size * 0.45, -0.09, 0), size, col, extrude=0.01); o.parent = r
    bpy.context.view_layer.update(); w = o.dimensions.x + size * 1.9
    box((0, 0, 0), (w, 0.14, size * 1.75), mat("badge", (0.08, 0.08, 0.11), 0.4), min(0.3, size * 0.7), parent=r)
    ix = -w / 2 + size * 0.7
    box((ix, -0.09, 0), (size * 0.42, 0.03, size * 0.75), mat("bicon", (0.85, 0.85, 0.9), 0.4), 0.03, parent=r)
    box((ix, -0.11, 0), (size * 0.3, 0.02, size * 0.58), mat("biconscr", (0.4, 0.7, 1.0), 0.2, emit=1.2), 0.01, parent=r)
    def f(t): r.location.z = loc[2] + 0.06 * math.sin(t * 2.2 + loc[0])
    UPD.append(f); return r

def present(loc, s=1.0, col=(0.15, 0.55, 0.25), rib=(0.95, 0.8, 0.15), rot_z=0):
    r = empty(loc, rot_z); m = mat("gift%s" % str(col), col, 0.6); rm = mat("rib%s" % str(rib), rib, 0.4)
    box((0, 0, s / 2), (s, s, s), m, 0.03 * s, parent=r)
    box((0, 0, s / 2), (s * 1.01, s * 0.14, s * 1.01), rm, 0.01, parent=r); box((0, 0, s / 2), (s * 0.14, s * 1.01, s * 1.01), rm, 0.01, parent=r)
    for sx in (-1, 1): sph((sx * 0.16 * s, 0, s * 1.06), 0.16 * s, rm, parent=r, scale=(1.4, 0.7, 0.8))
    return r

def lid_box(loc, s, col, rib, t_open):
    """big present whose lid flies off at t_open."""
    present(loc, s, col, rib)
    lid = empty((loc[0], loc[1], loc[2] + s)); m = mat("gift%s" % str(col), col, 0.6); rm = mat("rib%s" % str(rib), rib, 0.4)
    box((0, 0, 0.12 * s), (s * 1.06, s * 1.06, 0.24 * s), m, 0.03 * s, parent=lid)
    box((0, 0, 0.12 * s), (s * 1.07, s * 0.14, 0.25 * s), rm, 0.01, parent=lid)
    def f(t):
        a = max(0.0, t - t_open)
        lid.location = (loc[0] + 1.2 * a, loc[1] - 0.6 * a, loc[2] + s + 6 * a - 4 * a * a); lid.rotation_euler = (0, 2.2 * a, 0.6 * a)
    UPD.append(f)

def sweater_on(P, a=(0.12, 0.5, 0.22), b=(0.85, 0.1, 0.12)):
    m = mat_stripes("sweater%s%s" % (str(a), str(b)), a, b, 7.0); r = P['root']
    box((0, 0, 3.0), (2.12, 1.2, 2.08), m, 0.14, parent=r)
    for sh in P['shs']: box((0, 0, -0.85), (1.02, 1.02, 1.8), m, 0.1, parent=sh)

def living_room(day=True):
    room(w=12, d=10, h=7, wall=(0.92, 0.82, 0.7) if day else (0.55, 0.6, 0.75), window=False)
    xmas_tree((-3.6, 3.2, 0.1), 0.9, 4)

def night_sky():
    nt = bpy.context.scene.world.node_tree
    for nd in nt.nodes:
        if nd.type == 'VALTORGB': nd.color_ramp.elements[0].color = (0.1, 0.12, 0.3, 1); nd.color_ramp.elements[1].color = (0.01, 0.01, 0.05, 1)
    nt.nodes["Background"].inputs[1].default_value = 0.35

# ---------- shots ----------
@shot
def ST_00(dur):   # the rule: Santa on the street, a giant floating SCREEN TIME chart, presents of very different sizes
    town(seed=3, n=4)
    Sa = santa((0, -1.0, 0.1)); idle(Sa, sway=0.5)
    def f(t): arms(Sa, -10, -150 + 12 * math.sin(t * 3))
    UPD.append(f)
    bd = empty((0, 0.8, 7.0)); box((0, 0, 0), (6.2, 0.2, 2.6), mat("chartbg", (1, 1, 1), 0.5, emit=0.3), 0.15, parent=bd)
    t1 = text3d("SCREEN TIME", (0, -0.12, 0.8), 0.7, (0.1, 0.1, 0.12), extrude=0.01); t1.parent = bd
    for i, (h, c) in enumerate(((0.4, (0.2, 0.75, 0.3)), (0.9, (0.95, 0.75, 0.1)), (1.5, (0.95, 0.25, 0.2)))):
        box((-1.8 + i * 1.8, -0.12, -1.0 + h / 2), (0.9, 0.05, h), mat("bar%d" % i, c, 0.4, emit=0.4), 0.03, parent=bd)
    present((-3.0, -1.6, 0.1), 2.0, (0.15, 0.55, 0.25)); present((2.4, -2.2, 0.1), 0.35, (0.2, 0.35, 0.85))
    c = cam_rig(24); cam_path(c, (0.2, -10.2, 3.4), (0.1, -8.8, 3.6), (0, -0.5, 4.0), (0, -0.5, 4.2), dur, shake=0.012)

@shot
def ST_01(dur):   # less phone = bigger present: two kids, one with a huge box (1 h), one with a tiny box (10 h)
    town(seed=5, n=3)
    A = char((-2.2, -1.2, 0.1), rot_z=10, **person(31, "happy")); idle(A, sway=0.4); present((-4.0, -0.6, 0.1), 2.0, (0.15, 0.55, 0.25))
    B = char((2.4, -1.2, 0.1), rot_z=-10, **person(32, "sad")); idle(B, sway=0.3); present((3.4, -1.9, 0.1), 0.3, (0.2, 0.35, 0.85))
    badge("1 HR", (-2.2, -1.5, 4.0), 0.45, (0.4, 1, 0.5)); badge("10 HRS", (2.4, -1.5, 4.0), 0.45, (1, 0.35, 0.3))
    c = cam_rig(24); cam_path(c, (0, -11.5, 2.8), (0, -10.2, 2.9), (0, -1, 2.6), (0, -1, 2.7), dur, shake=0.012)

@shot
def ST_02(dur):   # the mayor: 11 hours a day, got one sock
    town(seed=7, n=3)
    M = char((0, -1.2, 0.1), rot_z=0, **MAYOR); phone(M, col=(0.5, 0.8, 1.0))
    box((0.35, -0.57, 3.2), (0.35, 0.05, 2.2), mat("sash", RED, 0.5), 0.02, rot=(0, math.radians(35), 0), parent=M['root'])
    sm = mat_stripes("sock", (0.9, 0.1, 0.15), (1, 1, 1), 8.0); so = empty((0, 0, 0)); so.parent = M['shs'][0]; so.location = (0, -0.2, -2.25)
    box((0, 0, -0.35), (0.42, 0.42, 0.9), sm, 0.08, parent=so); box((0, -0.25, -0.82), (0.42, 0.75, 0.38), sm, 0.08, parent=so)
    def f(t): arms(M, -30 + 4 * math.sin(t * 2), -72)
    UPD.append(f)
    badge("11 HRS", (0, -1.4, 4.35), 0.5, (1, 0.35, 0.3))
    c = cam_rig(26); cam_path(c, (0.3, -9.0, 2.9), (0.2, -7.8, 3.0), (0, -1, 2.9), (0, -1, 3.0), dur, shake=0.01)

@shot
def ST_03(dur):   # brother: 14 hours, a lump of coal... shaped like a charger
    living_room(); couch((0, 0.9, 0.05), 3.6, col=(0.3, 0.35, 0.55))
    Bm = char((0, 0.7, 0.22), rot_z=0, **BRO); sit(Bm); phone(Bm, col=(0.95, 0.5, 0.9))
    def f(t): arms(Bm, -20, -78 + 3 * math.sin(t * 9))
    UPD.append(f)
    co = empty((1.6, -1.2, 0.95)); blk = mat("coal", (0.05, 0.05, 0.06), 0.9)
    box((0, 0, 0), (1.0, 0.8, 0.85), blk, 0.25, parent=co)
    for sx in (-0.2, 0.2): box((sx, 0, 0.62), (0.1, 0.06, 0.45), mat("prong", (0.8, 0.8, 0.82), 0.2, metal=1), 0.01, parent=co)
    box((1.6, -1.2, 0.25), (1.4, 1.1, 0.5), mat("stool", (0.5, 0.32, 0.18), 0.6), 0.05)
    def fc(t): co.rotation_euler.z = 0.25 * math.sin(t * 1.5)
    UPD.append(fc)
    badge("14 HRS", (0, 0.4, 3.65), 0.45, (1, 0.35, 0.3))
    c = cam_rig(26); cam_path(c, (0.6, -8.2, 2.5), (0.5, -7.0, 2.4), (0.6, 0, 2.0), (0.7, 0, 2.0), dur, shake=0.01)

@shot
def ST_04(dur):   # Grandma: 2 minutes a day, only checks the weather (sun icon on her phone)
    town(seed=9, n=3)
    G = char((0, -1.2, 0.1), rot_z=0, **dict(GRANNY, face="smile")); phone(G, col=(0.55, 0.8, 1.0))
    sph((0.0, -0.1, 0), 0.01, mat("x", (1, 1, 1), 0.5), parent=G['shs'][1])
    def f(t): arms(G, -8, -80 + 3 * math.sin(t * 2))
    UPD.append(f)
    sun = empty((1.3, -2.2, 3.6)); sph((0, 0, 0), 0.32, mat("ownsun", (1, 0.8, 0.15), 0.3, emit=6), parent=sun)
    for k in range(8):
        a = k * math.pi / 4; box((0.55 * math.cos(a), 0, 0.55 * math.sin(a)), (0.3, 0.05, 0.08), mat("ownsun", (1, 0.8, 0.15), 0.3, emit=6), 0.02, rot=(0, -a, 0), parent=sun)
    def fs(t): sun.rotation_euler.y = t * 0.8
    UPD.append(fs)
    badge("2 MIN", (0, -1.4, 4.3), 0.5, (0.4, 1, 0.5))
    c = cam_rig(26); cam_path(c, (0.4, -9.0, 2.8), (0.3, -7.8, 2.9), (0, -1, 2.8), (0, -1, 2.9), dur, shake=0.01)

@shot
def ST_05(dur):   # forty years in a row: Grandma beside a gigantic present, townsfolk gawking
    town(seed=11, n=4)
    present((1.2, -0.2, 0.1), 4.2, (0.8, 0.12, 0.15), (0.95, 0.8, 0.15), rot_z=12)
    G = char((-1.6, -2.6, 0.1), rot_z=20, **GRANNY); idle(G, wave=True)
    for i, (x, y) in enumerate(((-5.0, 0.5), (4.6, -2.2), (-4.0, -3.4))):
        P = char((x, y, 0.1), rot_z=(30 if x < 0 else -30), **person(40 + i, "shock")); idle(P, sway=0.3)
    sg = empty((-4.4, -2.0, 0.1)); cylz((0, 0, 1.2), 0.08, 2.4, mat("signpost", (0.45, 0.3, 0.15), 0.7), 0, parent=sg)
    box((0, 0, 2.5), (2.6, 0.1, 0.9), mat("signw", (1, 1, 1), 0.6), 0.04, parent=sg)
    o = text3d("40 YEARS", (0, -0.08, 2.5), 0.45, (0.85, 0.1, 0.1), extrude=0.01); o.parent = sg
    c = cam_rig(24); cam_path(c, (0.6, -13.5, 3.4), (0.2, -12.0, 3.6), (-0.4, -0.5, 3.2), (-0.2, -0.5, 3.4), dur, shake=0.012)

@shot
def ST_06(dur):   # "Me? Nine hours. Last year I got one grape."
    town(seed=13, n=3)
    N = char((0, -1.2, 0.1), rot_z=0, **dict(NAR, face="sad"))
    gr = empty((0, 0, 0)); gr.parent = N['shs'][1]; gr.location = (0, -0.1, -2.25)
    sph((0, 0, 0), 0.2, mat("grape", (0.45, 0.1, 0.55), 0.25), parent=gr, scale=(1, 1, 1.15))
    cylz((0, 0, 0.24), 0.02, 0.12, mat("stem", (0.3, 0.45, 0.15), 0.6), 0, parent=gr)
    def f(t): arms(N, -8, -55 + 3 * math.sin(t * 2))
    UPD.append(f)
    badge("9 HRS", (0, -1.4, 4.3), 0.5, (1, 0.6, 0.2))
    c = cam_rig(28); cam_path(c, (0.3, -8.0, 2.7), (0.2, -6.8, 2.6), (0, -1, 2.6), (0, -1, 2.5), dur, shake=0.008)

@shot
def ST_07(dur):   # "This year I want the biggest present in town. I'm going to beat Grandma." — he points across the street at her
    town(seed=15, n=4)
    N = char((-1.8, -2.4, 0.1), rot_z=-35, **dict(NAR, face="smug"))
    G = char((2.6, 1.6, 0.1), rot_z=200, **dict(GRANNY, face="smug")); idle(G, sway=0.3)
    def f(t): arms(N, -8, -90 + 4 * math.sin(t * 3))
    UPD.append(f)
    present((4.2, 2.2, 0.1), 1.6, (0.8, 0.12, 0.15))
    c = cam_rig(24); cam_path(c, (-3.6, -9.5, 2.6), (-3.0, -8.6, 2.8), (0.2, 0, 2.6), (0.4, 0, 2.7), dur, shake=0.012)

@shot
def ST_08(dur):   # DAY 1: he hides his phone in the freezer
    room(w=12, d=10, h=7, wall=(0.85, 0.92, 0.95), window=False)
    fr = empty((1.6, 2.8, 0)); wm = mat("fridge", (0.95, 0.96, 0.98), 0.25)
    box((0, 0, 2.6), (2.6, 1.8, 5.2), wm, 0.12, parent=fr)
    box((0, -0.93, 3.4), (2.3, 0.04, 3.0), mat("freezein", (0.6, 0.85, 1.0), 0.2, emit=1.4), 0.02, parent=fr)
    for k in range(5): box((-0.7 + k * 0.35, -1.0, 2.3 + (k % 2) * 0.25), (0.3, 0.3, 0.3), mat("ice", (0.85, 0.95, 1.0), 0.05, emit=0.6), 0.05, parent=fr)
    door = empty((1.3, -0.9, 0)); door.parent = fr
    box((-1.2, -0.08, 3.4), (2.4, 0.18, 3.1), wm, 0.08, parent=door)
    def fd(t): door.rotation_euler.z = math.radians(105 * ease(t / 0.6))
    UPD.append(fd)
    N = char((-0.8, 0.2, 0.1), rot_z=115, **dict(NAR, face="sad")); phone(N)
    def f(t): k = ease((t - 0.4) / 1.2); arms(N, -10, -75 - 25 * k)
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (-1.8, -7.8, 3.0), (-1.4, -6.8, 3.1), (0.6, 1.5, 3.0), (0.8, 1.8, 3.1), dur, shake=0.01)

@shot
def ST_09(dur):   # DAY 4: the dog has his phone now (glowing face, 6 hours)
    living_room(); couch((0, 0.9, 0.05), 3.8, col=(0.55, 0.18, 0.2))
    d = empty((0.4, 0.6, 1.25)); m = mat("dog", (0.8, 0.55, 0.3), 0.7)
    box((0, 0, 0.45), (1.6, 0.7, 0.7), m, 0.15, parent=d); box((-0.75, -0.2, 1.05), (0.75, 0.7, 0.7), m, 0.15, parent=d)
    for sx in (-0.95, -0.55): box((sx, -0.25, 1.5), (0.15, 0.1, 0.3), mat("dogk", (0.3, 0.2, 0.1), 0.7), 0.03, parent=d)
    for sx in (-0.98, -0.52): sph((sx, -0.56, 1.15), 0.07, mat("dogeye", (0.02, 0.02, 0.02), 0.2), parent=d)
    pp = box((-0.75, -1.0, 0.75), (0.6, 0.1, 0.9), mat("phonebody", (0.06, 0.06, 0.07), 0.3), 0.06, rot=(math.radians(-60), 0, 0), parent=d)
    box((-0.75, -1.05, 0.78), (0.5, 0.02, 0.78), mat("phonescrd", (0.5, 0.8, 1.0), 0.2, emit=2.0), 0.02, rot=(math.radians(-60), 0, 0), parent=d)
    bpy.ops.object.light_add(type='POINT', location=(-0.4, -0.9, 2.2)); L = bpy.context.object; L.data.energy = 60; L.data.color = (0.5, 0.75, 1.0)
    N = char((3.2, -0.6, 0.1), rot_z=-35, **dict(NAR, face="shock")); idle(N, sway=0.3)
    badge("6 HRS", (-0.2, 0.3, 3.4), 0.42, (1, 0.6, 0.2))
    c = cam_rig(26); cam_path(c, (0.8, -8.0, 2.6), (0.9, -7.0, 2.5), (0.9, 0.2, 1.9), (1.0, 0.2, 1.9), dur, shake=0.01)

@shot
def ST_10(dur):   # DAY 10: night garden, he kneels at a little mound with a sign "PHONE"; moon
    toy.ground((0.18, 0.32, 0.18), 600); toy.sun((50, -20, 30), 0.25); night_sky()
    sph((-5, 18, 12), 1.4, mat("moon", (1, 1, 0.85), 0.3, emit=3))
    bpy.ops.object.light_add(type='POINT', location=(1.5, -3.5, 4.5)); L = bpy.context.object; L.data.energy = 420; L.data.color = (0.7, 0.8, 1.0)
    box((0, 4, 1.0), (14, 0.3, 2.0), mat("fence", (0.5, 0.35, 0.2), 0.8), 0.03)
    sph((0.6, -0.6, 0.0), 1.0, mat("dirt", (0.35, 0.22, 0.12), 0.95), scale=(1.3, 0.8, 0.45))
    sg = empty((0.6, -0.2, 0.1)); cylz((0, 0, 0.7), 0.06, 1.4, mat("signpost", (0.45, 0.3, 0.15), 0.7), 0, parent=sg)
    box((0, 0, 1.35), (1.3, 0.08, 0.5), mat("signw", (1, 1, 1), 0.6), 0.03, parent=sg)
    o = text3d("PHONE", (0, -0.06, 1.35), 0.3, (0.1, 0.1, 0.12), extrude=0.005); o.parent = sg
    for k in range(3): sph((0.1 + k * 0.4, -1.3, 0.12), 0.1, mat("flower%d" % k, [(1, 0.3, 0.5), (1, 0.9, 0.2), (1, 1, 1)][k], 0.5))
    N = char((-1.4, -1.4, -0.45), rot_z=-50, **dict(NAR, face="sad")); sit(N)
    def f(t): arms(N, -40 + 6 * math.sin(t * 1.6), -40 - 6 * math.sin(t * 1.6))
    UPD.append(f)
    c = cam_rig(26); cam_path(c, (-1.8, -7.8, 2.0), (-1.4, -6.6, 1.9), (0, -0.6, 1.2), (0, -0.6, 1.2), dur, shake=0.008)

def scoreboard(loc, top="GRANDMA  2 MIN", bot="ME  0 MIN"):
    sb = empty(loc); box((0, 0, 0), (7.0, 0.3, 3.0), mat("sbbg", (0.06, 0.07, 0.1), 0.4), 0.08, parent=sb)
    for sx in (-3.0, 3.0): cylz((sx, 0.1, -3.0), 0.12, 3.0, mat("iron", (0.1, 0.1, 0.12), 0.4, metal=0.6), 0, parent=sb)
    o = text3d(top, (0, -0.2, 0.62), 0.62, (1, 0.85, 0.15), extrude=0.01); o.parent = sb
    o2 = text3d(bot, (0, -0.2, -0.62), 0.62, (0.4, 1, 0.5), extrude=0.01); o2.parent = sb
    return sb

@shot
def ST_11(dur):   # Christmas Eve: the whole town watching (crowd in front of a scoreboard), evening
    town(seed=17, n=4, sun_e=1.4)
    nt = bpy.context.scene.world.node_tree
    for nd in nt.nodes:
        if nd.type == 'VALTORGB': nd.color_ramp.elements[0].color = (0.95, 0.5, 0.3, 1); nd.color_ramp.elements[1].color = (0.14, 0.1, 0.35, 1)
    scoreboard((0, 2.6, 4.5))
    for x in (-3, 3):
        bpy.ops.object.light_add(type='POINT', location=(x, -1.0, 4.5)); Lx = bpy.context.object; Lx.data.energy = 500; Lx.data.color = (1, 0.85, 0.6)
    rnd = random.Random(5)
    for i in range(9):
        x = -4.2 + (i % 5) * 2.1 + rnd.uniform(-0.3, 0.3); y = -2.2 - (i // 5) * 1.8
        P = char((x, y, 0.1), rot_z=180 + rnd.uniform(-20, 20), **person(60 + i, "happy")); idle(P, sway=0.6)
    c = cam_rig(24); cam_path(c, (0, -14.5, 3.6), (0, -12.5, 3.9), (0, 0.5, 3.6), (0, 0.5, 3.8), dur, shake=0.012)

@shot
def ST_12(dur):   # scoreboard close: GRANDMA 2 MIN vs ME 0 MIN; Grandma gasps, he grins
    town(seed=17, n=4, sun_e=1.4)
    scoreboard((0, 2.6, 4.5))
    for x in (-3, 3):
        bpy.ops.object.light_add(type='POINT', location=(x, -1.0, 4.5)); Lx = bpy.context.object; Lx.data.energy = 500; Lx.data.color = (1, 0.85, 0.6)
    G = char((-2.2, -1.0, 0.1), rot_z=20, **dict(GRANNY, face="shock")); idle(G, sway=0.2)
    N = char((2.2, -1.0, 0.1), rot_z=-20, **dict(NAR, face="smug"))
    def f(t): arms(N, -150 + 10 * math.sin(t * 6), -150 - 10 * math.sin(t * 6))
    UPD.append(f)
    c = cam_rig(24); cam_path(c, (0, -11.0, 3.8), (0, -9.6, 3.9), (0, 1.5, 4.2), (0, 1.5, 4.1), dur, shake=0.01)

@shot
def ST_13(dur):   # Christmas morning: Santa lands on HIS roof (sleigh slides in)
    toy.ground((0.8, 0.84, 0.9), 600); toy.sun((50, -20, 30), 1.8); hills(160)
    toy.house((0, 3, 0), 9, 7, 6, wall=(0.55, 0.75, 0.95), roof=(0.75, 0.15, 0.12))
    sl = empty((0, 0, 0)); sm = mat("sleigh", RED, 0.4); gm = mat("gold", (1, 0.8, 0.2), 0.3, metal=1)
    box((0, 0, 0.7), (3.2, 1.6, 1.1), sm, 0.2, parent=sl); box((-1.2, 0, 1.4), (0.8, 1.6, 1.0), sm, 0.2, parent=sl)
    for sy in (-0.65, 0.65): box((0, sy, 0.05), (3.6, 0.12, 0.12), gm, 0.04, parent=sl)
    Sa = santa((0, 0, 0)); Sa['root'].parent = sl; Sa['root'].location = (0.3, 0, 0.6)
    present((-1.1, 0, 1.9), 0.9, (0.2, 0.55, 0.3)).parent = sl
    def f(t):
        k = ease(t / (dur * 0.6)); sl.location = (-14 + 14 * k, 3, 9.0 + 6 * (1 - k)); sl.rotation_euler = (0, math.radians(-10 * (1 - k)), 0)
        arms(Sa, -40, -150 if k > 0.95 else -40)
    UPD.append(f)
    snowfall(0, 0, 9, 14, 0.1, 160, 1.0, 5, size=0.8)
    c = cam_rig(24); cam_path(c, (2.0, -12.5, 6.0), (1.2, -11.5, 6.6), (-1.0, 3, 8.6), (0, 3, 9.2), dur, shake=0.012)

@shot
def ST_14(dur):   # the biggest box in town (in his living room, he's tiny next to it)
    living_room()
    present((1.0, 1.2, 0.1), 4.4, (0.8, 0.12, 0.15), (0.95, 0.8, 0.15), rot_z=-8)
    N = char((-2.6, -1.2, 0.1), rot_z=20, **dict(NAR, face="shock")); idle(N, sway=0.3)
    c = cam_rig(22); cam_path(c, (-1.8, -9.0, 1.4), (-1.2, -8.2, 1.6), (0.4, 1, 3.8), (0.4, 1, 4.0), dur, shake=0.01)

@shot
def ST_15(dur):   # "I opened it." — the lid flies off
    living_room()
    lid_box((1.0, 1.2, 0.1), 4.4, (0.8, 0.12, 0.15), (0.95, 0.8, 0.15), t_open=0.55)
    poof((1.0, 1.2, 4.8), 0.5)
    N = char((-2.4, -1.0, 0.1), rot_z=25, **dict(NAR, face="happy"))
    def f(t): k = ease(t / 0.5); arms(N, -10, -90 - 40 * k)
    UPD.append(f)
    c = cam_rig(24); cam_path(c, (-1.0, -9.6, 3.0), (-0.8, -9.0, 3.2), (0.4, 1, 3.4), (0.4, 1, 3.8), dur, shake=0.02)

@shot
def ST_16(dur):   # "A sweater. A knitted sweater." — he's wearing it, deadpan
    living_room()
    N = char((0, -0.8, 0.1), rot_z=0, **dict(NAR, face="sad")); sweater_on(N)
    def f(t): arms(N, -6, -6)
    UPD.append(f)
    c = cam_rig(28); cam_path(c, (0.2, -7.6, 2.6), (0.1, -6.4, 2.6), (0, -0.8, 2.7), (0, -0.8, 2.8), dur, shake=0.006)

@shot
def ST_17(dur):   # Grandma's been getting sweaters for 40 years: her wardrobe, stacks of striped sweaters
    living_room()
    wd = empty((1.8, 3.6, 0)); box((0, 0.3, 3.0), (4.6, 1.2, 6.0), mat("wardrobe", (0.45, 0.28, 0.15), 0.6), 0.08, parent=wd)
    box((0, -0.3, 3.0), (4.2, 0.1, 5.6), mat("wardin", (0.3, 0.18, 0.1), 0.7), 0.02, parent=wd)
    cols = [((0.12, 0.5, 0.22), (0.85, 0.1, 0.12)), ((0.85, 0.1, 0.12), (1, 1, 1)), ((0.2, 0.35, 0.8), (1, 1, 1)), ((0.95, 0.75, 0.1), (0.12, 0.5, 0.22))]
    for row in range(6):
        for colx in range(3):
            a, b = cols[(row + colx) % 4]
            box((-1.35 + colx * 1.35, -0.55, 0.7 + row * 0.85), (1.2, 0.9, 0.7), mat_stripes("sw%d%d" % (row % 4, colx % 4), a, b, 7.0), 0.08, parent=wd)
    G = char((-1.6, -1.0, 0.1), rot_z=15, **dict(GRANNY, face="smug")); sweater_on(G, (0.95, 0.75, 0.1), (0.12, 0.5, 0.22))
    def f(t): arms(G, -60 + 3 * math.sin(t * 2), -8)
    UPD.append(f)
    cylz((0, 0, 0), 0.01, 0.01, mat("x", (1, 1, 1), 0.5), 0)
    c = cam_rig(24); cam_path(c, (-0.4, -9.4, 3.0), (-0.2, -8.4, 3.1), (0.2, 1.0, 3.0), (0.4, 1.0, 3.1), dur, shake=0.01)

@shot
def ST_18(dur):   # "She just never told anyone." — Grandma in her sweater, smug wink at camera, mug of cocoa
    living_room()
    G = char((0, -0.8, 0.1), rot_z=0, **dict(GRANNY, face="smug")); sweater_on(G, (0.95, 0.75, 0.1), (0.12, 0.5, 0.22))
    mug = empty((0, 0, 0)); mug.parent = G['shs'][1]; mug.location = (0, -0.1, -2.2)
    cylz((0, 0, 0), 0.32, 0.55, mat("mug", (0.95, 0.95, 0.95), 0.3), 0.04, parent=mug)
    cylz((0, 0, 0.26), 0.27, 0.04, mat("cocoa", (0.35, 0.18, 0.08), 0.4), 0, parent=mug)
    def f(t): arms(G, -6, -70 + 4 * math.sin(t * 1.5))
    UPD.append(f)
    c = cam_rig(28); cam_path(c, (0.3, -7.4, 2.8), (0.1, -5.8, 2.8), (0, -0.8, 2.9), (0, -0.8, 3.0), dur, shake=0.006)

# In This Town: 3 A.M. REFLECTIONS — at 3 a.m. your reflection gets one hour of freedom. (night / eerie)
import math, random
from kit2 import *
from patrick_shots import room, text3d, night, S, ME, CROWD
from huss1_shots import lamp_light

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

# reflections: same people but cold, pale-blue clothes and skin-tint, slightly glowing
def ref_of(d):
    r = dict(d); r['top'] = (0.35, 0.5, 0.85); r['pants'] = (0.2, 0.28, 0.55); r['face'] = 'smug'; return r
DALE = dict(skin="light", top=(0.4, 0.6, 0.3), pants=(0.3, 0.25, 0.2), hair="fade", hair_col=(0.5, 0.5, 0.5), face="smile", hood=False, scale=S)
JENNY = dict(skin="tan", top=(0.85, 0.3, 0.4), pants=(0.2, 0.2, 0.25), hair="long", hair_col=(0.15, 0.08, 0.04), face="smile", hood=False, scale=S)

def dim_lights(f=0.35):
    for L in bpy.data.lights:
        if L.type in ('AREA', 'POINT') and L.color[2] < 0.99 or L.type in ('AREA', 'POINT'):
            if not L.get('keep'): L.energy *= f

def ghost_glow(P, strength=0.12):
    for o in P['root'].children_recursive:
        if o.type == 'MESH':
            for slot in o.material_slots:
                m = slot.material
                if m and not m.name.startswith('g_'):
                    g = m.copy(); g.name = 'g_' + m.name; b = g.node_tree.nodes["Principled BSDF"]
                    c = b.inputs["Base Color"].default_value
                    b.inputs["Base Color"].default_value = (c[0] * 0.75 + 0.05, c[1] * 0.75 + 0.1, c[2] * 0.75 + 0.2, 1)
                    b.inputs["Emission Color"].default_value = (0.4, 0.6, 1.0, 1); b.inputs["Emission Strength"].default_value = strength
                    slot.material = g

def no_reflection(P):
    P['root'].visible_glossy = False
    for o in P['root'].children_recursive: o.visible_glossy = False

def mirror(loc, w=2.2, h=3.6, rot_z=0):
    r = empty(loc, rot_z)
    box((0, 0, h / 2 + 0.3), (w + 0.3, 0.12, h + 0.3), mat("mframe", (0.35, 0.22, 0.1), 0.5), 0.04, parent=r)
    box((0, -0.07, h / 2 + 0.3), (w, 0.02, h), mat("mirror", (0.95, 0.97, 1.0), 0.02, metal=1.0), 0.0, parent=r)
    return r

def bedroom_night():
    night(); room(w=12, d=10, h=7, wall=(0.35, 0.38, 0.55), window=False); dim_lights(0.25)
    box((-3.2, 2.5, 0.6), (3.6, 5.0, 1.2), mat("bedframe", (0.3, 0.2, 0.15), 0.6), 0.1)
    box((-3.2, 2.6, 1.3), (3.4, 4.8, 0.4), mat("sheet", (0.75, 0.8, 0.95), 0.8), 0.15)
    box((-3.2, 1.6, 1.62), (3.5, 3.0, 0.25), mat("duvet", (0.25, 0.3, 0.6), 0.8), 0.12)
    bpy.ops.object.light_add(type='AREA', location=(4, -2, 6)); L = bpy.context.object; L.data.energy = 300; L.data.color = (0.5, 0.6, 1.0); L.data.size = 4
    lamp_light((-0.8, 4.0, 1.9), 120, (1, 0.7, 0.4)); sph((-0.8, 4.0, 1.7), 0.25, mat("lampshade", (1, 0.8, 0.5), 0.4, emit=3))
    box((-0.8, 4.0, 0.7), (0.8, 0.8, 1.4), mat("nstand", (0.3, 0.2, 0.15), 0.6), 0.05)

def clock(loc, txt, col=(1, 0.1, 0.1)):
    box(loc, (1.6, 0.2, 0.7), mat("clockb", (0.05, 0.05, 0.06), 0.4), 0.05)
    return text3d(txt, (loc[0], loc[1] - 0.12, loc[2]), 0.45, col, extrude=0.02)

def step_out(P, a, b, t0=0.0, speed=1.4):
    walk(P, [a, b], speed=speed, t0=t0)

@shot
def RF_00(dur):   # frame 1: 3:00 on the clock, a reflection steps OUT of the mirror while its owner sleeps
    bedroom_night(); mirror((2.5, 4.85, 0.1), rot_z=0)
    o = clock((-0.8, 4.2, 2.6), "3:00")
    sleeper = char((-3.2, 2.2, 1.75), **dict(ME, face="closed")); sleeper['root'].rotation_euler = (math.radians(-90), 0, 0)
    R = char((2.5, 4.3, 0.1), rot_z=180, **ref_of(ME)); ghost_glow(R)
    step_out(R, (2.5, 4.3, 0.1), (1.2, 0.0, 0.1), t0=0.2, speed=1.3)
    c = cam_rig(24); cam_path(c, (4.5, -4.5, 2.6), (3.8, -3.6, 2.5), (1.8, 3.0, 2.0), (1.5, 2.0, 2.0), dur, shake=0.015)

@shot
def RF_01(dur):   # reflections raid the fridge
    night(); room(w=12, d=10, h=7, wall=(0.4, 0.45, 0.5), window=False); dim_lights(0.2)
    fr = box((0, 4.2, 2.0), (2.4, 1.4, 4.0), mat("fridge", (0.9, 0.92, 0.95), 0.3), 0.08)
    bpy.ops.object.light_add(type='AREA', location=(0, 3.0, 2.4)); L = bpy.context.object; L.data.energy = 600; L.data.color = (1, 0.95, 0.85); L.data.size = 2
    look(L, (0, 3.0, 2.4), (0, -2, 1.5))
    door = box((1.25, 3.0, 2.0), (0.1, 2.2, 3.9), mat("fridge", (0.9, 0.92, 0.95), 0.3), 0.05)
    R = char((0.2, 2.6, 0.1), rot_z=180, **ref_of(dict(ME, hair="braids"))); ghost_glow(R)
    def eat(t): pose(R, arm_r=-120 + 40 * abs(math.sin(t * 6)), arm_l=-60)
    UPD.append(eat)
    for i, col in enumerate([(1, 0.85, 0.2), (0.9, 0.2, 0.2), (0.4, 0.8, 0.3)]): box((-0.6 + i * 0.5, 3.6, 2.6), (0.35, 0.35, 0.5), mat("food%d" % i, col, 0.6), 0.04)
    c = cam_rig(26); cam_path(c, (-2.5, -4.0, 2.4), (-2.0, -3.2, 2.3), (0.2, 2.6, 2.0), (0.2, 2.6, 2.1), dur, shake=0.015)

@shot
def RF_02(dur):   # Mr. Dale's reflection mows the lawn at night — perfect stripes
    night(); toy.ground((0.12, 0.3, 0.12), 300)
    for i in range(10): box((-9 + i * 2, 2, 0.05), (2.0, 20, 0.04), mat("lawn%d" % (i % 2), (0.15, 0.42, 0.15) if i % 2 else (0.22, 0.55, 0.2), 0.8), 0)
    building((0, 16, 0), w=10, floors=2, d=8, seed=3, shop=False)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(30))); L = bpy.context.object; L.data.energy = 0.8; L.data.color = (0.5, 0.6, 1.0)
    R = char((-1, -6, 0.1), rot_z=0, **ref_of(DALE)); ghost_glow(R)
    mower = empty((-1, -7.2, 0.1)); box((0, 0, 0.35), (1.0, 0.8, 0.5), mat("mower", (0.85, 0.1, 0.1), 0.4), 0.06, parent=mower)
    cylz((0, 0.55, 1.0), 0.04, 1.4, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0, parent=mower, rot=(math.radians(-35), 0, 0))
    def mow(t):
        y = -6 + 2.2 * t; R['root'].location.y = y; mower.location.y = y - 1.2 + 0.0; R['root'].rotation_euler.z = math.radians(180)
        pose(R, arm_l=-50, arm_r=-50, legs=25 * math.sin(t * 7))
    UPD.append(mow)
    c = cam_rig(22); cam_path(c, (5.5, -12, 3.0), (4.5, -10.5, 2.6), (-1, -3, 0.8), (-1, -1, 0.8), dur, shake=0.015)

@shot
def RF_03(dur):   # Jenny's reflection goes to her job interview… and gets the job
    room(w=12, d=10, h=7, wall=(0.85, 0.88, 0.9))
    box((0, 1.5, 1.3), (4, 2, 0.15), mat("desk", (0.4, 0.28, 0.18), 0.5), 0.04)
    for x in (-1.8, 1.8): box((x, 1.5, 0.65), (0.2, 1.8, 1.3), mat("desk", (0.4, 0.28, 0.18), 0.5), 0.02)
    B = char((0.6, 3.0, 0.1), rot_z=180, **dict(skin="brown", top=(0.15, 0.15, 0.2), pants=(0.15, 0.15, 0.2), hair="fade", face="happy", hood=False, scale=S))
    J = char((0.2, -0.3, 0.1), rot_z=0, **ref_of(JENNY)); ghost_glow(J, 0.4)
    def shake(t):
        pose(B, arm_r=-75 + 10 * math.sin(t * 10), arm_l=-10); pose(J, arm_r=-75 - 10 * math.sin(t * 10), arm_l=-10)
    UPD.append(shake)
    text3d("HIRED!", (-2.5, 4.7, 4.6), 0.8, (0.1, 0.6, 0.2))
    c = cam_rig(26); cam_path(c, (-3.5, -4.5, 2.6), (-2.8, -3.6, 2.6), (0.4, 1.4, 2.3), (0.4, 1.4, 2.4), dur, shake=0.012)

def back_in_scene(n=4, t0=0.3):
    night(); room(w=16, d=10, h=7, wall=(0.3, 0.33, 0.5), window=False); dim_lights(0.25)
    bpy.ops.object.light_add(type='AREA', location=(0, -2, 6)); L = bpy.context.object; L.data.energy = 350; L.data.color = (0.5, 0.6, 1.0); L.data.size = 6
    mirror((0, 4.85, 0.1), w=6.0, h=4.6)
    rnd = random.Random(5)
    for i in range(n):
        x = -4.5 + i * 3.0
        R = char((x, -2.5, 0.1), rot_z=0, **ref_of(dict(skin=rnd.choice(list(toy.SKINS)), top=CROWD[i], hair=rnd.choice(["fade", "long", "bun", "blond", "braids"]), face="smug", hood=False, scale=S)))
        ghost_glow(R)
        walk(R, [(x, -2.5, 0.1), (x * 0.4, 4.4, 0.1)], speed=2.0, t0=t0 + 0.25 * i)
        def vanish(t, R=R):
            if R['root'].location.y > 4.0: R['root'].scale = (0.001, 0.001, 0.001)
        UPD.append(vanish)

@shot
def RF_04(dur):   # 4:00 — they all walk back into the mirror
    back_in_scene(); clock((-6.5, 4.6, 5.6), "4:00")
    c = cam_rig(22); cam_path(c, (0, -9.5, 3.0), (0, -8.5, 2.8), (0, 2, 2.2), (0, 3, 2.2), dur, shake=0.012)

@shot
def RF_05(dur):   # "All of them." — the empty mirror wall, slow push
    back_in_scene(n=4, t0=-3.0); clock((-6.5, 4.6, 5.6), "4:00")
    c = cam_rig(28); cam_path(c, (0, -7.5, 2.6), (0, -5.5, 2.6), (0, 4.8, 2.6), (0, 4.8, 2.6), dur, shake=0.01)

def bathroom_mirror_scene(turn=False):
    night(); room(w=10, d=8, h=7, wall=(0.55, 0.6, 0.65), window=False); dim_lights(0.3)
    for i in range(-4, 5): box((i, 3.85, 1.2), (0.98, 0.05, 2.4), mat("tile%d" % (i % 2), (0.85, 0.9, 0.95) if i % 2 else (0.75, 0.8, 0.88), 0.2), 0.0)
    box((0, 3.2, 1.0), (2.6, 1.3, 0.2), mat("sink", (0.95, 0.95, 0.97), 0.2), 0.08)
    mirror((0, 3.85, 1.9), w=2.6, h=2.4)
    lamp_light((0, 1.5, 6.4), 260, (0.75, 0.85, 1.0))
    clock((-3.2, 3.7, 5.3), "4:01")
    P = char((0.2, 1.4, 0.1), rot_z=180, **dict(ME, face="sad")); no_reflection(P)
    if turn:
        def f(t):
            k = ease((t - 0.8) / 0.6); P['root'].rotation_euler.z = math.radians(180 - 180 * k)
            if t > 1.0:
                for o in P['root'].children_recursive:
                    pass
        UPD.append(f)
    return P

@shot
def RF_06(dur):   # 4:01 — he walks up to his bathroom mirror
    night(); room(w=10, d=8, h=7, wall=(0.55, 0.6, 0.65), window=False); dim_lights(0.3)
    for i in range(-4, 5): box((i, 3.85, 1.2), (0.98, 0.05, 2.4), mat("tile%d" % (i % 2), (0.85, 0.9, 0.95) if i % 2 else (0.75, 0.8, 0.88), 0.2), 0.0)
    box((0, 3.2, 1.0), (2.6, 1.3, 0.2), mat("sink", (0.95, 0.95, 0.97), 0.2), 0.08)
    mirror((0, 3.85, 1.9), w=2.6, h=2.4); lamp_light((0, 1.5, 6.4), 260, (0.75, 0.85, 1.0)); clock((-3.2, 3.7, 5.3), "4:01")
    P = char((0.6, -2.5, 0.1), rot_z=180, **dict(ME, face="happy")); no_reflection(P)
    walk(P, [(0.6, -2.5, 0.1), (0.2, 1.4, 0.1)], speed=1.5, face_end=180)
    c = cam_rig(24); cam_path(c, (-2.8, -5.5, 3.0), (-2.2, -4.6, 2.9), (0.2, 2.5, 2.5), (0.2, 2.8, 2.6), dur, shake=0.012)

@shot
def RF_07(dur):   # "It was empty." — over-the-shoulder: no reflection in the mirror
    bathroom_mirror_scene()
    c = cam_rig(30); cam_path(c, (1.4, -2.6, 3.3), (1.2, -2.0, 3.2), (0.0, 3.85, 2.9), (0.0, 3.85, 2.9), dur, shake=0.008)

@shot
def RF_08(dur):   # "So which one of us is telling you this story?" — he turns around, pale and glowing: he's the reflection
    P = bathroom_mirror_scene(turn=True); ghost_glow(P, 0.2)
    c = cam_rig(34); cam_path(c, (0.9, -3.2, 3.0), (0.6, -2.4, 3.0), (0.2, 1.4, 2.6), (0.2, 1.4, 2.7), dur, shake=0.01)

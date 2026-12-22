# In This Town (isiZulu, local SA): "Gogo drives a taxi." First of the Zulu / Afrikaans / Xhosa run (22 Dec).
# Gogo stands on the ROOF of a white minibus taxi, steering wheel in hand, flying down a sunny street.
# Frame 1 = Gogo on the roof racing at the camera + hook text; the last shot is the same picture (loop).
import math, random
from kit2 import *
import toy
from patrick_shots import text3d, S, CROWD
from huss2_shots import GRANNY, TEEN, dawn
from santa_shots import MAYOR, badge

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

def sunny_street(seed=21):
    toy.ground((0.45, 0.62, 0.3), 600); hills(160)
    box((0, -4.0, 0.02), (200, 9.0, 0.04), mat("tar", (0.12, 0.12, 0.13), 0.9), 0)          # tar road
    for i in range(-20, 21): box((i * 5.0, -4.0, 0.05), (2.2, 0.25, 0.02), mat("roadline", (1, 1, 1), 0.6), 0)
    rnd = random.Random(seed)
    cols = [(0.95, 0.85, 0.55), (0.6, 0.85, 0.75), (0.95, 0.6, 0.45), (0.75, 0.75, 0.95), (1, 1, 0.9)]
    for i, x in enumerate(range(-60, 61, 10)):
        building((x, 8, 0), w=9.6, floors=rnd.choice([1, 2]), d=8, wall=cols[i % 5], seed=210 + i, shop=True)
    dawn(1.0)

def taxi(loc, rot_z=0, gogo=True, mayor_roof=False):
    """white minibus taxi, red stripe; Gogo standing on the roof with a steering wheel."""
    r = empty(loc, rot_z)
    box((0, 0, 1.75), (6.0, 2.6, 2.8), mat("taxiwhite", (0.96, 0.96, 0.94), 0.35), 0.35, parent=r)
    box((0, -1.32, 1.6), (5.8, 0.04, 0.35), mat("taxistripe", (0.85, 0.1, 0.1), 0.5), 0, parent=r)
    box((0, 1.32, 1.6), (5.8, 0.04, 0.35), mat("taxistripe", (0.85, 0.1, 0.1), 0.5), 0, parent=r)
    glass = mat("taxiglass", (0.12, 0.16, 0.22), 0.05, metal=0.2)
    for x in (-1.9, -0.6, 0.7):
        box((x, -1.32, 2.4), (1.1, 0.05, 0.9), glass, 0.08, parent=r); box((x, 1.32, 2.4), (1.1, 0.05, 0.9), glass, 0.08, parent=r)
    box((2.98, 0, 2.3), (0.06, 2.2, 1.0), glass, 0.08, parent=r)                                   # windscreen (front = +X)
    for x in (2.98,):
        for y in (-0.85, 0.85): sph((x + 0.02, y, 1.2), 0.22, mat("headlamp", (1, 1, 0.85), 0.2, emit=4), parent=r)
    for x in (-1.9, 1.9):
        for y in (-1.25, 1.25): cylz((x, y, 0.5), 0.5, 0.35, mat("tyre", (0.03, 0.03, 0.03), 0.8), 0.05, parent=r, rot=(math.radians(90), 0, 0))
    # waving passenger arms out of the windows (the whole taxi is screaming)
    arms = []
    sk = mat("skin_arm", (0.45, 0.3, 0.2), 0.4)
    for i, x in enumerate((-1.9, -0.6, 0.7)):
        a = box((x, -1.6, 2.6), (0.22, 0.7, 0.22), sk, 0.08, parent=r); arms.append((a, i))
    G = None
    if gogo:
        G = char((0.6, 0, 3.15), rot_z=-90, **dict(GRANNY, face="smug")); G['root'].parent = r
        G['root'].location = (0.6, 0, 3.15)
        bpy.ops.mesh.primitive_torus_add(location=(1.35, 0, 4.25), major_radius=0.45, minor_radius=0.07, rotation=(0, math.radians(70), 0))
        w = bpy.context.object; w.data.materials.append(mat("wheel", (0.05, 0.05, 0.05), 0.5)); w.parent = r
        cylz((1.3, 0, 3.65), 0.06, 1.0, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0, parent=r)
    M = None
    if mayor_roof:   # mayor strapped to the roof rack with the luggage
        for x in (-2.4, -1.6): box((x, 0, 3.6), (0.7, 1.4, 0.8), mat("luggage", (0.45, 0.3, 0.18), 0.7), 0.06, parent=r)
        M = char((-0.9, 0, 3.4), rot_z=0, **dict(MAYOR, face="shock")); M['root'].parent = r
        M['root'].location = (-0.9, 0, 3.4); M['root'].rotation_euler = (math.radians(-90), 0, math.radians(-90))
        for x in (-1.3, -0.4): box((x, 0, 3.75), (0.12, 2.7, 0.1), mat("rope", (0.8, 0.65, 0.35), 0.8), 0.02, parent=r)
    def f(t):
        for a, i in arms: a.rotation_euler.x = 0.6 * math.sin(t * 12 + i * 2)
        r.location.z = loc[2] + 0.06 * abs(math.sin(t * 9))                      # bumpy road
        if G: pose(G, arm_l=-80 + 8 * math.sin(t * 6), arm_r=-80 - 8 * math.sin(t * 6))
        if M: pose(M, arm_l=-170 + 20 * math.sin(t * 10), arm_r=-10)
    UPD.append(f)
    return r, G

def hero_shot(dur, label=False):
    """the hook: taxi racing straight at a low camera, Gogo on the roof."""
    sunny_street()
    r, G = taxi((-30, -4.0, 0), rot_z=0)
    def drive(t): r.location.x = -14 + 9.0 * t
    UPD.append(drive)
    c = cam_rig(22)
    def track(t):
        x = -14 + 9.0 * t
        look(c, (x + 7.5, -8.0, 3.4), (x + 0.6, -4.0, 4.3))
    UPD.append(track)

# ---------- shots ----------
@shot
def ZT_00(dur):   # "Kuleli dolobha, uGogo ushayela itekisi." — Gogo on the taxi roof racing at the camera
    hero_shot(dur)

@shot
def ZT_05(dur):   # "Ungaya kuphi ethekisini likaGogo?" — same picture (loop)
    hero_shot(dur)

@shot
def ZT_01(dur):   # "Akaze ame. Neze." — straight through a red robot, a pedestrian spins
    sunny_street(seed=22)
    cylz((4, -9.0, 2.5), 0.12, 5.0, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0)
    box((4, -9.0, 5.4), (0.7, 0.7, 1.9), mat("robotbox", (0.08, 0.08, 0.08), 0.5), 0.08)
    sph((4, -9.4, 6.0), 0.24, mat("robotred", (1, 0.02, 0.02), 0.2, emit=3))
    r, G = taxi((-25, -4.0, 0))
    UPD.append(lambda t: setattr(r.location, 'x', -16 + 14.0 * t))
    P = char((6.5, -7.8, 0.1), rot_z=180, **dict(TEEN, top=CROWD[1], face="shock"))
    def spin(t):
        k = max(0.0, t - 0.9); P['root'].rotation_euler.z = math.radians(180) + k * 14; pose(P, arm_l=-170, arm_r=-170)
    UPD.append(spin)
    c = cam_rig(20); cam_path(c, (12.0, -17.0, 3.0), (11.0, -16.5, 3.2), (2.0, -5.0, 3.0), (5.0, -5.0, 3.2), dur, shake=0.02)

@shot
def ZT_02(dur):   # "Ufuna ukwehla? Gxuma!" — a passenger dives out of the moving taxi into a pile of boxes
    sunny_street(seed=23)
    r, G = taxi((-20, -4.0, 0))
    UPD.append(lambda t: setattr(r.location, 'x', -6 + 7.0 * t))
    for i in range(6): box((3 + (i % 3) * 1.1, -9.5 - (i // 3) * 0.9, 0.5 + 0.0), (1.0, 0.8, 1.0), mat("crate", (0.75, 0.55, 0.3), 0.8), 0.05)
    J = char((-6, -5.5, 2.0), rot_z=-90, **dict(TEEN, top=CROWD[3], face="shock"))
    def jump(t):
        k = min(1.0, max(0.0, (t - 0.3) / 1.1)); x0 = -6 + 7.0 * 0.3
        J['root'].location = (x0 + (4.0 - x0 + 0.0) * k, -5.5 - 4.0 * k, 2.0 + 3.0 * math.sin(math.pi * k) - 1.5 * k)
        J['root'].rotation_euler.x = math.radians(-60 * k); pose(J, arm_l=-170, arm_r=-170, legs=20)
    UPD.append(jump)
    c = cam_rig(22); cam_path(c, (6.0, -19.0, 3.2), (6.5, -18.5, 3.4), (0.0, -5.5, 2.5), (2.5, -6.5, 2.2), dur, shake=0.02)

@shot
def ZT_03(dur):   # "Imeya yazama ukummisa." — the mayor in the road with a STOP sign, the taxi coming
    sunny_street(seed=24)
    M = char((6, -4.0, 0.1), rot_z=-90, **dict(MAYOR, face="smug"))
    cylz((6.9, -4.0, 2.0), 0.06, 4.0, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0)
    cylz((6.9, -4.0, 4.3), 0.75, 0.08, mat("stopred", (0.85, 0.08, 0.08), 0.4), 0, rot=(0, math.radians(90), 0))
    text3d("STOP", (6.97, -4.0, 4.15), 0.42, (1, 1, 1), rot=(math.radians(90), 0, math.radians(90)), extrude=0.02)
    UPD.append(lambda t: pose(M, arm_l=-170, arm_r=-90))
    r, G = taxi((-30, -4.0, 0))
    UPD.append(lambda t: setattr(r.location, 'x', -22 + 6.0 * t))
    c = cam_rig(24); cam_path(c, (16.0, -8.5, 2.2), (15.0, -8.2, 2.3), (5.0, -4.0, 2.6), (4.0, -4.0, 2.8), dur, shake=0.01)

@shot
def ZT_04(dur):   # "Manje naye ungumgibeli." — the mayor strapped to the roof rack, screaming; Gogo smug
    sunny_street(seed=25)
    r, G = taxi((-30, -4.0, 0), mayor_roof=True)
    UPD.append(lambda t: setattr(r.location, 'x', -8 + 8.0 * t))
    c = cam_rig(24)
    UPD.append(lambda t: look(c, (-8 + 8.0 * t + 2.0, -13.5, 6.0), (-8 + 8.0 * t - 0.2, -4.0, 3.9)))

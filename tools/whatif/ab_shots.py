# In This Town (Afrikaans, local SA): "In hierdie dorp braai Ouma alles." (22 Dec)
# Ouma braais everything: wors, chops, the neighbour's trampoline... and the mayor's car. Now the whole town queues for a piece.
# Frame 1 = Ouma flipping a whole car on a giant braai + hook text; the last shot is the same picture (loop).
import math, random
from kit2 import *
import toy
from patrick_shots import text3d, S, CROWD
from huss2_shots import GRANNY, TEEN, dawn
from santa_shots import MAYOR, badge

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn
OUMA = dict(GRANNY, top=(0.2, 0.55, 0.3))          # green apron top: different look from the other towns

def yard(seed=41):
    toy.ground((0.55, 0.6, 0.3), 600); hills(150)
    for i, x in enumerate(range(-30, 31, 12)): building((x, 14, 0), w=10, floors=1, d=8, wall=(0.95, 0.9, 0.8), seed=410 + i, shop=False)
    box((0, 9.0, 0.9), (60, 0.3, 1.8), mat("wall", (0.85, 0.8, 0.7), 0.8), 0.05)            # boundary wall
    dawn(1.0)

def braai(loc=(0, 0, 0), w=7.0, d=4.0):
    """giant braai: brick base, grill, flickering flames."""
    x0, y0, z0 = loc
    box((x0, y0, 0.6), (w, d, 1.2), mat("brick", (0.6, 0.25, 0.15), 0.9), 0.05)
    box((x0, y0, 1.35), (w - 0.3, d - 0.3, 0.3), mat("coals", (0.15, 0.05, 0.02), 0.9, emit=1.2), 0.02)
    for i in range(int(w / 0.5)): box((x0 - w / 2 + 0.25 + i * 0.5, y0, 1.65), (0.06, d, 0.06), mat("grill", (0.2, 0.2, 0.2), 0.4, metal=0.8), 0)
    rnd = random.Random(7); fl = []; fm = mat("flame", (1, 0.45, 0.05), 0.2, emit=6)
    for i in range(14):
        o = sph((x0 + rnd.uniform(-w / 2 + 0.5, w / 2 - 0.5), y0 + rnd.uniform(-d / 2 + 0.5, d / 2 - 0.5), 1.8), 0.3, fm); fl.append((o, rnd.uniform(0, 6)))
    def f(t):
        for o, ph in fl: k = 0.7 + 0.5 * abs(math.sin(t * 9 + ph)); o.scale = (k * 0.5, k * 0.5, k * 1.1)
    UPD.append(f)

def grilled_car(loc, flip=True):
    r = toy.car(loc, col=(0.15, 0.3, 0.75))          # the mayor's blue car (same as AB_02)
    if flip:
        def f(t): r.location.z = loc[2] + 1.2 * abs(math.sin(t * 2.2)); r.rotation_euler.y = math.pi * (0.5 - 0.5 * math.cos(min(1, (t % 2.86) / 1.43) * math.pi))
        UPD.append(f)
    return r

def ouma(loc, rot_z=0, face="smug", tongs=True):
    G = char(loc, rot_z=rot_z, **dict(OUMA, face=face))
    if tongs: box((0.9, -0.9, 3.0), (0.12, 1.6, 0.12), mat("tongs", (0.7, 0.7, 0.72), 0.3, metal=0.9), 0.02, parent=G['root'])
    UPD.append(lambda t: pose(G, arm_r=-70 + 25 * math.sin(t * 5), arm_l=-20)); return G

def hero(dur, mayor=False):
    yard()
    braai((0, 0, 0), 7.5, 4.4); grilled_car((0, 0, 2.2))
    ouma((-3.3, -3.0, 0.1), rot_z=-40, face="smug")
    badge("BRAAI", (0, 2.5, 6.5), 0.6, (1, 0.5, 0.1))
    if mayor:
        M = char((4.8, -2.0, 0.1), rot_z=50, **dict(MAYOR, face="shock")); UPD.append(lambda t: pose(M, arm_l=-170, arm_r=-170))
    c = cam_rig(22); cam_path(c, (-2.0, -11.0, 3.8), (-1.8, -10.0, 3.7), (-1.2, -1.0, 2.6), (-1.2, -1.0, 2.7), dur, shake=0.01)

@shot
def AB_00(dur): hero(dur)
@shot
def AB_05(dur): hero(dur)
@shot
def AB_03(dur): hero(dur, mayor=True)       # "Het sy sy kar ook gebraai." — the mayor sees his car on the braai

@shot
def AB_01(dur):   # "Die wors. Die tjops. Die buurman se trampoline." — wors, chops, then a trampoline on the grill
    yard(seed=42); braai((0, 0, 0), 7.5, 4.4)
    wm = mat("wors", (0.45, 0.2, 0.1), 0.5)
    for i in range(5):
        bpy.ops.mesh.primitive_torus_add(location=(-2.6, -0.8 + 0.0, 1.85), major_radius=0.5 + 0.18 * i, minor_radius=0.09)
        o = bpy.context.object; o.data.materials.append(wm)
    for x in (-0.4, 0.6): box((x, -0.6, 1.8), (0.8, 1.1, 0.15), mat("chop", (0.6, 0.3, 0.2), 0.6), 0.1)
    tr = empty((2.4, 0.2, 6.0))
    cylz((0, 0, 0), 1.6, 0.12, mat("trampoline", (0.05, 0.05, 0.08), 0.6), 0.02, parent=tr)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0), major_radius=1.6, minor_radius=0.12); o = bpy.context.object
    o.data.materials.append(mat("trampblue", (0.15, 0.4, 0.95), 0.5)); o.parent = tr
    def drop(t): tr.location.z = max(1.95, 6.0 - 9.0 * max(0.0, t - 0.6) ** 2 * 2)
    UPD.append(drop)
    ouma((-5.0, -1.2, 0.1), rot_z=-60, face="happy")
    c = cam_rig(22); cam_path(c, (0.0, -10.0, 5.6), (0.3, -9.4, 5.3), (0.0, 0, 1.8), (0.3, 0, 2.0), dur, shake=0.01)

@shot
def AB_02(dur):   # "Toe die burgemeester kla." — the mayor storms in, pointing and complaining
    yard(seed=43); braai((-2.0, 0, 0), 6.0, 4.0)
    ouma((-1.0, -2.9, 0.1), rot_z=60, face="smug")
    M = char((3.2, -3.2, 0.1), rot_z=-80, **dict(MAYOR, face="shock"))
    UPD.append(lambda t: pose(M, arm_l=-90 + 15 * math.sin(t * 10), arm_r=-20))
    toy.car((7.5, -6.0, 0), col=(0.15, 0.3, 0.75), rot_z=90)
    c = cam_rig(26); cam_path(c, (1.2, -12.0, 2.6), (1.0, -11.0, 2.6), (1.2, -3.0, 2.0), (1.2, -3.0, 2.1), dur, shake=0.008)

@shot
def AB_04(dur):   # "Nou staan die hele dorp in die ry vir 'n stukkie kar." — the whole town queuing with plates
    yard(seed=44); braai((0, 1.5, 0), 6.0, 3.6); grilled_car((0, 1.5, 1.8), flip=False)
    ouma((-3.6, -0.6, 0.1), rot_z=-20, face="happy")
    for i in range(9):
        P = char((-1.5 + 1.6 * i, -2.6 - 0.25 * i, 0.1), rot_z=90 + 10, **dict(TEEN, top=CROWD[i % 6], face="happy"))
        box((-1.5 + 1.6 * i - 0.6, -3.3 - 0.25 * i, 2.1), (0.7, 0.7, 0.05), mat("plate", (0.97, 0.97, 0.97), 0.3), 0.0)
        idle(P, sway=0.4)
    c = cam_rig(20); cam_path(c, (9.0, -14.0, 5.0), (8.0, -13.5, 4.8), (1.0, -1.0, 2.0), (0.5, -1.0, 2.1), dur, shake=0.008)

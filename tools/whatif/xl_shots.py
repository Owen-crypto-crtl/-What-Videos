# In This Town (isiXhosa, local SA): "When load shedding hits, Grandma glows." (22 Dec)
# The whole town goes dark; Makhulu glows like a lamp. Kids do homework next to her, neighbours charge phones on her.
# Frame 1 = glowing Makhulu in the dark street + hook text; the last shot is the same picture (loop).
import math, random
from kit2 import *
import toy
from patrick_shots import text3d, S, CROWD
from huss2_shots import GRANNY, TEEN, dawn
from huss1_shots import lamp_light
from santa_shots import badge

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn
KID = dict(TEEN, scale=S * 0.75)

def dark_street(seed=31, lit=None):
    """load-shedding night: no street lights. lit(t) -> 0..1 turns the windows back on."""
    toy.ground((0.2, 0.3, 0.2), 600); paving(-40, 40, -30, 14); hills(160)
    rnd = random.Random(seed)
    for i, x in enumerate(range(-30, 31, 10)): building((x, 10, 0), w=9.6, floors=rnd.choice([1, 2]), d=8, seed=310 + i, shop=False)
    win = mat("winglow", (1, 0.85, 0.5), 0.3, emit=0.0); wl = []
    for x in range(-34, 35, 3): wl.append(box((x, 5.9, 2.6 + (x % 2) * 2.5), (1.2, 0.05, 1.0), win, 0.02))
    dawn(0.0); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.12
    if lit:
        n = win.node_tree.nodes.get("Principled BSDF")
        def f(t):
            k = lit(t)
            if n: n.inputs["Emission Strength"].default_value = 3.0 * k
        UPD.append(f)

def glow_gran(loc, rot_z=0, face="smug", off=None):
    """Makhulu glowing: warm point light + a soft halo. off(t) -> 0..1 dims her (power back)."""
    G = char(loc, rot_z=rot_z, **dict(GRANNY, face=face))
    L = lamp_light((loc[0], loc[1] - 2.5, loc[2] + 2.2), 900, (1, 0.85, 0.55))           # light on the people around her
    halo = cylz((0, 1.0, 2.8), 2.6, 0.05, mat("halo", (1, 0.8, 0.35), 0.2, emit=2.2), 0.0, parent=G['root'], rot=(math.radians(90), 0, 0))   # glow disc behind her
    def f(t):
        k = 1.0 - (off(t) if off else 0.0)
        L.data.energy = 900 * k; s = (0.001 + k) * (1 + 0.06 * math.sin(t * 6)); halo.scale = (s, s, s)
    UPD.append(f); return G

def hero(dur):
    dark_street()
    glow_gran((0, -1.0, 0.1), face="smug")
    for i, (x, y) in enumerate(((-3.4, -0.2), (3.4, -0.4), (-2.6, 1.6), (2.8, 1.4))):
        P = char((x, y, 0.1), rot_z=(-60 if x < 0 else 60), **dict(TEEN, top=CROWD[i], face="happy")); idle(P, sway=0.6)
    badge("LOAD SHEDDING", (0, 3.0, 7.0), 0.5, (1, 0.3, 0.2))
    c = cam_rig(24); cam_path(c, (0.4, -8.5, 2.4), (0.3, -7.3, 2.4), (0, -1.0, 1.9), (0, -1.0, 2.0), dur, shake=0.01)

@shot
def XL_00(dur): hero(dur)
@shot
def XL_05(dur): hero(dur)

@shot
def XL_01(dur):   # everyone walks to her house
    dark_street(seed=32)
    glow_gran((0, 2.0, 0.1), face="happy")
    for i in range(8):
        x0 = -16 + 2.2 * i if i < 4 else 16 - 2.2 * (i - 4)
        P = char((x0, -3.0, 0.1), rot_z=0, **dict(TEEN, top=CROWD[i % 6], face="happy"))
        walk(P, [(x0, -3.0, 0.1), (x0 * 0.35, 0.0, 0.1)], speed=2.4)
    c = cam_rig(20); cam_path(c, (0, -16.0, 5.0), (0, -14.5, 4.6), (0, 0.5, 1.8), (0, 0.5, 2.0), dur, shake=0.01)

@shot
def XL_02(dur):   # kids do homework next to her
    dark_street(seed=33)
    glow_gran((0, 0.6, 0.1), face="happy")
    box((0, -1.6, 1.1), (4.4, 1.6, 0.12), mat("table", (0.55, 0.35, 0.2), 0.7), 0.04)
    for x in (-1.6, 1.6): box((x, -1.6, 0.55), (0.12, 1.4, 1.0), mat("table", (0.55, 0.35, 0.2), 0.7), 0.02)
    for i, x in enumerate((-1.4, 0.0, 1.4)):
        box((x, -1.7, 1.2), (0.9, 0.6, 0.05), mat("paper", (0.97, 0.97, 0.93), 0.8), 0.0)
        K = char((x, -2.8, 0.1), rot_z=180, **dict(KID, top=CROWD[i + 2], face="happy")); idle(K, talk=(i == 1), sway=0.3)
    c = cam_rig(22); cam_path(c, (2.5, -8.5, 3.4), (2.0, -7.8, 3.2), (0, -1.2, 1.6), (0, -1.0, 1.7), dur, shake=0.008)

@shot
def XL_03(dur):   # neighbours charge their phones on her
    dark_street(seed=34)
    G = glow_gran((0, 0.0, 0.1), face="smug")
    cab = mat("cable", (0.05, 0.05, 0.05), 0.5)
    for i, (x, y) in enumerate(((-3.0, -1.5), (3.0, -1.5), (-2.0, -3.2), (2.2, -3.4))):
        P = char((x, y, 0.1), rot_z=180 + (-30 if x < 0 else 30), **dict(TEEN, top=CROWD[i], face="happy")); pose(P, arm_l=-60, arm_r=-60)
        ph = box((x * 0.85, y + 0.4, 1.9), (0.35, 0.08, 0.6), mat("phone", (0.1, 0.1, 0.12), 0.2), 0.04)
        sc = box((x * 0.85, y + 0.35, 1.9), (0.28, 0.02, 0.5), mat("phonescreen", (0.3, 0.9, 0.4), 0.2, emit=2.0), 0.0)
        # cable from her hand to the phone
        a, b = Vector((0, 0.0, 2.4)), Vector((x * 0.85, y + 0.4, 1.9)); m = (a + b) / 2; d = b - a
        cy = cylz((m.x, m.y, m.z), 0.04, d.length, cab, 0); cy.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    badge("100%", (0, -1.0, 5.6), 0.5, (0.3, 0.95, 0.4))
    c = cam_rig(22); cam_path(c, (0.3, -11.5, 3.6), (0.3, -10.5, 3.4), (0, -1.2, 1.9), (0, -1.2, 2.0), dur, shake=0.008)

@shot
def XL_04(dur):   # the power comes back... and Makhulu goes dark
    on = lambda t: ease((t - 0.8) / 0.3)
    dark_street(seed=35, lit=on)
    G = glow_gran((0, 0.0, 0.1), face="shock", off=on)
    lamp_light((0, -6, 8), 0, (1, 0.9, 0.7))
    c = cam_rig(26); cam_path(c, (0, -9.5, 2.4), (0, -7.5, 2.5), (0, 0, 2.2), (0, 0, 2.4), dur, shake=0.005)

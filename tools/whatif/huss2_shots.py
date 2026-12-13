# In This Town: HUSS HUSS HUSS — "Grandma" (our own take). Everyone sleeps in except 104-year-old Grandma.
import math, random
from kit2 import *
from patrick_shots import text3d, S, CROWD, GRAN
from huss1_shots import lamp_light

SHOTS = {}
def shot(fn): SHOTS[fn.__name__] = fn; return fn

GRANNY = dict(GRAN, top=(0.95, 0.2, 0.55), pants=(0.25, 0.25, 0.35), face="puff")
TEEN = dict(skin="tan", pants=(0.12, 0.2, 0.45), hair="fade", face="happy", hood=False, scale=S)

def dawn(level=0.0):
    """level 0 = 5 am blue dark, 1 = sunrise."""
    w = bpy.context.scene.world.node_tree.nodes
    ramp = [n for n in w if n.type == 'VALTORGB'][0]
    lo = (0.05 + 0.6 * level, 0.07 + 0.35 * level, 0.2 + 0.1 * level, 1); hi = (0.02 + 0.3 * level, 0.03 + 0.2 * level, 0.08 + 0.2 * level, 1)
    ramp.color_ramp.elements[0].color = lo; ramp.color_ramp.elements[1].color = hi
    w["Background"].inputs[1].default_value = 0.3 + 0.9 * level
    toy.sun((10 + 10 * level, -30, 30), 0.2 + 2.8 * level)

def sleepy_street(level=0.0, seed=5):
    toy.ground((0.3, 0.6, 0.3), 600); paving(-40, 40, -30, 14); hills(160)
    rnd = random.Random(seed)
    for i, x in enumerate(range(-30, 31, 10)): building((x, 10, 0), w=9.6, floors=rnd.choice([2, 3]), d=8, seed=90 + i, shop=False)
    zz = []
    for i, x in enumerate((-20, -10, 0, 10, 20)):
        o = text3d("Zzz", (x + 2, 5.6, 6.5 + (i % 2)), 0.9, (0.85, 0.9, 1.0)); zz.append((o, o.location.z, i))
    def drift(t):
        for o, z0, i in zz: o.location.z = z0 + 0.3 * math.sin(t * 1.5 + i); o.rotation_euler.y = 0.15 * math.sin(t + i)
    UPD.append(drift)
    cylz((-3.5, 0.5, 3.2), 0.1, 6.4, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0)
    sph((-3.5, 0.5, 6.5), 0.3, mat("lampbulb", (1, 0.9, 0.7), 0.2, emit=10)); lamp_light((-3.0, 0.2, 6.0), 900 * (1 - 0.6 * level))
    dawn(level)

def pushups(P, period=0.8, t0=0.0):
    """plank facing -Y side-on to camera, arms straight down, body bobbing."""
    r = P['root']; base_z = r.location.z
    def f(t):
        ph = ((t - t0) / period) % 1.0; k = 0.5 - 0.5 * math.cos(2 * math.pi * ph)   # 0 up .. 1 down
        r.rotation_euler.x = math.radians(78 + 6 * k); r.location.z = base_z + 0.55 - 0.35 * k
        pose(P, arm_l=-80 - 40 * k, arm_r=-80 - 40 * k)
    UPD.append(f)

def granny_pushups(loc=(-1.6, -1.0, 0.1), rot_z=90):
    G = char(loc, rot_z=rot_z, **GRANNY)
    box((0, -0.1, 4.95), (1.32, 1.32, 0.18), mat("headband", (1, 1, 1), 0.6), 0.03, parent=G['root'])
    pushups(G); return G

def teens_collapsed(xs=(1.2, 3.0, 4.8), y=-1.6):
    out = []
    for i, x in enumerate(xs):
        T = char((x, y, 0.35), rot_z=90, **dict(TEEN, top=CROWD[i], face="puff"))
        T['root'].rotation_euler.x = math.radians(-90); out.append((T, i))
    def pant(t):
        for T, i in out: T['root'].location.z = 0.35 + 0.06 * abs(math.sin(t * 7 + i)); pose(T, arm_l=-170, arm_r=-10)
    UPD.append(pant); return out

def open_cam(c, dur):
    cam_path(c, (2.8, -9.5, 2.2), (2.3, -8.3, 2.3), (-0.5, 0, 1.6), (-0.6, 0, 1.7), dur, shake=0.015)

@shot
def H2_00(dur):   # 5 am: whole street asleep (Zzz) — Grandma doing push-ups under the lamp
    sleepy_street(0.0); granny_pushups(); c = cam_rig(26); open_cam(c, dur)

@shot
def H2_08(dur):   # sunrise, same frame: Grandma still doing push-ups, the teens collapsed panting beside her (loop)
    sleepy_street(0.55); granny_pushups(); teens_collapsed(); c = cam_rig(26); open_cam(c, dur)

@shot
def H2_01(dur):   # "Everyone… except Grandma." — push in on her
    sleepy_street(0.0); granny_pushups()
    c = cam_rig(32); cam_path(c, (1.8, -7.5, 1.8), (1.0, -5.0, 1.4), (-1.6, -1.0, 1.0), (-1.6, -1.0, 1.0), dur, shake=0.01)

@shot
def H2_02(dur):   # close: huss huss huss
    sleepy_street(0.1); granny_pushups()
    c = cam_rig(36); cam_path(c, (2.2, -4.6, 1.3), (1.9, -4.1, 1.25), (0.3, -1.0, 0.9), (0.3, -1.0, 0.9), dur, shake=0.02)

def rooster(loc):
    r = empty(loc, 0); m = mat("roost", (0.95, 0.9, 0.85), 0.6)
    box((0, 0, 0.6), (0.7, 1.0, 0.7), m, 0.2, parent=r); box((0, -0.55, 1.15), (0.4, 0.4, 0.45), m, 0.12, parent=r)
    box((0, -0.55, 1.45), (0.12, 0.35, 0.22), mat("comb", (0.9, 0.1, 0.1), 0.5), 0.04, parent=r)
    box((0, -0.82, 1.15), (0.14, 0.18, 0.1), mat("beak", (1, 0.7, 0.1), 0.5), 0.02, parent=r)
    for x in (-0.15, 0.15): box((x, -0.76, 1.22), (0.08, 0.02, 0.02), mat("ink", (0.01, 0.01, 0.01), 0.3), 0.0, parent=r)   # closed eyes
    for x in (-0.15, 0.15): cylz((x, 0, 0.13), 0.04, 0.26, mat("beak", (1, 0.7, 0.1), 0.5), 0, parent=r)
    return r

@shot
def H2_03(dur):   # a hundred push-ups before the roosters wake up — sleeping rooster on the fence, counter 100
    sleepy_street(0.05)
    for x in range(-6, 3): box((x, 1.5, 0.6), (0.15, 0.15, 1.2), mat("fencew", (0.95, 0.95, 0.9), 0.6), 0.02)
    box((-2, 1.5, 1.1), (9, 0.1, 0.15), mat("fencew", (0.95, 0.95, 0.9), 0.6), 0.02)
    rooster((0.5, 1.5, 1.2)); text3d("Zzz", (1.4, 1.2, 3.4), 0.5, (0.85, 0.9, 1.0))
    granny_pushups((-2.2, -0.6, 0.1))
    cnt = text3d("97", (-2.2, -0.3, 3.4), 0.9, (1, 0.85, 0.1))
    def count(t): cnt.data.body = str(min(100, 97 + int(t / 0.8)))
    UPD.append(count)
    c = cam_rig(26); cam_path(c, (0.2, -8.5, 2.2), (-0.2, -7.4, 2.2), (-0.6, 0.5, 1.6), (-0.6, 0.5, 1.7), dur, shake=0.015)

@shot
def H2_04(dur):   # she ran past the mailman — he was in a car
    sleepy_street(0.3)
    G = char((-9, -8.5, 0.1), rot_z=90, **dict(GRANNY, face="smug"))
    walk(G, [(-9, -8.5, 0.1), (20, -8.5, 0.1)], speed=6.5, mode="run")
    van = empty((-9, -4.5, 0.05), 0)
    box((0, 0, 1.3), (4.0, 2.0, 2.2), mat("van", (0.95, 0.95, 0.95), 0.5), 0.15, parent=van)
    box((0, -1.02, 1.6), (2.4, 0.04, 0.6), mat("vanstripe", (0.15, 0.35, 0.9), 0.5), 0.0, parent=van)
    for x in (-1.3, 1.3):
        for y in (-1.0, 1.0): cylz((x, y, 0.4), 0.4, 0.3, mat("tyre", (0.05, 0.05, 0.05), 0.8), 0.05, parent=van, rot=(math.radians(90), 0, 0))
    text3d("MAIL", (0, -1.06, 2.2), 0.45, (0.15, 0.35, 0.9), extrude=0.02).parent = van
    def drive(t): van.location.x = -6 + 4.0 * t
    UPD.append(drive)
    c = cam_rig(24)
    def track(t):   # camera tracks Grandma as she overtakes the van
        gx = G['root'].location.x
        look(c, (gx - 2.5, -15.5, 1.8 + 0.03 * math.sin(t * 9)), (gx + 0.8, -6.5, 1.6))
    UPD.append(track)

@shot
def H2_05(dur):   # the town's fastest teenagers challenge her — start line
    sleepy_street(0.45)
    box((0, -2.5, 0.12), (14, 0.25, 0.02), mat("startline", (1, 1, 1), 0.5), 0)
    for x in (-6.5, 6.5): cylz((x, -2.5, 2.2), 0.1, 4.4, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0)
    box((0, -2.5, 4.4), (13, 0.15, 1.0), mat("bannerr", (0.95, 0.15, 0.15), 0.5), 0.03); text3d("RACE", (0, -2.62, 4.4), 0.7, (1, 1, 1))
    teens = []
    for i, x in enumerate((-3.5, -1.5, 0.5)):
        T = char((x, -3.0, 0.1), rot_z=0, **dict(TEEN, top=CROWD[i], face="smug")); teens.append((T, i))
    def stretch(t):
        for T, i in teens: pose(T, arm_l=-170 + 30 * math.sin(t * 4 + i), arm_r=-170 - 30 * math.sin(t * 4 + i), legs=12 * math.sin(t * 3 + i))
    UPD.append(stretch)
    G = char((3.0, -3.0, 0.1), rot_z=0, **dict(GRANNY, face="smile"))
    box((0, -0.1, 4.95), (1.32, 1.32, 0.18), mat("headband", (1, 1, 1), 0.6), 0.03, parent=G['root']); idle(G, sway=0.4)
    c = cam_rig(24); cam_path(c, (0.5, -12.5, 2.2), (0.3, -10.5, 2.4), (0, -2.5, 2.0), (0, -2.5, 2.2), dur, shake=0.015)

@shot
def H2_06(dur):   # She's 104 — close on Grandma, AGE 104
    sleepy_street(0.5)
    G = char((0, -2.0, 0.1), rot_z=0, **dict(GRANNY, face="smug"))
    box((0, -0.1, 4.95), (1.32, 1.32, 0.18), mat("headband", (1, 1, 1), 0.6), 0.03, parent=G['root']); idle(G, sway=0.4)
    text3d("AGE 104", (0, 1.5, 4.6), 1.0, (1, 0.85, 0.1))
    c = cam_rig(36); cam_path(c, (0.3, -7.5, 2.2), (0.2, -6.4, 2.1), (0, -2.0, 2.3), (0, -2.0, 2.3), dur, shake=0.012)

@shot
def H2_07(dur):   # finish line: teens collapsed, catching their breath; Grandma jogging away
    sleepy_street(0.6)
    box((0, -0.2, 0.12), (14, 0.25, 0.02), mat("startline", (1, 1, 1), 0.5), 0)
    box((0, -0.2, 4.4), (13, 0.15, 1.0), mat("bannerf", (0.15, 0.6, 0.25), 0.5), 0.03); text3d("FINISH", (0, -0.32, 4.4), 0.7, (1, 1, 1))
    for x in (-6.5, 6.5): cylz((x, -0.2, 2.2), 0.1, 4.4, mat("pole", (0.25, 0.27, 0.3), 0.4, metal=0.6), 0)
    teens_collapsed(xs=(-2.5, -0.6, 1.3), y=-1.8)
    G = char((0.6, -0.6, 0.1), rot_z=90, **dict(GRANNY, face="happy"))
    walk(G, [(0.6, -0.6, 0.1), (9, 2, 0.1)], speed=1.7, mode="run")
    c = cam_rig(24); cam_path(c, (0, -9.5, 2.0), (0.3, -8.3, 2.3), (0, -1.5, 0.9), (0.3, -1.5, 1.1), dur, shake=0.015)
